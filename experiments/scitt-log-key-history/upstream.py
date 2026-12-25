"""Compare check.py with the five published point-in-time v1 vectors (ietf-wg-scitt/examples PR #10).

Usage: python3 upstream.py <checkout>/test-vectors/point-in-time/v1
Reads the published files as data. Runs none of their code. at_or_after_T_answer is not recomputed.
"""
import json, sys
from pathlib import Path
from check import K_BASIS, W_BASIS, answer, consistent, included, key_record_status, read_note


def facts(d, omit=()):
    ev = json.loads((d / "evidence.json").read_text("utf-8"))
    log, wit = ((d / n).read_text("utf-8").strip() for n in ("log.vkey", "witness.vkey"))
    unhex = lambda xs: [bytes.fromhex(x) for x in xs]
    cur = read_note((d / "current.txt").read_text("utf-8"), [log], wit)
    rows, notes = [], []
    for size in (3, 5, 8):
        name = f"checkpoint-{size}.txt"
        if name in omit:
            continue
        n = read_note((d / name).read_text("utf-8"), [log], wit)
        proof = ev["inclusion_proofs"].get(str(size))
        both = n["log_signature"] == n["cosignature"] == "valid"
        rows.append({"file": name, "tree_size": n["size"], "witness_time": n["time"],
                     "log_signature_valid": n["log_signature"] == "valid", "cosignature_valid": n["cosignature"] == "valid",
                     "inclusion_verified": both and proof is not None
                     and included(bytes.fromhex(ev["entry_hex"]), ev["entry_index"], size, unhex(proof), n["root"]),
                     "consistent_with_current": consistent(size, cur["size"], unhex(ev["consistency_proofs"][str(size)]), n["root"], cur["root"])})
        notes.append(n)
    inc = [r for r in rows if r["inclusion_verified"]]
    first = min(inc, key=lambda r: r["witness_time"], default=None)
    limit = ev["T"] - ev["tolerance"]
    got = {"checkpoints": rows,
           "not_after": first and {"time": first["witness_time"], "checkpoint": first["file"], "basis": "witness cosignature"},
           "held_at_T": any(r["witness_time"] <= limit for r in inc),
           "view_consistent": cur["log_signature"] == cur["cosignature"] == "valid" and all(r["consistent_with_current"] for r in rows)}
    # The same bytes under the two policies. The set supplies no key record at all.
    status = [key_record_status(n, [], set(), [log]) for n in notes]
    times = [r["witness_time"] for r in inc]
    covered = [r["witness_time"] for r, s in zip(rows, status) if r["inclusion_verified"] and s == "covers"]
    return got, {"witness_delegation": answer(times, [], limit, W_BASIS), "key_evidence": answer(covered, [], limit, K_BASIS)}


def main(root):
    root, bad, out = Path(root), 0, {"vectors": {}, "omitted_checkpoint_5": {}, "entry3-T1500_two_policies": None}
    for d in sorted(p for p in root.iterdir() if p.is_dir()):
        want, (got, _) = json.loads((d / "expected.json").read_text("utf-8")), facts(d)
        differs = [k for k in got if got[k] != want[k]]
        out["vectors"][d.name] = "agrees" if not differs else differs
        bad += bool(differs)
    # Figures reported in issue #9, comments 7927152379 and 7950536923.
    for case, want in {"entry3-T1500": (2000, False), "entry3-T2500": (2000, True)}.items():
        got, _ = facts(root / case, omit=("checkpoint-5.txt",))
        same = (got["not_after"]["time"], got["held_at_T"]) == want
        out["omitted_checkpoint_5"][case] = "agrees" if same else [got["not_after"], got["held_at_T"]]
        bad += not same
    out["entry3-T1500_two_policies"] = facts(root / "entry3-T1500")[1]
    print(json.dumps(out, indent=1))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
