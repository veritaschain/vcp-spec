"""Build vectors.json: one complete case, and one RFC 7396 patch for each other case. Public test keys only."""
import base64
import hashlib
import json
from copy import deepcopy

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

import holder as h
from holder import v

LOWER, CLAIMED, UPPER = v.T0 + 50, v.T0 + 100, v.T0 + 3000
SEED = v.sha(b"PUBLIC cp008-r2 test/holder")
KEY = Ed25519PrivateKey.from_private_bytes(SEED)
IDENTITY = h.encode(h.ZERO)


def public(key):
    return key.public_key().public_bytes_raw()


def order8():
    for y in range(2, 100):
        p = h.decode(y.to_bytes(32, "little"))
        if p and not h.is_zero(h.mul(4, h.mul(h.Q, p))):
            return h.mul(h.Q, p)
    raise ValueError("no point of order 8")


def backend(key, message, text):
    """What OpenSSL says without the key check of section 3 item 3."""
    try:
        Ed25519PublicKey.from_public_bytes(key).verify(base64.b64decode(text), message)
        return True
    except InvalidSignature:
        return False


def sign(z, key=KEY, profile=h.H):
    z["Envelope"]["Signature"] = v.b64(key.sign(v.frame(profile, "sign", z["Envelope"]["Statement"])))


def receipt(target, data, at, final=True):
    fields = [target, data, None if at is None else str(at), final]
    return dict(Fields=fields, Signature=v.sign("service", h.receipt_bytes(fields)))


def observe(z, at=UPPER, target=v.TARGET, data=None, final=True):
    z["Receipt"] = receipt(target, data or v.digest(h.H, "external", z["Envelope"]), at, final)


def commit(z):
    """Put the current manifest digest into the statement and into what the verifier selected."""
    d = v.digest(h.H, "manifest", z["SourceManifest"])
    z["Envelope"]["Statement"]["ManifestDigest"] = z["Selected"]["Statement"]["ManifestDigest"] = d


def lower_bound(z, at):
    """List a receipt for SourceRoot in the manifest."""
    got = receipt("source-service", z["Envelope"]["Statement"]["SourceRoot"], at)
    z["SourceReceipts"] = z.get("SourceReceipts", []) + [got]
    z["SourceManifest"]["BatchArtifacts"].append(
        dict(Role="receipt", ArtifactID=f"source-{len(z['SourceReceipts'])}", Digest=h.receipt_digest(got)))
    commit(z)


def complete():
    rows, manifest, _, root = v.archive(3)
    s = dict(Profile=h.H, StatementID="h-3", HolderID="custodian", KeyID="holder", SourceProfile=v.SOURCE,
             ProducerID="issuer", StreamID="original-stream", BatchID="archive-3", TreeScheme="lab-6962",
             SourceRoot=root, ManifestDigest="", EventCount="3", FirstEventID="old-0", LastEventID="old-2",
             PolicyID="reg", PolicyDigest=v.hx(v.REG), ClaimedAtNs=str(CLAIMED), TargetID=v.TARGET)
    period = dict(Start=str(v.T0), End=str(v.T0 + 10000), Governs="signing")
    z = dict(SourceRows=rows, SourceAuthority=True, Policy=v.b64(v.REG), SourceManifest=manifest,
             Envelope=dict(Statement=s, Signature=""),
             Keys=dict(holder=public(KEY).hex(), producer=public(v.KEYS["producer"]).hex()),
             Trust=dict(holder=dict(Role="holder", **period), producer=dict(Role="producer", **period)),
             Selected=dict(Records=[e["RecordDigest"] for e in manifest["Entries"]],
                           Statement={k: x for k, x in s.items() if k not in ("StatementID", "ClaimedAtNs")}))
    lower_bound(z, LOWER)
    sign(z)
    observe(z)
    return z


def resigned(**edit):
    def change(z):
        z["Envelope"]["Statement"].update(edit)
        sign(z, v.KEYS["producer"] if edit.get("KeyID") == "producer" else KEY)
        observe(z)
    return change


def without(*names):
    def change(z):
        for n in names:
            del z[n]
    return change


def trust(drop=(), **edit):
    def change(z):
        z["Trust"]["holder"].update(edit)
        for k in drop:
            del z["Trust"]["holder"][k]
    return change


def no_lower(edit):
    def change(z):
        edit(z)
        del z["SourceReceipts"]
    return change


def bad_signature(z):
    z["Envelope"]["Signature"] = z["SourceRows"][0]["Original"]
    observe(z)


def bad_signature_no_receipt(z):
    bad_signature(z)
    del z["Receipt"]


def statement_edit(**edit):
    def change(z):
        z["Envelope"]["Statement"].update(edit)
        if "EventCount" not in edit:  # A JSON number has no external input. Keep the earlier receipt.
            observe(z)
    return change


def append(item):
    def change(z):
        z["SourceManifest"]["BatchArtifacts"].append(deepcopy(item(z)))
        commit(z)
        sign(z)
        observe(z)
    return change


def old_identifier(z):
    z["Envelope"]["Statement"]["Profile"] = h.OLD
    sign(z, profile=h.OLD)
    observe(z)


def key_case(encoding):
    """Identity key or alias: R = identity and S = 0 satisfy the equation for every message."""
    def change(z):
        z["Keys"]["holder"] = encoding.hex()
        z["Envelope"]["Signature"] = v.b64(IDENTITY + bytes(32))
        observe(z)
    return change


def scalar():
    d = hashlib.sha512(SEED).digest()
    return int.from_bytes(d[:32], "little") & (2**254 - 8) | 2**254


def forge(z, key, torsion):
    """Sign with R = rB + torsion under the given key encoding."""
    message = v.frame(h.H, "sign", z["Envelope"]["Statement"])
    for r in range(1, 200):
        point = h.encode(h.add(h.mul(r, h.BASE), torsion))
        k = int.from_bytes(hashlib.sha512(point + key + message).digest(), "little") % h.Q
        yield v.b64(point + ((r + k * scalar()) % h.Q).to_bytes(32, "little")), message


def key_torsion(z):
    key = h.encode(h.add(h.decode(public(KEY)), h.mul(4, order8())))
    z["Keys"]["holder"] = key.hex()
    # About half of all nonces satisfy the cofactorless equation. Take the first that does.
    z["Envelope"]["Signature"] = next(t for t, m in forge(z, key, h.ZERO) if backend(key, m, t))
    observe(z)


def r_torsion(z):
    z["Envelope"]["Signature"], _ = next(forge(z, public(KEY), order8()))
    observe(z)


def s_plus_l(z):
    raw = base64.b64decode(z["Envelope"]["Signature"])
    s = int.from_bytes(raw[32:], "little") + h.Q
    z["Envelope"]["Signature"] = v.b64(raw[:32] + s.to_bytes(32, "little"))
    observe(z)


def later_receipt(at, **edit):
    def change(z):
        lower_bound(z, at)
        sign(z)
        observe(z)
        z["Trust"]["holder"].update(edit)
    return change


CASES = {
    "complete": lambda z: None,
    "absent": without("Envelope", "Receipt"),
    "bad-signature": bad_signature,
    "source-approval-changed": lambda z: z["SourceRows"][0].update(Approval=z["SourceRows"][1]["Approval"]),
    "different-source": lambda z: z["SourceRows"][0].update(Raw=z["SourceRows"][1]["Raw"]),
    "order-changed": lambda z: z["SourceManifest"]["Entries"].reverse(),
    "duplicate-artifact": lambda z: z["SourceManifest"]["BatchArtifacts"].append(
        z["SourceManifest"]["BatchArtifacts"][0]),
    "resigned-count": resigned(EventCount="2"),
    "resigned-first": resigned(FirstEventID="old-1"),
    "resigned-last": resigned(LastEventID="old-1"),
    "resigned-source-root": resigned(SourceRoot="0" * 64),
    "resigned-policy": resigned(PolicyDigest="0" * 64),
    "resigned-key-id": resigned(KeyID="producer"),
    "extra-member": statement_edit(Unlisted="field"),
    "count-as-number": statement_edit(EventCount=3),
    "manifest-missing": without("SourceManifest"),
    "source-policy-missing": without("Policy"),
    "trust-missing": without("Trust"),
    "historical-authorization-missing": without("SourceAuthority"),
    "outside-interval": trust(End=str(UPPER - 1)),
    "revoked-key": trust(Excluded=True),
    "receipt-missing": without("Receipt"),
    "receipt-other-target": lambda z: observe(z, target="other"),
    "receipt-other-input": lambda z: observe(z, data="0" * 64),
    "receipt-not-final": lambda z: observe(z, final=False),
    "time-missing": lambda z: observe(z, at=None),
    "failure-and-unknown": bad_signature_no_receipt,
    "seen-at-end": trust(End=str(UPPER)),
    "seen-before-start": trust(Start=str(UPPER + 1)),
    "signed-after-end": trust(End=str(LOWER)),
    "acceptance-no-lower-bound": no_lower(trust(Governs="acceptance")),
    "signing-no-lower-bound": no_lower(trust()),
    "unstated-no-lower-bound": no_lower(trust(drop=["Governs"])),
    "unstated-with-lower-bound": trust(drop=["Governs"]),
    "signing-start-after-lower-bound": trust(Start=str(LOWER + 1)),
    "new-receipt-before-signing": later_receipt(LOWER + 20, Start=str(LOWER + 1)),
    "uncommitted-lower-bound": lambda z: z.update(SourceReceipts=[receipt(
        "source-service", z["Envelope"]["Statement"]["SourceRoot"], LOWER + 1)]),
    "bounds-contradict": later_receipt(UPPER + 1),
    "revoked-without-time": trust(Revocation={}),
    "revoked-before-seen": trust(Revocation=dict(EffectiveAtNs=str(UPPER - 1))),
    "revoked-after-seen": trust(Revocation=dict(EffectiveAtNs=str(UPPER + 1))),
    "key-identity-forgery": key_case(IDENTITY),
    "key-noncanonical": key_case((h.P + 1).to_bytes(32, "little")),
    "key-torsion": key_torsion,
    "signature-s-plus-l": s_plus_l,
    "signature-r-torsion": r_torsion,
    "earlier-statement-listed": append(lambda z: dict(
        Role="holder-statement", ArtifactID="h-2", Digest=v.hx(b"earlier envelope"))),
    "signed-duplicate-artifact": append(lambda z: z["SourceManifest"]["BatchArtifacts"][0]),
    "old-identifier": old_identifier,
}


def diff(a, b):
    out = {k: None for k in a if k not in b}
    for k, x in b.items():
        if k not in a or a[k] != x:
            out[k] = diff(a[k], x) if isinstance(x, dict) and isinstance(a.get(k), dict) else x
    return out


def build():
    base, patches = complete(), {}
    for name, change in CASES.items():
        z = deepcopy(base)
        change(z)
        patches[name] = diff(base, z)
        v.require(h.merge(base, patches[name]) == z, "patch " + name)
    return dict(base=base, cases=patches)


def rendered():
    made = build()
    lines = ",\n".join(f"  {json.dumps(k)}: {json.dumps(x, sort_keys=True, ensure_ascii=False)}"
                       for k, x in made["cases"].items())
    base = json.dumps(made["base"], indent=1, sort_keys=True, ensure_ascii=False)
    return f'{{"base": {base},\n"cases": {{\n{lines}\n}}}}\n'.encode()


if __name__ == "__main__":
    (h.HERE / "vectors.json").write_bytes(rendered())
