#!/usr/bin/env python3
"""Build VCP v1.3 Working Draft 1 from the current-branch v1.2 English text.

Every edit is an exact-match replacement that must match the expected number
of times, so an edit that silently misses fails the build.
Usage: build.py <vcp-spec repo> <vap-spec repo> <out dir>

The vcp-spec clone needs full history (pinned commits and the v1.0.0 tag are read with git show).
The vap-spec clone needs spec/v1.2/VAP_Framework_Specification.md at SHA-256 a35d5e08...9998.
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
VAP = Path(sys.argv[2])
OUT = Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)

SRC = REPO / "spec/v1.2/VCP-Specification-v1_2_en.md"
t = SRC.read_text(encoding="utf-8")
assert hashlib.sha256(SRC.read_bytes()).hexdigest() == \
    "fed1ef2d06bc39f06b4d642dd1b6859cb06dde427b2727a4e284aba67ce45030"

applied = []


def rep(tag, old, new, n=1):
    global t
    c = t.count(old)
    assert c == n, f"{tag}: expected {n} match(es), found {c}: {old[:70]!r}"
    t = t.replace(old, new)
    applied.append(tag)


def boxline(tag, old_text, new_text):
    """Replace text inside one box-drawing line, keeping the line width."""
    global t
    lines = t.split("\n")
    hits = [i for i, l in enumerate(lines) if old_text in l]
    assert len(hits) == 1, f"{tag}: {len(hits)} lines contain {old_text!r}"
    i = hits[0]
    line = lines[i]
    start = line.index(old_text)
    end = start + len(old_text)
    # spaces available after the old text, up to the next border
    j = end
    while j < len(line) and line[j] == " ":
        j += 1
    room = j - start
    assert len(new_text) < room, f"{tag}: no room for {new_text!r}"
    lines[i] = line[:start] + new_text + " " * (room - len(new_text)) + line[j:]
    assert len(lines[i]) == len(line)
    t = "\n".join(lines)
    applied.append(tag)


def git_show(repo, ref, path):
    return subprocess.run(["git", "-C", str(repo), "show", f"{ref}:{path}"],
                          check=True, capture_output=True).stdout


# ---------------------------------------------------------------- sources
PREC_COMMIT = "ca1355fd08c0065ebd99ed357dfe05db75850b64"
prec_lines = git_show(REPO, PREC_COMMIT,
                      "proposals/precedence-2026-11-08/README.md").decode().split("\n")[26:34]
PREC_BLOCK = "\n".join(prec_lines) + "\n"
assert hashlib.sha256(PREC_BLOCK.encode()).hexdigest() == \
    "5c2d2ac5199a64d4f1a6638ba6333f276781c2f112ddcd3399024033d19001b4"
assert len(PREC_BLOCK.encode()) == 765

vap_spec = (VAP / "spec/v1.2/VAP_Framework_Specification.md")
assert hashlib.sha256(vap_spec.read_bytes()).hexdigest() == \
    "a35d5e082fd4b2f9921a78b1a71df263018320375e09fa18cf81533a18a19998"
vap_lines = vap_spec.read_text(encoding="utf-8").split("\n")
i16 = next(i for i, l in enumerate(vap_lines) if l.startswith("### 1.6 Legal Scope"))
VAP_16 = vap_lines[i16 + 2]
assert VAP_16.startswith("> VAP and its domain profiles define mechanisms")
assert VAP_16.endswith("competent authorities and courts evaluate it.")

ERR_COMMIT = "161974a31a445b5e8f6049404d39b110a240d72a"
err = git_show(REPO, ERR_COMMIT,
               "proposals/integrity-2026-10-24/technical-errata-draft.md")
assert hashlib.sha256(err).hexdigest() == \
    "08f2b3bff3b16a1ce6b3718be14ba1b6dea68352f095980884b13543e3c514e0"
notices = re.findall(r"\*\*Proposed notice:\*\* (.*?)\n\n", err.decode(), flags=re.S)
assert len(notices) == 3
N_MERKLE, N_ANCHOR, N_NUM = [" ".join(n.split()) for n in notices]

CP8_COMMIT = "a47ab58df57993f8567a130ceabd9b257ee91d28"
cp8 = git_show(REPO, CP8_COMMIT,
               "proposals/integrity-split-2026-12-13/VCP-CP-2026-008.md")
assert hashlib.sha256(cp8).hexdigest() == \
    "5c08e5955d3dcea40ee6b61055a53e1bb22cef843daef48d2a24fb22cdfd02cb"
cp8_lines = cp8.decode().split("\n")
a = cp8_lines.index("## 1. Applicability")
b = cp8_lines.index("## 5. Review and release evidence")
cp8_body = cp8_lines[a:b]
HEAD_MAP = {
    "## 1. Applicability": "#### G.1 Applicability",
    "## 2. Objects and bytes": "#### G.2 Objects and bytes",
    "## 3. Signing, attachment and verification": "#### G.3 Signing, attachment and verification",
    "## 4. Observable outcomes": "#### G.4 Observable outcomes",
}
g_lines = []
for l in cp8_body:
    if l.startswith("## "):
        g_lines.append(HEAD_MAP[l])
    else:
        g_lines.append(l)
APPENDIX_G_BODY = "\n".join(g_lines).rstrip("\n")

# legacy example code, kept verbatim for Appendix H
m1 = re.search(r"```python\ndef merkle_hash\(.*?\n```", t, flags=re.S)
m3 = re.search(r"```python\ndef generate_audit_path\(.*?\n```", t, flags=re.S)
LEGACY_BUILD, LEGACY_PATH = m1.group(0), m3.group(0)

# ---------------------------------------------------------------- header
rep("header", t[:t.index("---\n\n## Revision History")], """# VeritasChain Protocol (VCP) Specification
## Version 1.3 — Working Draft 1

**Status:** Working Draft 1 (WD1). **Unadopted.** This is not a release and not a release candidate; no `v1.3.0` tag exists. VCP v1.2 (tag `v1.2.0`) remains the current released specification. Of the changes in this draft, only the precedence clause in §1.7 has an accepted decision record. Every other change is either under public review or a candidate, and needs its own decision under VCP-PROC-001 before it can be released.

**Category:** Financial Technology / Audit Standards
**Date:** 2026-12-21
**Maintainer:** VeritasChain Standards Organization (VSO), operated by VeritasChain Co., Ltd.
**Editor:** Tokachi Kamimura (VeritasChain Co., Ltd.)
**License:** CC BY 4.0 International
**Website:** https://veritaschain.org

**Baseline.** This draft is derived from the current-branch English text of VCP v1.2 (`spec/v1.2/VCP-Specification-v1_2_en.md`, SHA-256 `fed1ef2d06bc39f06b4d642dd1b6859cb06dde427b2727a4e284aba67ce45030`) at vcp-spec commit `1c6e22b544e5954fe95506883ea2061fb52b9e86`. The tagged `v1.2.0` text (SHA-256 `ce94399bde111c8b805d3804fad2e6d61cab2f1839533d5009e94e812d15a942`), the normative annex VSO-SPEC-CHANGE-001, the v1.2 schema and all tags are unchanged by this draft. Historical signed data MUST NOT be rewritten.

**Procedure.** Changes follow the interim change-control procedure VCP-PROC-001 (`CHANGE-CONTROL.md`, SHA-256 `0613dbe62f99172ac11c2cae0ffb689547ebd42ee32fe6d5ca7c3e62957e9cce`), in effect since 2026-12-13 05:54:11 UTC. Under that procedure a change is adopted only when its accepted decision record is merged into `decisions/`. Inclusion in this draft is not adoption.

**Disclosures.** The Editor is affiliated with VeritasChain Co., Ltd., which operates VSO and is the only conformity assessment body listed in the VC-Certified registry. This draft was prepared with AI assistance (Claude, Anthropic) on the Editor's instruction. It is a first-party document and no independent review has been recorded. As recorded in the v1.2 README, VCP has zero external implementations and no production deployments in institutional trading environments.

### How to read the status markers

| Marker | Meaning (terms as in VCP-PROC-001 §7) |
|---|---|
| **ADOPTED** | An accepted decision record is merged. The text can be published in a versioned specification once the release gates are met |
| **UNDER REVIEW** | A numbered proposal is in public review. No decision exists. The text is shown as proposed |
| **CANDIDATE** | Drafted here from recorded known issues or review inputs. No public review has opened. Where noted, no proposal number is assigned |

The labels W-01 to W-14 and OI-1 to OI-12 are local to this draft. They are not VSO identifiers, erratum numbers or test identifiers.

""")

rep("revhist",
    "| 1.2 (editorial) | 2026-11-02 |",
    "| 1.3 WD1 | 2026-12-21 | Working draft. Adopted precedence clause (VCP-CP-2026-002). Integrity notices (VCP-CP-2026-003) and optional detached witness (VCP-CP-2026-008) shown as under review. Candidate errata and editorial corrections drawn from the v1.2 known issues. Unadopted; no tag | VSO Editor (first-party, AI-assisted) |\n"
    "| 1.2 (editorial) | 2026-11-02 |")

rep("revhist-note",
    "| 1.0 | 2025-11-25 | Initial release | VSO Technical Committee |\n",
    "| 1.0 | 2025-11-25 | Initial release | VSO Technical Committee |\n\n"
    "> The rows for 1.0, 1.1 and 1.2 are reproduced as published. They attribute those versions to a \"VSO Technical Committee\"; no membership or decision record of a VCP Technical Committee has been published (v1.2 known issues, 2026-11-08). Decisions since 2026-12-13 are taken by the Editor under VCP-PROC-001 and recorded in `decisions/`.\n")

SUMMARY_13 = """## Summary of Changes from v1.2 (Working Draft 1)

VCP-DR-2026-002 adopted a Class M change, the precedence clause, and recorded that \"publication in a versioned specification is a separate step\" with the target \"MINOR release, version unassigned\". This draft uses the number 1.3 because the next MINOR release after 1.2 is 1.3 under §1.3. The version number itself is assigned only when a release is made.

A MINOR release holds backward-compatible additions, with eligible errata batched in (VCP-PROC-001 §4). It cannot change the bytes a conforming producer hashes or signs, a wire type or a required field, and it cannot narrow what is accepted. Changes of that kind are listed under \"Not eligible for v1.3\" below.

### Change register (status on 2026-12-21)

| ID | Change | Class | Status | Proposal or record | Sections |
|---|---|---|---|---|---|
| W-01 | Normative precedence among VCP artifacts | M | **ADOPTED** — VCP-DR-2026-002, merged 2026-12-13 06:05:01 UTC | VCP-CP-2026-002 | §1.7 |
| W-02 | Integrity notices: Merkle examples, AnchorRecord coverage, exact numbers | P / S (Merkle, AnchorRecord); P (numbers) | **UNDER REVIEW** — closes no earlier than 2026-12-27 06:11 UTC | VCP-CP-2026-003, issue #51 | §6.1.1, §6.2.1, §6.3.1–§6.3.3 |
| W-03 | Optional detached witness for retained evidence | M | **UNDER REVIEW** — closes no earlier than 2027-01-12 06:41 UTC | VCP-CP-2026-008, issue #54 | §6.5, Appendix G |
| W-04 | Merkle examples corrected to RFC 6962 §2.1; size- and index-aware inclusion check; legacy construction kept for historical verification | P (examples); M (verification rule and vectors) | **CANDIDATE** — no proposal number | VCP-CP-2026-002 §3; VCP-CP-2026-003 §3 (\"separate repair decision\"); VCP-CP-2026-004 §3.3, §7 | §6.2, Appendix H |
| W-05 | Legal scope and non-guarantee statement (VAP v1.2 §1.6, verbatim) | P | **CANDIDATE** — no proposal number | VAP v1.2 §1.6 (\"Profiles SHOULD adopt this statement verbatim\") | §1.8 |
| W-06 | Inherited v1.0 text pinned by file and digest | E | **CANDIDATE** | v1.2 known issues (§4 \"unchanged from v1.0\") | §1.9 |
| W-07 | Unsupported compatibility statements withdrawn or qualified | P | **CANDIDATE** — VCP-CP-2026-007 A-3 (draft; no review opened) | v1.2 known issues, 2026-11-10 | §1.3, §6.0.2, §10.1, §10.4–§10.6 |
| W-08 | Example timestamp pairs corrected | P | **CANDIDATE** — VCP-CP-2026-007 A-2 | v1.2 known issues, 2026-11-10 | §3.2.1, §6.3.2 |
| W-09 | Elapsed grace dates marked as historical | P | **CANDIDATE** — VCP-CP-2026-007 A-4 | v1.2 known issues, 2026-11-10 | §10.3 |
| W-10 | Post-quantum table and bibliography corrected; unregistered `DILITHIUM3` example removed | P | **CANDIDATE** — VCP-CP-2026-007 A-5 | v1.2 known issues, 2026-12-05 | §6.3.1, Appendix E, §12 |
| W-11 | Capability wording: omission detectability, VCP-XREF, per-event chain checks | P | **CANDIDATE** — no proposal number | v1.2 known issues (§1.1 note, §2.2.3, §5.6, §6.0, Appendix D) | §1.4, §2.2.3, §5.6, §6.0–§6.2, Appendix D |
| W-12 | CAB wording (\"accredited\" becomes \"registered\") with the current-state disclosure | P | **CANDIDATE** — no proposal number | v1.2 known issues, 2026-10-25 | §6.3.3, §9.2 |
| W-13 | References and regulatory citations updated | E / P | **CANDIDATE** — no proposal number | v1.2 known issues (§12; 2026-11-20) | §2.2.3, §8.1, §9.1.3, §12 |
| W-14 | Editorial alignment: module list, algorithm status, withdrawn database example, inherited event-type table shown | E / P | **CANDIDATE** — no proposal number | v1.2 known issues | §1.4, §1.6, §3.2, §6.3.3 |

### Open items with no proposed text in this draft

Each item needs its own proposal and class. None is decided here.

| ID | Open item | Likely class | Record |
|---|---|---|---|
| OI-1 | `REJ`, `PRT`, `SNC`, `ALG`, `AUD` and `REC` are in the inherited v1.0 registry but not in the v1.2 schema `EventType` enum. Annex §1.4.10 calls event names in workflow diagrams \"conceptual shorthand\". VCP-DR-2026-002 records that a diagram alone does not establish that an event type outranks the schema | M if the schema is widened | v1.2 known issues; VCP-CP-2026-002 §3 |
| OI-2 | No schema location exists for `ErrorDetails`, which §3.2.1 makes REQUIRED | M | v1.2 known issues; VCP-CP-2026-002 §3 |
| OI-3 | Whether `MerkleRoot`, `MerkleIndex` and the anchor reference are protocol or certification requirements, and whether `AnchorReference` or `AnchorRef` is the canonical name | separate proposal | v1.2 known issues (§6.4, §6.4.1) |
| OI-4 | Ed25519 verification rule: cofactored or cofactorless verification, small-order and non-canonical public keys | M with vectors | v1.2 known issues, 2026-11-08 |
| OI-5 | The bytes an event signature covers are not defined in v1.2 (only in v1.0 §6.2.2) | M or X | v1.2 known issues (§6.3.1, §7.1) |
| OI-6 | Risk-decision symmetry: a rejection is recorded, while acceptance by pre-trade risk controls is implicit in the transition from `SIG` to `ORD` | M | review record of 2026-10-06 (input for v1.3) |
| OI-7 | Approval reference in VCP-GOV. It follows the VAP candidate on typed approval references, which is unadopted, and depends on VCP-CP-2026-006 | M | review record of 2026-09-05 (V-5) |
| OI-8 | No v1.2 test-ID and acceptance-criteria mapping for the strengthened RECOVERY constraints and anchor continuity | separate proposal | VCP-CP-2026-007 B-3 |
| OI-9 | Anchor-target classification: attested database against the VAP INT-006 target classes; TSA against PUBLIC_SERVICE at Silver; RFC 3161 support against qualified status | P where no acceptance rule changes; otherwise M or X | VCP-CP-2026-007 B-5 |
| OI-10 | Delegated signing at Silver is undefined; no SBE-to-hash-input mapping at Platinum; no machine-readable AnchorRecord schema; no published cryptographic test vectors | M | v1.2 known issues, 2026-11-08 |
| OI-11 | No v1.3 JSON Schema is produced with this draft. `vcp-event-v1.2.json` stays the only published schema of the v1.2 line until OI-1 and OI-2 are decided | M | — |
| OI-12 | A consolidated, self-contained text. It is blocked on the field-layout conflicts between inherited v1.0 text and the closed v1.2 schema | M / X | VCP-CP-2026-006 (draft) |

### Not eligible for v1.3 (Class X — MAJOR)

- VCP-CP-2026-009, versioned event commitments and evidence-preserving migration. It is under public review until no earlier than 2027-02-11 06:41 UTC and is proposed for a future major version.
- Decimal-string wire types for `TimestampInt`, counts and indices (VCP-CP-2026-005 inventory; VCP-CP-2026-009 §2).
- Any change to the EventHash input, including coverage of `PolicyIdentification` and the encoding of `PrevHash`.
- A signed AnchorRecord statement as a requirement, or any change to an existing signature input.
- Removal of `RSA_2048` or of the legacy tree construction, and any change that narrows what the schema accepts.

### Release gates still open (VCP-PROC-001 §6.5, Class M)

- Accepted decision records for every change other than W-01.
- A v1.3 schema decision (OI-11) and updated known issues.
- Normative test vectors for every new or changed mechanism (W-03, W-04), reproduced by at least two implementations. If all of them are maintained inside VeritasChain Co., Ltd., the release is labelled \"first-party implementations only\".
- CI passing on the exact commit to be tagged, repository-root mirrors byte-identical to the `spec/` copies, and SHA-256 values recorded in the release notes.

### Normative annexes (candidate statement, to be fixed at release)

- **VSO-SPEC-CHANGE-001** continues to apply to v1.3 for the changes it introduced in v1.2.
- A v1.3 annex for adopted Class M changes has no number assigned. VCP-PROC-001 §5 reserves the `VSO-SPEC-CHANGE-NNN` series for such annexes. That series is distinct from the VAP series `VSO-VAP-CHANGE-NNN`.

---

## Summary of Changes from v1.1 (historical, as published in v1.2)

> This summary is reproduced from v1.2. Its compatibility statements are qualified by §1.3 and §10.5 of this draft (W-07).

"""
rep("summary13", "## Summary of Changes from v1.1\n\n", SUMMARY_13)
rep("summary10-title", "## Summary of Changes from v1.0\n",
    "## Summary of Changes from v1.0 (historical, as published in v1.1)\n")

# ---------------------------------------------------------------- §1
rep("s1.1",
    "See the known issues concerning odd-node construction, AnchorRecord signature coverage and numeric canonicalization before relying on the examples.",
    "See the notices in §6.1.1, §6.2.1 and §6.3.1 on numeric canonicalization, the former odd-node tree examples and AnchorRecord signature coverage before relying on the examples.")

rep("s1.3",
    "Full backward compatibility is guaranteed within the v1.x series.\n",
    "Change classes and their version effect are defined in VCP-PROC-001 §4. A MINOR release contains backward-compatible additions and does not change the bytes a conforming producer hashes or signs. A change to a hash or signature preimage, a wire type or a required field, and any change that narrows what is accepted, requires a MAJOR release.\n\n"
    "> **[W-07 · CANDIDATE · Class P · VCP-CP-2026-007 A-3]** The v1.2 sentence \"Full backward compatibility is guaranteed within the v1.x series.\" is withdrawn. Historical v1.0, v1.1 and v1.2 records keep their original validation context and signed bytes. Whether an older record is accepted by a later schema or verifier is a separate question (§10.5). Known Header, EventType and Merkle-construction divergences rule out a blanket statement.\n")

rep("s1.4a", "VCP implements crypto agility to ensure future-proof security:",
    "VCP supports algorithm agility, so that an algorithm can be replaced over time:")
rep("s1.4b", "- **Supported Algorithms**: Ed25519, ECDSA_SECP256K1, RSA_2048\n",
    "- **Supported Algorithms**: Ed25519, ECDSA_SECP256K1. RSA_2048 is DEPRECATED (§1.5.1)\n")
rep("s1.4c",
    "- **Experimental (NEW in v1.2)**: Post-quantum algorithms",
    "- **Experimental (since v1.2)**: Post-quantum algorithms")
rep("s1.4d",
    "- **Migration Path**: Automated algorithm upgrade capability (see Appendix E for the PQC migration roadmap)\n",
    "- **Migration Path**: See Appendix E (non-normative guidance). Appendix E does not define how existing evidence is renewed when an algorithm is no longer acceptable (v1.2 known issues, 2026-12-05)\n\n"
    "> **[W-11, W-14 · CANDIDATE]** Wording aligned with §1.5.1. No algorithm, status or requirement is changed.\n")

rep("s1.6",
    "- **VCP-XREF**: Cross-reference and dual logging (NEW in v1.1)\n",
    "- **VCP-XREF**: Cross-reference and dual logging (NEW in v1.1)\n"
    "- **VCP-ANCHOR**: Anchor migration and failover details (`SYS_ANCHOR_MIGRATION`, `SYS_ANCHOR_FAILOVER`; §3.2.3, Annex §1.4.10)\n\n"
    "> **[W-14 · CANDIDATE · Class E]** VCP-ANCHOR is used by §3.2.3 and Annex §1.4.10 and was missing from this list in v1.2.\n\n"
    "### 1.7 Precedence (NEW in v1.3)\n\n"
    "> **[W-01 · ADOPTED · Class M]** VCP-CP-2026-002, accepted without changes by decision record VCP-DR-2026-002, merged 2026-12-13 06:05:01 UTC. The block between the two comment markers is the reviewed clause, reproduced byte for byte: 765 bytes of UTF-8 including the quote markers and one final line feed, SHA-256 `5c2d2ac5199a64d4f1a6638ba6333f276781c2f112ddcd3399024033d19001b4`.\n\n"
    "<!-- BEGIN VCP-CP-2026-002 clause (verbatim) -->\n"
    + PREC_BLOCK +
    "<!-- END VCP-CP-2026-002 clause (verbatim) -->\n\n"
    "**Limits recorded in the decision (informative).** The decision adopts the clause above and nothing else. It authorizes no repair that the clause makes possible; each repair needs its own proposal and class. The decision record also notes that:\n\n"
    "- the mixed-case word \"Required\" in the §9.1.1 matrix does not, by its spelling alone, meet the capitalized key-word test in item 2 of the clause, and the matrix is a requirements table, so treating it as an example would also need justification;\n"
    "- a diagram alone cannot establish that an event type outranks the schema;\n"
    "- the decision waives no tier test and adds no event type.\n\n"
    "Implementations that followed an example where it conflicts with a normative statement may need an explicitly labelled legacy verification path. Historical signed bytes and their original validation context are preserved.\n\n"
    "### 1.8 Legal Scope and Non-Guarantee Statement (NEW in v1.3)\n\n"
    "> **[W-05 · CANDIDATE · Class P · no proposal number]** VAP v1.2.0 Draft 3 §1.6 says \"Profiles SHOULD adopt this statement verbatim.\" VCP v1.2 does not carry it. The quoted statement below is VAP §1.6 word for word, from `spec/v1.2/VAP_Framework_Specification.md` (SHA-256 `a35d5e082fd4b2f9921a78b1a71df263018320375e09fa18cf81533a18a19998`).\n\n"
    + VAP_16 + "\n\n"
    "In this specification, \"tier\", \"conformance\" and \"VC-Certified\" describe conformance to VCP requirements. They are not findings of regulatory compliance, and the regulatory tables in §8 are informative.\n\n"
    "**Relationship to VAP (informative).** The VAP status checked on 11 November 2026 records the integrity alignment of VCP v1.1 and v1.2 as under review, a clause-level mapping as outstanding, and full conformance as not established. Adopting the statement above does not change that status. VAP and VCP version numbers are assigned independently.\n\n"
    "### 1.9 Document Structure and Inherited Text (NEW in v1.3)\n\n"
    "> **[W-06 · CANDIDATE · Class E]** VCP v1.1, v1.2 and this draft are written as differences from VCP v1.0. This section fixes which text the placeholders refer to. It resolves none of the conflicts between that text and the v1.2 schema.\n\n"
    "Where a section below reads \"unchanged from v1.0\" or \"inherited from v1.0\", it refers to the following text of `VCP-Specification-v1_0_en.md` at tag `v1.0.0` (SHA-256 `30289d062edacae448a45aca4395e34457530763e4012d70b6c3068ce2e1d013`), and to no other text.\n\n"
    "| Placeholder in this document | Inherited text (v1.0) | Notes |\n"
    "|---|---|---|\n"
    "| §3 Event Lifecycle; §3.2 core event types | §3.1; §3.2.1 Fixed Event Type Codes; §3.2.2 Event Type Table | This document reuses the numbers 3.2.1 to 3.2.3 for sections added in v1.1 and v1.2. A reference to \"v1.0 §3.2.1\" always means the v1.0 file |\n"
    "| §4 Data Model | §4.1 VCP-CORE: Standard Header; §4.2 VCP-TRADE: Trading Payload | Six v1.0 header fields are rejected in `Header` by the closed v1.2 schema (v1.2 known issues, 2026-10-25). Observed while preparing this draft: v1.0 §4.1.1 names the time field `Timestamp` and types `EventType` as an Int8 code, while the v1.2 schema uses `TimestampInt` and string codes |\n"
    "| §5.1 to §5.4 | §5.1 VCP-GOV; §5.2 VCP-RISK; §5.3 VCP-PRIVACY; §5.4 VCP-RECOVERY | Amended by Annex §1 (RECOVERY) and Annex §3 (ERASURE). The v1.2 schema defines no `LastApprovalBy`, `TestingRecordLink` or `OperatorID` in VCP-GOV |\n"
    "| §7 Implementation Guidelines | §7.1 to §7.3 | §7.1 of this document has the same number as v1.0 §7.1 (Language-Specific Recommendations). v1.1 did not say whether it replaces or supplements that section |\n"
    "| §8 Regulatory Compliance (core) | §8.1 to §8.4 | Informative. The v1.0 headings read \"MiFID II Compliance\", \"GDPR Compliance\" and \"EU AI Act Compliance\". Under §1.8 those tables relate VCP records to the subject matter of the cited provisions; they are not findings of compliance. v1.0 §8.1 cites RTS 25, which has been repealed (§8.1.1). §8.1 of this document has the same number as v1.0 §8.1 |\n"
    "| Appendices A to C | Appendix A, B and C | — |\n\n"
    "A consolidated, self-contained text is not attempted in this draft (OI-12). Writing one requires decisions on the field-layout conflicts recorded in the v1.2 known issues and in the draft VCP-CP-2026-006.\n")

# ---------------------------------------------------------------- §2
rep("s2.1-note",
    "> **CHANGE FROM v1.0**: External Anchor is now REQUIRED for all tiers to ensure externally verifiable integrity.",
    "> **Open (OI-10):** The table lists \"Ed25519 (Delegated)\" for Silver. This specification does not define delegated signing: who holds the key, what is delegated, and how the delegation is recorded. It also publishes no SBE schema or SBE-to-hash-input mapping for Platinum; hash inputs are defined only for JSON with JCS (v1.2 known issues).\n\n"
    "> **CHANGE FROM v1.0**: External Anchor is now REQUIRED for all tiers to ensure externally verifiable integrity.")
rep("s2.2.3-rts",
    "subject to MiFID II RTS 25, SEC Rule 17a-4, or equivalent clock synchronization requirements.",
    "subject to the EU business-clock synchronisation rules (Articles 11–16 of Delegated Regulation (EU) 2025/1155, which replaced MiFID II RTS 25 from 2 March 2026), SEC Rule 17a-4, or equivalent clock synchronization requirements.")
rep("s2.2.3-rt", "| No real-time gap detection unless enabled |",
    "| No per-event gap detection unless enabled |")
rep("s2.2.3-scope",
    "> **Completeness Guarantee Scope:** Silver tier provides batch-level completeness guarantees at anchor time, not continuous real-time completeness.",
    "> **Scope of omission detectability:** At Silver tier, omission is detectable only at batch granularity and only after the batch is anchored. An event that never entered an anchored batch is not revealed by the anchor (§1.1).\n>\n"
    "> **[W-11, W-13 · CANDIDATE · Class P]** Wording and citation corrected as recorded in the v1.2 known issues. No tier requirement is changed.")

# ---------------------------------------------------------------- §3
rep("s3-ph", "*[Section 3 unchanged from v1.0]*", "*[Section 3 unchanged from v1.0; see §1.9]*")

EVT = """*[Core event types inherited from v1.0 §3.2.1–§3.2.2; see §1.9]*

> **[W-14 · CANDIDATE · Class E]** The inherited registry is shown here for reference. The right-hand column is added by this draft. It records a known divergence and does not resolve it (OI-1).

| EventType | Code | Category | Description | Required Extensions | In the `vcp-event-v1.2.json` `EventType` enum |
|-----------|------|----------|-------------|---------------------|------|
| **SIG** | 1 | Trading | Signal/Decision generated | VCP-GOV | Yes |
| **ORD** | 2 | Trading | Order sent | VCP-TRADE, VCP-RISK | Yes |
| **ACK** | 3 | Trading | Order acknowledged | VCP-TRADE | Yes |
| **EXE** | 4 | Trading | Full execution | VCP-TRADE | Yes |
| **PRT** | 5 | Trading | Partial fill | VCP-TRADE | **No** |
| **REJ** | 6 | Trading | Order rejected | VCP-TRADE, VCP-RISK | **No** |
| **CXL** | 7 | Trading | Order cancelled | VCP-TRADE | Yes |
| **MOD** | 8 | Trading | Order modified | VCP-TRADE, VCP-GOV | Yes |
| **CLS** | 9 | Trading | Position closed | VCP-TRADE | Yes |
| **ALG** | 20 | Governance | Algorithm update | VCP-GOV | **No** |
| **RSK** | 21 | Governance | Risk parameter change | VCP-RISK | Yes |
| **AUD** | 22 | Governance | Audit request | VCP-GOV | **No** |
| **HBT** | 98 | System | Heartbeat | VCP-CORE | Yes |
| **ERR** | 99 | System | Error | VCP-CORE | Yes |
| **REC** | 100 | System | Recovery | VCP-RECOVERY | **No** |
| **SNC** | 101 | System | Clock sync status | VCP-CORE | **No** |

The schema enum also contains `INIT` and `ANC`, which have no row in the inherited registry. `INIT` appears in the §3.1 diagram and `ANC` is named in Annex §1.4.10. This was observed while preparing this draft and is not in the v1.2 known-issue list.

> **Open (OI-6):** A rejection by risk controls is recorded (the transition from `SIG` to `REJ` in §3.1, and the `ERR_RISK` error type in §3.2.1). Acceptance by pre-trade risk controls has no event of its own; it is implicit in the transition from `SIG` to `ORD`, whose VCP-RISK snapshot is inherited from v1.0 §5.2. This asymmetry was recorded on 2026-10-06 as an input for v1.3. No text is proposed here."""
rep("s3.2-ph", "*[Core event types inherited from v1.0]*", EVT)

rep("s3.2.1-ts",
    '    "Timestamp": 1735520400000000,\n    "TimestampISO": "2025-12-30T00:00:00.000000Z"',
    '    "TimestampInt": 1767052800000000000,\n    "TimestampISO": "2025-12-30T00:00:00.000000Z"')
rep("s3.2.1-note",
    "##### Requirements\n\n| Requirement | Level | Notes |\n|-------------|-------|-------|\n| Error event logging |",
    "> **[W-08 · CANDIDATE · Class P · VCP-CP-2026-007 A-2]** The v1.2 example used the field `Timestamp` with the value `1735520400000000`. Read as microseconds, that value denotes 2024-12-30T01:00:00Z, not the adjacent ISO value. The example now uses the schema field `Header.TimestampInt` in nanoseconds, and the pair agrees. Stored signed events are not modified.\n>\n"
    "> **Open (OI-2):** The example still places `ErrorDetails` at the top level of the event. The closed v1.2 schema allows only `Header`, `Payload`, `Security` and `PolicyIdentification` there and defines no `ErrorDetails`, so a schema-valid event cannot carry it in this position. The requirement in the table below stands (§1.7); the schema location needs its own Class M proposal.\n\n"
    "##### Requirements\n\n| Requirement | Level | Notes |\n|-------------|-------|-------|\n| Error event logging |")

rep("s4-ph", "*[Section 4 unchanged from v1.0]*", "*[Section 4 unchanged from v1.0; see §1.9]*")
rep("s5-ph", "*[Sections 5.1-5.4 unchanged from v1.0]*",
    "*[Sections 5.1-5.4 unchanged from v1.0, as amended by Annex §1 and §3; see §1.9]*\n\n"
    "> **Open (OI-7):** v1.0 §5.1 records human approval as `Governance.LastApprovalBy`, an operator identifier. The v1.2 schema defines no such member in VCP-GOV. A typed reference from an approval to the authority record it relies on is a VAP candidate that is not adopted. VCP would follow it only after it is adopted there and after the field layout is settled (VCP-CP-2026-006). No text is proposed here.")

# ---------------------------------------------------------------- §5.6
rep("s5.6.1-diagram",
    "Guarantee: Unless both parties collude, \n           omission or modification by one party \n           is detectable by the other.",
    "Property: When both parties record and do not collude,\n          omission or modification by one party\n          is detectable by the other.")
rep("s5.6.1-text",
    "This provides a higher level of assurance than single-party logging by ensuring that collusion between parties is required to manipulate records undetected.",
    "This provides a higher level of assurance than single-party logging: when both parties record, undetected manipulation requires collusion between them.")
rep("s5.6.2", "| **Prop Firm Trading** | Trader | Prop Firm | Prevent payout disputes |",
    "| **Prop Firm Trading** | Trader | Prop Firm | Evidence for payout disputes |")
rep("s5.6.7",
    "> **KEY GUARANTEE**: If Party A claims an event occurred and Party B denies it, the presence or absence of VCP-XREF records from both parties provides **non-repudiable evidence**. Manipulation requires collusion between both parties AND compromise of external anchors.",
    "> **KEY PROPERTY**: If Party A claims an event occurred and Party B denies it, the presence or absence of VCP-XREF records from both parties is evidence that each party can check against the other's anchored records. Undetected manipulation requires collusion between both parties and compromise of the external anchors. VCP-XREF does not prevent disputes, and the evidential weight of the records is for competent authorities and courts (§1.8).\n>\n"
    "> **[W-11 · CANDIDATE · Class P]** v1.2 wording \"Guarantee\", \"Prevent payout disputes\" and \"KEY GUARANTEE … non-repudiable evidence\" replaced as recorded in the v1.2 known issues. No VCP-XREF requirement is changed.")

# ---------------------------------------------------------------- §6.0
boxline("s6.0-a", "Purpose: Prove completeness of event batches", "Purpose: Commit to the ordered events of a batch")
boxline("s6.0-b", "Note: Enables third-party verification of batch completeness", "Note: Lets a third party check events committed to a batch")
boxline("s6.0-c", "Purpose: Individual event completeness", "Purpose: Integrity of each individual event")
boxline("s6.0-d", "Note: PrevHash provides real-time detection (OPTIONAL in v1.1)", "Note: PrevHash supports per-event chain checks (OPTIONAL)")
rep("s6.0-note",
    "#### 6.0.1 Layer Responsibilities",
    "> **[W-11 · CANDIDATE · Class P]** Diagram wording corrected as recorded in the v1.2 known issues. The property provided is detectability, at batch granularity, of omission after anchoring and of split-view presentation. An event that never entered an anchored batch is not revealed (§1.1). Layers, components and requirement levels are unchanged.\n\n"
    "#### 6.0.1 Layer Responsibilities")
rep("s6.0.2-a",
    "to prioritize real-time, in-process tamper detection.",
    "to prioritize per-event, in-process detection of chain breaks.")
rep("s6.0.2-b",
    "because equivalent or stronger integrity guarantees can be achieved through",
    "because comparable or stronger integrity properties can be obtained through")
rep("s6.0.2-c",
    "3. **Maintains full backward compatibility** with v1.0 implementations that use hash chains",
    "3. **Keeps hash chains usable**: v1.0 implementations that use hash chains can continue to do so (limits of compatibility statements: §10.5)")
rep("s6.0.2-d",
    "Implementations that benefit from real-time tamper detection (e.g., HFT systems) SHOULD continue to use PrevHash.",
    "Implementations that benefit from per-event chain checks (e.g., HFT systems) SHOULD continue to use PrevHash.")

# ---------------------------------------------------------------- §6.1
rep("s6.1.1-notice",
    "#### 6.1.2 Hash Chain Linking (OPTIONAL)",
    "> **Notice on exact numbers and JCS — [W-02 · UNDER REVIEW · Class P · VCP-CP-2026-003 §5]** Proposed wording, line breaks removed, from the text pinned for review (commit `161974a31a445b5e8f6049404d39b110a240d72a`, SHA-256 `08f2b3bff3b16a1ce6b3718be14ba1b6dea68352f095980884b13543e3c514e0`). Not adopted.\n>\n"
    "> " + N_NUM + "\n\n"
    "> **Known limits of this section (v1.2 known issues, 2026-11-08; no change proposed in v1.3).** The EventHash input is `JCS(Header) + JCS(Payload)`. The top-level `PolicyIdentification` object, including `ConformanceTier` and `VerificationDepth`, is outside that input; `Header.PolicyID` is inside it. `Security.MerkleRoot`, `MerkleIndex` and the anchor reference are attached after batch closure and are also outside it. A change to the hash input is Class X.\n\n"
    "#### 6.1.2 Hash Chain Linking (OPTIONAL)")
rep("s6.1.2-a",
    "Implementations MAY include PrevHash to create a hash chain for real-time tamper detection.",
    "Implementations MAY include PrevHash to create a hash chain for per-event, in-process detection of chain breaks.")
rep("s6.1.2-b",
    "    OPTIONAL: Use when real-time tamper detection is desired",
    "    OPTIONAL: Use when per-event chain checks are desired")
rep("s6.1.3-a",
    "#### 6.1.3 When to Use Hash Chains",
    "> **Known limit (v1.2 known issues, 2026-11-08; no change proposed in v1.3).** `PrevHash` is appended to the hash input as a hex string, and the all-zero value means \"no chain\". A chain start therefore cannot be distinguished from a non-chained event. Changing this is Class X.\n\n"
    "#### 6.1.3 When to Use Hash Chains")
rep("s6.1.3-b", "| HFT Systems | Yes | Real-time detection of event loss |",
    "| HFT Systems | Yes | Per-event detection of a broken chain |")

# ---------------------------------------------------------------- §6.2
old_621 = t[t.index("#### 6.2.1 Merkle Tree Construction (REQUIRED)"):t.index("---\n\n### 6.3 Layer 3: External Verifiability")]
NEW_62 = """#### 6.2.1 Merkle Tree Construction (REQUIRED)

All VCP implementations MUST construct Merkle Trees over event batches.

**MANDATORY**: Merkle tree construction MUST follow RFC 6962. Its distinct leaf and internal-node prefixes give the tree second-preimage resistance.

> **Notice on the examples published in v1.1 and v1.2 — [W-02 · UNDER REVIEW · Class P / S · VCP-CP-2026-003 §3]** Proposed wording, line breaks removed, from the text pinned for review (commit `161974a31a445b5e8f6049404d39b110a240d72a`). Not adopted.
>
> """ + N_MERKLE + """

> **[W-04 · CANDIDATE · Class P for the examples, Class M for the verification rule and its vectors · no proposal number]** The examples below replace the v1.1 and v1.2 examples, which duplicated the last node on an odd level and so did not implement the construction the text requires. Under §1.7 the requirement outranks the example. VCP-DR-2026-002 does not authorize this repair; it needs its own proposal, review and vectors. The former example code is kept in Appendix H for the verification of historical data only.

The leaf input for an event is the decoded digest bytes of its EventHash. The tree is the Merkle Tree Hash of RFC 6962 §2.1 over the ordered list of leaf inputs: leaf prefix `0x00`, internal-node prefix `0x01`, and a split at the largest power of two smaller than the number of leaves. An odd node is never duplicated. The list keeps the producer's order. An empty batch is not anchored (§7.1).

```python
import hashlib
from typing import List


def leaf_hash(leaf_input: bytes) -> bytes:
    \"\"\"RFC 6962 §2.1 leaf hash: SHA-256(0x00 || leaf_input)\"\"\"
    return hashlib.sha256(b"\\x00" + leaf_input).digest()


def node_hash(left: bytes, right: bytes) -> bytes:
    \"\"\"RFC 6962 §2.1 internal node hash: SHA-256(0x01 || left || right)\"\"\"
    return hashlib.sha256(b"\\x01" + left + right).digest()


def split_point(n: int) -> int:
    \"\"\"Largest power of two smaller than n, for n >= 2\"\"\"
    k = 1
    while k * 2 < n:
        k *= 2
    return k


def merkle_root(leaf_inputs: List[bytes]) -> bytes:
    \"\"\"RFC 6962 §2.1 Merkle Tree Hash over an ordered, nonempty list\"\"\"
    n = len(leaf_inputs)
    if n == 0:
        raise ValueError("an empty batch is not anchored")
    if n == 1:
        return leaf_hash(leaf_inputs[0])
    k = split_point(n)
    return node_hash(merkle_root(leaf_inputs[:k]), merkle_root(leaf_inputs[k:]))


def leaf_inputs_from_event_hashes(event_hashes: List[str]) -> List[bytes]:
    \"\"\"Decode each EventHash (hex digest) to its digest bytes, in batch order\"\"\"
    return [bytes.fromhex(h) for h in event_hashes]
```

> **Open points of W-04.** (1) The v1.2 example applies `bytes.fromhex` to the EventHash string. That fails for the algorithm-prefixed form (`sha256:` followed by 64 hex characters) described in the v1.2 schema. Reading the leaf input as the 32 decoded digest bytes is the candidate in VCP-CP-2026-004 §3.3 and is not adopted. (2) No tree-scheme identifier is assigned. The unadopted byte-contract candidate v0 uses the research label `rfc6962-sha256-digest-leaf-v0`. (3) No normative vectors exist yet. The examples in this section were run against the RFC 6962 vectors of that candidate (`proposals/integrity-2026-10-24/byte-contract-candidate-v0/data/merkle-vectors.jsonl`): all 68 tree sizes in the file (1 to 64, 65, 127, 128 and 129) and all 2,529 indexed paths agree. That is a first-party check against first-party vectors, not a release vector set and not an independent reproduction.

#### 6.2.2 Merkle Root (REQUIRED)

Every batch of VCP events MUST produce a Merkle Root that is externally anchored according to the tier requirements.

```python
def get_merkle_root(event_hashes: List[str]) -> str:
    \"\"\"
    Get the Merkle root as hex string

    REQUIRED for external anchoring
    \"\"\"
    return merkle_root(leaf_inputs_from_event_hashes(event_hashes)).hex()
```

#### 6.2.3 Audit Path Generation (REQUIRED)

Implementations MUST be able to generate audit paths for individual event verification.

An audit path is the list of sibling hashes of RFC 6962 §2.1.1, from the leaf towards the root. It carries no left or right flags. A verifier checks it with the leaf index and the tree size, following RFC 9162 §2.1.3.2. A generic tree-depth bound or caller-supplied left/right flags is not a substitute for the size-aware check.

```python
def audit_path(leaf_inputs: List[bytes], index: int) -> List[bytes]:
    \"\"\"RFC 6962 §2.1.1 audit path for the leaf at a zero-based index\"\"\"
    n = len(leaf_inputs)
    if not 0 <= index < n:
        raise ValueError("index out of range")
    if n == 1:
        return []
    k = split_point(n)
    if index < k:
        return audit_path(leaf_inputs[:k], index) + [merkle_root(leaf_inputs[k:])]
    return audit_path(leaf_inputs[k:], index - k) + [merkle_root(leaf_inputs[:k])]


def verify_inclusion(leaf_input: bytes, index: int, tree_size: int,
                     path: List[bytes], root: bytes) -> bool:
    \"\"\"RFC 9162 §2.1.3.2 inclusion check using the leaf index and tree size\"\"\"
    if tree_size <= 0 or not 0 <= index < tree_size:
        return False
    if len(root) != 32 or any(len(p) != 32 for p in path):
        return False
    fn, sn = index, tree_size - 1
    r = leaf_hash(leaf_input)
    for p in path:
        if sn == 0:
            return False                      # surplus node
        if fn & 1 or fn == sn:
            r = node_hash(p, r)
            if not fn & 1:
                while fn != 0 and not fn & 1:
                    fn >>= 1
                    sn >>= 1
        else:
            r = node_hash(r, p)
        fn >>= 1
        sn >>= 1
    return sn == 0 and r == root              # sn != 0 means a missing node
```

What an inclusion check establishes, and what it does not:

- It establishes that one leaf is at one index of a tree of the stated size with the stated root.
- It does not show that the verifier received every member of the batch. A full-batch check recomputes every EventHash, the ordered root and the count from the complete list.
- In v1.x the tree size is taken from `AnchorRecord.EventCount`, which the root signature does not cover (notice in §6.3.1). A size-aware check therefore establishes consistency with the claimed count. It does not authenticate the count.
- No record mechanism reveals an event that was never recorded.

"""
rep("s6.2", old_621, NEW_62)

# ---------------------------------------------------------------- §6.3
rep("s6.3.1-table",
    "| SignAlgo Enum | Use Case | Key Size | Performance | Quantum-Resistant |\n"
    "|---------------|----------|----------|-------------|-------------------|\n"
    "| **ED25519** | Default | 256-bit | Fastest | No |\n"
    "| **ECDSA_SECP256K1** | Bitcoin compatibility | 256-bit | Fast | No |\n"
    "| **RSA_2048** | Legacy systems | 2048-bit | Slow | No |\n"
    "| **DILITHIUM2** | Future (reserved) | 2420 bytes | Medium | Yes |\n"
    "| **FALCON512** | Future (reserved) | 897 bytes | Fast | Yes |\n\n"
    "> **NOTE on Quantum Resistance**: Post-quantum mechanisms are OPTIONAL and intended for experimental or high-assurance deployments. DILITHIUM2 and FALCON512 are reserved for future use pending wider ecosystem support.\n",
    "| SignAlgo Enum | Use Case | Key Size | Performance | Quantum-Resistant | Status (§1.5.1) |\n"
    "|---------------|----------|----------|-------------|-------------------|-----------------|\n"
    "| **ED25519** | Default | 256-bit | Fastest | No | DEFAULT |\n"
    "| **ECDSA_SECP256K1** | Bitcoin compatibility | 256-bit | Fast | No | SUPPORTED |\n"
    "| **RSA_2048** | Legacy systems | 2048-bit | Slow | No | DEPRECATED |\n"
    "| **DILITHIUM2** | Testing and hybrid deployments | 1,312-byte public key (2,420-byte signature) | Medium | Yes | EXPERIMENTAL |\n"
    "| **FALCON512** | Testing and hybrid deployments | 897-byte public key | Fast | Yes | EXPERIMENTAL |\n\n"
    "> **NOTE on Quantum Resistance**: Post-quantum mechanisms are OPTIONAL. DILITHIUM2 and FALCON512 are EXPERIMENTAL (§1.5.1): available for testing and for hybrid (classical + PQC) deployments, and not a certification requirement.\n\n"
    "> **[W-10 · CANDIDATE · Class P · VCP-CP-2026-007 A-5]** v1.2 showed both post-quantum values as \"Future (reserved)\", gave a signature size for `DILITHIUM2` and a public-key size for `FALCON512` in one \"Key Size\" column. The sizes above are those of ML-DSA-44 and Falcon-512. This table does not settle how the registry values map to final FIPS parameter sets or select an FN-DSA encoding. No algorithm is added or removed.\n\n"
    "> **Open (OI-4, OI-5):** \"All VCP events MUST be digitally signed\" stands, but v1.2 defines only the Merkle-root signature below. The bytes an event signature covers are defined only in v1.0 §6.2.2. The Ed25519 verification rule (cofactored or cofactorless; small-order and non-canonical keys) is not specified. No text is proposed here.\n")

rep("s6.3.1-notice",
    "#### 6.3.2 Timestamps (REQUIRED)",
    "> **Notice on AnchorRecord coverage — [W-02 · UNDER REVIEW · Class P / S · VCP-CP-2026-003 §4]** Proposed wording, line breaks removed, from the text pinned for review (commit `161974a31a445b5e8f6049404d39b110a240d72a`). Not adopted.\n>\n"
    "> " + N_ANCHOR + "\n\n"
    "#### 6.3.2 Timestamps (REQUIRED)")

rep("s6.3.2-ts",
    '  "TimestampISO": "2025-12-25T12:00:00.123456789Z",\n  "TimestampInt": 1735128000123456789',
    '  "TimestampISO": "2025-12-25T12:00:00.123456789Z",\n  "TimestampInt": 1766664000123456789')
rep("s6.3.2-note",
    "> **Precision vs. Accuracy**:",
    "> **[W-08 · CANDIDATE · Class P · VCP-CP-2026-007 A-2]** The v1.2 integer `1735128000123456789` denotes 2024-12-25T12:00:00.123456789Z, not the 2025 ISO value beside it. The integer above agrees with the ISO value. It is larger than 2^53 and is not exactly representable as an IEEE 754 binary64 number, which is the case the notice in §6.1.1 describes.\n\n"
    "> **Precision vs. Accuracy**:")

rep("s6.3.3-qldb",
    "| AWS QLDB + SOC 2 Type II | High | Immutable ledger with annual audit |\n", "")
rep("s6.3.3-cab",
    "For detailed attestation acceptance criteria, see: **VSO-CAB-REQ-001** (CAB Accreditation Requirements)",
    "For detailed attestation acceptance criteria, see: **VSO-CAB-REQ-001** (published under the title \"CAB Accreditation Requirements\"; VSO approval of a CAB is not accreditation in the ISO/IEC 17000 sense, see §9.2)\n\n"
    "> **[W-12, W-14 · CANDIDATE · Class P]** The v1.2 example \"AWS QLDB + SOC 2 Type II\" is removed: AWS QLDB reached end of support on 2025-07-31 (v1.2 known issues). A product name together with a SOC 2 report does not by itself document the cryptographic integrity mechanism that the criteria above require.\n>\n"
    "> **Open (OI-9):** An attested database is not among the anchor-target classes of VAP v1.2 INT-006. The tables above limit an RFC 3161 TSA to Platinum and Gold while the Silver options below include FreeTSA. RFC 3161 protocol support and legally qualified time-stamp status are distinct. No target is accepted or rejected by this note.")

rep("s6.3.3-record-note",
    "##### Silver Tier Anchoring Options",
    "> The AnchorRecord above is annotated pseudo-JSON; no machine-readable schema is published (OI-10). Its `Signature` covers the Merkle root only. `EventCount`, `FirstEventID`, `LastEventID`, `PolicyID` and `Timestamp` are not covered by it (notice in §6.3.1).\n\n"
    "##### Silver Tier Anchoring Options")

rep("s6.4-add",
    "---\n\n## 7. Implementation Guidelines",
    "### 6.5 Optional Detached Witness for Retained Evidence (proposed for v1.3)\n\n"
    "> **[W-03 · UNDER REVIEW · Class M · VCP-CP-2026-008]** Public review opened on 2026-12-13 at 06:41 UTC and closes no earlier than 2027-01-12 06:41 UTC. No decision exists. Until an accepted decision record is merged, nothing in this section or in Appendix G is a requirement or an option of VCP.\n\n"
    "The proposal lets an evidence holder issue a new, separately verifiable statement about a preserved batch. The statement is carried in an envelope kept outside the original event, AnchorRecord and receipt, and it leaves every historical verification result as it was. A reader that does not implement the proposal is unaffected, and the absence of an envelope leaves the evaluation of the source unchanged.\n\n"
    "The proposal states its own limit: the witness asserts what its signer committed at the time of the new statement. It cannot confer an earlier signature, an external timestamp, a completeness property or a missing authorization on the source.\n\n"
    "The proposed text is reproduced in Appendix G from the pinned proposal. The pinned file prevails over the reproduction.\n\n"
    "Open before any release (proposal §5 and the first-party review comment of 2026-12-13 on issue #54): no annex number, closed schema or native test vectors exist; the relation to evidence renewal and the reference to an earlier witness; the fixed use of SHA-256, which means the profile is not a hash-renewal mechanism; the Ed25519 acceptance rule (OI-4); and the vocabulary for results.\n\n"
    "---\n\n## 7. Implementation Guidelines")

# §7.1 example follows the new helper
rep("s7-ph", "*[Section 7 largely unchanged from v1.0, with updates for three-layer architecture]*",
    "*[Section 7 largely unchanged from v1.0, with updates for three-layer architecture; see §1.9]*")
rep("s7.1-merkle",
    "        merkle_tree = build_merkle_tree(event_hashes)\n        merkle_root = get_merkle_root(merkle_tree)\n",
    "        merkle_root = get_merkle_root(event_hashes)\n")
rep("s7.1-note",
    "---\n\n## 8. Regulatory Compliance",
    "> **Notes on this example.** It calls `sign_event`, which this specification does not define (OI-5). It attaches `MerkleRoot`, `MerkleIndex` and `AnchorReference` after the batch is closed; these members are outside the EventHash input (§6.1.1). The Merkle call follows §6.2 of this draft (W-04, candidate).\n\n"
    "---\n\n## 8. Regulatory Compliance")

# ---------------------------------------------------------------- §8
rep("s8-ph", "*[Core requirements unchanged from v1.0]*", "*[Core requirements unchanged from v1.0; see §1.9. Informative; see §1.8]*")
rep("s8.1.1-a", "| MiFID II RTS 25 (gateway-level) |", "| EU business-clock rules¹ (gateway-level) |")
rep("s8.1.1-b", "| MiFID II RTS 25 (general), CAT Rule 613 |", "| EU business-clock rules¹ (general), CAT Rule 613 |")
rep("s8.1.2-title", "#### 8.1.2 Example: MiFID II RTS 25 Compliance Assessment",
    "¹ Articles 11–16 of Delegated Regulation (EU) 2025/1155 apply from 2 March 2026, when MiFID II RTS 25 (Delegated Regulation (EU) 2017/574) was repealed. v1.2 cited RTS 25 in this table.\n\n"
    "> **[W-13 · CANDIDATE · Class P]** Citation updated as recorded in the v1.2 known issues (2026-11-20). The interpretations in the table are informative and are not a finding of compliance (§1.8).\n\n"
    "#### 8.1.2 Example: Clock-Accuracy Illustration (written against the former RTS 25)")
rep("s8.1.2-note",
    "#### 8.1.3 Accuracy Degradation Handling",
    "> This example was written against MiFID II RTS 25, which has been repealed. It has not been re-checked against Articles 11–16 of Delegated Regulation (EU) 2025/1155 and is not a current compliance assessment.\n\n"
    "#### 8.1.3 Accuracy Degradation Handling")
rep("s8.1.3-snc",
    "4. Document the degradation period for regulatory inquiry\n",
    "4. Document the degradation period for regulatory inquiry\n\n"
    "> **Open (OI-1):** `SNC` is in the inherited v1.0 registry but not in the v1.2 schema `EventType` enum, so an `SNC` event fails validation against that schema.\n")

# ---------------------------------------------------------------- §9
rep("s9.1.2-note",
    "#### 9.1.3 Non-Critical Tests (NEW in v1.1)",
    "> **Open (OI-8):** The table above has columns for v1.0 and v1.1 only. No test identifiers or acceptance criteria are published for the strengthened RECOVERY constraints and the anchor-continuity obligations of v1.2 (Annex §1, §7), and this draft adds none for v1.3. Schema fixtures and an SDK verifier are not a substitute for a certification matrix.\n\n"
    "#### 9.1.3 Non-Critical Tests (NEW in v1.1)")
rep("s9.1.3-rts",
    "implementations targeting regulatory use cases (MiFID II RTS 25, SEC CAT Rule 613) SHOULD enable hash chain linking.",
    "implementations targeting regulatory use cases (the EU business-clock rules in Articles 11–16 of Delegated Regulation (EU) 2025/1155, formerly MiFID II RTS 25; SEC CAT Rule 613) SHOULD enable hash chain linking.")

old_92 = t[t.index("### 9.2 Certification Governance"):t.index("---\n\n## 10. Migration")]
NEW_92 = """### 9.2 Certification Governance

> **[W-12 · CANDIDATE · Class P]** v1.2 described CABs as \"VSO-accredited\". VSO approval of a CAB is not accreditation in the ISO/IEC 17000 sense (v1.2 known issues, 2026-10-25). The roles are unchanged.

Under the VC-Certified scheme, certification is issued by Conformity Assessment Bodies (CABs) registered by VSO, not by VSO directly. VSO functions as the **Scheme Owner**, responsible for specification development, the test criteria and the registration of CABs. The scheme requires CABs that are independent of the scheme owner.

```
VSO (Scheme Owner)
  │
  │  Registration
  ▼
Registered CABs
  │
  │  Certification
  ▼
VCP Adopters
```

| Entity | Role | Responsibilities |
|--------|------|------------------|
| **VSO** | Scheme Owner | Specification development, CAB registration, test criteria |
| **Registered CAB** | Certification Body | Certification issuance, conformance assessment |

**Current state (disclosure).** The only registered CAB, VeritasChain Co., Ltd., operates VSO and is not independent of it. No independent CAB is registered (VAP v1.2 §8.3, §10.1; ERRATA E-2026-10-21).

For detailed governance structure, see: **VSO-GOV-SCHEME-001** (VC-Certified Scheme Governance Structure)

"""
rep("s9.2", old_92, NEW_92)

# ---------------------------------------------------------------- §10
rep("s10.1",
    "VCP v1.1 is fully backward compatible with v1.0:\n",
    "The following table is the v1.0 to v1.1 statement as published. It needs separate assessment against the divergences listed in §10.5 (W-07).\n\n"
    "VCP v1.1 is described as backward compatible with v1.0:\n")
rep("s10.3",
    "Implementations have the following grace period to comply with v1.1:\n",
    "> **[W-09 · CANDIDATE · Class P · VCP-CP-2026-007 A-4]** The dates below have passed. The table is kept as a historical record of the v1.1 transition. It is not a current certification decision, and this draft sets no replacement deadline.\n\n"
    "Implementations had the following grace period to comply with v1.1:\n")
rep("s10.4",
    "v1.2 introduces **no breaking changes**. Existing v1.1 implementations interoperate with v1.2 verifiers without modification, and all v1.1 events remain valid v1.2 events. To obtain **VC-Certified v1.2**, implementations must additionally:",
    "> **[W-07 · CANDIDATE · Class P · VCP-CP-2026-007 A-3]** v1.2 stated here that it \"introduces no breaking changes\" and that \"all v1.1 events remain valid v1.2 events\". Those sentences are withdrawn. The v1.2 schema does not accept every earlier event type or header layout, and the migration from the untagged pre-GA ERASURE encoding is explicitly breaking (Annex §3.4.3). The certification steps below are unchanged.\n\n"
    "To obtain **VC-Certified v1.2**, implementations must additionally:")
rep("s10.4b", "No data migration is required.\n",
    "Original signed records are preserved and evaluated in their original version and policy context. They are not rewritten to satisfy a later schema.\n")

old_105 = t[t.index("### 10.5 Version Compatibility Matrix"):t.index("---\n\n## 11. Appendices")]
NEW_105 = """### 10.5 Version Compatibility Matrix

> **[W-07 · CANDIDATE · Class P · VCP-CP-2026-007 A-3]** The v1.2 tables said \"Full\" for every earlier producer against a v1.2 consumer and for every earlier proof against a v1.2 verifier. The tables below replace them. They separate four questions that v1.2 merged: verification of historical records, production of new records, schema validity, and certification. Annex §4.3 and §4.4 carry the same broad statements; under §1.7 the annex outranks this text, so those annex statements need their own erratum.

#### Verification of historical records

| Record | Verifier | Statement |
|--------|----------|-----------|
| v1.0 or v1.1 event | v1.2 or v1.3 | Verified in its original version and policy context, selected from trusted configuration. Not every such event passes the v1.2 schema (Header fields; the six event types in OI-1) |
| v1.1 or v1.2 batch built with the former example tree | v1.3 | Verified only under the legacy construction in Appendix H. Its root differs from the RFC 6962 root unless the batch size is a power of two |
| v1.2 event | v1.0 or v1.1 | ERASURE and the five system events are unknown to earlier verifiers |
| Untagged pre-GA v1.2 ERASURE | v1.2 GA or v1.3 | Not accepted in the GA encoding; see Annex §3.4.3 |

#### Production of new records

| Producer | Statement |
|----------|-----------|
| v1.2 producer that follows the normative text | No change to hashed or signed bytes in this draft |
| v1.2 producer that copied the former Merkle examples | Diverges from §6.2.1 (\"MUST follow RFC 6962\"). New batches follow §6.2; earlier batches are preserved |

#### Schema validity and certification

- Schema validity is necessary for conformance only where the text requires it, and it is never sufficient (§1.7).
- No v1.3 schema is published with this draft (OI-11).
- Certification under an earlier version does not establish v1.2 or v1.3 schema compatibility or certification. No v1.3 certification requirement is defined by this draft (OI-8).

> See **Annex §4** for the algorithm deprecation timeline (Ed25519 DEFAULT; RSA_2048 DEPRECATED, planned removal in v2.0; DILITHIUM2 / FALCON512 EXPERIMENTAL).

### 10.6 Migration from v1.2 to v1.3 (Working Draft)

> **[W-07 · CANDIDATE]** This section describes the draft as it stands and will be rewritten against the changes that are actually adopted.

- **Hashed and signed bytes.** No change in this draft alters the EventHash input, the Merkle leaf input, the root-signature input, a wire type or a required field. A change that does so is Class X and is not eligible for v1.3.
- **Merkle trees.** A producer that built trees with the v1.1 or v1.2 example code produced roots that differ from RFC 6962 roots whenever the batch size is not a power of two. Those roots, proofs and signatures are preserved and are never regenerated. A deployment that changes construction needs a recorded cutover point that a verifier can select from trusted configuration. This draft does not define that record (open point of W-04).
- **Precedence.** Where an implementation followed an example that conflicts with a normative statement, the statement applies (§1.7).
- **Detached witness.** If VCP-CP-2026-008 is accepted, the witness is optional and additive. No existing producer or verifier needs to change.
- **Data.** No data migration is defined. Historical signed data MUST NOT be rewritten.

"""
rep("s10.5", old_105, NEW_105)

# ---------------------------------------------------------------- §11
rep("s11-ph", "*[Appendices largely unchanged from v1.0]*", "*[Appendices A to C unchanged from v1.0; see §1.9]*")
boxline("appD-a", "→ Proves batch completeness", "→ Commits to the ordered events of a batch")
boxline("appD-b", "→ Individual event completeness", "→ Integrity of each individual event")
rep("appE-open",
    "These recommendations are informational and do not constitute v1.1 requirements.",
    "These recommendations are informational and do not constitute requirements of this version.\n\n"
    "> **[W-10 · CANDIDATE · Class P · VCP-CP-2026-007 A-5]** The v1.2 text said \"v1.1 requirements\" here and listed `DILITHIUM3` in E.2. `DILITHIUM3` is not a registered SignAlgo value (§1.5.1), so that row is removed; no replacement value is assigned. The optional fields in this appendix do not define signature coverage, removal of a signature set, selection of a trusted algorithm policy or renewal of existing evidence (v1.2 known issues, 2026-12-05).")
rep("appE-d3", "| **High Assurance** | ED25519 | DILITHIUM3 | NIST Level 3 |\n", "")

APP_GH = """---

### Appendix G: Optional Detached Witness — Proposed Text (VCP-CP-2026-008, under review)

> **[W-03 · UNDER REVIEW · Class M]** Sections G.1 to G.4 reproduce sections 1 to 4 of the proposal as pinned for public review: commit `a47ab58df57993f8567a130ceabd9b257ee91d28`, file `proposals/integrity-split-2026-12-13/VCP-CP-2026-008.md`, SHA-256 `5c08e5955d3dcea40ee6b61055a53e1bb22cef843daef48d2a24fb22cdfd02cb`. Only the four headings are renumbered; every other line is unchanged. The pinned file prevails. The text is not adopted. A substantive change to it would restart the review period.

""" + APPENDIX_G_BODY + """

---

### Appendix H: Legacy Tree Construction of the v1.1 and v1.2 Examples (for historical verification only)

> **[W-04 · CANDIDATE]** This appendix keeps the former example code so that data produced with it can still be checked. It is not a construction for new batches.

The code below is the example published in v1.1 and v1.2 §6.2.1 and §6.2.3, unchanged. On an odd level it concatenates the last node with itself.

""" + LEGACY_BUILD + """

""" + LEGACY_PATH + """

Recorded observations about this construction (VCP-CP-2026-003 §3, from the saved probe at vap-spec commit `9fa5fbc68075079b4599e16940e9078db976cd59`; synthetic data, not a test of any deployed producer):

- Its root differs from the RFC 6962 root at 11 of the tested sizes from 1 to 16: 3, 5, 6, 7 and 9 to 15.
- It gives the same root for `[e0,e1,e2]` and `[e0,e1,e2,e2]`. This is a structural ambiguity in the construction, not a collision in SHA-256. A root alone therefore does not fix the number of events.
- 19 of 136 paths produced by the path generator do not fold to the builder's own root.

Rules for a verifier that handles such data:

1. Select the construction from trusted configuration for the stream and period concerned. Do not select it by trying alternatives until one succeeds.
2. Decide membership in a legacy batch by recomputing its root from the complete ordered list of EventHashes with the code above. A legacy path can fail to fold to the root for a genuine member (19 of 136 in the recorded probe), so a failed fold alone is not evidence that an event is absent.
3. Report that the legacy construction was used and that the count is not fixed by the root. Do not report conformance to §6.2 on the basis of a legacy root.
4. Preserve the original roots, proofs, signatures and reports. Do not regenerate them under §6.2.

The first-party vcp-sdk reports a recognized legacy tree as `INDETERMINATE` with the reason `LEGACY_MERKLE_CONSTRUCTION`. That is an implementation interpretation and is not adopted here. No result vocabulary is defined by this draft.

---

## 12. References"""
rep("appGH", "---\n\n## 12. References", APP_GH)

# ---------------------------------------------------------------- §12
rep("ref-std",
    "- **draft-ietf-scitt-architecture**: SCITT — Supply Chain Integrity, Transparency and Trust (IETF, Work in Progress)\n"
    "- **draft-ietf-cose-merkle-tree-proofs**: COSE Receipts (IETF, Work in Progress)\n"
    "- **draft-kamimura-scitt-vcp**: SCITT Profile for Financial Trading Audit Trails — VCP (IETF Internet-Draft; individual submission, no formal IETF standing)\n",
    "- **RFC 2119** and **RFC 8174** (BCP 14): requirement key words, used by §1.7\n"
    "- **RFC 9943**: An Architecture for Trustworthy and Transparent Digital Supply Chains (SCITT; June 2026; formerly draft-ietf-scitt-architecture)\n"
    "- **RFC 9942**: CBOR Object Signing and Encryption (COSE) Receipts (June 2026; formerly draft-ietf-cose-merkle-tree-proofs)\n"
    "- **draft-kamimura-scitt-vcp**: A SCITT Profile for Verifiable Audit Trails in Algorithmic Trading: The VeritasChain Protocol (VCP) (revision -07, 2026-11-24; individual Internet-Draft, not adopted by a working group, no IETF standing)\n")
rep("ref-reg",
    "- **RTS 6 / RTS 24 / RTS 25**: Regulatory Technical Standards (algorithmic trading organisational requirements; order record-keeping; business-clock synchronisation)\n",
    "- **RTS 6 / RTS 24**: Regulatory Technical Standards (algorithmic trading organisational requirements; order record-keeping)\n"
    "- **Delegated Regulation (EU) 2025/1155**, Articles 11–16: synchronisation of business clocks, applying from 2 March 2026; it repealed MiFID II RTS 25 (Delegated Regulation (EU) 2017/574) — https://eur-lex.europa.eu/eli/reg_del/2025/1155/oj\n")
rep("ref-crypto",
    "- **FIPS 204**: Module-Lattice-Based Digital Signature Standard (Dilithium)\n"
    "- **NIST SP 800-208**: Post-Quantum Cryptography\n",
    "- **FIPS 204**: Module-Lattice-Based Digital Signature Standard (ML-DSA)\n"
    "- **NIST SP 800-208**: Recommendation for Stateful Hash-Based Signature Schemes (LMS/HSS and XMSS/XMSS-MT; distinct from the stateless SLH-DSA of FIPS 205)\n")
rep("ref-annex",
    "### VSO Normative Annexes\n- **VSO-SPEC-CHANGE-001**: VCP v1.2 Change Proposal — complete normative specification of all v1.2 changes ([VSO-SPEC-CHANGE-001.md](VSO-SPEC-CHANGE-001.md))\n",
    "### VSO Normative Annexes\n- **VSO-SPEC-CHANGE-001**: VCP v1.2 Change Proposal — complete normative specification of all v1.2 changes (`spec/v1.2/VSO-SPEC-CHANGE-001.md`)\n"
    "- A v1.3 annex for adopted Class M changes: number not assigned\n\n"
    "### VSO Procedure and Decision Records\n"
    "- **VCP-PROC-001**: VCP Change Control — Interim Procedure (`CHANGE-CONTROL.md`)\n"
    "- **VCP-DR-2026-001**: decision record for VCP-CP-2026-001 (the procedure)\n"
    "- **VCP-DR-2026-002**: decision record for VCP-CP-2026-002 (normative precedence)\n"
    "- `decisions/REGISTER.md`: register of change proposals VCP-CP-2026-001 to VCP-CP-2026-009\n\n"
    "> **[W-13 · CANDIDATE · Class E / P]** Reference entries updated as recorded in the v1.2 known issues. `FALCON512` is still described in §1.5.1 as \"FN-DSA (FIPS 206, draft)\"; whether FIPS 206 has been published in final form was not confirmed for this draft.\n")

# the draft is filed under proposals/<dir>/, so the one same-directory link of v1.2 is repointed
rep("annex-link", "](VSO-SPEC-CHANGE-001.md)", "](../../spec/v1.2/VSO-SPEC-CHANGE-001.md)")

rep("footer", "*End of VeritasChain Protocol (VCP) Specification v1.2*",
    "*End of VeritasChain Protocol (VCP) Specification v1.3 — Working Draft 1 (unadopted)*")

out = OUT / "VCP-Specification-v1_3_en_WD1.md"
out.write_text(t, encoding="utf-8")
print("applied", len(applied), "edits")
print("bytes", len(t.encode()), "sha256", hashlib.sha256(t.encode()).hexdigest())
