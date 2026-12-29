#!/usr/bin/env python3
"""Checks on the candidate v1.2.1 text. Usage: check_v121.py <vcp-spec repo> <candidate.md>"""
import difflib
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import List

REPO, CAND = Path(sys.argv[1]), Path(sys.argv[2])
base = (REPO / "spec/v1.2/VCP-Specification-v1_2_en.md").read_text(encoding="utf-8")
d = CAND.read_text(encoding="utf-8")
ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (" — " + detail if detail else ""))


check("baseline digest", hashlib.sha256(base.encode()).hexdigest() ==
      "fed1ef2d06bc39f06b4d642dd1b6859cb06dde427b2727a4e284aba67ce45030")

# 1. notices are the reviewed wording
err = subprocess.run(["git", "-C", str(REPO), "show",
                      "161974a31a445b5e8f6049404d39b110a240d72a:proposals/integrity-2026-10-24/technical-errata-draft.md"],
                     check=True, capture_output=True).stdout
check("pinned CP-003 text digest", hashlib.sha256(err).hexdigest() ==
      "08f2b3bff3b16a1ce6b3718be14ba1b6dea68352f095980884b13543e3c514e0")
notices = [" ".join(n.split()) for n in re.findall(r"\*\*Proposed notice:\*\* (.*?)\n\n", err.decode(), flags=re.S)]
check("three notices present, wording unchanged (line breaks removed)",
      len(notices) == 3 and all(d.count(n) == 1 for n in notices))

# 2. where the text changed
bl, dl = base.split("\n"), d.split("\n")
sm = difflib.SequenceMatcher(None, bl, dl, autojunk=False)
s621 = bl.index("#### 6.2.1 Merkle Tree Construction (REQUIRED)")
s63 = bl.index("### 6.3 Layer 3: External Verifiability")
outside, inserts = [], []
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        continue
    if tag in ("replace", "delete"):
        if not (s621 <= i1 and i2 <= s63):
            outside.append((tag, i1 + 1, i2))
    if tag == "insert":
        inserts.append((i1 + 1, j2 - j1, dl[j1][:60]))
check("baseline lines replaced or removed lie only in §6.2.1–§6.2.3", not outside, str(outside))
print("INFO insert points (baseline line, lines added, first line):")
for x in inserts:
    print("   ", x)
added = [l[2:] for l in difflib.ndiff(bl, dl) if l.startswith("+ ")]
removed = [l[2:] for l in difflib.ndiff(bl, dl) if l.startswith("- ")]
print(f"INFO diff vs v1.2 current text: +{len(added)} / -{len(removed)} lines; candidate {len(d.splitlines())} lines, baseline {len(base.splitlines())} lines")

# 3. requirement sentences outside code are unchanged
KW = re.compile(r"\b(MUST NOT|MUST|SHALL NOT|SHALL|SHOULD NOT|SHOULD|REQUIRED|RECOMMENDED|MAY|OPTIONAL)\b")


def prose(text):
    out, code = [], False
    for l in text.split("\n"):
        if l.startswith("```"):
            code = not code
            continue
        if not code:
            out.append(l)
    return out


bp, dp = prose(base), prose(d)
b_req = [l for l in bp if KW.search(l)]
d_req = [l for l in dp if KW.search(l)]
gone = [l for l in b_req if l not in d_req]
new = [l for l in d_req if l not in b_req]
check("no requirement sentence outside code is removed", not gone, str([g[:80] for g in gone]))
print("INFO lines outside code that contain a requirement word and are new (expected: quotations and the history row only):")
for l in new:
    print("    +", l[:150])

# 4. run the corrected examples
a = d.index("#### 6.2.1 Merkle Tree Construction (REQUIRED)")
b = d.index("### 6.3 Layer 3: External Verifiability")
blocks = re.findall(r"```python\n(.*?)```", d[a:b], flags=re.S)
check("four example blocks in §6.2.1–§6.2.3", len(blocks) == 4, str(len(blocks)))


class MerkleTree:                     # the specification leaves this type undefined
    def __init__(self, **kw):
        self.__dict__.update(kw)


ns = {"hashlib": hashlib, "List": List, "MerkleTree": MerkleTree}
for blk in blocks:
    exec(blk, ns)
build, get_root, gen_path, verify = ns["build_merkle_tree"], ns["get_merkle_root"], ns["generate_audit_path"], ns["verify_audit_path"]

vdir = REPO / "proposals/integrity-2026-10-24/byte-contract-candidate-v0/data"
vectors = json.loads((vdir / "vectors.json").read_text())
trees = [json.loads(l) for l in (vdir / "merkle-vectors.jsonl").read_text().splitlines()]
hexes = [e["event_hash"].split(":", 1)[1] for e in vectors["events"]]
bad_root = bad_path = n_paths = 0
for tv in trees:
    n = int(tv["count"])
    tr = build(hexes[:n])
    if get_root(tr) != tv["root_hex"]:
        bad_root += 1
    for pr in tv["proofs"]:
        i = int(pr["index"])
        n_paths += 1
        if gen_path(tr, i) != pr["nodes_hex"] or not verify(hexes[i], i, n, pr["nodes_hex"], tv["root_hex"]):
            bad_path += 1
check("roots equal the repository's RFC 6962 research vectors", bad_root == 0, f"{len(trees)} tree sizes")
check("audit paths equal the vectors and pass the path check", bad_path == 0, f"{n_paths} paths")


def ref_root(ls):                     # written separately, for cross-checking
    nodes = [hashlib.sha256(b"\x00" + x).digest() for x in ls]

    def mth(x):
        if len(x) == 1:
            return x[0]
        k = 1 << ((len(x) - 1).bit_length() - 1)
        return hashlib.sha256(b"\x01" + mth(x[:k]) + mth(x[k:])).digest()
    return mth(nodes)


syn = [hashlib.sha256(f"e{i}".encode()).hexdigest() for i in range(200)]
check("matches a separately written reference, sizes 1–200",
      all(get_root(build(syn[:n])) == ref_root([bytes.fromhex(h) for h in syn[:n]]).hex() for n in range(1, 201)))
check("known answer: single empty leaf",
      ns["merkle_tree_hash"]([b""]).hex() == "6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30617afa01d")
ct = [bytes.fromhex(x) for x in ["", "00", "10", "2021", "3031", "40414243", "5051525354555657", "606162636465666768696a6b6c6d6e6f"]]
check("known answer: Certificate Transparency reference tree of 8 leaves",
      ns["merkle_tree_hash"](ct).hex() == "5dc9da79a70659a9ad559cb701ded9a2ab9d823aad2f4960cfe370eff4604328")

neg = True
for n in range(1, 65):
    tr = build(syn[:n]); root = get_root(tr)
    for i in range(n):
        p = gen_path(tr, i)
        if not verify(syn[i], i, n, p, root):
            neg = False
        if verify(syn[i], i, n, p + [syn[0]], root):
            neg = False                               # surplus node
        if p and verify(syn[i], i, n, p[:-1], root):
            neg = False                               # missing node
        if verify(syn[(i + 1) % 200], i, n, p, root):
            neg = False                               # another leaf
        if verify(syn[i], n, n, p, root) or verify(syn[i], -1, n, p, root):
            neg = False                               # index out of range
check("path check: valid paths pass; surplus node, missing node, other leaf and out-of-range index fail (sizes 1–64)", neg)

t8 = build(syn[:8]); r8 = get_root(t8)
res = [verify(syn[i], i, 6, gen_path(t8, i), r8) for i in range(6)]
check("8 events presented as 6: indices 0–3 pass, 4–5 fail (as recorded in CP-003 §4)",
      res == [True, True, True, True, False, False], str(res))

# 5. Appendix G is the replaced code, and behaves as recorded
a0 = base.index("#### 6.2.1 Merkle Tree Construction (REQUIRED)")
b0 = base.index("### 6.3 Layer 3: External Verifiability")
old_blocks = re.findall(r"```python\n(.*?)```", base[a0:b0], flags=re.S)
g = d.index("### Appendix G:")
g_blocks = re.findall(r"```python\n(.*?)```", d[g:d.index("## 12. References")], flags=re.S)
check("Appendix G reproduces the replaced code byte for byte", g_blocks == [old_blocks[0], old_blocks[2]])
ls = {"hashlib": hashlib, "List": List, "MerkleTree": MerkleTree}
exec(old_blocks[0], ls); exec(old_blocks[2], ls)
diff_sizes = [n for n in range(1, 17) if ls["build_merkle_tree"](syn[:n]).root.hex() != get_root(build(syn[:n]))]
check("replaced construction: root differs at sizes 3, 5, 6, 7 and 9–15 of 1–16", diff_sizes == [3, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15], str(diff_sizes))
check("replaced construction: [e0,e1,e2] and [e0,e1,e2,e2] share a root",
      ls["build_merkle_tree"](syn[:3]).root == ls["build_merkle_tree"](syn[:3] + [syn[2]]).root)
fail = tot = 0
for n in range(1, 17):
    tr = ls["build_merkle_tree"](syn[:n])
    for i in range(n):
        tot += 1
        r = ls["merkle_hash"](bytes.fromhex(syn[i]), leaf=True)
        for el in ls["generate_audit_path"](tr, i):
            h = bytes.fromhex(el["hash"])
            r = ls["merkle_hash"]((h + r) if el["position"] == "left" else (r + h), leaf=False)
        fail += r != tr.root
check("replaced path generator: 19 of 136 paths do not fold to its own root", (fail, tot) == (19, 136), f"{fail}/{tot}")

# 6. form
check("code fences balanced", d.count("```") % 2 == 0, str(d.count("```")))
for h in ["#### 6.2.1 Merkle Tree Construction (REQUIRED)", "#### 6.2.2 Merkle Root (REQUIRED)",
          "#### 6.2.3 Audit Path Generation (REQUIRED)", "### Appendix G: Example Code of §6.2.1 and §6.2.3 as Published before v1.2.1 (Informative)"]:
    check("heading present: " + h[:60], d.count("\n" + h + "\n") == 1)
row = [l for l in dl if l.startswith("| 1.2.1 (candidate")]
check("revision-history row has four cells", len(row) == 1 and row[0].count(" | ") == 3)
print("RESULT", "ALL PASS" if ok else "FAILURES")
