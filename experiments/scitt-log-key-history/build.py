"""Write data/artifacts.json. Every key here is public TEST-ONLY material."""
import base64, hashlib, json, sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ORIGIN, WITNESS = "log.example.test/key-history", "witness.example.test/w1"
ENTRIES = [b"vso-key-history-entry-%d" % i for i in range(8)]
RECORD_PREFIX = b"VSO-TEST log key record v0\0"
sha = lambda b: hashlib.sha256(b).digest()
b64 = lambda b: base64.b64encode(b).decode()


def key(role):
    k = Ed25519PrivateKey.from_private_bytes(sha(b"PUBLIC VSO log-key-history test/" + role.encode()))
    return k, k.public_key().public_bytes_raw()


def split(n):
    k = 1
    while k * 2 < n:
        k *= 2
    return k


def mth(d):
    if len(d) == 1:
        return sha(b"\0" + d[0])
    k = split(len(d))
    return sha(b"\1" + mth(d[:k]) + mth(d[k:]))


def path(i, d):
    if len(d) == 1:
        return []
    k = split(len(d))
    return path(i, d[:k]) + [mth(d[k:])] if i < k else path(i - k, d[k:]) + [mth(d[:k])]


def subproof(m, d, whole=True):
    if m == len(d):
        return [] if whole else [mth(d)]
    k = split(len(d))
    if m <= k:
        return subproof(m, d[:k], whole) + [mth(d[k:])]
    return subproof(m - k, d[k:], False) + [mth(d[:k])]


def key_id(name, kind, pub):
    return sha(name.encode() + b"\n" + bytes([kind]) + pub)[:4]


def vkey(name, kind, pub):
    return f"{name}+{key_id(name, kind, pub).hex()}+{b64(bytes([kind]) + pub)}"


def note_text(size, origin=ORIGIN):
    return f"{origin}\n{size}\n{b64(mth(ENTRIES[:size]))}\n"


def checkpoint(size, log, time, origin=ORIGIN):
    text, (lk, lp), (wk, wp) = note_text(size, origin), key(log), key("witness")
    log_sig = lk.sign(text.encode())
    co_sig = wk.sign(f"cosignature/v1\ntime {time}\n{text}".encode())
    return (f"{text}\n\u2014 {ORIGIN} {b64(key_id(ORIGIN, 1, lp) + log_sig)}\n"
            f"\u2014 {WITNESS} {b64(key_id(WITNESS, 4, wp) + time.to_bytes(8, 'big') + co_sig)}\n")


def record(log, scope, signer="authority", issued_at=2200, origin=ORIGIN):
    body = json.dumps({"origin": origin, "log_vkey": vkey(ORIGIN, 1, key(log)[1]), "scope": scope,
                       "issued_at": issued_at}, separators=(",", ":"))
    k, pub = key(signer)
    return {"body": body, "signer": pub.hex(), "signature": b64(k.sign(RECORD_PREFIX + body.encode()))}


def exact(size):
    return {"kind": "checkpoint", "note_sha256": sha(note_text(size).encode()).hex()}


def interval(start, end):
    return {"kind": "interval", "from": start, "to": end}


def artifacts():
    return {
        "warning": "Synthetic. All signing seeds are public. Never reuse.",
        "vkeys": {"K1": vkey(ORIGIN, 1, key("K1")[1]), "K2": vkey(ORIGIN, 1, key("K2")[1]),
                  "witness": vkey(WITNESS, 4, key("witness")[1])},
        "authorities": {"authority": key("authority")[1].hex()},
        "checkpoints": {"cp5-1000": checkpoint(5, "K1", 1000), "cp5-1900": checkpoint(5, "K1", 1900),
                        "cp8-2000": checkpoint(8, "K2", 2000)},
        "records": {
            "K1-exact-cp5": record("K1", exact(5)),
            "K1-exact-cp5-by-K2": record("K1", exact(5), signer="K2"),
            "K1-until-1800": record("K1", interval(None, 1800)),
            "K1-900-to-1800": record("K1", interval(900, 1800)),
            "K1-1200-to-1800": record("K1", interval(1200, 1800)),
            "K2-exact-cp8": record("K2", exact(8)),
        },
        "entry_hex": ENTRIES[3].hex(),
        "inclusion": {str(n): [h.hex() for h in path(3, ENTRIES[:n])] for n in (5, 8)},
        "consistency_5_8": [h.hex() for h in subproof(5, ENTRIES)],
    }


if __name__ == "__main__":
    with open(sys.argv[1], "x", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(artifacts(), indent=1, ensure_ascii=False) + "\n")
