# VCP v1.3 — Working Draft 1 (unadopted)

**Status:** Working draft. Not adopted, not a release and not a release candidate. No `v1.3.0` tag exists.
VCP v1.2 (tag `v1.2.0`) remains the current released specification.
**Date:** 21 December 2026 (JST). **Proposal number:** none; this directory is not a change proposal.
**Decision record:** none.
**Baseline:** [`spec/v1.2/VCP-Specification-v1_2_en.md`](../../spec/v1.2/VCP-Specification-v1_2_en.md),
SHA-256 `fed1ef2d06bc39f06b4d642dd1b6859cb06dde427b2727a4e284aba67ce45030`, at commit
[`1c6e22b`](https://github.com/veritaschain/vcp-spec/tree/1c6e22b544e5954fe95506883ea2061fb52b9e86).
**Preparation:** first-party. Drafted with AI assistance (Claude, Anthropic) on the Editor's instruction.
No independent review has been recorded.
**License:** text CC BY 4.0 International; the two scripts additionally under [Apache-2.0](../../LICENSE-CODE).

## What this is

[`VCP-Specification-v1_3_en_WD1.md`](VCP-Specification-v1_3_en_WD1.md) is one working text that shows
what a next MINOR release could contain, as the records stood on 21 December 2026. It is a reading aid
for the Editor and for reviewers.

It changes nothing under [VCP-PROC-001](../../CHANGE-CONTROL.md):

- it opens no public review and extends none;
- it assigns no `VCP-CP`, `VCP-DR`, `VCP-ERR` or `VSO-SPEC-CHANGE` identifier;
- it changes the status of no proposal in [`decisions/REGISTER.md`](../../decisions/REGISTER.md);
- it changes no file under `spec/`, no schema, no repository-root mirror and no tag.

Under VCP-PROC-001 a change is adopted only when its accepted decision record is merged into
`decisions/`. Inclusion in this draft is not adoption. The number 1.3 is used because the next MINOR
release after 1.2 would be 1.3; a version number is assigned only when a release is made.

## What the draft contains

The draft marks every change with one of three statuses. The labels W-01 to W-14 and OI-1 to OI-12 are
local to the draft and are not VSO identifiers.

| Status in the draft | Items | Source |
|---|---|---|
| **ADOPTED** | W-01, the precedence clause in §1.7, copied byte for byte | VCP-CP-2026-002, [VCP-DR-2026-002](../../decisions/VCP-DR-2026-002.md) |
| **UNDER REVIEW**, shown as proposed | W-02 integrity notices; W-03 optional detached witness (§6.5, Appendix G) | VCP-CP-2026-003 ([#51](https://github.com/veritaschain/vcp-spec/issues/51)); VCP-CP-2026-008 ([#54](https://github.com/veritaschain/vcp-spec/issues/54)) |
| **CANDIDATE** | W-04 to W-14: corrected Merkle examples with a size- and index-aware inclusion check and the earlier construction kept for historical verification; the VAP v1.2 §1.6 non-guarantee statement; inherited v1.0 text pinned by digest; errata and editorial corrections drawn from the v1.2 known issues | v1.2 known issues; VCP-CP-2026-007 (draft, no review opened); several have no proposal number |

Twelve open items (OI-1 to OI-12) are listed with no proposed text. The draft also lists what a MINOR
release cannot hold (Class X), including VCP-CP-2026-009, decimal-string wire types, any change to the
EventHash input, and a signed AnchorRecord statement as a requirement.

On 21 December 2026 (JST) issues #51, #54 and #55 were open with the labels `public-review` and
`decision-pending`. #51 carried the opening notice only. #54 and #55 each carried the opening notice and
one first-party comment of 13 December 2026. No comment from outside VeritasChain Co., Ltd. was present.

## Limits

- **English only.** No Japanese or Chinese text, no v1.3 README, no v1.3 JSON Schema, no annex and no
  normative test vectors are produced.
- **None of the release gates of VCP-PROC-001 §6.5 is met** for the changes other than W-01: decision
  records, test vectors reproduced by at least two implementations, CI on the commit to be tagged,
  byte-identical root mirrors and digests in release notes.
- **Delta style.** Like v1.2, the draft inherits text from v1.0 and is not self-contained (OI-12).
- **The checks are first-party.** [`check.py`](check.py) was written by the same process that wrote the
  draft. Its Merkle checks compare the new example code with the RFC 6962 research vectors already in
  this repository (`proposals/integrity-2026-10-24/byte-contract-candidate-v0/data/`), which are unadopted.
  This is not a second implementation in the sense of §6.5.
- **Historical summaries are reproduced.** The "Summary of Changes from v1.1" section is the v1.2 text.
  Its phrase "included in this directory" refers to `spec/v1.2/`; the link was repointed so that it
  resolves from here.
- **Not verified when the draft was written:** whether FIPS 206 has been published as a final standard;
  the EUR-Lex text of Delegated Regulation (EU) 2025/1155 (its application date and the repeal of
  Delegated Regulation (EU) 2017/574 were taken from secondary sources); whether any later amending act
  touches its Articles 11–16.
- **Checked 25 December 2026 (JST)** ([review record](../../maintenance/2026-12-25/regulatory-reference-review.md));
  the draft text and its digests are unchanged. (1) NIST has not published FIPS 206, so W-13's open
  point is answered and the "draft" label in §1.5.1 still has no document behind it. (2) The OJ text of
  Delegated Regulation (EU) 2025/1155 confirms the repeal with effect from 2 March 2026 (Article 25)
  and the application of Articles 11–16 from that date (Article 26). (3) Annex IV, Table 2 has no row
  for general trading activity: it sets 100 microseconds with a granularity of 0.1 microseconds or
  better for high-frequency algorithmic trading and 1 second for voice, human-intervention
  request-for-quote and negotiated trading. The "(general)" class kept in the §8.1.1 table of this
  draft, and the §8.1.2 example, have no counterpart there. (4) Delegated Regulation (EU) 2026/1763
  (OJ L, 23.10.2026) amends Delegated Regulation (EU) 2025/1155 as regards the OTC derivatives
  consolidated tape; whether it touches Articles 11–16 was not checked.
- **Implementation status.** As the v1.2 README records, VCP has zero external implementations. The
  Editor is affiliated with VeritasChain Co., Ltd., which operates VSO and is the only conformity
  assessment body listed in the VC-Certified registry.

## Files

| File | SHA-256 | Purpose |
|---|---|---|
| `VCP-Specification-v1_3_en_WD1.md` | `fa16d894db648cfec8d6a4ddad5f9353443868e19ac005aec65a26bbc54362d2` | The working draft (130,158 bytes, 2,157 lines) |
| `build.py` | `668a7794c0905fbb804292c6648e91512c36299ddd6dc02e7854ecf9296a07b0` | Builds the draft from the baseline with exact-match replacements; an edit that does not match fails the build |
| `check.py` | `dc2ed31d203c46262bb37af672bfb5ade5389361e1ff8e980745c1d96f88e38b` | Checks the draft against pinned sources and vectors |
| `check-report.txt` | `76125bdb2c0259f44cffe22d1ad8325e654340046df0941018765c64d3a3fad6` | Output of `check.py`: 29 checks passed, 0 failed |
| `v1.2-to-v1.3-WD1.diff` | `d896aae2f8bfafb44a1039d6fc7c1dfe685c79ede7e048375c750fcd71a2d4c9` | Unified diff from the baseline, made with GNU `diff -u` (+600 / −161 lines; `check.py` counts +599 / −160 with a different algorithm) |

## Reproducing the draft and the checks

Python 3 with the standard library only (run here with Python 3.13). Both scripts read pinned text with
`git show`, so the `vcp-spec` clone needs full history, including tag `v1.0.0` and commits `ca1355fd`,
`161974a3` and `a47ab58d`.

```sh
git clone https://github.com/veritaschain/vcp-spec
git clone https://github.com/veritaschain/vap-spec
git -C vcp-spec checkout 1c6e22b544e5954fe95506883ea2061fb52b9e86 -- spec/v1.2/VCP-Specification-v1_2_en.md
git -C vap-spec checkout d1a263b6600f135de03c147e82e1e5247cfd8747 -- spec/v1.2/VAP_Framework_Specification.md

D=vcp-spec/proposals/v1.3-working-draft-2026-12-21
python3 $D/build.py vcp-spec vap-spec out
cmp out/VCP-Specification-v1_3_en_WD1.md $D/VCP-Specification-v1_3_en_WD1.md
python3 $D/check.py vcp-spec vap-spec $D/VCP-Specification-v1_3_en_WD1.md | diff - $D/check-report.txt
```

The two `checkout` lines restore the baseline files if either has changed since. `build.py` stops with
an assertion if a baseline or pinned digest differs. The `vap-spec` clone is needed only for the
non-guarantee statement, which is copied from VAP v1.2.0 Draft 3 §1.6
(SHA-256 `a35d5e082fd4b2f9921a78b1a71df263018320375e09fa18cf81533a18a19998`).

## Decisions this draft leaves to the Editor

1. Whether the unnumbered candidates (W-04, W-05, W-11 to W-14) are opened as proposals, and in which class.
2. Whether VCP-CP-2026-003 is issued as a v1.2.1 patch first or batched into the next MINOR release.
   Its review closes no earlier than 2026-12-27 06:11 UTC.
3. The number of a v1.3 annex. `VSO-SPEC-CHANGE-002` would be next in this series and is easily confused
   with the VAP identifier `VSO-VAP-CHANGE-002`.
4. How the six inherited event types missing from the v1.2 schema enum (OI-1) and the location of
   `ErrorDetails` (OI-2) are settled before any v1.3 schema.
