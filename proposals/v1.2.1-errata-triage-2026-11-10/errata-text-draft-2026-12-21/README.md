# VCP-CP-2026-007 — draft errata text for v1.2.1 (integrity items only)

**Status:** Draft, unadopted. Prepared on 21 December 2026 (JST). Not submitted for review; no public review is
open on this text. Merging this directory adopts nothing, opens no review and releases nothing.
**Relation to the triage:** [§4 of the CP-2026-007 triage](../README.md#4-next-decision-record) names "an exact
errata text" for eligible Class P items as its next step. This is a draft of that text for the integrity items.
**Baseline:** [`spec/v1.2/VCP-Specification-v1_2_en.md`](../../../spec/v1.2/VCP-Specification-v1_2_en.md), SHA-256
`fed1ef2d06bc39f06b4d642dd1b6859cb06dde427b2727a4e284aba67ce45030`, at commit
[`5b4a307`](https://github.com/veritaschain/vcp-spec/tree/5b4a307cd67bf84897028ffb1f5bdb5d51d4b314).
**Proposed class:** P, with S handling for the Merkle item. **Target release:** v1.2.1.
**Preparation:** first-party; drafted with AI assistance (Claude, Anthropic) on the Editor's instruction. No
independent review has been recorded. VCP has zero external implementations (v1.2 README).
**License:** text CC BY 4.0 International; the two scripts additionally under [Apache-2.0](../../../LICENSE-CODE).

## Dependence on the open review of VCP-CP-2026-003

The three notices that this text places in the specification are under public review in
[VCP-CP-2026-003](https://github.com/veritaschain/vcp-spec/issues/51) until no earlier than 2026-12-27 06:11 UTC.
No decision on them exists. This draft does not anticipate that decision:

- the notes that quote the notices say that the identifier is provisional and the notice is not issued;
- if a notice is revised or not accepted, its note changes or is removed;
- the correction of the example code (items 2 to 4 below) does not rest on the notices. It rests on the
  requirement in §6.2.1 and on [VCP-DR-2026-002](../../../decisions/VCP-DR-2026-002.md).

## 1. What v1.2.1 would contain

A PATCH release limited to the integrity errata. Four things change in the English specification text:

| # | Change | Sections | Basis |
|---|---|---|---|
| 1 | The three notices of VCP-CP-2026-003, as notes at the places they concern | §6.1.1, §6.2.1, §6.3.1 | Only if and as that proposal's decision record issues them |
| 2 | The example code of §6.2.1 and §6.2.3 replaced by code that implements the construction of RFC 6962 §2.1 and the audit path of RFC 6962 §2.1.1 | §6.2.1, §6.2.3 | §6.2.1 already says "MUST follow RFC 6962"; VCP-DR-2026-002 puts a requirement above an example |
| 3 | One informative example that checks an audit path with the leaf index and the tree size (procedure of RFC 9162 §2.1.3.2) | §6.2.3 | Informative; adds no requirement |
| 4 | The replaced example code kept, unchanged, in a new informative Appendix G | Appendix G | So that data produced with the earlier examples can still be recomputed |

A revision-history row records the change. No sentence that carries a requirement is added, removed or changed.

## 2. What it would not contain

- **No new requirement and no verification rule.** A rule that verifiers use a size-aware check, a tree-scheme
  identifier, and rules for handling data built with the earlier examples are Class M and need vectors
  ([VCP-PROC-001 §4](../../../CHANGE-CONTROL.md#4-change-classes)). They are not in this text.
- **No change to the leaf input.** The corrected example keeps the earlier example's input convention
  (`bytes.fromhex` over the event-hash string). Whether the leaf input is the decoded digest of an
  algorithm-prefixed EventHash is an open question of VCP-CP-2026-004 §3.3 and is not decided here.
- **No repair for AnchorRecord coverage or number handling.** Those change a signature input or a wire type
  (Class X; VCP-CP-2026-009 is under review until no earlier than 2027-02-11 06:41 UTC). v1.2.1 would carry the
  notices only.
- **Not the other eligible errata of the triage** (A-2 example timestamps, A-3 compatibility statements, A-4
  elapsed dates, A-5 post-quantum table, B-5 anchor terminology). Candidate text for A-2 to A-5 exists in the
  [working draft of 21 December](../../v1.3-working-draft-2026-12-21/README.md) (W-07 to W-10); B-5 has no text
  yet. They are left out to keep this release small and are not rejected. The Editor can add them before review
  opens; adding them afterwards restarts the review.

## 3. Why this is proposed as Class P

VCP-PROC-001 §4 defines Class P as a fix that leaves unchanged both the bytes a conforming producer hashes or
signs and the set of documents the schema accepts, and names "correcting an example to match existing normative
text" as an instance.

- The requirement ("Merkle tree construction MUST follow RFC 6962") is unchanged. A producer that conforms to
  it already builds the tree this example builds.
- The schema is not touched.
- A producer that copied the earlier example builds different roots for batches of 3, 5, 6, 7 and 9 to 15
  events (of the sizes 1 to 16 tested). Such a producer did not follow the requirement. Its existing roots and
  proofs are not regenerated; Appendix G keeps the code needed to recompute them.

Points a reviewer may contest:

1. **The path-checking example is new material.** It is informative and states that it adds no requirement. If
   review finds that it amounts to a newly specified verification rule (Class M), it is removed from v1.2.1.
2. **The example path changes shape.** The earlier example returned each element with a left/right marker. The
   corrected one returns a list of hex strings, as RFC 6962 §2.1.1 defines the path. The annex (§1.4,
   `ChainValidation.MerkleProof`) and v1.0 already carry a proof as an array of strings. No schema defines the
   marker form.
3. **S handling.** The Merkle item is handled as S because a check based on the earlier examples does not fix the
   number of events. The findings are public, so review would be public. The seven-day option of §6.3 is not
   proposed; the full 14 days would apply.
4. **No rule for earlier data.** Appendix G keeps the earlier code but defines no legacy verification path and no
   rule for choosing between constructions. A verifier that meets a root built with the earlier example gets no
   normative guidance from v1.2.1.

## 4. Exact text

The candidate text is produced by `build_v121.py` from the baseline by five exact-match edits.

| File | SHA-256 | Purpose |
|---|---|---|
| `VCP-Specification-v1_2_1_en_candidate.md` | `99ece4e61bd19e0a981bb68095ba9f65920c287b402d986b5cc84013d556eb40` | Candidate text (86,512 bytes, 1,835 lines) |
| `v1.2-to-v1.2.1-candidate.diff` | `8b52a1c696da20414fee6fb8292072173b69d0b420a966a4cd2db7bb77192a43` | Unified diff from the baseline |
| `build_v121.py` | `a79f371cc4c76d12de83caabf372b244df451d9ca838d4834be839dfa6994eba` | Builds the candidate; an edit that does not match fails the build |
| `check_v121.py` | `0cad763e38afe3a47d1a6d96d02b91cd23be4064c8ac0485fd38b342232dbc47` | Checks the candidate |
| `check-report-v121.txt` | `f32f8cf4bb21340719647cc21bf48a31f51196ef72698862ee21eddc6299a247` | Output of `check_v121.py`: 23 checks passed, 0 failed |

The candidate is the text as it would stand in `spec/v1.2/`. Its relative links are those of that directory and
do not resolve from here.

Edits, in document order:

1. **Revision history:** one row for 1.2.1, marked as candidate text.
2. **§6.1.1:** note with the notice on exact numbers and JCS (provisional identifier VCP-ERR-1.2-003).
3. **§6.2.1 to §6.2.3:** note with the notice on the Merkle examples (provisional identifier VCP-ERR-1.2-001) and
   a statement of the correction; the builder example replaced (the `merkle_hash` helper is kept as published; a
   recursive `merkle_tree_hash` splits at the largest power of two smaller than the number of leaves and
   duplicates no node); the path generator replaced; the path-checking example added.
4. **§6.3.1:** note with the notice on AnchorRecord coverage (provisional identifier VCP-ERR-1.2-002).
5. **Appendix G (new, informative):** the earlier example code of §6.2.1 and §6.2.3, byte for byte, with the
   sentence of VCP-DR-2026-002 on historical signed bytes.

## 5. Checks made on the candidate

All first-party; `check_v121.py` was written by the same process that wrote the text.

- Lines of the baseline that are replaced or removed lie only in §6.2.1 to §6.2.3. Elsewhere there are insertions
  only, at the four places listed above.
- No sentence outside code that contains a requirement word is removed, and none is added.
- The three notices are the wording pinned for the review of VCP-CP-2026-003 (commit `161974a`), with line breaks
  removed.
- The corrected examples were executed. Their roots equal the RFC 6962 research vectors already in this
  repository (`proposals/integrity-2026-10-24/byte-contract-candidate-v0/data/`) for 68 tree sizes, and their
  2,529 audit paths equal the vectors and pass the path check. They agree with a separately written reference for
  sizes 1 to 200 and with two known answers (a single empty leaf; the 8-leaf Certificate Transparency reference
  tree).
- The path check rejects a surplus node, a missing node, another leaf and an out-of-range index (sizes 1 to 64).
  For 8 events presented as 6 it passes indices 0 to 3 and rejects 4 and 5, as recorded in VCP-CP-2026-003 §4.
- Appendix G equals the earlier code byte for byte, and running it reproduces the recorded observations
  (different roots at 11 sizes; one root for `[e0,e1,e2]` and `[e0,e1,e2,e2]`; 19 of 136 paths not folding).

The research vectors are unadopted. Class P requires no normative vectors, and none is claimed.

To reproduce (Python 3, standard library only; the clone needs full history):

```sh
git clone https://github.com/veritaschain/vcp-spec
git -C vcp-spec checkout 5b4a307cd67bf84897028ffb1f5bdb5d51d4b314 -- spec/v1.2/VCP-Specification-v1_2_en.md
D=vcp-spec/proposals/v1.2.1-errata-triage-2026-11-10/errata-text-draft-2026-12-21
python3 $D/build_v121.py vcp-spec out
cmp out/VCP-Specification-v1_2_1_en_candidate.md $D/VCP-Specification-v1_2_1_en_candidate.md
python3 $D/check_v121.py vcp-spec $D/VCP-Specification-v1_2_1_en_candidate.md | diff - $D/check-report-v121.txt
```

## 6. What a release would still need (VCP-PROC-001 §6.5, Class P)

- Accepted decision records: one for the notices of VCP-CP-2026-003 and a further one for this text.
- The provisional brackets removed from the notes; the version line, date and closing line of the specification
  set to 1.2.1; the Documents table and digests in `spec/v1.2/README.md` updated; known issues updated.
- The same code changes in the Japanese and Chinese translations (convenience copies), and repository-root
  mirrors byte-identical to the `spec/` copies.
- CI passing on the exact commit to be tagged, SHA-256 values in the release notes, and a new tag `v1.2.1`. The
  `v1.2.0` tag is not moved.
- The Python quickstart verifier, which the Merkle notice also names, is outside the normative artifacts. Whether
  it is corrected in the same release is a separate choice.

## 7. Decisions for the Editor before this is submitted

1. Scope: this narrow text, or this text plus the other eligible errata (A-2 to A-5, B-5).
2. Vehicle: a revision of VCP-CP-2026-007, or a new proposal number.
3. Timing: open the 14-day review once the decision on VCP-CP-2026-003 is recorded, or earlier.
