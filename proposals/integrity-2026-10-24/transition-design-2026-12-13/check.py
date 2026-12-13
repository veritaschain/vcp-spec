"""Offline CP-004 illustration. Public test seeds. Never give this program real records."""
import base64
import hashlib
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

# All keys are public fixtures. Role names have no authority outside this example.
KEYS = {role: Ed25519PrivateKey.from_private_bytes(bytes([i]) * 32)
        for i, role in enumerate(("source", "witness", "producer", "converter", "anchor"), 1)}
DOMAIN = b"CP004-LAB-20261213/"
LEGACY = (
    b"a|1791504000000000000|10.00\n",
    b"b|1791504000000000001|10.0\n",
    b"c|1791504000000000256|0.01\n",
)
REG = b"registration/demo-1\n"
NUM = b"numeric/unix_no_leap/ns/lexeme-1\n"
RULE = b"one-to-one/keep-order/price-unchanged/ns-to-pair-1\n"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def canonical(value):
    """Only generated objects, arrays, printable ASCII strings and null."""
    if isinstance(value, dict):
        for key, item in value.items():
            require(type(key) is str, "key")
            canonical(key)
            canonical(item)
    elif isinstance(value, list):
        for item in value:
            canonical(item)
    elif value is not None:
        require(type(value) is str and value.isascii() and value.isprintable(), "scalar")
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("ascii")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def message(label, obj):
    return DOMAIN + label.encode("ascii") + b"\x00" + canonical(obj)


def commit(label, obj):
    return digest(message(label, obj))


def sign(role, label, obj):
    raw = message(label, obj)
    sig = KEYS[role].sign(raw)
    KEYS[role].public_key().verify(sig, raw)
    return {"body": obj, "signature": base64.b64encode(sig).decode("ascii")}


def iso(ns):
    require(type(ns) is str and re.fullmatch(r"0|[1-9][0-9]{0,18}", ns), "ns spelling")
    n = int(ns)
    require(n <= 2**63 - 1, "ns overflow")
    sec, frac = divmod(n, 10**9)
    dt = datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=sec)
    return dt.strftime("%Y-%m-%dT%H:%M:%S") + f".{frac:09d}Z"


def root(items):
    # RFC 6962 shape over decoded 32-byte digests, for this toy format only.
    require(len(items) > 0, "empty batch")
    if len(items) == 1:
        return hashlib.sha256(b"\x00" + bytes.fromhex(items[0])).digest()
    k = 1 << ((len(items) - 1).bit_length() - 1)
    return hashlib.sha256(b"\x01" + root(items[:k]) + root(items[k:])).digest()


def build(rows=LEGACY, numeric=NUM, target="service-A"):
    manifest, values = [], []
    for row in rows:
        require(re.fullmatch(rb"[a-z]\|[0-9]+\|[0-9]+\.[0-9]+\n", row), "toy source")
        name, ns, price = row[:-1].decode("ascii").split("|")
        stamp = iso(ns)
        sig = KEYS["source"].sign(row)
        KEYS["source"].public_key().verify(sig, row)
        manifest.append({"id": name, "bytes": digest(row), "signatureBytes": digest(sig)})
        values.append((name, ns, price, stamp))
    require(len({v[0] for v in values}) == len(rows), "duplicate identity")
    source = commit("source-list", manifest)
    old_root = root([m["bytes"] for m in manifest]).hex()

    # M reads preserved bytes. X below has no dependency on a witness signature.
    witness = sign("witness", "m-sign", {
        "contract": "toy-M", "sourceContract": "toy-source", "key": "witness",
        "batch": "old-7", "tree": "toy-6962", "root": old_root,
        "count": str(len(rows)), "first": values[0][0], "last": values[-1][0],
        "policy": digest(REG), "source": source, "target": target,
        "claimedAtNs": "1797120000000000000"})
    policies = {"registration": digest(REG), "numeric": digest(numeric)}
    plan = {"source": source, "sourceContract": "toy-source", "targetContract": "toy-X",
            "chain": "new-1", "rules": digest(RULE), "policies": policies,
            "map": [[v[0], "new-" + v[0]] for v in values]}
    plan_id = commit("plan", plan)
    events, previous = [], None
    for name, ns, price, stamp in values:
        event = {"contract": "toy-X", "chain": plan["chain"], "id": "new-" + name,
                 "policies": policies, "ns": ns, "iso": stamp, "price": price,
                 "origin": {"kind": "derived", "plan": plan_id, "entry": name},
                 "mode": "linked" if previous else "start", "previous": previous}
        previous = commit("x-event", event)
        proof = sign("producer", "x-sign", {"contract": "toy-X", "key": "producer",
                                            "event": previous, "id": event["id"]})
        events.append({"event": event, "proof": proof})
    tree = root([e["proof"]["body"]["event"] for e in events]).hex()
    output = commit("output-list", events)
    anchor = sign("anchor", "x-anchor", {
        "contract": "toy-X", "tree": "toy-6962", "batch": "new-7", "chain": plan["chain"],
        "root": tree, "count": str(len(events)), "first": events[0]["event"]["id"],
        "last": events[-1]["event"]["id"], "policies": policies, "output": output,
        "key": "anchor", "target": "service-X", "claimedAtNs": "1797120001000000000"})
    external = commit("x-external", anchor)
    result = {"plan": plan_id, "source": source, "output": output, "anchorInput": external,
              "root": tree, "key": "converter", "count": str(len(events))}
    return {"sourceList": manifest, "witness": witness, "externalInput": commit("m-external", witness),
            "plan": plan, "events": events, "anchor": anchor,
            "attestation": sign("converter", "attest", result)}


def controls(v):
    for wrong in ("", "00", "+1", "-1", "1e9", " 1", "1\n", 1, True, "9223372036854775808"):
        try:
            iso(wrong)
        except ValueError:
            continue
        raise ValueError("unexpected timestamp acceptance")
    for wrong in ((), (LEGACY[0], LEGACY[0])):
        try:
            build(rows=wrong)
        except ValueError:
            continue
        raise ValueError("unexpected batch acceptance")
    require(iso("0") == "1970-01-01T00:00:00.000000000Z", "epoch")
    require(iso("9223372036854775807") == "2262-04-11T23:47:16.854775807Z", "upper bound")
    require(iso("1791504000000000000") != iso("1791504000000000001"), "lost ns")
    other = build(target="service-B")
    require(other["externalInput"] != v["externalInput"] and
            other["attestation"] == v["attestation"], "M must be separate")
    policy = build(numeric=NUM + b"\n")
    require(policy["witness"] == v["witness"] and
            policy["attestation"] != v["attestation"], "numeric policy binding")
    reverse = build(rows=LEGACY[::-1])
    require(reverse["witness"] != v["witness"] and
            reverse["attestation"] != v["attestation"], "order")
    # The same EventHash list leaves the tree intact, but a different proof
    # changes the ordered output digest that the target anchor also covers.
    events = v["events"]
    changed = [{"event": e["event"], "proof": dict(e["proof"], signature="")} for e in events]
    body = v["anchor"]["body"]
    require(root([e["proof"]["body"]["event"] for e in changed]).hex() == body["root"] and
            commit("output-list", changed) != body["output"], "event signature coverage")
    # Keeping a signature while changing the count cannot validate that new assertion.
    witness = v["witness"]
    try:
        KEYS["witness"].public_key().verify(
            base64.b64decode(witness["signature"]), message("m-sign", dict(witness["body"], count="2")))
    except InvalidSignature:
        return
    raise ValueError("modified count")


if __name__ == "__main__":
    expected = build()
    controls(expected)
    result = json.dumps(expected, sort_keys=True, indent=2) + "\n"
    if sys.argv[1:] == ["--emit"]:
        sys.stdout.buffer.write(result.encode("ascii"))
    else:
        require(len(sys.argv) == 1, "usage: check.py [--emit]")
        require(Path(__file__).with_name("vector.json").read_bytes() == result.encode("ascii"),
                "frozen fixture differs")
        print("PASS: Python reconstruction, fixture bytes and transition controls")
