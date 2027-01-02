"""Build ONLY synthetic test data. All test secrets here are public.
Run in an empty output directory. Never use these keys for real services.
"""
import hashlib
import json
import sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

def h(value):
    return hashlib.sha256(value).digest()

def head(major, n):
    prefix = major << 5
    if n < 24:
        return bytes([prefix + n])
    if n < 256:
        return bytes([prefix + 24, n])
    return bytes([prefix + 25]) + n.to_bytes(2, "big")

def enc(value):
    """Fixed, definite-length, small-item subset used by this fixture only."""
    if value is None:
        return bytes([246])
    if type(value) is bool:
        return bytes([245 if value else 244])
    if type(value) is int:
        return head(0, value) if value >= 0 else head(1, -1-value)
    if isinstance(value, bytes):
        return head(2, len(value)) + value
    if isinstance(value, str):
        b = value.encode()
        return head(3, len(b)) + b
    if isinstance(value, list):
        return head(4, len(value)) + b"".join(map(enc, value))
    if isinstance(value, dict):
        return head(5, len(value)) + b"".join(enc(k) + enc(v) for k, v in value.items())
    raise ValueError(type(value))

def key(label):
    return Ed25519PrivateKey.from_private_bytes(h(("public-ccf08-example-" + label).encode()))

def render(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()

def build(d):
    d.mkdir(exist_ok=False, parents=True)
    service, authority = key("B"), key("configuration")
    # Input is limited to the two synthetic issuer-signed statements from PR 45 and
    # the fixture issuer public key. No old Receipt or authorization is reused.
    target = bytes.fromhex("d2845855a4012703706170706c69636174696f6e2f6a736f6e04464953535545520fa2017668747470733a2f2f6973737565722e6578616d706c6502781b75726e3a6578616d706c653a666978747572653a7072696d617279a058547b226172746966616374223a2275726e3a6578616d706c653a666978747572653a7072696d617279222c226f62736572766174696f6e223a226f7264696e6172792073796e746865746963207265636f7264227d5840525c378812f0dc4427877ebc5900529e84714713773476b303922864ac66da9f6694d94069b1fe3c954691a2883d78b2faaa9a4e6268d1fef0a171b0cc55850f")
    peer = bytes.fromhex("d2845855a4012703706170706c69636174696f6e2f6a736f6e04464953535545520fa2017668747470733a2f2f6973737565722e6578616d706c6502781b75726e3a6578616d706c653a666978747572653a7369626c696e67a058547b226172746966616374223a2275726e3a6578616d706c653a666978747572653a7369626c696e67222c226f62736572766174696f6e223a226f7264696e6172792073796e746865746963207265636f7264227d58403f52fab28efabd4f31e2bf07971aaed142c4431bb3ffaac029314eea89a65fd969a57d067ff8f5ebf0e10bf508c18dde047eff0e1900c495fa934128ba9b0801")
    issuer_pk = "3cea83c85c9cadf1e9a275e8030e0aad3d1aecd4bfe3663051b9e60d2d0bf6ef"
    (d/"candidate.cbor").write_bytes(target)
    (d/"peer.cbor").write_bytes(peer)
    # Only leaves 3 and 4 need inclusion proofs. Other subtrees are opaque
    # synthetic commitments. Evidence strings are PUBLIC test constants.
    def leaf(i, data):
        return [h(f"internal-{i}".encode()), f"test-only-evidence-{i}", h(data)]
    def value(t):
        return h(t[0] + h(t[1].encode()) + t[2])
    third, fourth = leaf(3, peer), leaf(4, target)
    a, b, c, e, f = [value(leaf(1,b"a")), value(leaf(2,b"b")),
                     value(third), value(fourth), value(leaf(5,b"f"))]
    r2, right = h(a+b), h(c+e)
    r3, r4 = h(r2+c), h(r2+right)
    r5 = h(r4+f)
    inc4 = enc({1: fourth, 2: [[True,c],[True,r2]]})
    inc3 = enc({1: third, 2: [[False,e],[True,r2]]})
    c14 = enc({1:a, 2:[[False,b],[False,right]]})
    c34 = enc({1:c, 2:[[False,e],[True,r2]]})
    c35 = enc({1:c, 2:[[False,e],[True,r2],[False,f]]})
    sid = "https://successor.example"
    subject = "urn:example:fixture:primary"
    protected = enc({1:-19,4:b"kt",15:{1:sid,2:subject},395:2})
    def emit(name, root, vdp):
        sig = service.sign(enc(["Signature1",protected,b"",root]))
        out = bytes([0xd2]) + enc([protected,{396:vdp},None,sig])
        (d/(name+".cbor")).write_bytes(out)
        return out
    emit("M", r4, {-1:[inc4],-2:[c14,c34]})
    emit("M1only", r4, {-1:[inc4],-2:[c14]})
    emit("Mtwo", r4, {-1:[inc4,inc3],-2:[c14,c34]})
    single = emit("I", r4, {-1:[inc4]})
    emit("C14", r4, {-2:[c14]})
    emit("C34", r4, {-2:[c34]})
    emit("C35", r5, {-2:[c35]})
    # The local trust and previous state are scenario inputs. They are not
    # learned from any receipt. One record also scopes authority to exact bytes.
    ap = authority.public_key().public_bytes_raw().hex()
    (d/"local.json").write_bytes(render(dict(predecessor="https://previous.example",
        latest_preverified_root=r3.hex(),service=sid,authority=ap,
        issuer_public=issuer_pk,subject=subject,algorithm=-19,vds=2)))
    def grant(exact):
        doc = dict(service=sid,public=service.public_key().public_bytes_raw().hex(),
                   algorithm=-19,vds=2,kid="kt",receipt_sha256=exact)
        body = render(doc)
        return dict(body=body.hex(),signer=ap,signature=authority.sign(body).hex())
    (d/"presented.json").write_bytes(render(dict(
        old_root_claim=r3.hex(),service=grant(None),receipt_specific=grant(h(single).hex()))))
    # Expectations obtained from full tree construction, separate from replay.
    (d/"tree.json").write_bytes(render(dict(R1=a.hex(),R3=r3.hex(),R4=r4.hex(),R5=r5.hex())))

if __name__=="__main__":
    if len(sys.argv)!=2:
        sys.exit("Usage: python3 build.py NEW_DIRECTORY")
    build(Path(sys.argv[1]))
