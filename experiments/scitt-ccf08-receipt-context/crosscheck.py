"""Second check of fixture facts, excluding local policy verdicts.

Python 3.12 with cryptography. This checks the exact definite-length corpus.
It is not a general CBOR reader or a conformance implementation.
"""
from pathlib import Path
from io import BytesIO
from functools import reduce
import hashlib
import json
import sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HERE = Path(__file__).resolve().parent
DATA = HERE / 'data'
if not __debug__:
    sys.exit('Run without -O so all checks are active.')

def parse(buf):
    fd = BytesIO(buf)
    def read(n):
        out = fd.read(n)
        assert len(out) == n
        return out
    def pull(depth=0):
        assert depth < 14
        tag = read(1)[0]
        if tag in (244, 245, 246):
            return {244: False, 245: True, 246: None}[tag]
        major, info = divmod(tag, 32)
        assert info < 26
        n = info if info < 24 else int.from_bytes(read(1 << (info-24)), 'big')
        if major == 0:
            return n
        if major == 1:
            return ~n
        if major == 2:
            return read(n)
        if major == 3:
            return read(n).decode('utf-8')
        assert n <= 32
        if major == 4:
            return [pull(depth+1) for _ in range(n)]
        if major == 5:
            items = {}
            for _ in range(n):
                k = pull(depth+1)
                assert type(k) is int and k not in items
                items[k] = pull(depth+1)
            return items
        raise ValueError('Unexpected CBOR type in fixed corpus')
    item = pull()
    assert not fd.read()
    return item

def h(x):
    return hashlib.sha256(x).digest()

def check(key, sig, msg):
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(key)).verify(sig, msg)

def sign1(name):
    raw = (DATA/(name+'.cbor')).read_bytes()
    assert raw[:2] == bytes.fromhex('d284')
    ph,u,p,s = parse(raw[1:])
    def verify(key, payload):
        def wrap(x):
            assert 24 <= len(x) <= 255
            return bytes([0x58,len(x)]) + x
        check(key, s, bytes.fromhex('846a5369676e617475726531') + wrap(ph) + b'@' + wrap(payload))
    return raw, parse(ph), u, p, verify

def receipt(name, auth, local):
    raw, hdr, u, p, verify = sign1(name)
    assert hdr == {1: -19, 4: b'kt', 15: {1:local['service'],2:local['subject']},395:2}
    assert p is None and set(u)=={396} and 0 < len(u[396]) <= 2
    new, old, entries = set(), [], []
    for kind, arr in u[396].items():
        assert kind in (-1, -2) and isinstance(arr, list) and arr
        for proof in arr:
            m = parse(proof)
            assert set(m) == {1,2}
            start, path = m[1], m[2]
            assert all(type(left) is bool and type(side) is bytes and len(side)==32 for left,side in path)
            if kind == -2:
                assert path and path[0][0] is False and len(start)==32
                older = reduce(lambda x,y: h(y+x), (q for l,q in path if l), start)
                old.append(older.hex())
            else:
                its, ev, digest = start
                assert len(its)==len(digest)==32 and 1<=len(ev.encode())<=1024
                entries.append(digest.hex())
                start = h(b''.join((its,h(ev.encode()),digest)))
            def join(x, pair):
                return h(pair[1]+x) if pair[0] else h(x+pair[1])
            new.add(reduce(join,path,start))
    assert len(new)==1
    root = new.pop()
    verify(auth['public'], root)
    return dict(sha=h(raw).hex(), new=root.hex(), old=old, entries=entries)

def inspect(row):
    local = json.loads((DATA/'local.json').read_bytes())
    if row['prior'] != 'pinned':
        local.pop('latest_preverified_root')
    if row['trust'] == 'presenter_only':
        local.pop('authority')
    offer = json.loads((DATA/'presented.json').read_bytes())
    g = offer['receipt_specific' if row['trust']=='receipt_specific' else 'service']
    body = bytes.fromhex(g['body'])
    check(g['signer'],bytes.fromhex(g['signature']),body)
    auth = json.loads(body)
    assert auth['service']==local['service'] and auth['vds']==2 and auth['algorithm']==-19
    main = receipt(row['receipt'], auth, local)
    bridge = receipt(row['bridge'], auth, local) if row['bridge'] else (main if main['old'] else None)
    candidate = None
    if row['statement']:
        raw, headers, u, p, verify = sign1('candidate')
        assert u == {} and headers[1]==-8 and headers[15][2]==local['subject']
        verify(local['issuer_public'],p)
        candidate = h(raw).hex()
    previous = local.get('latest_preverified_root')
    matched = candidate and all(entry==candidate for entry in main['entries'])
    d = 'missing_statement' if candidate is None else 'pass' if matched else 'mismatch'
    link = 'no_proof'
    if bridge:
        link = 'missing_trusted_root' if previous is None else (
            'no_match' if previous not in bridge['old'] else (
            'different_target' if main['new']!=bridge['new'] else 'pass'))
    pin = local.get('authority')
    permitted = [pin==g['signer'] and auth['receipt_sha256'] in (None,r['sha'])
                 for r in (main,bridge) if r]
    grant = 'denied' if row['trust']=='deny' else (
            'pass' if all(permitted) else 'partial' if permitted[0] else 'insufficient')
    return dict(id=row['id'], signature_math='pass', key=grant, digest=d, link=link,
                root=main['new'], receipt_sha256=main['sha'], statement_sha256=candidate,
                authorized_previous=previous, old_roots=bridge['old'] if bridge else [],
                candidate_digests=main['entries'], bridge_root=bridge['new'] if bridge else None,
                separate_bridge_sha256=bridge['sha'] if row['bridge'] else None)

facts = [inspect(s) for s in json.loads((HERE/'cases.json').read_bytes())]
# Compare observed facts with the separately captured JS transcript only at the end.
ref = json.loads((HERE/'results.json').read_bytes())['results']
for actual, other in zip(facts, ref, strict=True):
    all_fields = {'id':other['id'], **other['report'], **other['evidence']}
    assert all(v == all_fields[k] for k,v in actual.items()), actual['id']
print(json.dumps(dict(facts_matched=len(facts),facts=facts),indent=2))
