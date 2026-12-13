"""Offline, deterministic check of review fixtures. Reject drift, even in stored reports."""
import json
import sys
from collections import Counter
from copy import deepcopy

import checks
import vectors as v

PINS = {
    "008": "5c08e5955d3dcea40ee6b61055a53e1bb22cef843daef48d2a24fb22cdfd02cb",
    "009": "76b96861e6e7e85c8412bbc8de551bf298f66fc9328f90ce9d067cc0ff9ce55c",
}


def expect_error(fn, argument):
    try:
        fn(argument)
    except (ValueError, TypeError):
        return
    raise ValueError(f"unexpected acceptance {argument!r}")


def controls(data):
    # UTF-16 key order differs from scalar order. Combining characters stay unchanged.
    test = {"\ue000": "e\u0301", "\U00010000": "é"}
    v.require(v.jcs(test) == '{"𐀀":"é","":"é"}'.encode(), "unicode order")
    expect_error(v.jcs, "\ud800")
    expect_error(v.tree, [])
    expect_error(v.witness, 0)
    for sample, key, sub, validator in (
        ("Witness1", "SourceManifest", "Entries", checks.M_SCHEMA),
        ("Capture", None, "Packages", checks.X_SCHEMA),
    ):
        empty = deepcopy(data[sample]["Wire"])
        (empty[key] if key else empty)[sub] = []
        v.require(not validator.is_valid(empty), "empty batch " + sample)
    expect_error(v.batch, [data["Capture"]["Wire"]["Packages"][0]] * 2)
    expect_error(lambda s: json.loads(s, object_pairs_hook=v.distinct), '{"k":1,"k":2}')
    v.require(v.iso("0") == "1970-01-01T00:00:00.000000000Z", "epoch")
    v.require(v.iso(str(v.MAX)) == "2262-04-11T23:47:16.854775807Z", "max")
    for n in (2**53-1, 2**53, 2**53+1, v.T0, v.T0+1):
        v.require(v.uint(str(n)) == n and v.iso(str(n)) != v.iso(str(n+1)), "precision")
    for bad in ["", "01", "-0", "+1", " 1", "1\n", "1e5", "1.0", "１", True, 1, str(2**63)]:
        expect_error(v.uint, bad)
    v.uint(str(v.LIMIT), 1, v.LIMIT)
    for bad in ("0", str(2**31)):
        expect_error(lambda s: v.uint(s, 1, v.LIMIT), bad)
    migration = data["Migration"]
    h = migration["Wire"]["Packages"][0]["EventStatement"]["EventHash"]
    root = migration["Wire"]["AnchorEnvelope"]["AnchorStatement"]["MerkleRoot"]
    for count, index in [("0", "0"), ("3", "3"), ("3", "-1"), ("1", "0")]:
        v.require(not v.prove(h, index, count, migration["Paths"][0], root), "invalid inclusion")
    env = data["Witness1"]["Wire"]["Envelope"]
    s = env["Signature"]
    for noncanonical in (s + "\n", s[:-2], s + "=", s[:-4] + "AAAA"):
        v.require(not v.valid("witness", v.frame(v.M, "sign", env["Statement"]), noncanonical), "base64")
    # Numeric values never enter JCS in this closed test profile.
    for obj in (checks.M_SCHEMA, checks.X_SCHEMA):
        obj.check_schema(obj.schema)
    for name in ("Witness1", "Witness3", "Capture", "Migration"):
        schema = checks.M_SCHEMA if name.startswith("W") else checks.X_SCHEMA
        schema.validate(data[name]["Wire"])


def rehearse(migration):
    """Exercise a synthetic cutover with a separate, local authorization policy."""
    wire = migration["Wire"]
    plan = wire["DerivationPlan"]
    source = v.digest(v.X, "source-list", wire["SourceManifest"])
    first = wire["Packages"][0]["EventCommitment"]
    v.require(source == plan["SourceDigest"] and first["ChainMode"] == "start" and
              first["PreviousEventHash"] is None, "fresh chain")
    frozen = {"legacy": v.jcs(migration["SourceRows"]), "legacy-report": b"retained\n"}
    store = frozen.copy()
    store["target"] = v.jcs(wire)
    store["target-report"] = migration["Report"].encode()
    before = store.copy()
    state = "shadow"
    log = []

    def authorize(action, signer):
        nonlocal state
        frm, to = {"cutover": ("shadow", "live"), "recover": ("halted", "live")}[action]
        record = [action, source, plan["ChainID"], migration["ExternalInput"], str(len(log))]
        message = b"LAB/transition\0" + v.jcs(record)
        sig = v.sign(signer, message)
        if state != frm or not v.valid("converter", message, sig):
            return False
        state = to
        log.append([record, sig])
        return True

    v.require(authorize("cutover", "converter"), "cutover")
    # A substitution can leave membership intact and still stop new issuance.
    if checks.check_x(migration, "event-signature-changed")[0] == "FAIL":
        state = "halted"
    v.require(state == "halted" and not authorize("recover", "producer"), "halt")
    v.require(store == before and all(store[k] == raw for k, raw in frozen.items()), "retention")
    v.require(authorize("recover", "converter") and state == "live", "recovery")
    v.require(store == before and len(log) == 2, "no rewrite")
    return v.hx(v.jcs(log))


def run():
    for name, pin in {
        "cases.json": "35b0cae7ed0757fd6c7fe13fb32422042fce6948b12d96d4dac7a726435c525b",
        "cp008.schema.json": "db0dc1f52659d4e91dee5d892c889242a23bc820085268b93c5c689d7a7e1c29",
        "cp009.schema.json": "18cdeab60f7f94383f7fce9833e3b008f776922497ae40dd30f8b8b4741e48e5",
    }.items():
        v.require(v.hx((v.HERE / name).read_bytes()) == pin, "input drift " + name)
    for n, want in PINS.items():
        path = v.HERE.parents[1] / "proposals/integrity-split-2026-12-13" / f"VCP-CP-2026-{n}.md"
        v.require(v.hx(path.read_bytes()) == want, "review pin " + n)
    built = v.build()
    controls(built)
    generated = (json.dumps(built, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()
    v.require(generated == (v.HERE / "vectors.json").read_bytes(), "vector drift")
    cases = v.read("cases.json")
    v.require(set(cases) == {"Witness3", "Migration"}, "case suites")
    report = {}
    for suite, ops in cases.items():
        check = checks.check_m if suite == "Witness3" else checks.check_x
        for op, expected in ops.items():
            verdict, facts = check(built[suite], op)
            v.require(verdict == expected, suite + "/" + op)
            failed = sorted(k for k, x in facts.items() if x is False)
            unknown = sorted(k for k, x in facts.items() if x is None)
            if op == "failure-and-unknown":
                v.require(failed and unknown and verdict == "FAIL", "precedence")
            report[suite + "/" + op] = [verdict, failed, unknown]
    totals = Counter(row[0] for row in report.values())
    v.require(totals == {"PASS":2, "ABSENT":1, "FAIL":49, "UNASSESSED":15}, "case count")
    return dict(cases=report, sizes=len(v.SIZES), positions=sum(v.SIZES),
                transitionLogSHA256=rehearse(built["Migration"]),
                totals=dict(totals), vectorSHA256=v.hx(generated))


if __name__ == "__main__":
    raw = (json.dumps(run(), indent=2, sort_keys=True) + "\n").encode()
    if sys.argv[1:] == ["--report"]:
        sys.stdout.buffer.write(raw)
    else:
        v.require(len(sys.argv) == 1, "usage: verify.py [--report]")
        v.require(raw == (v.HERE / "results.json").read_bytes(), "result drift")
        print("Python OK: review pins, schemas, vectors, 71 sizes / 3297 positions, 67 cases")
