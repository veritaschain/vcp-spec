"""Generate a separate deterministic, synthetic corpus; never modify 27 Nov inputs."""
import argparse
import copy
import json
import sys
from pathlib import Path

import cbor2

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from make_fixtures import authority_record, cbor, json_bytes, public, sha, sign1, statement, test_key

SERVICE = "https://transparency.example"
OTHER = "https://other-transparency.example"
ISSUER = "https://issuer.example"
PRIMARY = "urn:example:fixture:primary"
SIBLING = "urn:example:fixture:sibling"
HINT = -65537  # local experiment label, not a registered or proposed COSE parameter
issuer = test_key("statement issuer")
service = test_key("K1")
archive = test_key("entry-rule archive authority")
key_authority = test_key("historical signing key authority")
first = statement(issuer, PRIMARY)
second = statement(issuer, SIBLING)
sibling = sha(b"\x00" + second)


def make_statement(subject, observation):
    return sign1(issuer, {1: -8, 3: "application/json", 4: b"ISSUER",
                          15: {1: ISSUER, 2: subject}}, {},
                 json_bytes({"artifact": subject, "observation": observation}))


def leaf(entry, method="A1"):
    return sha(b"\x00" + (entry if method == "A1" else sha(entry)))


def node(left, right):
    return sha(b"\x01" + left + right)


def receipt(entry=first, *, service_id=SERVICE, subject=PRIMARY, path=None,
            size=2, root=None, extra=None, key=service):
    path = [sibling] if path is None else path
    root = node(leaf(entry), path[0]) if root is None else root
    protected = {1: -8, 4: b"K1", 15: {1: service_id, 2: subject}, 395: 1}
    protected.update(extra or {})
    return sign1(key, protected, {396: {-1: [cbor([size, 0, path])]}},
                 root, detached=True)


def replace_fields(raw, *, unprotected=None, signature=None, payload=None):
    obj = cbor2.loads(raw).value
    p, u, b, s = obj
    return cbor(cbor2.CBORTag(18, [p, u if unprotected is None else unprotected,
                                  b if payload is None else payload,
                                  s if signature is None else signature]))


def rule(entry, *, service_id=SERVICE, rule_id="A1", method="A1", epoch="epoch-1",
         exact_receipt=None):
    body = {"kind": "entry-rule", "service": service_id,
            "rule": rule_id, "method": method, "epoch": epoch,
            "preprocessing": "restricted-E-v1"}
    if exact_receipt is None:
        body["entry_sha256"] = sha(entry).hex()
    else:
        body["receipt_sha256"] = sha(exact_receipt).hex()
    return authority_record(archive, body)


def key_record(wire, *, service_id=SERVICE, status="current", key=service):
    return authority_record(key_authority, {
        "kind": "receipt-key", "service": service_id, "kid": "K1",
        "public_key": public(key), "receipt_sha256": sha(wire).hex(),
        "epoch": "key-epoch-1", "status": status,
    })


def fixture(case, variant, *, raw=first, wire=None, rules=None, key_status="current",
            service_id=SERVICE, allowed=None, mode="archive", configured=None,
            trial="A1", event_time=None, auth_wire=None, key=service):
    wire = receipt() if wire is None else wire
    return {
        "case": case, "variant": variant, "statement": raw.hex(),
        "receipt": wire.hex(), "issuer_key": public(issuer),
        "archive_key": public(archive), "key_authority": public(key_authority),
        "allowlist": [SERVICE] if allowed is None else allowed,
        "mode": mode, "configured_method": configured or "",
        "diagnostic_trial": trial,
        "unsigned_event_time": event_time or "",
        "rules": [rule(first)] if rules is None else rules,
        "key_record": key_record(wire if auth_wire is None else auth_wire,
                                 service_id=service_id, status=key_status, key=key),
    }


def make():
    cases = []
    # CX-02: a real signed policy Statement and Receipt cannot authorize their own rule.
    policy_subject = "urn:example:fixture:policy"
    policy = make_statement(policy_subject, "proposed entry rule A1")
    cases.append(fixture("CX-02", "policy_bootstrap", raw=policy,
                         wire=receipt(policy, subject=policy_subject), rules=[]))

    # The hint is deliberately a local unknown protected label and is signed.
    cases.append(fixture("CX-03", "unknown_protected_rule",
                         wire=receipt(extra={HINT: "unknown-rule"})))
    cases.append(fixture("CX-04", "authenticated_conflict", configured="A1",
                         rules=[rule(first, rule_id="A2", method="A2", epoch="epoch-2")]))

    ordinary = receipt()
    # The original protected/payload/signature elements use canonical lengths;
    # adding an unprotected map item only is the intended exact-byte change.
    with_map = replace_fields(first, unprotected={42: [ordinary]})
    cases.append(fixture("CX-05", "unprotected_map_added", raw=with_map))
    # Nonminimal byte-string length preserves decoded protected bytes.
    assert first[:2] == b"\xd2\x84" and first[2] == 0x58
    nonminimal = first[:2] + b"\x59\x00" + first[3:]
    cases.append(fixture("CX-06", "retained_length_changed", raw=nonminimal,
                         mode="preconfigured", configured="A1", rules=[]))
    cases.append(fixture("CX-07", "A2_against_A1_root", mode="preconfigured",
                         configured="A2", trial="A2", rules=[]))

    # Unsupported restricted-corpus encodings, not blanket base-COSE rules.
    parts = cbor2.loads(first).value
    malformed = {
        "nonminimal_tag": b"\xd8\x12" + first[1:],
        "indefinite_array": b"\xd2\x9f" + first[2:] + b"\xff",
        "indefinite_protected_bstr": b"\xd2\x84\x5f" + cbor(parts[0]) + b"\xff"
                                    + cbor(parts[1]) + cbor(parts[2]) + cbor(parts[3]),
        "detached_statement": cbor(cbor2.CBORTag(18, [parts[0], {}, None, parts[3]])),
        "duplicate_unprotected_label": b"\xd2\x84" + cbor(parts[0])
                                        + b"\xa2\x01\x00\x01\x01" + cbor(parts[2]) + cbor(parts[3]),
    }
    for variant, raw in malformed.items():
        cases.append(fixture("CX-08", variant, raw=raw))
    cases.append(fixture("CX-11", "unsigned_time_only", rules=[],
                         event_time="2025-01-01T00:00:00Z"))

    # The extra unprotected metadata is outside the signed root; the exact
    # Receipt digest authorization for the rule no longer applies.
    exact = rule(first, exact_receipt=ordinary)
    changed_map = dict(cbor2.loads(ordinary).value[1])
    changed_map[42] = "unsigned metadata"
    changed_receipt = replace_fields(ordinary, unprotected=changed_map)
    cases.append(fixture("CX-12", "exact_binding", wire=ordinary,
                         mode="receipt", rules=[exact]))
    cases.append(fixture("CX-12", "binding_changed", wire=changed_receipt,
                         mode="receipt", rules=[exact]))

    # Two distinct authorized rule/epoch identities using the same A1 bytes.
    # This does not assume a collision between A1 and A2.
    cases.append(fixture("CX-13", "two_matching_rules",
                         rules=[rule(first, rule_id="A1-old"),
                                rule(first, rule_id="A1-new", epoch="epoch-2")]))
    cases.append(fixture("CX-14", "compromised_claimed_old_time", key_status="compromised",
                         event_time="2025-01-01T00:00:00Z"))

    foreign = test_key("supplemental other service")
    cases.append(fixture("CX-15", "valid_wrong_service", service_id=OTHER, key=foreign,
                         wire=receipt(service_id=OTHER, key=foreign),
                         rules=[rule(first, service_id=OTHER)]))

    # Test specific failure with complete preconfigured A1 context. The new
    # test authority attests to the exact mutated Receipt bytes, independently
    # of whether the cryptographic signature on that Receipt is correct.
    changed_statement = make_statement(PRIMARY, "different signed observation")
    bad_proof = dict(cbor2.loads(ordinary).value[1])
    bad_proof[396] = {-1: [cbor([2, 0, [sha(b"unrelated sibling")]])]}
    bad_sig = bytearray(cbor2.loads(ordinary).value[3])
    bad_sig[0] ^= 1
    for variant, raw, wire in (
        ("statement_changed", changed_statement, ordinary),
        ("proof_changed", first, replace_fields(ordinary, unprotected=bad_proof)),
        ("signature_changed", first, replace_fields(ordinary, signature=bytes(bad_sig))),
    ):
        cases.append(fixture("CX-16", variant, raw=raw, wire=wire,
                             mode="preconfigured", configured="A1", rules=[]))

    # Four-leaf tree, index 0. A proof of the same shape also reconstructs
    # the signed root when the unprotected claimed tree size is 3.
    third = leaf(make_statement("urn:example:fixture:third", "third"))
    fourth = leaf(make_statement("urn:example:fixture:fourth", "fourth"))
    path = [sibling, node(third, fourth)]
    root = node(node(leaf(first), sibling), path[1])
    full = receipt(path=path, size=4, root=root)
    smaller = receipt(path=path, size=3, root=root)
    cases.append(fixture("CX-18", "original_size_4", wire=full))
    cases.append(fixture("CX-18", "mutated_size_3", wire=smaller))
    # Confirm the same protected bytes/signature: the size is not signed directly.
    a, b = cbor2.loads(full).value, cbor2.loads(smaller).value
    assert a[0] == b[0] and a[3] == b[3] and full != smaller

    # Service S2 is allowed here, independently of S1's unrelated archive rule.
    cases.append(fixture("CX-20", "other_allowed_service",
                         wire=receipt(service_id=OTHER, key=foreign),
                         service_id=OTHER, allowed=[SERVICE, OTHER], key=foreign))
    cases.append(fixture("CX-20", "different_entry", raw=changed_statement,
                         wire=receipt(changed_statement)))
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.write_bytes((json.dumps(make(), sort_keys=True, indent=2) + "\n").encode())


if __name__ == "__main__":
    main()
