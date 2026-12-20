#!/usr/bin/env python3
"""Checks on the v1.3 working draft. Usage: check.py <vcp-spec> <vap-spec> <draft.md>"""
import datetime
import difflib
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

REPO, VAP, DRAFT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
d = DRAFT.read_text(encoding="utf-8")
base = (REPO / "spec/v1.2/VCP-Specification-v1_2_en.md").read_text(encoding="utf-8")
ok = True


def check(name, cond, detail=""):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (" — " + detail if detail else ""))


# 1. adopted clause, byte for byte
m = re.search(r"<!-- BEGIN VCP-CP-2026-002 clause \(verbatim\) -->\n(.*?)<!-- END", d, flags=re.S)
blk = m.group(1).encode()
check("precedence clause digest", hashlib.sha256(blk).hexdigest() ==
      "5c2d2ac5199a64d4f1a6638ba6333f276781c2f112ddcd3399024033d19001b4", f"{len(blk)} bytes")

# 2. VAP §1.6 verbatim
vap = (VAP / "spec/v1.2/VAP_Framework_Specification.md").read_text(encoding="utf-8").split("\n")
i = next(k for k, l in enumerate(vap) if l.startswith("### 1.6 Legal Scope"))
check("VAP §1.6 statement present verbatim", vap[i + 2] in d.split("\n"))

# 3. Appendix G equals pinned CP-008 §§1-4 except four headings
cp8 = subprocess.run(["git", "-C", str(REPO), "show",
                      "a47ab58df57993f8567a130ceabd9b257ee91d28:proposals/integrity-split-2026-12-13/VCP-CP-2026-008.md"],
                     check=True, capture_output=True).stdout.decode().split("\n")
src = cp8[cp8.index("## 1. Applicability"):cp8.index("## 5. Review and release evidence")]
while src and src[-1] == "":
    src.pop()
dl = d.split("\n")
g0 = dl.index("#### G.1 Applicability")
g1 = next(k for k in range(g0, len(dl)) if dl[k].startswith("### Appendix H"))
g = dl[g0:g1]
while g and g[-1] in ("", "---"):
    g.pop()
diffs = [(a, b) for a, b in zip(src, g) if a != b]
check("Appendix G = pinned CP-008 §§1–4 (headings only differ)",
      len(src) == len(g) and len(diffs) == 4 and all(a.startswith("## ") and b.startswith("#### G.") for a, b in diffs),
      f"{len(src)} lines, {len(diffs)} differing")

# 4. Merkle examples: execute the draft's code
sec = d[d.index("#### 6.2.1 Merkle Tree Construction"):d.index("### 6.3 Layer 3")]
code = "\n".join(re.findall(r"```python\n(.*?)```", sec, flags=re.S))
ns = {}
exec(code, ns)
merkle_root, audit_path, verify_inclusion = ns["merkle_root"], ns["audit_path"], ns["verify_inclusion"]

vdir = REPO / "proposals/integrity-2026-10-24/byte-contract-candidate-v0/data"
vectors = json.loads((vdir / "vectors.json").read_text())


trees = [json.loads(l) for l in (vdir / "merkle-vectors.jsonl").read_text().splitlines()]
digests = [e["event_hash"].split(":", 1)[1] for e in vectors["events"]]
dpath = f"vectors.json events[*].event_hash, {len(digests)} events"
if merkle_root([bytes.fromhex(digests[0])]).hex() != trees[0]["root_hex"]:
    digests = None
check("located ordered event digests in vectors.json", digests is not None, dpath if digests else "")
if digests:
    leaves = [bytes.fromhex(h) for h in digests]
    bad_root = bad_path = n_paths = 0
    for tv in trees:
        n = int(tv["count"])
        if merkle_root(leaves[:n]).hex() != tv["root_hex"]:
            bad_root += 1
        for pr in tv["proofs"]:
            idx = int(pr["index"])
            n_paths += 1
            mine = [p.hex() for p in audit_path(leaves[:n], idx)]
            if mine != pr["nodes_hex"] or not verify_inclusion(leaves[idx], idx, n, [bytes.fromhex(x) for x in pr["nodes_hex"]], bytes.fromhex(tv["root_hex"])):
                bad_path += 1
    check("roots equal repository RFC 6962 vectors", bad_root == 0, f"{len(trees)} tree sizes: {sorted(int(t['count']) for t in trees)[:3]}…{max(int(t['count']) for t in trees)}")
    check("audit paths equal vectors and verify", bad_path == 0, f"{n_paths} paths")

# independent RFC 6962 reference (iterative, written separately) for cross-check
def ref_root(ls):
    nodes = [hashlib.sha256(b"\x00" + x).digest() for x in ls]
    def mth(a):
        if len(a) == 1:
            return a[0]
        k = 1 << ((len(a) - 1).bit_length() - 1)
        return hashlib.sha256(b"\x01" + mth(a[:k]) + mth(a[k:])).digest()
    return mth(nodes)

syn = [hashlib.sha256(f"e{i}".encode()).digest() for i in range(200)]
check("matches independent reference, sizes 1–200",
      all(merkle_root(syn[:n]) == ref_root(syn[:n]) for n in range(1, 201)))
# RFC 6962 known answer: tree of one empty leaf; and CT test vector leaves
check("known answer: single empty leaf",
      merkle_root([b""]).hex() == "6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30617afa01d")
ct = [bytes.fromhex(x) for x in ["", "00", "10", "2021", "3031", "40414243", "5051525354555657", "606162636465666768696a6b6c6d6e6f"]]
check("known answer: CT reference tree of 8 leaves",
      merkle_root(ct).hex() == "5dc9da79a70659a9ad559cb701ded9a2ab9d823aad2f4960cfe370eff4604328")

neg_ok = True
for n in range(1, 65):
    root = merkle_root(syn[:n])
    for i in range(n):
        p = audit_path(syn[:n], i)
        if not verify_inclusion(syn[i], i, n, p, root):
            neg_ok = False
        if verify_inclusion(syn[i], i, n, p + [b"\x00" * 32], root):      # surplus node
            neg_ok = False
        if p and verify_inclusion(syn[i], i, n, p[:-1], root):            # missing node
            neg_ok = False
        if verify_inclusion(syn[(i + 1) % 200], i, n, p, root) and n > 0 and syn[(i + 1) % 200] != syn[i]:
            neg_ok = False
        if verify_inclusion(syn[i], n, n, p, root):                       # index out of range
            neg_ok = False
check("inclusion check: all valid proofs pass; surplus, missing, wrong leaf, out-of-range fail (sizes 1–64)", neg_ok)

# P6 scenario: batch of 8 presented as 6
root8 = merkle_root(syn[:8])
res = [verify_inclusion(syn[i], i, 6, audit_path(syn[:8], i), root8) for i in range(6)]
check("8 events presented as 6: indices 0–3 pass, 4–5 fail (as in CP-003 §4)", res == [True] * 4 + [False] * 2, str(res))

# legacy code from Appendix H
app_h = d[d.index("### Appendix H"):d.index("## 12. References")]
leg = "\n".join(re.findall(r"```python\n(.*?)```", app_h, flags=re.S))
lns = {"hashlib": hashlib}
from typing import List
lns["List"] = List


class MerkleTree:
    def __init__(self, root, levels):
        self.root, self.levels = root, levels


lns["MerkleTree"] = MerkleTree
exec(leg, lns)
differ = [n for n in range(1, 17) if lns["build_merkle_tree"]([h.hex() for h in syn[:n]]).root != merkle_root(syn[:n])]
check("legacy root differs at sizes 3,5,6,7,9–15 of 1–16", differ == [3, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15], str(differ))
t3 = lns["build_merkle_tree"]([h.hex() for h in syn[:3]]).root
t4 = lns["build_merkle_tree"]([h.hex() for h in syn[:3] + [syn[2]]]).root
check("legacy: [e0,e1,e2] and [e0,e1,e2,e2] share a root", t3 == t4)
fails = total = 0
for n in range(1, 17):
    tree = lns["build_merkle_tree"]([h.hex() for h in syn[:n]])
    for i in range(n):
        total += 1
        r = lns["merkle_hash"](syn[i], leaf=True)
        for st in lns["generate_audit_path"](tree, i):
            sib = bytes.fromhex(st["hash"])
            r = lns["merkle_hash"](sib + r if st["position"] == "left" else r + sib, leaf=False)
        fails += r != tree.root
check("legacy path generator: 19 of 136 paths fail against its own root", (fails, total) == (19, 136), f"{fails}/{total}")
check("Appendix H code equals v1.2 example code",
      all(c in base for c in re.findall(r"```python\n.*?```", app_h, flags=re.S)))

# 5. timestamps
E = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)


def ns_of(iso):
    m = re.fullmatch(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\.(\d+)Z", iso)
    sec = int((datetime.datetime.fromisoformat(m.group(1)).replace(tzinfo=datetime.timezone.utc) - E).total_seconds())
    return sec * 10**9 + int(m.group(2).ljust(9, "0"))


check("§3.2.1 pair agrees", '"TimestampInt": 1767052800000000000,\n    "TimestampISO": "2025-12-30T00:00:00.000000Z"' in d
      and ns_of("2025-12-30T00:00:00.000000Z") == 1767052800000000000)
check("§6.3.2 pair agrees", '"TimestampInt": 1766664000123456789' in d and ns_of("2025-12-25T12:00:00.123456789Z") == 1766664000123456789)
check("§6.3.2 integer not binary64-exact", int(float(1766664000123456789)) != 1766664000123456789)
check("old §3.2.1 value reads 2024-12-30T01:00:00Z as microseconds",
      (E + datetime.timedelta(microseconds=1735520400000000)).isoformat() == "2024-12-30T01:00:00+00:00")

# 6. structure
check("code fences balanced", d.count("```") % 2 == 0, str(d.count("```")))
bad_tables = []
lines = d.split("\n")
infence = False
k = 0
while k < len(lines):
    if lines[k].startswith("```"):
        infence = not infence
    if not infence and lines[k].startswith("|") and k + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[k + 1]):
        cols = lines[k].count("|")
        j = k
        while j < len(lines) and lines[j].startswith("|"):
            body = re.sub(r"`[^`]*`", "", lines[j])
            if body.count("|") != cols:
                bad_tables.append((j + 1, lines[j][:60]))
            j += 1
        k = j
    else:
        k += 1
check("table rows have consistent column counts", not bad_tables, str(bad_tables[:5]))
heads = [l for l in lines if re.match(r"^#{2,4} ", l)]
for want in ["### 1.7 Precedence", "### 1.8 Legal Scope", "### 1.9 Document Structure", "### 6.5 Optional Detached Witness",
             "### 10.6 Migration from v1.2 to v1.3", "### Appendix G", "### Appendix H"]:
    check("heading present: " + want, any(h.startswith(want) for h in heads))
toc = re.findall(r"\]\(#([^)]+)\)", d)
anchors = set()
for h in heads:
    a = re.sub(r"[^\w\- ]", "", h.lstrip("# ").lower()).replace(" ", "-")
    anchors.add(a)
check("TOC anchors resolve", all(a in anchors for a in toc), str([a for a in toc if a not in anchors]))

# section references used in new text must exist in the draft
refs = set(re.findall(r"§(\d+(?:\.\d+){0,2})", d))
have = set(re.findall(r"^#{2,5} (\d+(?:\.\d+){0,2})[ .]", d, flags=re.M))
annex = (REPO / "spec/v1.2/VSO-SPEC-CHANGE-001.md").read_text(encoding="utf-8")
annex_have = set(re.findall(r"^#{2,5} (\d+(?:\.\d+){0,2})[ .]", annex, flags=re.M))
v10 = subprocess.run(["git", "-C", str(REPO), "show", "v1.0.0:VCP-Specification-v1_0_en.md"], check=True, capture_output=True).stdout.decode()
v10_have = set(re.findall(r"^#{2,5} (\d+(?:\.\d+){0,2})[ .]", v10, flags=re.M))
missing = sorted(r for r in refs if r not in have and r not in annex_have and r not in v10_have)
print("INFO section refs not found in draft/annex/v1.0 headings (external documents expected):", missing)

# 7. wording scan on added lines only
added = [l[2:] for l in difflib.ndiff(base.split("\n"), lines) if l.startswith("+ ")]
removed = [l[2:] for l in difflib.ndiff(base.split("\n"), lines) if l.startswith("- ")]
print(f"INFO diff vs v1.2: +{len(added)} / -{len(removed)} lines; draft {len(d.splitlines())} lines, base {len(base.splitlines())} lines")
terms = r"immutab|tamper-proof|tamperproof|guarantee|prevent|real-time|realtime|non-profit|nonprofit|independent standards|ensur|prove[sd]? |provabl|world.s first|accredit|production.ready"
print("INFO added lines containing watched terms:")
for l in added:
    for mm in re.finditer(terms, l, flags=re.I):
        s = max(0, mm.start() - 70)
        print("   …" + l[s:mm.end() + 60].replace("\n", " "))
kw = r"\b(MUST NOT|MUST|SHALL NOT|SHALL|SHOULD NOT|SHOULD|REQUIRED|RECOMMENDED|MAY|OPTIONAL)\b"
print("INFO removed lines containing RFC 2119 key words:")
for l in removed:
    if re.search(kw, l):
        print("   - " + l[:170])
print("INFO added lines containing RFC 2119 key words outside Appendix G:")
gtxt = set(g)
for l in added:
    if re.search(kw, l) and l not in gtxt:
        print("   + " + l[:170])
print("RESULT", "ALL PASS" if ok else "FAILURES")
