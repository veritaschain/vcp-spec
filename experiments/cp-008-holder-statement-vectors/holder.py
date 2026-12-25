"""Evaluate one case against the CP-008 revision 2 draft. `off` disables named rules for the controls."""
import base64
import hashlib
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cp-008-009-review-vectors"))
import vectors as v  # noqa: E402  Recipe of the text under review: JCS, frames, tree, public test keys.

H = "VCP-CP008-HOLDER-1"
OLD = "VCP-CP008-WITNESS-1"
RESERVED = ("holder-statement", "holder-receipt")
SCHEMA = json.loads((HERE / "holder.schema.json").read_text(encoding="utf-8"))
ENVELOPE, MANIFEST = (Draft202012Validator({"$defs": SCHEMA["$defs"], "$ref": "#/$defs/" + n})
                      for n in ("envelope", "manifest"))

# edwards25519, RFC 8032 section 5.1
P = 2**255 - 19
Q = 2**252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, -1, P) % P
ROOT = pow(2, (P - 1) // 4, P)
ZERO = (0, 1, 1, 0)


def add(a, b):
    m, n = (a[1] - a[0]) * (b[1] - b[0]), (a[1] + a[0]) * (b[1] + b[0])
    c, d = 2 * D * a[3] * b[3], 2 * a[2] * b[2]
    e, f, g, h = n - m, d - c, d + c, n + m
    return e * f % P, g * h % P, f * g % P, e * h % P


def mul(k, a):
    out = ZERO
    while k:
        if k & 1:
            out = add(out, a)
        a, k = add(a, a), k >> 1
    return out


def neg(a):
    return -a[0] % P, a[1], a[2], -a[3] % P


def encode(a):
    z = pow(a[2], -1, P)
    x, y = a[0] * z % P, a[1] * z % P
    return (y | (x & 1) << 255).to_bytes(32, "little")


def decode(raw, strict=True):
    """Return a point, or None. Without `strict`, reduce y and ignore the sign of x = 0."""
    n = int.from_bytes(raw, "little")
    y, sign = n & (2**255 - 1), n >> 255
    if strict and y >= P:
        return None
    y %= P
    square = (y * y - 1) * pow(D * y * y + 1, -1, P) % P
    x = pow(square, (P + 3) // 8, P)
    if x * x % P != square:
        x = x * ROOT % P
    if x * x % P != square or (strict and not x and sign):
        return None
    x = -x % P if x & 1 != sign else x
    return x, y, 1, x * y % P


BASE = decode((4 * pow(5, -1, P) % P).to_bytes(32, "little"))


def is_zero(a):
    return a[0] % P == 0 and (a[1] - a[2]) % P == 0


def key_point(raw, off=()):
    """Section 3 item 3, first condition."""
    if "key-check" in off:
        return decode(raw, strict=False)
    a = decode(raw)
    if a is None or is_zero(mul(8, a)):
        return None
    return a if "key-subgroup" in off or is_zero(mul(Q, a)) else None


def verify(key_hex, message, text, off=()):
    raw = bytes.fromhex(key_hex)
    a = key_point(raw, off)
    if a is None:
        return None
    try:
        sig = base64.b64decode(text, validate=True)
    except ValueError:
        return False
    if len(sig) != 64 or v.b64(sig) != text:
        return False
    s = int.from_bytes(sig[32:], "little")
    if s >= Q and "s-range" not in off:
        return False
    k = int.from_bytes(hashlib.sha512(sig[:32] + raw + message).digest(), "little") % Q
    r = add(mul(s, BASE), neg(mul(k, a)))
    if "cofactorless" in off:
        point = decode(sig[:32])
        return point is not None and is_zero(mul(8, add(r, neg(point))))
    return encode(r) == sig[:32]


def receipt_bytes(fields):
    return b"LAB/receipt\0" + v.jcs(fields)


def receipt_digest(receipt):
    return v.hx(receipt_bytes(receipt["Fields"]) + base64.b64decode(receipt["Signature"]))


def authentic(receipt):
    return v.valid("service", receipt_bytes(receipt["Fields"]), receipt["Signature"])


def unique(items):
    names = [(x["Role"], x["ArtifactID"]) for x in items]
    return len(names) == len(set(names))


def interval(entry, upper, lower, off):
    if entry is None or (upper is not None and lower is not None and lower > upper and "contradiction" not in off):
        return None
    start, end, open_ended = int(entry["Start"]), int(entry["End"]), False
    revocation = entry.get("Revocation")
    if revocation is not None and "revocation" not in off:
        if "EffectiveAtNs" in revocation:
            end = min(end, int(revocation["EffectiveAtNs"]))
        else:
            open_ended = "revocation-time" not in off
    if upper is not None and upper < start:
        return False
    if lower is not None and lower >= end and "lower-after-end" not in off:
        return False
    if upper is None or open_ended:
        return None
    if upper > end or (upper == end and "end-exclusive" not in off):
        return False if "after-end-open" in off else None
    governs = entry.get("Governs", "acceptance" if "unstated-is-signing" in off else "signing")
    if governs == "acceptance" or "lower-bound" in off:
        return True
    return True if lower is not None and lower >= start else None


def status(facts):
    if False in facts.values():
        return "FAIL"
    return "UNASSESSED" if None in facts.values() else "PASS"


def evaluate(z, off=()):
    rows, chosen = z["SourceRows"], z["Selected"]
    raw = [base64.b64decode(r["Raw"]) for r in rows]
    digests = [v.hx(b) for b in raw]
    facts = {
        "records": digests == chosen["Records"],
        "historical": all(v.valid("original", b, r["Original"]) for b, r in zip(raw, rows)),
        "approval": all(v.valid("approval", b, r["Approval"]) for b, r in zip(raw, rows)),
        "sourceAuthority": True if z.get("SourceAuthority") else None,
    }
    env, listed = z.get("Envelope"), z.get("SourceManifest")
    if env is None:
        return "ABSENT", facts
    s = env["Statement"]
    facts["schema"] = "schema" in off or (
        ENVELOPE.is_valid(env) and (listed is None or MANIFEST.is_valid(listed)))
    try:
        message = v.frame(H, "sign", s)
    except ValueError:  # A JSON number has no frame in this profile.
        return status(facts), facts

    trust, name = z.get("Trust"), s["KeyID"]
    entry = None if trust is None else trust.get(name)
    facts["signature"] = verify(z["Keys"][name], message, env["Signature"], off) if name in z["Keys"] else None
    facts["authority"] = None if trust is None else (
        entry is not None and entry["Role"] == "holder" and "Excluded" not in entry)

    same = {k: x for k, x in s.items() if k not in ("StatementID", "ClaimedAtNs")}
    facts["statement"] = same == chosen["Statement"]
    facts["policy"] = None if "Policy" not in z else s["PolicyDigest"] == v.hx(base64.b64decode(z["Policy"]))
    facts["retainedRoot"] = v.tree(digests)[0] == s["SourceRoot"]
    committed = None
    facts["manifest"] = facts["recordDigests"] = facts["chaining"] = None
    if listed is not None:
        arrays = [e["Signatures"] for e in listed["Entries"]] + [listed["BatchArtifacts"]]
        committed = v.digest(H, "manifest", listed) == s["ManifestDigest"]
        facts["manifest"] = committed and ("duplicates" in off or all(map(unique, arrays)))
        facts["recordDigests"] = [e["RecordDigest"] for e in listed["Entries"]] == digests
        facts["chaining"] = "chaining" in off or not any(x["Role"] in RESERVED for a in arrays for x in a)

    upper = lower = None
    seen = z.get("Receipt")
    known = {x["Digest"] for x in listed["BatchArtifacts"]} if committed else set()
    for source in z.get("SourceReceipts", []):
        if authentic(source) and source["Fields"][3] and ("commitment" in off or receipt_digest(source) in known):
            at = v.uint(source["Fields"][2])
            lower = at if lower is None else lower if "latest-bound" in off else max(lower, at)
    if "claimed-time" in off and lower is None:
        lower = v.uint(s["ClaimedAtNs"])
    facts["receipt"] = authentic(seen) if seen else None
    if seen:
        target, data, at, final = seen["Fields"]
        facts["target"] = target == s["TargetID"]
        facts["input"] = data == v.digest(H, "external", env)
        facts["finality"] = True if final else None
        facts["time"] = None if at is None else True
        checks = ("receipt", "target", "input", "finality", "time")
        if at is not None and ("receipt-checks" in off or all(facts[k] is True for k in checks)):
            upper = v.uint(at)
        if None not in (upper, lower) and lower > upper and "contradiction" not in off:
            facts["time"] = False
    facts["interval"] = interval(entry, upper, lower, off)
    return status(facts), facts


def summary(z, off=()):
    verdict, facts = evaluate(z, off)
    return [verdict, sorted(k for k, x in facts.items() if x is False),
            sorted(k for k, x in facts.items() if x is None)]


def merge(target, patch):
    """RFC 7396 JSON Merge Patch. A null removes a member, which here means "not supplied"."""
    if not isinstance(patch, dict):
        return patch
    out = dict(target) if isinstance(target, dict) else {}
    for k, x in patch.items():
        if x is None:
            out.pop(k, None)
        else:
            out[k] = merge(out.get(k), x)
    return out
