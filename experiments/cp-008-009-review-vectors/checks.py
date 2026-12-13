"""Known-answer controls on frozen archives. No external records or CLI paths."""
import base64
from copy import deepcopy

from jsonschema import Draft202012Validator

import vectors as v


def same(x, y):
    return v.jcs(x) == v.jcs(y)


def status(checks):
    if False in checks.values():
        return "FAIL"
    return "UNASSESSED" if None in checks.values() else "PASS"


def receipt(op, target, external):
    # Authentication by a separate synthetic service key, no live receipt adapter.
    if op in ("receipt-missing", "failure-and-unknown"):
        return {"receipt": None}
    service = "other" if op == "receipt-other-target" else "lab-service"
    observed = None if op == "time-missing" else str(v.T0 + 3000)
    final = op != "receipt-not-final"
    data = [service, "0"*64 if op == "receipt-other-input" else external, observed, final]
    message = b"LAB/receipt\0" + v.jcs(data)
    sig = v.sign("service", message)
    return {"receipt": v.valid("service", message, sig), "target": data[0] == target,
            "input": data[1] == external, "time": None if not observed else v.uint(observed) > v.T0,
            "finality": True if final else None}


def source_checks(rows, reference, op):
    # The fixture archive is selected out-of-band. An unsupported key is not a pass.
    raw = [v.base64.b64decode(r["Raw"]) for r in rows]
    return {
        "records": [r["Raw"] for r in rows] == [r["Raw"] for r in reference],
        "historical": all(v.valid("original", b, r["Original"]) for b, r in zip(raw, rows)),
        "approval": None if op == "missing-approval" else all(
            v.valid("approval", b, r["Approval"]) for b, r in zip(raw, rows)),
        "sourceAuthority": None if op == "historical-authorization-missing" else True,
    }


def check_m(ref, op):
    z = deepcopy(ref)
    w = z["Wire"]
    env, manifest = w["Envelope"], w["SourceManifest"]
    s = env["Statement"]
    rows = z["SourceRows"]
    if op == "source-approval-changed":
        rows[0]["Approval"] = rows[1]["Approval"]
    if op == "different-source":
        rows[0]["Raw"] = rows[1]["Raw"]
    facts = source_checks(rows, ref["SourceRows"], op)
    if op == "absent":
        del w["Envelope"]
        v.require("Envelope" not in w and status(facts) == "PASS", op)
        return "ABSENT", facts
    if op in ("bad-signature", "failure-and-unknown"):
        env["Signature"] = rows[0]["Original"]
    if op == "order-changed":
        manifest["Entries"].reverse()
    if op == "duplicate-artifact":
        manifest["BatchArtifacts"].append(manifest["BatchArtifacts"][0])
    if op == "extra-member":
        s["Unlisted"] = "field"
    if op == "count-as-number":
        s["EventCount"] = 3
        facts["schema"] = M_SCHEMA.is_valid(w)
        return status(facts), facts
    edits = {"resigned-count": ("EventCount", "2"), "resigned-first": ("FirstEventID", "old-1"),
             "resigned-last": ("LastEventID", "old-1"), "resigned-source-root": ("SourceRoot", "0"*64),
             "resigned-policy": ("PolicyDigest", "0"*64), "resigned-key-id": ("KeyID", "producer")}
    if op in edits:
        key, value = edits[op]
        s[key] = value
        env["Signature"] = v.sign("witness", v.frame(v.M, "sign", s))
    now = v.T0 + 3000
    end = now - 1 if op == "outside-interval" else now + 1
    facts["authority"] = None if op == "trust-missing" else (
        s["KeyID"] == "witness" and v.T0 <= now <= end and op != "revoked-key")
    facts["signature"] = v.valid("witness", v.frame(v.M, "sign", s), env["Signature"])
    if op in edits:
        v.require(facts["signature"], "re-signed control")
    facts["schema"] = M_SCHEMA.is_valid(w)
    facts["manifest"] = None if op == "manifest-missing" else (
        same(manifest, ref["Wire"]["SourceManifest"]) and
        s["ManifestDigest"] == v.digest(v.M, "manifest", manifest))
    facts["policy"] = None if op == "source-policy-missing" else s["PolicyDigest"] == v.hx(v.REG)
    # Match every assertion against the independently reconstructed archive.
    facts["statement"] = same(s, ref["Wire"]["Envelope"]["Statement"])
    facts["recordDigests"] = None if op == "manifest-missing" else (
        [e["RecordDigest"] for e in manifest["Entries"]] ==
        [v.hx(base64.b64decode(row["Raw"])) for row in rows])
    facts["retainedRoot"] = v.tree([v.hx(base64.b64decode(row["Raw"])) for row in rows])[0] == s["SourceRoot"]
    facts.update(receipt(op, s["TargetID"], v.digest(v.M, "external", env)))
    if op == "bad-signature":
        v.require(facts["historical"] and not facts["signature"], op)
    return status(facts), facts


def check_x(ref, op):
    z = deepcopy(ref)
    w, paths = z["Wire"], z["Paths"]
    env, att = w["AnchorEnvelope"], w["Attestation"]
    a, t = env["AnchorStatement"], att["MigrationStatement"]
    packages, plan, archive = w["Packages"], w["DerivationPlan"], w["SourceManifest"]
    p = packages[0]
    event, stmt = p["EventCommitment"], p["EventStatement"]
    if op == "unsupported-profile":
        return "UNASSESSED", {"selector": None}
    if op == "subset":
        # A positive membership result for one disclosed item cannot prove full submission.
        signed = v.valid("anchor", v.frame(v.X, "anchor-sign", a), env["Signature"])
        proof = v.prove(stmt["EventHash"], "0", a["EventCount"], paths[0], a["MerkleRoot"])
        v.require(signed and proof, "subset")
        return "UNASSESSED", {"membership": proof, "fullBatch": None}
    if op == "duplicate-event":
        packages[1] = p
    if op == "order-changed":
        packages.reverse()
    if op == "wrong-chain":
        event["Header"]["ChainID"] = "old"
    if op == "missing-predecessor":
        packages[1]["EventCommitment"]["PreviousEventHash"] = None
    if op == "old-as-predecessor":
        event["PreviousEventHash"] = archive[0]["Artifacts"][0]["Digest"]
    if op == "wrong-origin":
        event["Origin"]["Kind"] = "capture"
    if op == "approval-changed":
        event["Payload"]["Approval"] = packages[1]["EventCommitment"]["Payload"]["Approval"]
    if op == "extra-package-member":
        p["Extra"] = "x"
    if op in ("resigned-bad-iso", "resigned-wrong-policy"):
        if op == "resigned-bad-iso":
            event["Header"]["TimestampISO"] = v.iso(str(v.T0+1))
        else:
            event["Header"]["PolicyID"] = "wrong"
        stmt["EventHash"] = v.digest(v.X, "event", event)
        p["Signature"] = v.sign("producer", v.frame(v.X, "event-sign", stmt))
    if op == "event-signature-changed":
        p["Signature"] = packages[1]["Signature"]
    if op in ("anchor-signature-changed", "failure-and-unknown"):
        env["Signature"] = p["Signature"]
    if op == "converter-signature-changed":
        att["Signature"] = p["Signature"]
    edits = {"resigned-count": ("EventCount", "2"), "resigned-first": ("FirstEventID", "new-1"),
             "resigned-last": ("LastEventID", "new-1"), "resigned-wrong-output": ("OutputDigest", "0"*64)}
    if op in edits:
        key, value = edits[op]
        a[key] = value
        env["Signature"] = v.sign("anchor", v.frame(v.X, "anchor-sign", a))
    if op == "short-path":
        paths[0].pop()
    if op == "extra-path":
        paths[0].append("0"*64)
    if op == "bad-node-length":
        paths[0][0] = "00"
    if op == "misplaced-batch":
        archive.reverse()
    if op == "duplicate-entry":
        archive[1]["EntryID"] = archive[0]["EntryID"]
    if op == "duplicate-artifact":
        archive[0]["Artifacts"].append(archive[0]["Artifacts"][0])
    if op == "batch-in-mapping":
        plan["Mapping"][0]["SourceEntryID"] = "@batch"
    if op == "duplicate-target":
        plan["Mapping"][1]["EventID"] = "new-0"
    if op == "missing-mapping":
        plan["Mapping"].pop()
    if op == "changed-report":
        z["Report"] += " "
    facts = source_checks(z["SourceRows"], ref["SourceRows"], op)
    facts["schema"] = X_SCHEMA.is_valid(w)
    facts["archive"] = None if op == "source-list-missing" else (
        same(archive, ref["Wire"]["SourceManifest"]) and
        v.digest(v.X, "source-list", archive) == plan["SourceDigest"] == t["SourceDigest"])
    facts["plan"] = same(plan, ref["Wire"]["DerivationPlan"]) and v.digest(v.X, "plan", plan) == t["PlanDigest"]
    facts["authority"] = None if op == "missing-converter-authority" else t["KeyID"] == "converter"
    entry_ids = [entry["EntryID"] for entry in archive]
    facts["archiveStructure"] = None if op == "source-list-missing" else (
        entry_ids[-1] == "@batch" and len(set(entry_ids)) == len(entry_ids) and
        all(len(set(a["ArtifactID"] for a in row["Artifacts"])) == len(row["Artifacts"]) for row in archive))
    projected = [(m["SourceEntryID"], m["EventID"]) for m in plan["Mapping"]]
    target_ids = [item["EventCommitment"]["Header"]["EventID"] for item in packages]
    facts["mapping"] = None if op == "source-list-missing" else (
        projected == list(zip(entry_ids[:-1], target_ids, strict=True)) and
        len(set(target_ids)) == len(target_ids) and set(target_ids).isdisjoint(entry_ids))
    ids, hashes = [], []
    for i, item in enumerate(packages):
        e, st = item["EventCommitment"], item["EventStatement"]
        h = e["Header"]
        ids.append(h["EventID"])
        facts[f"event{i}"] = same(item, ref["Wire"]["Packages"][i])
        facts[f"identity{i}"] = (st["KeyID"] == "producer" and e["ContractID"] == st["ContractID"] == a["ContractID"] == v.X
            and st["ActorID"] == h["ActorID"] == a["ActorID"] and st["EventID"] == h["EventID"]
            and st["ChainID"] == h["ChainID"] == a["ChainID"] == plan["ChainID"])
        facts[f"origin{i}"] = e["Origin"] == dict(Kind="derived", PlanDigest=t["PlanDigest"],
                                                  SourceEntryID=ref["Wire"]["SourceManifest"][i]["EntryID"])
        row = z["SourceRows"][i]
        facts[f"innerApproval{i}"] = None if op == "missing-approval" else (
            v.valid("approval", base64.b64decode(row["Raw"]), e["Payload"]["Approval"]))
        facts[f"time{i}"] = v.iso(h["TimestampInt"]) == h["TimestampISO"]
        facts[f"policy{i}"] = (
            h["PolicyID"] == e["RegistrationPolicyBinding"]["PolicyID"] == e["PolicyIdentification"]["PolicyID"]
            and all(e[field] == a[field] == plan[field] == v.CTX[field]
                    for field in ("NumericPolicyBinding", "RegistrationPolicyBinding")))
        facts[f"chain{i}"] = (e["ChainMode"] == ("linked" if i else "start") and
                              e["PreviousEventHash"] == (hashes[-1] if i else None))
        hashes.append(v.digest(v.X, "event", e))
        facts[f"signature{i}"] = (st["EventHash"] == hashes[-1] and
            v.valid("producer", v.frame(v.X, "event-sign", st), item["Signature"]))
        idx = "1" if i == 0 and op == "wrong-inclusion-index" else str(i)
        facts[f"proof{i}"] = v.prove(hashes[-1], idx, a["EventCount"], paths[i], a["MerkleRoot"])
    facts["tree"] = v.tree(hashes)[0] == a["MerkleRoot"]
    facts["list"] = v.digest(v.X, "output-list", packages) == a["OutputDigest"] == t["OutputDigest"]
    facts["batch"] = (len(ids) == len(set(ids)) == v.uint(a["EventCount"], 1, v.LIMIT) and
                      ids[0] == a["FirstEventID"] and ids[-1] == a["LastEventID"])
    facts["anchor"] = v.valid("anchor", v.frame(v.X, "anchor-sign", a), env["Signature"])
    ext = v.digest(v.X, "external", env)
    facts["attestation"] = v.valid("converter", v.frame(v.X, "migration-sign", t), att["Signature"])
    facts["link"] = ext == t["AnchorInputDigest"] and v.hx(z["Report"].encode()) == t["ReportDigest"]
    facts.update(receipt(op, a["TargetID"], ext))
    if op in edits:
        v.require(facts["anchor"], "changed but signed anchor")
    if op == "event-signature-changed":
        v.require(facts["tree"] and not facts["list"] and not facts["signature0"], op)
    if op in ("resigned-bad-iso", "resigned-wrong-policy"):
        v.require(facts["signature0"] and not (facts["time0"] and facts["policy0"]), op)
    return status(facts), facts


M_SCHEMA = Draft202012Validator(v.read("cp008.schema.json"))
X_SCHEMA = Draft202012Validator(v.read("cp009.schema.json"))
