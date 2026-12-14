"""Bounded verification of additional synthetic cases; no VCP conformance claim."""
import argparse
import hashlib
import json
from pathlib import Path

import cbor2
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HINT = -65537


class OutsideCorpus(ValueError):
    pass


def sha(*data):
    h = hashlib.sha256()
    for item in data:
        h.update(item)
    return h.digest()


def ensure(ok, reason):
    if not ok:
        raise OutsideCorpus(reason)


def item_end(data, start, depth=0):
    # A deliberately small, bounded CBOR structural scanner. Only integer
    # or text map labels are needed in this corpus; no indefinite items.
    ensure(depth <= 16 and start < len(data), "truncated or deep CBOR")
    major, ai = data[start] >> 5, data[start] & 31
    i = start + 1
    ensure(ai < 28, "indefinite or reserved encoding")
    if ai < 24:
        n = ai
    else:
        k = 1 << (ai - 24)
        ensure(i + k <= len(data), "truncated argument")
        n = int.from_bytes(data[i:i+k], "big")
        i += k
    if major in (0, 1, 7):
        return i
    if major in (2, 3):
        ensure(n <= len(data) - i, "truncated string")
        return i + n
    if major == 6:
        return item_end(data, i, depth + 1)
    ensure(major in (4, 5) and n <= 1024, "unsupported container")
    seen = set()
    for _ in range(n):
        end = item_end(data, i, depth + 1)
        if major == 5:
            label = cbor2.loads(data[i:end])
            ensure(type(label) in (int, str), "unsupported map label")
            ensure(label not in seen, "duplicate map label")
            seen.add(label)
            end = item_end(data, end, depth + 1)
        i = end
    return i


def parse(raw, detached=False):
    ensure(raw.startswith(b"\xd2\x84") and len(raw) <= 65536, "outer form")
    fields, pos = [], 2
    for _ in range(4):
        end = item_end(raw, pos)
        fields.append(raw[pos:end])
        pos = end
    ensure(pos == len(raw), "trailing bytes")
    ensure(fields[0][0] >> 5 == 2 and fields[1][0] >> 5 == 5
           and fields[3][0] >> 5 == 2, "Sign1 field types")
    ensure(fields[2] == b"\xf6" if detached else fields[2][0] >> 5 == 2,
           "payload form")
    p, u, b, s = [cbor2.loads(field) for field in fields]
    ensure(p and p[0] >> 5 == 5 and item_end(p, 0) == len(p), "protected map")
    headers = cbor2.loads(p)
    ensure(headers.get(1) == -8 and isinstance(headers.get(4), bytes)
           and len(s) == 64 and isinstance(headers.get(15), dict), "protected fields")
    claims = headers[15]
    ensure(isinstance(claims.get(1), str) and isinstance(claims.get(2), str),
           "service/subject claims")
    e = b"\xd2\x84" + fields[0] + b"\xa0" + fields[2] + fields[3]
    return headers, u, b, s, p, e


def valid_signature(key, sig, message):
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(key)).verify(sig, message)
        return True
    except InvalidSignature:
        return False


def signature_message(protected, payload):
    return cbor2.dumps(["Signature1", protected, b"", payload])


def signed_record(envelope, key):
    body = bytes.fromhex(envelope["body"])
    if not valid_signature(key, bytes.fromhex(envelope["signature"]), body):
        raise RuntimeError("Fixture authority signature invalid")
    return json.loads(body)


def root_for(entry, method, size, index, path):
    ensure(type(size) is int and type(index) is int and 0 <= index < size
           and 0 < size <= 1024 and len(path) <= 32, "proof bounds")
    ensure(method in ("A1", "A2"), "unsupported local method")
    r = sha(b"\x00", entry if method == "A1" else sha(entry))
    fn, sn = index, size - 1
    for p in path:
        ensure(isinstance(p, bytes) and len(p) == 32 and sn != 0, "proof shape")
        if fn & 1 or fn == sn:
            r = sha(b"\x01", p, r)
            while fn != 0 and not fn & 1:
                fn >>= 1
                sn >>= 1
        else:
            r = sha(b"\x01", r, p)
        fn >>= 1
        sn >>= 1
    ensure(sn == 0, "incomplete proof")
    return r


def evaluate(f):
    raw, wire = bytes.fromhex(f["statement"]), bytes.fromhex(f["receipt"])
    out = {"case": f["case"], "variant": f["variant"],
           "statement_sha256": sha(raw).hex(), "receipt_sha256": sha(wire).hex(),
           "entry_sha256": "", "issuer_signature": "not_checked",
           "receipt_math": "not_checked", "computed_root": "", "matching_rules": 0,
           "position_and_size": "unassessed", "issuance_time": "unassessed",
           "history_consistency": "unassessed", "source_completeness": "unassessed",
           "local_vcp_batch_integrity": "unassessed"}

    def finish(outcome):
        return dict(out, outcome=outcome)

    try:
        h, _, payload, s, p, entry = parse(raw)
        out["entry_sha256"] = sha(entry).hex()
        ensure(h[15][1] == "https://issuer.example" and h[4] == b"ISSUER"
               and h.get(3) == "application/json", "issuer headers")
        if not valid_signature(f["issuer_key"], s, signature_message(p, payload)):
            out["issuer_signature"] = "invalid"
            return finish("rejected_issuer_signature")
        out["issuer_signature"] = "valid"
        rh, u, _, rs, rp, _ = parse(wire, detached=True)
        ensure(rh.get(395) == 1 and rh[4] == b"K1" and rh[15][2] == h[15][2],
               "receipt fields")
        service = rh[15][1]
        proofs = u[396][-1]
        ensure(len(proofs) == 1, "expected one proof")
        size, index, path = cbor2.loads(proofs[0])
        key = signed_record(f["key_record"], f["key_authority"])
        key_matches = (key["kind"] == "receipt-key" and key["service"] == service
                       and key["kid"] == "K1" and key["receipt_sha256"] == sha(wire).hex())
        if not key_matches:
            return finish("context_insufficient_key")
        # Diagnostic math under a declared test trial; it cannot authorize a rule.
        root = root_for(entry, f["diagnostic_trial"], size, index, path)
        out["computed_root"] = root.hex()
        out["receipt_math"] = "valid" if valid_signature(
            key["public_key"], rs, signature_message(rp, root)) else "invalid"

        if service not in f["allowlist"]:
            return finish("rejected_service")
        if key["status"] == "compromised":
            return finish("context_insufficient_key")
        ensure(key["status"] in ("current", "retired"), "key status")
        if HINT in rh and rh[HINT] not in ("A1", "A2"):
            return finish("context_insufficient_rule")

        applicable = set()
        for record in f["rules"]:
            doc = signed_record(record, f["archive_key"])
            if (doc["kind"] != "entry-rule" or doc["service"] != service
                    or doc["preprocessing"] != "restricted-E-v1"):
                continue
            binding = (doc.get("receipt_sha256") == sha(wire).hex()
                       if f["mode"] == "receipt" else
                       doc.get("entry_sha256") == sha(entry).hex())
            if binding:
                applicable.add((doc["rule"], doc["epoch"], doc["method"]))
        if f["mode"] == "preconfigured":
            applicable = {(f["configured_method"], "preconfigured", f["configured_method"])}
        for _, _, method in applicable:
            candidate_root = root_for(entry, method, size, index, path)
            if valid_signature(key["public_key"], rs, signature_message(rp, candidate_root)):
                out["matching_rules"] += 1
        if not applicable:
            return finish("context_insufficient_rule")
        if f["configured_method"] and any(
                method != f["configured_method"] for _, _, method in applicable):
            return finish("rejected_context_conflict")
        if len(applicable) != 1:
            return finish("context_ambiguous_rule")
        return finish("verified_inclusion" if out["matching_rules"] == 1
                      else "rejected_receipt_proof_or_signature")
    except OutsideCorpus:
        return finish("rejected_restricted_input")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fixtures", type=Path)
    args = p.parse_args()
    reports = [evaluate(f) for f in json.loads(args.fixtures.read_bytes())]
    print(json.dumps(reports, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
