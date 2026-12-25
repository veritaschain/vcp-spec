"""Evaluate the ten cases. Prints one JSON object with the facts and both policy answers."""
import base64, hashlib, json, sys
from pathlib import Path
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HERE = Path(__file__).resolve().parent
RECORD_PREFIX = b"VSO-TEST log key record v0\0"
W_BASIS, K_BASIS = "witness delegation + witness clock", "log key record + witness clock"
sha = lambda b: hashlib.sha256(b).digest()


def unb64(s):
    raw = base64.b64decode(s, validate=True)
    if base64.b64encode(raw).decode() != s:
        raise ValueError("non-canonical base64")
    return raw


def verifies(pub, sig, msg):
    try:
        Ed25519PublicKey.from_public_bytes(pub).verify(sig, msg)
        return True
    except InvalidSignature:
        return False


def parse_vkey(v, kind):
    name, kid, raw = v.split("+", 2)
    raw = unb64(raw)
    if raw[0] != kind or len(raw) != 33 or sha(name.encode() + b"\n" + raw)[:4].hex() != kid:
        raise ValueError("bad vkey")
    return name, bytes.fromhex(kid), raw[1:]


def read_note(note, log_vkeys, witness_vkey):
    """signed-note v1.1.0: ignore unknown keys, reject the note if a known key fails."""
    text, _, tail = note.rpartition("\n\n")
    text += "\n"
    origin, size, root = text.split("\n")[:3]
    out = {"text": text, "origin": origin, "size": int(size), "root": unb64(root),
           "log_signature": "unknown_key", "log_vkey": None, "cosignature": "missing", "time": None}
    logs = {parse_vkey(v, 1)[:2]: (parse_vkey(v, 1)[2], v) for v in log_vkeys}
    wname, wid, wpub = parse_vkey(witness_vkey, 4)
    for line in tail.splitlines():
        dash, name, blob = line.split(" ")
        blob = unb64(blob)
        if dash != "\u2014":
            raise ValueError("bad signature line")
        if (name, blob[:4]) in logs:
            pub, v = logs[name, blob[:4]]
            ok = verifies(pub, blob[4:], text.encode())
            out.update(log_signature="valid" if ok else "invalid", log_vkey=v if ok else None)
        elif (name, blob[:4]) == (wname, wid):
            t = int.from_bytes(blob[4:12], "big")
            ok = verifies(wpub, blob[12:], f"cosignature/v1\ntime {t}\n{text}".encode())
            out.update(cosignature="valid" if ok else "invalid", time=t)
    return out


def included(entry, index, size, proof, root):
    """RFC 9162 section 2.1.3.2."""
    if index >= size:
        return False
    fn, sn, r = index, size - 1, sha(b"\0" + entry)
    for p in proof:
        if sn == 0:
            return False
        if fn & 1 or fn == sn:
            r = sha(b"\1" + p + r)
            while not fn & 1 and fn:
                fn, sn = fn >> 1, sn >> 1
        else:
            r = sha(b"\1" + r + p)
        fn, sn = fn >> 1, sn >> 1
    return sn == 0 and r == root


def consistent(first, second, proof, first_root, second_root):
    """RFC 9162 section 2.1.4.2."""
    if first == second:
        return not proof and first_root == second_root
    if not 0 < first < second:
        return False
    if first & (first - 1) == 0:
        proof = [first_root] + proof
    if not proof:
        return False
    fn, sn = first - 1, second - 1
    while fn & 1:
        fn, sn = fn >> 1, sn >> 1
    fr = sr = proof[0]
    for c in proof[1:]:
        if sn == 0:
            return False
        if fn & 1 or fn == sn:
            fr, sr = sha(b"\1" + c + fr), sha(b"\1" + c + sr)
            while not fn & 1 and fn:
                fn, sn = fn >> 1, sn >> 1
        else:
            sr = sha(b"\1" + sr + c)
        fn, sn = fn >> 1, sn >> 1
    return sn == 0 and fr == first_root and sr == second_root


def key_record_status(note, records, authorities, log_vkeys, wrong=()):
    """What the supplied records show about the key that signed this checkpoint."""
    if note["log_signature"] != "valid":
        return "key_unavailable"
    if "supplied_key_is_authorised" in wrong:
        return "covers"
    log_pubs = {parse_vkey(v, 1)[2].hex() for v in log_vkeys}
    found, log_only = set(), False
    for rec in records:
        body = json.loads(rec["body"])
        if not verifies(bytes.fromhex(rec["signer"]), unb64(rec["signature"]), RECORD_PREFIX + rec["body"].encode()):
            continue
        if body["origin"] != note["origin"] or body["log_vkey"] != note["log_vkey"]:
            continue
        scope, t = body["scope"], note["time"]
        if scope["kind"] == "checkpoint":
            if scope["note_sha256"] != sha(note["text"].encode()).hex():
                continue
            status = "covers"
        elif "interval_ignores_time" in wrong:
            status = "covers"
        elif "retired_key_is_void" in wrong and scope["to"] is not None:
            status = "not_shown"
        elif scope["from"] is not None and t < scope["from"]:
            status = "contradicts"      # the signature existed before the key was authorised
        elif scope["to"] is not None and t >= scope["to"] and "interval_end_is_ignored" not in wrong:
            status = "not_shown"        # an upper bound past the end cannot place signing inside
        elif scope["from"] is None:
            status = "covers"
        else:
            status = "open"             # signing time has no lower bound
        if rec["signer"] in authorities or ("successor_is_authority" in wrong and rec["signer"] in log_pubs):
            found.add(status)
        elif rec["signer"] in log_pubs:
            log_only = True
    for status in ("contradicts", "covers", "open", "not_shown"):
        if status in found:
            return status
    return "log_key_only" if log_only else "none"


def answer(settled, unresolved, limit, basis):
    na = min(settled, default=None)
    op = min(unresolved, default=None)
    if op is not None and na is not None and op >= na:
        op = None
    held = True if na is not None and na <= limit else "open" if op is not None and op <= limit else False
    return {"not_after": na, "open_not_after": op, "held_at_T": held,
            "basis": basis if na is not None or op is not None else None}


# Reasons a delegated answer or an interval record is disputed, and which reading settles each one.
DISPUTED = {"contradicts": "delegation", "not_shown": "delegation", "key_unavailable": "log_signature", "open": "authorised_when"}
ACCEPTS = {"final", "not_required", "seen"}


def split(items, disputed, reading):
    """Times that count, and times that count only if an open question is settled that way."""
    settled, unresolved = [], []
    for t, r in items:
        choice = reading.get(DISPUTED[r]) if r in disputed else "final"
        if choice is None:
            unresolved.append(t)
        elif choice in ACCEPTS:
            settled.append(t)
    return settled, unresolved


def evaluate(case, meta, art, wrong=(), reading=None):
    reading = reading or {}
    notes = {c: read_note(art["checkpoints"][c], [art["vkeys"][k] for k in case["log_vkeys"]], art["vkeys"]["witness"])
             for c in case["checkpoints"]}
    records = [art["records"][r] for r in case["records"]]
    authorities = {art["authorities"][a] for a in case["local"]["authorities"]}
    entry = bytes.fromhex(art["entry_hex"])
    facts, usable = {}, {}
    for cid, n in notes.items():
        inc = included(entry, meta["entry_index"], n["size"], [bytes.fromhex(h) for h in art["inclusion"][str(n["size"])]], n["root"])
        rec = key_record_status(n, records, authorities, [art["vkeys"][k] for k in case["log_vkeys"]], wrong)
        facts[cid] = {"log_signature": n["log_signature"], "cosignature": n["cosignature"],
                      "inclusion": "verified" if inc else "failed", "log_key_record": rec}
        if n["origin"] == meta["origin"] and inc and n["cosignature"] == "valid" and n["log_signature"] != "invalid":
            usable[cid] = (n["time"], rec)
    old, new = (notes[c] for c in case["checkpoints"])
    linked = consistent(old["size"], new["size"], [bytes.fromhex(h) for h in art["consistency_5_8"]], old["root"], new["root"])

    if "consistency_carries_key_authority" in wrong and linked and facts[case["checkpoints"][1]]["log_key_record"] == "covers":
        usable = {c: (t, "covers") for c, (t, _) in usable.items()}
    delegated = meta["origin"] in case["local"]["delegated_origins"] or "clock_trust_is_delegation" in wrong
    w_ok, w_open = split(usable.values() if delegated else [], ("contradicts", "not_shown", "key_unavailable"), reading)
    k_ok, k_open = split([v for v in usable.values() if v[1] in ("covers", "open")], ("open",), reading)
    if "record_issue_time_is_the_bound" in wrong:
        issued = {json.loads(r["body"])["log_vkey"]: json.loads(r["body"])["issued_at"] for r in records}
        k_ok = [max(t, issued.get(notes[c]["log_vkey"], t)) for c, (t, r) in usable.items() if r == "covers"]
    limit = case["T"] - meta["tolerance"]
    w, k = answer(w_ok, w_open, limit, W_BASIS), answer(k_ok, k_open, limit, K_BASIS)
    if "one_bound_for_both_policies" in wrong and k["held_at_T"] is True:
        k["not_after"] = min(t for t, _ in usable.values())
    return {"checkpoints": facts, "consistency": "verified" if linked else "failed",
            "witness_delegation": w, "key_evidence": k}


def run(wrong=(), art=None, meta=None, reading=None):
    meta = meta or json.loads((HERE / "cases.json").read_text("utf-8"))
    art = art or json.loads((HERE / "data/artifacts.json").read_text("utf-8"))
    return {c["id"]: evaluate(c, meta, art, wrong, reading) for c in meta["cases"]}


if __name__ == "__main__":
    json.dump(run(), sys.stdout, indent=1)
    print()
