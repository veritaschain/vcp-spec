#!/usr/bin/env python3
"""Build a candidate VCP v1.2.1 English text (draft errata text, unadopted).

Applies a small set of exact-match edits to the current-branch v1.2 text:
the three notices of VCP-CP-2026-003 as errata notes, the corrected example
code of sections 6.2.1 to 6.2.3, an informative appendix that keeps the
replaced example code, and one revision-history row.
Usage: build_v121.py <vcp-spec repo (full history)> <out dir>
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

REPO, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
SRC = REPO / "spec/v1.2/VCP-Specification-v1_2_en.md"
BASE_SHA = "fed1ef2d06bc39f06b4d642dd1b6859cb06dde427b2727a4e284aba67ce45030"
assert hashlib.sha256(SRC.read_bytes()).hexdigest() == BASE_SHA, "baseline digest"
t = SRC.read_text(encoding="utf-8")
applied = []


def rep(tag, old, new):
    global t
    assert t.count(old) == 1, f"{tag}: {t.count(old)} matches: {old[:60]!r}"
    t = t.replace(old, new)
    applied.append(tag)


# notices, from the text pinned for the public review of VCP-CP-2026-003
ERR_COMMIT = "161974a31a445b5e8f6049404d39b110a240d72a"
err = subprocess.run(["git", "-C", str(REPO), "show",
                      ERR_COMMIT + ":proposals/integrity-2026-10-24/technical-errata-draft.md"],
                     check=True, capture_output=True).stdout
assert hashlib.sha256(err).hexdigest() == "08f2b3bff3b16a1ce6b3718be14ba1b6dea68352f095980884b13543e3c514e0"
notices = re.findall(r"\*\*Proposed notice:\*\* (.*?)\n\n", err.decode(), flags=re.S)
assert len(notices) == 3
N_MERKLE, N_ANCHOR, N_NUM = [" ".join(n.split()) for n in notices]

# Until VCP-DR-2026-003 exists, the notes say that the identifier and the notice are not yet issued.
PROV = ("*[Identifier provisional. The notice is under public review in VCP-CP-2026-003 and is not issued. "
        "This bracket is removed, or the note is changed or dropped, according to that decision.]*")

# ---- section 6.1.1: notice on exact numbers and JCS
rep("s6.1.1-err003", "#### 6.1.2 Hash Chain Linking (OPTIONAL)",
    "> **Erratum VCP-ERR-1.2-003 — exact numbers and JCS (notice).** " + PROV + " " + N_NUM + "\n\n"
    "#### 6.1.2 Hash Chain Linking (OPTIONAL)")

# ---- sections 6.2.1 to 6.2.3: corrected examples
a = t.index("#### 6.2.1 Merkle Tree Construction (REQUIRED)")
b = t.index("\n---\n\n### 6.3 Layer 3: External Verifiability")
old_62 = t[a:b]
blocks = re.findall(r"```python\n(.*?)```", old_62, flags=re.S)
assert len(blocks) == 3, len(blocks)
LEGACY_BUILD, LEGACY_ROOT, LEGACY_PATH = blocks
assert "Duplicate odd node" in LEGACY_BUILD and "sibling_index = index ^ 1" in LEGACY_PATH
m = re.match(r"(def merkle_hash\(.*?\n)\n\ndef build_merkle_tree", LEGACY_BUILD, flags=re.S)
MERKLE_HASH = m.group(1)          # the leaf / node hashing helper is kept as published

NEW_BUILD = MERKLE_HASH + '''

def merkle_tree_hash(leaves: List[bytes]) -> bytes:
    """
    Merkle Tree Hash of RFC 6962 Section 2.1 over an ordered, non-empty list

    The list is split at the largest power of two smaller than its length.
    No node is duplicated.
    """
    n = len(leaves)
    if n == 0:
        raise ValueError("this example does not build a tree for an empty batch")
    if n == 1:
        return merkle_hash(leaves[0], leaf=True)
    k = 1
    while k * 2 < n:
        k *= 2
    return merkle_hash(merkle_tree_hash(leaves[:k]) + merkle_tree_hash(leaves[k:]), leaf=False)


def build_merkle_tree(event_hashes: List[str]) -> MerkleTree:
    """
    Build the RFC 6962 Merkle tree over a batch of event hashes

    REQUIRED for all VCP implementations
    """
    # Convert hex strings to bytes (unchanged from the earlier example)
    leaves = [bytes.fromhex(h) for h in event_hashes]

    return MerkleTree(root=merkle_tree_hash(leaves), leaves=leaves)
'''

NEW_PATH = '''def generate_audit_path(tree: MerkleTree, leaf_index: int) -> List[str]:
    """
    Generate the RFC 6962 Section 2.1.1 audit path for a specific event

    REQUIRED for verification
    """
    def path(leaves: List[bytes], m: int) -> List[bytes]:
        n = len(leaves)
        if n == 1:
            return []
        k = 1
        while k * 2 < n:
            k *= 2
        if m < k:
            return path(leaves[:k], m) + [merkle_tree_hash(leaves[k:])]
        return path(leaves[k:], m - k) + [merkle_tree_hash(leaves[:k])]

    if not 0 <= leaf_index < len(tree.leaves):
        raise ValueError("leaf index out of range")
    return [node.hex() for node in path(tree.leaves, leaf_index)]
'''

NEW_VERIFY = '''def verify_audit_path(event_hash: str, leaf_index: int, tree_size: int,
                      audit_path: List[str], root: str) -> bool:
    """
    Check an audit path using the leaf index and the tree size
    (procedure of RFC 9162 Section 2.1.3.2)

    Informative example
    """
    if tree_size <= 0 or not 0 <= leaf_index < tree_size:
        return False
    fn, sn = leaf_index, tree_size - 1
    r = merkle_hash(bytes.fromhex(event_hash), leaf=True)
    for p in (bytes.fromhex(x) for x in audit_path):
        if sn == 0:
            return False
        if fn & 1 or fn == sn:
            r = merkle_hash(p + r, leaf=False)
            if not fn & 1:
                while fn != 0 and not fn & 1:
                    fn >>= 1
                    sn >>= 1
        else:
            r = merkle_hash(r + p, leaf=False)
        fn >>= 1
        sn >>= 1
    return sn == 0 and r.hex() == root
'''

NEW_62 = (
    "#### 6.2.1 Merkle Tree Construction (REQUIRED)\n\n"
    "All VCP implementations MUST construct Merkle Trees over event batches.\n\n"
    "**MANDATORY**: Merkle tree construction MUST follow RFC 6962 to prevent second preimage attacks:\n\n"
    "> **Erratum VCP-ERR-1.2-001 — Merkle construction and proof examples (notice).** " + PROV + " " + N_MERKLE + "\n>\n"
    "> **Correction in v1.2.1.** The notice above concerns the example code of §6.2.1 and §6.2.3 as published in v1.1 and "
    "v1.2.0; the test counts it mentions are recorded with the erratum in the v1.2 README. That code is replaced below by examples that implement the construction of RFC 6962 §2.1, which the sentence "
    "above requires. No requirement is added, removed or changed. The replaced code is reproduced unchanged in Appendix G, "
    "so that data produced with it can still be checked. Example code is informative.\n\n"
    "```python\n" + NEW_BUILD + "```\n\n"
    "#### 6.2.2 Merkle Root (REQUIRED)\n\n"
    "Every batch of VCP events MUST produce a Merkle Root that is externally anchored according to the tier requirements.\n\n"
    "```python\n" + LEGACY_ROOT + "```\n\n"
    "#### 6.2.3 Audit Path Generation (REQUIRED)\n\n"
    "Implementations MUST be able to generate audit paths for individual event verification.\n\n"
    "```python\n" + NEW_PATH + "```\n\n"
    "> **Correction in v1.2.1 (VCP-ERR-1.2-001).** The audit path of RFC 6962 §2.1.1 is a list of node hashes. The example "
    "above returns it as a list of hex strings, ordered from the leaf towards the root. The earlier example attached a "
    "left/right marker to each element and omitted a sibling that was absent from a stored level.\n\n"
    "The following example checks an audit path with the leaf index and the tree size. It follows the procedure of "
    "RFC 9162 §2.1.3.2, which keeps the tree construction of RFC 6962. It is informative and adds no requirement.\n\n"
    "```python\n" + NEW_VERIFY + "```"
)
rep("s6.2", old_62, NEW_62)

# ---- section 6.3.1: notice on AnchorRecord coverage
rep("s6.3.1-err002", "#### 6.3.2 Timestamps (REQUIRED)",
    "> **Erratum VCP-ERR-1.2-002 — AnchorRecord coverage (notice).** " + PROV + " " + N_ANCHOR + "\n\n"
    "#### 6.3.2 Timestamps (REQUIRED)")

# ---- Appendix G: the replaced example code, for checking earlier data
APP_G = (
    "### Appendix G: Example Code of §6.2.1 and §6.2.3 as Published before v1.2.1 (Informative)\n\n"
    "This appendix reproduces, unchanged, the example code that v1.1 and v1.2.0 published in §6.2.1 and §6.2.3. "
    "It is kept so that roots and paths produced with it can still be recomputed. It is not the construction that §6.2.1 "
    "requires: on a level with an odd number of nodes it concatenates the last node with itself, and its path generator "
    "omits a sibling that is absent from the stored level (VCP-ERR-1.2-001).\n\n"
    "```python\n" + LEGACY_BUILD + "```\n\n"
    "```python\n" + LEGACY_PATH + "```\n\n"
    "VCP-DR-2026-002 records: \"Implementations that followed conflicting examples may need an explicitly labelled legacy "
    "verification path. Preserve historical signed bytes and their original validation context.\" This appendix defines no "
    "such path and no rule for choosing between constructions. Those questions are outside v1.2.1.\n\n"
    "---\n\n"
)
rep("appendix-g", "## 12. References\n", APP_G + "## 12. References\n")

# ---- revision history
rep("revhist", "| 1.2 (editorial) | 2026-11-02 |",
    "| 1.2.1 (candidate errata text; unadopted) | — | Errata VCP-ERR-1.2-001 to -003 recorded as notes at §6.2.1, §6.3.1 and "
    "§6.1.1. Example code of §6.2.1 and §6.2.3 corrected to the RFC 6962 construction that §6.2.1 requires; the replaced "
    "code kept in Appendix G; an informative path-checking example added. No requirement, schema, hash input or signature "
    "input changed | VSO Editor (first-party, AI-assisted) |\n"
    "| 1.2 (editorial) | 2026-11-02 |")

out = OUT / "VCP-Specification-v1_2_1_en_candidate.md"
out.write_text(t, encoding="utf-8")
(OUT / "notices.txt").write_text("\n\n".join([N_MERKLE, N_ANCHOR, N_NUM]) + "\n", encoding="utf-8")
print("applied", len(applied), "edits:", ", ".join(applied))
print("bytes", len(t.encode()), "sha256", hashlib.sha256(t.encode()).hexdigest())
for name, n in (("ERR-001", N_MERKLE), ("ERR-002", N_ANCHOR), ("ERR-003", N_NUM)):
    print(name, "notice sha256", hashlib.sha256(n.encode()).hexdigest(), len(n.encode()), "bytes")
