# VCP Specification v1.2

**VeritasChain Protocol (VCP)** — The open standard for cryptographic audit trails in algorithmic trading systems.

> *"Verify, Don't Trust"*

---

## Status

**Specification GA** — Released. GA declared 2026-07-06 (Release Candidate RC1 published 2026-05-31); tag `v1.2.0` (commit `b23acb2`, 2026-10-09) on the validated correction commit, not the earlier PR #1 merge.

v1.2 adds features and stricter certification requirements over v1.1. Historical v1.0/v1.1 records retain their original validation context and signed bytes; this is not a guarantee that every old-format event passes the v1.2 schema. Known Header and EventType divergences prevent an unconditional backward-compatibility claim (see Known issues). Assess producer/verifier compatibility against an explicit, trusted version/policy context; the limits of version and ruleset selection across profiles are recorded below. This informative clarification does not amend the frozen specifications or schemas. The normative annex VSO-SPEC-CHANGE-001 is provided in this directory (see Documents below).

The 2026-10-09 GA consistency correction changes the untagged pre-GA ERASURE encoding and adds the five Annex system codes to the schema. **This is not technically identical to RC1.** See [GA consistency and compatibility](GA-CONSISTENCY.md) for migration, validation scope and release gates. The 2026-07-06 GA declaration is historical; it is not evidence of a tag or completed release.

## Overview

v1.2 strengthens operational integrity (VCP-RECOVERY), reconciles append-only audit trails with the GDPR right to erasure (ERASURE / crypto-shredding), aligns with IETF SCITT for interoperability, and adds support for multi-party (cross-organization) audit chains.

## Key Changes in v1.2

| # | Change | Type | Annex |
|---|--------|------|-------|
| 1 | VCP-RECOVERY constraint strengthening (SKIP/REBUILD/MERGE/CHECKPOINT bounds, Emergency Override) | Normative | §1 |
| 2 | External Anchor blockchain selection criteria | Normative | §2 |
| 3 | ERASURE event type (GDPR Art. 17 / crypto-shredding) | Normative | §3 |
| 4 | Version Compatibility Matrix | Informative | §4 |
| 5 | SCITT alignment fields (COSE Receipts, transparency service) | Normative (opt-in) | §5 |
| 6 | Latency budget clarification | Informative (the annex classifies it as Normative — see Known issues) | §6 |
| 7 | Anchor target continuity plan | Normative | §7 |
| 8 | Reference implementation benchmarks | Informative | §8 |
| 9 | Multi-actor chain linking (cross-party VCP-XREF) | Normative (when used) | §9 |

**Certification:** VC-Certified v1.2 additionally requires the strengthened VCP-RECOVERY constraints and a documented anchor continuity plan. Prior-version certification alone does not establish v1.2 schema compatibility or v1.2 certification; these must be assessed separately against the applicable requirements and known divergences.

**Post-quantum:** `DILITHIUM2` (ML-DSA / FIPS 204) and `FALCON512` (FN-DSA; the specification text reads "FIPS 206, draft", and NIST has not published FIPS 206 — see [known issues](#known-issues-in-v12-informative)) advance from *FUTURE* to *EXPERIMENTAL*. `Ed25519` remains the DEFAULT; PQC is not yet a certification requirement.

## What v1.2 GA Claims — and What It Does Not

GA is a **specification-level publication** status, not an implementation production-readiness claim. The original `v1.2.0` release preserves its historical header. The current-branch EN/JA/ZH copies in `spec/v1.2/` and their byte-identical repository-root mirrors carry a dated editorial clarification and corrected status/purpose wording; this does not amend the tag or adopt changes to algorithms, schemas or the normative annex. The known technical divergences below remain unresolved. The following distinctions apply.

**GA means:**

- The v1.2 specification text (EN/JA/ZH), its normative annex
  (VSO-SPEC-CHANGE-001), and the canonical JSON Schema are stable and
  frozen only by the verified release tag. Future tagged-artifact changes require errata or a new version.
- Historical v1.0/v1.1 events retain their original validation context and signed bytes.
  Acceptance by a v1.2 verifier or schema is a separate compatibility question;
  known Header and EventType divergences rule out a blanket guarantee.
  Untagged v1.2 ERASURE migration is explicitly breaking (Annex §3.4.3).
- An IETF SCITT profile aligned with v1.2 exists as an individual
  Internet-Draft ([draft-kamimura-scitt-vcp](https://datatracker.ietf.org/doc/draft-kamimura-scitt-vcp/)).

**GA does not claim:**

- **Production track record.** VCP has zero external implementations
  and no production deployments in institutional trading environments.
  The benchmark figures in Annex §8 are informative and cannot be
  reproduced from published artifacts (see Known issues).
- **IETF status.** draft-kamimura-scitt-vcp is an individual
  submission. It is not adopted by the SCITT Working Group, is not
  endorsed by the IETF, and confers no formal standing.
- **Regulatory compliance.** VCP supports evidence generation for
  obligations such as EU AI Act Articles 12/19/26/72 and MiFID II RTS 6.
  For EU business-clock synchronisation, Articles 11–16 of
  [Delegated Regulation (EU) 2025/1155](https://eur-lex.europa.eu/eli/reg_del/2025/1155/oj)
  apply from 2 March 2026, when the former RTS 25 was repealed.
  It does not make any system compliant, is not a
  harmonised standard, and carries no presumption of conformity.
- **Legal certainty for ERASURE.** Crypto-shredding is a technical
  mechanism supporting erasure obligations, not a legal
  determination. Case law is evolving — CJEU C-413/23 P (judgment of
  4 September 2025) confirmed a "relative" approach to personal data
  for pseudonymised data, supportive but not dispositive for
  crypto-shredding as GDPR Article 17 erasure — and interaction with
  retention regimes (e.g., SEC Rule 17a-4, MiFID II Art. 16(7))
  remains jurisdiction-dependent.
- **Completeness beyond its limits.** v1.2 strengthens omission
  *detection* (sequence continuity, external anchoring). It cannot
  prove that an event was never recorded in the first place — an
  information-theoretic limit, stated as such.
- **Implementation GA.** SDKs and the conformance test suite do not
  yet validate v1.2-specific structures (SCITTAlignment, ERASURE).
  Until they do, GA is a statement about the specification, not the
  toolchain.

The certification scheme requires that certification against VCP be performed
by Conformity Assessment Bodies (CABs) that are independent of the scheme owner,
not by VSO. The only registered CAB, VeritasChain Co., Ltd., operates VSO and is
not independent of it; no independent CAB is registered (VAP v1.2 §8.3, §10.1,
ERRATA E-2026-10-21).

## Documents

| Language | File | Status |
|----------|------|--------|
| 🇬🇧 English | [VCP-Specification-v1_2_en.md](VCP-Specification-v1_2_en.md) | Specification GA (normative text) |
| 📎 Change Proposal (normative annex) | [VSO-SPEC-CHANGE-001.md](VSO-SPEC-CHANGE-001.md) | Adopted into v1.2 (Rev. 3 + 2026-10-09 correction); prevails over the specification text where they differ |
| 🧩 JSON Schema | [vcp-event-v1.2.json](vcp-event-v1.2.json) | Canonical source; website copy must match at release (https://veritaschain.org/schema/vcp-event-v1.2.json) |
| 🇯🇵 日本語 | [VCP-Specification-v1_2_ja.md](VCP-Specification-v1_2_ja.md) | Translation (convenience only; English prevails) |
| 🇨🇳 中文 | [VCP-Specification-v1_2_zh.md](VCP-Specification-v1_2_zh.md) | Translation (convenience only; English prevails) |
| 📄 PDF | VCP-Specification-v1_2_en.pdf | Planned |

## Current-branch editorial history and digests

These entries identify corrected working-branch text, not a replacement release.
The original `v1.2.0` tag and its contents remain unchanged. The 2026-07-06 date
is the historical GA declaration; the verified release tag is dated 2026-10-09.

| Date | Editorial change |
|------|------------------|
| 2026-11-01 | Clarify specification GA and §1.1 assurance/completeness wording in EN/JA/ZH and root mirrors. |
| 2026-11-02 | Record the editorial correction in all three revision histories; replace the English §3.2.2 immutable-record description with append-only, tamper-evident; add historical-version notices to the current-branch v1.0/v1.1 files. Requirements, schemas, algorithms, annex and tagged artifacts remain unchanged. |
| 2026-11-02 (navigation follow-up) | Correct §6 TOC fragments in the three root v1.0 files and the §10 TOC fragment in both current-branch CHANGE-001 copies; record navigation-only edits in their histories. Normative clauses, v1.2 specification bytes and the digests below, schemas, algorithms and tagged artifacts remain unchanged. |
| 2026-11-05 (JST) | PR [#23](https://github.com/veritaschain/vcp-spec/pull/23), merge `2dd82e2a70b7f3245ba00e851c991c035649beee` (4 November, 23:49:21 UTC), changes only the status line in each EN/JA/ZH specification and its root mirror. The specification-internal revision tables were not updated by that PR; this entry records the omission without changing those files. |
| 2026-11-10 | Recompute the current-branch specification digests and add the missing 5 November editorial record. Expand the informative known-issue inventory and link the unadopted CP-2026-007 triage. No specification, schema, annex or tagged bytes are changed by this follow-up. |
| 2026-11-11 | Correct the remaining Japanese and Chinese §3.2.2 descriptions of new ERASURE events to append-only, tamper-evident, matching the English text; correct the Chinese audit-trail wording, record both translation edits and update both root mirrors and digests. Add CI checks for published digests and this clause's EN/JA/ZH terminology. English normative requirements, schemas, algorithms, annex and tagged artifacts are unchanged. |

SHA-256 of the current-branch v1.2 specification files, checked 11 November 2026 after the translation corrections recorded above. The English bytes remain those of PR #23; the Japanese and Chinese bytes include the 11 November editorial corrections:

| File | SHA-256 |
|------|---------|
| [VCP-Specification-v1_2_en.md](VCP-Specification-v1_2_en.md) | `fed1ef2d06bc39f06b4d642dd1b6859cb06dde427b2727a4e284aba67ce45030` |
| [VCP-Specification-v1_2_ja.md](VCP-Specification-v1_2_ja.md) | `2fbdcdf0473e59b190528b466e477dbc57c59852d617d39cc65526c6dcb32bc0` |
| [VCP-Specification-v1_2_zh.md](VCP-Specification-v1_2_zh.md) | `ea25738abdce9ccf16874eccaf47b9e660d2b07b91583907270ce90db7e85242` |

The corresponding repository-root files are byte-identical mirrors.

## Three-Layer Architecture

The three-layer integrity architecture introduced in v1.1 (Layer 1 Event Integrity, Layer 2 Collection Integrity / Merkle Tree, Layer 3 External Verifiability) is **unchanged** in v1.2. See Section 6 of the specification for details.

## Errata

Errata to VCP v1.2 are issued under [VCP-PROC-001](../../CHANGE-CONTROL.md). An erratum is issued when its
decision record is merged. The three entries below are notices. Each states what the published material does
and does not establish. They change no algorithm, schema, hash input, signature input or tag, and the tagged
`v1.2.0` files are unchanged. No correction or repair is adopted by them.

| ID | Issued (UTC) | Class | Subject | Decision |
|---|---|---|---|---|
| VCP-ERR-1.2-001 | 2026-12-27 | P / S | Merkle construction and proof examples | [VCP-DR-2026-003](../../decisions/VCP-DR-2026-003.md) |
| VCP-ERR-1.2-002 | 2026-12-27 | P / S | AnchorRecord coverage | [VCP-DR-2026-003](../../decisions/VCP-DR-2026-003.md) |
| VCP-ERR-1.2-003 | 2026-12-27 | P | Exact numbers and JCS | [VCP-DR-2026-003](../../decisions/VCP-DR-2026-003.md) |

The notice text is the wording reviewed in [VCP-CP-2026-003](https://github.com/veritaschain/vcp-spec/blob/161974a31a445b5e8f6049404d39b110a240d72a/proposals/integrity-2026-10-24/technical-errata-draft.md) (commit `161974a31a445b5e8f6049404d39b110a240d72a`), with line breaks
removed. The identifiers were assigned by the decision record and were not part of the review. "Recorded
observations" summarize the same reviewed document and its
[saved probe](https://github.com/veritaschain/vap-spec/blob/9fa5fbc68075079b4599e16940e9078db976cd59/experiments/vcp-v1.2-integrity-alignment/README.md). The probe used synthetic data and reconstructed selected published algorithms; it is
first-party and is not a test of any deployed producer.

### VCP-ERR-1.2-001 — Merkle construction and proof examples

- **Affected material:** English specification §§6.2.1–6.2.3 and the Python quickstart proof verifier. The same
  specification examples appear in v1.1 §§6.2.1–6.2.3.
- **Recorded observations:** the example builder duplicates the last node on an odd level, which RFC 6962 §2.1
  does not do. Its root differs from the RFC 6962 root at 11 of the tested sizes from 1 to 16 (3, 5, 6, 7 and
  9 to 15). It gives the same root for `[e0,e1,e2]` and `[e0,e1,e2,e2]`; this is a structural ambiguity, not a
  collision in SHA-256. 19 of 136 paths from the example path generator do not fold to the builder's own root.
  The quickstart verifier omits the leaf and node prefixes and accepts none of the 136 paths.
- **Notice:**

  > The published builder and path examples do not implement the required RFC 6962 construction consistently. The quickstart verifier is also incompatible with those prefixed hashes. Do not infer RFC conformance or authenticated batch cardinality solely from successful root comparison using these examples. The finite test counts above are not a universal failure rate.

- **What a check based on these examples does not establish:** conformance to RFC 6962, or the number of events
  in a batch.
- **Correction:** none is adopted by this erratum. A correction of the example code is a separate proposal.

### VCP-ERR-1.2-002 — AnchorRecord coverage

- **Affected material:** English specification §§6.3.1 and 6.3.3, and the corresponding v1.1 examples.
- **Recorded observations:** the example signs only the decoded Merkle-root bytes. In the probe, a root signature
  stayed valid after the claimed count was changed from 8 to 6, the final event identifier from `e7` to `e5`, and
  the policy identifier. All six presented paths passed a check that does not use the tree size; a size-aware
  check rejected indices 4 and 5.
- **Notice:**

  > Validity of the example's root signature does not establish the authenticity of the other AnchorRecord fields. Claims based on count, endpoints, or policy need an explicit authenticated binding. The general requirement to sign events and the optional SCITT encoding do not specify that this particular signature covers the full record. An implementation with separately signed metadata is outside this root-only demonstration until its binding is examined.

- **What a valid example signature does not establish:** the authenticity of `EventCount`, `FirstEventID`,
  `LastEventID`, `PolicyID`, `Timestamp`, the algorithm information or the external target and proof carried in
  the same AnchorRecord.
- **Correction:** none is adopted by this erratum. A signature that covers those fields changes a signature
  input and is outside a PATCH release.

### VCP-ERR-1.2-003 — Exact numbers and JCS

- **Affected material:** English specification §§6.1.1 and 6.3.2, `Header.TimestampInt` in the event schema, and
  timestamp fields in the annex syntax fixtures. The v1.1 §6.3.2 example raises the same question.
- **Recorded observations:** a Python JCS library (`rfc8785` 0.1.4) rejected all 40 valid-fixture Header inputs when
  their timestamps were parsed as integers. All 40 carry the same value, `1791504000000000000`, which is exactly
  representable in IEEE 754 binary64. The diagnostic value `1791504000000000001` loses one nanosecond when
  converted to binary64. Rejection by a library and loss of precision are separate findings.
- **Notice:**

  > The published integer wire type, exact-nanosecond intent, and JCS processing need a single interoperable contract. The observed library rejection and potential rounding are distinct findings. Schema-valid JSON alone does not establish portable canonical bytes or preservation of an arbitrary timestamp's exact value.

- **What schema-valid JSON does not establish:** portable canonical bytes, or preservation of the exact value of
  an arbitrary nanosecond timestamp.
- **Correction:** none is adopted by this erratum. Changing the wire type of a number is outside a PATCH release.

## Known issues in v1.2 (informative)

### Integrity review notice — 24 October 2026 (informative)

The published specification requires RFC 6962 construction, but its odd-node
builder and audit-path examples conflict with that requirement. The shown
root-only AnchorRecord signature does not authenticate attached count, endpoint
or policy metadata. Exact nanosecond integer handling also needs a portable
canonicalization contract. These are the bounded observations P1, P2, P4, P6 and
P8 in the [pinned research record](https://github.com/veritaschain/vap-spec/blob/9fa5fbc68075079b4599e16940e9078db976cd59/experiments/vcp-v1.2-integrity-alignment/README.md); P5, cited here from 2026-10-25, records that the VCP Merkle leaf input, `H(0x00 || EventHash)`, differs from the `H(0x00 || canonical(E))` of VAP v1.2 Mechanism B, a mapping item for the clause-level mapping; P3 separately concerns the quickstart verifier (its claims were corrected on 2026-10-25; the algorithm is unchanged).

The numeric finding distinguishes library input rejection from precision loss:
all 40 tested fixture timestamps are exactly binary64-representable, whereas
arbitrary nanosecond integers need not be. The duplicate-node example is a tree-construction ambiguity, not a SHA-256
collision. Metadata tampering applies where no separate signature or external
anchor authenticates the full AnchorRecord; EventID uniqueness checks and other
controls require implementation-specific assessment. An inclusion proof alone
is not a check of the entire submitted batch. No claim is made that all deployed
implementations have the example's behavior.

The [technical-errata draft](../../proposals/integrity-2026-10-24/technical-errata-draft.md)
and the [normative-change draft](../../proposals/integrity-2026-10-24/normative-change-draft.md)
were merged on 24 October 2026 as discussion documents (PR #3 and PR #4). Merging them did not adopt them. The three notices of the technical-errata draft were issued as errata VCP-ERR-1.2-001 to
VCP-ERR-1.2-003 on 2026-12-27 ([VCP-DR-2026-003](../../decisions/VCP-DR-2026-003.md)). No repair is adopted: the
normative-change draft and its successors remain unadopted proposals. Target
version and migration remain undecided. Existing signed data and fixed releases
are preserved. VAP integrity alignment is under review; full conformance has
not been established. Internal synthetic results are not independent third-party
reproduction, which remains unestablished. Current protocol requirements and
K3 baselines, criteria and results are unchanged.

The tagged v1.2 text is unchanged. The current-branch copies correct the status and §1.1 purpose/completeness wording on 1 November 2026; the remaining locations and technical divergences below are still candidates for a future revision. This editorial correction does not adopt the technical proposals above.

| Location | Issue |
|----------|-------|
| §12 References | `draft-ietf-scitt-architecture` and `draft-ietf-cose-merkle-tree-proofs` are now **RFC 9943** and **RFC 9942** (June 2026) |
| §12 References | `draft-kamimura-scitt-vcp` is cited under a former title, "SCITT Profile for Financial Trading Audit Trails — VCP". The current title is "A SCITT Profile for Verifiable Audit Trails in Algorithmic Trading: The VeritasChain Protocol (VCP)" (revision -07, document date 2026-11-24); it remains an individual Internet-Draft with no IETF standing |
| §6.4, §6.4.1; `vcp-event-v1.2.json` | §6.4 names the anchor reference `AnchorReference`, and §6.4.1 lists `AnchorReference`, `MerkleRoot` and `MerkleIndex` as REQUIRED from v1.1. The v1.2 schema requires only `EventHash` and `SignAlgo` in `Security`, describes the three fields as VC-Certified requirements enforced by Registration Policy, and also accepts `AnchorRef`, the field name used by draft-kamimura-scitt-vcp. Whether the three fields are protocol or certification requirements, and which name is canonical, is to be settled in the next revision |
| §6.3.3 Attested Database Examples; Annex §2.4, §8.8 | AWS QLDB reached end of support on 2025-07-31 |
| §6.3.1 table | DILITHIUM2 / FALCON512 still shown as "Future (reserved)", while §1.4 and §1.5.1 give their v1.2 status as EXPERIMENTAL; §1.5.1 prevails |
| §1.1 (tagged text; current-branch wording corrected 2026-11-01) | "immutable" and "ensuring compliance with international regulations" — the property provided is tamper-evidence, and conformance does not constitute compliance (VAP v1.2 §1.6) |
| §3.2.2 (tagged text; current-branch wording corrected 2026-11-02) | ERASURE described as "a new immutable event" — append-only, tamper-evident |
| §1.1 note (current-branch wording corrected 2026-11-01); §2.2.3; §6.0; Appendix D | "Completeness guarantees", "no required events were omitted", "provably complete" — the property provided is detectability, at batch granularity, of omission after anchoring and of split-view presentation (VAP v1.2 INT-008); an event that never entered an anchored batch is not revealed by it |
| Summary of Changes; Annex Executive Summary, Appendix A | Change counts disagree: both summaries state 7 Normative / 2 Informative; the specification's own change table lists 6 / 3; annex Appendix A lists 7 / 3 (adding §10 Silver Tier guidance). Annex Appendix A has no heading of its own (A.1 follows §10 directly) |
| Summary of Changes #6 vs Annex §6.2, A.1 | Latency budget clarification is Informative in the specification's change table and Normative in the annex; the annex prevails (Summary of Changes note) |
| §1.1 (tagged text; current-branch wording corrected 2026-11-01) | "a global standard specification" — VCP is a published VSO specification; it has not been adopted by any established standards body, and its IETF profile is an individual Internet-Draft. "establishes truth ('Veritas')" — the chain of evidence makes alteration and post-anchor omission of records detectable; it does not establish that the recorded decisions or events were correct or true (VAP v1.2 §1.6(c)) |
| §5.6.1 diagram; §5.6.2 use-case table; §5.6.7 | "Guarantee: Unless both parties collude …", "Prevent payout disputes" and "KEY GUARANTEE … non-repudiable evidence" — VCP-XREF makes one party's omission or modification detectable by the other party when both parties record and do not collude; it does not prevent disputes, and the evidential weight of the records is for competent authorities and courts (VAP v1.2 §1.6) |
| Annex §8 | Benchmark figures are reported for `vcp-core-py` / `vcp-core-cpp` v1.2.0, which are not publicly available; the figures cannot be reproduced from published artifacts and are informative only (§8.2) |
| §3.2.1 Error Event Schema Extension | The example puts `ErrorDetails` at the top level of the event and uses `Header.Timestamp`. The v1.2 event schema allows only `Header`, `Payload`, `Security` and `PolicyIdentification` at the top level (`additionalProperties: false`), requires `Header.TimestampInt`, does not allow `Header.Timestamp`, and defines no `ErrorDetails`. A schema-valid event therefore cannot carry `ErrorDetails` where §3.2.1 places it, although §3.2.1 makes `ErrorDetails.Severity` and `ErrorDetails.ErrorMessage` REQUIRED |
| §6.3.1; §7.1 example | "All VCP events MUST be digitally signed", but v1.2 defines only the Merkle-root signature (`sign_merkle_root`, over the decoded root bytes). The §7.1 example calls `sign_event`, which v1.2 does not define; the bytes an event signature covers are defined only in VCP v1.0 §6.2.2 (`event_hash.encode()`, the ASCII hex digest) |
| §2.1 tier table | Silver lists "Ed25519 (Delegated)"; the specification does not define delegated signing (who holds the key, what is delegated, and how the delegation is recorded) |

The last three rows were found while writing [vcp-sdk](https://github.com/veritaschain/vcp-sdk) v0.1.0, a first-party, pre-release offline core for v1.2. Its [INTERPRETATIONS.md](https://github.com/veritaschain/vcp-sdk/blob/v0.1.0/INTERPRETATIONS.md) records the reading that library takes in each case (I-5, I-7). Those readings are the library's and are not adopted by VSO change control. The unit of `AnchorRecord.Timestamp` is covered by the [numeric-field inventory](../../proposals/numeric-fields-2026-10-25/).

Recorded 2026-10-25:

| Location | Issue |
|----------|-------|
| §9.2; §6.3.3 (VSO-CAB-REQ-001 reference); JA/ZH §9.2 | "VSO-accredited Conformity Assessment Bodies (CABs)", "Accredited CABs (multiple)", "CAB accreditation" as a VSO responsibility, and "CAB Accreditation Requirements" — the scheme requires CABs that are independent of the scheme owner; the only registered CAB, VeritasChain Co., Ltd., operates VSO and is not independent of it (VAP v1.2 §8.3, §10.1, ERRATA E-2026-10-21). VSO approval of a CAB is not accreditation in the ISO/IEC 17000 sense |
| Annex §3.1, §3.3, §10.4, §10.8, Appendix B.2 | "for GDPR Article 17 compliance", "Immutability by design", "This single line achieves v1.2 Silver compliance" (`vcp-core-py`), "Zero-config compliance", "Do you need GDPR Article 17 compliance?" — `vcp-core-py` is not publicly available, so the configuration claim cannot be checked from published artifacts; tier conformance is not regulatory compliance (VAP v1.2 §1.6); crypto-shredding may support but does not determine Article 17 compliance (VAP v1.2 §6.3.4); the records are append-only and tamper-evident, not immutable |
| §2.2.2, §2.2.3, §6.3.3 (anchor targets; AnchorRecord `AnchorTarget.Type`) | An attested database is accepted as an external anchor target and `DATABASE` is an AnchorRecord target type. VAP v1.2 §4.1.4 (INT-006) lists the anchor target classes profiles select from (RFC 3161 TSA, RFC 6962-class transparency log, public blockchain, SCITT transparency service, public timestamping service); an attested database is not among them, and `DATABASE` is not in the VAP §7.5 `anchor_target.type` enum. Mapping item for the clause-level mapping |
| §4 ("unchanged from v1.0"); `vcp-event-v1.2.json` `Header`, `VCP-GOV` | The v1.0 §4.1.1 header fields `ClockSyncStatus`, `TimestampPrecision`, `VenueID`, `Symbol`, `AccountID` and `OperatorID` are rejected in `Header` by the closed v1.2 schema (`VenueID`, `Symbol`, `AccountID` are defined under `Payload.VCP-TRADE`; `ClockSyncStatus` and `TimestampPrecision` have no schema location). `VCP-GOV` defines no `LastApprovalBy`, `TestingRecordLink` or `OperatorID`, which VAP v1.2 §5.1.4 maps. See the unadopted [native-layout migration draft](../../proposals/native-layout-migration-2026-10-25/README.md) |
| §3.1 diagram, §3.2, §8.1.3; §1.3; `vcp-event-v1.2.json` `EventType` | The §3.1 diagram uses `REJ` and `PRT`, §8.1.3 uses `SNC`, and §3.2 inherits the v1.0 core event types, which also include `ALG`, `AUD` and `REC` (v1.0 §3.2.1). None of these six is in the schema `EventType` enum, so such events fail schema validation; §1.3 "Full backward compatibility is guaranteed within the v1.x series" is not supported by the schema for these types. The same applies to the VSO-SPEC-CHANGE-001 §4.3 rows "v1.2 accepts all v1.0 events" and "v1.2 accepts all v1.1 events" (recorded 2026-10-28) |
| §6.3.1, §5.5.3; `vcp-event-v1.2.json` `Security`, `PolicyIdentification` | The text requires every event to be signed and makes `ConformanceTier`, `RegistrationPolicy.Issuer` and `VerificationDepth` REQUIRED; the schema requires only `EventHash` and `SignAlgo` in `Security`, makes the top-level `PolicyIdentification` block optional and does not require `Issuer` or `VerificationDepth` in it. For the Merkle and anchor fields see the §6.4 / §6.4.1 row above. Schema validity is not conformance |
| §5.5.2; `vcp-event-v1.2.json` (root) | The closed schema rejects the VAP v1.2 §7.1 top-level `vap_version` member, has no counterpart of `policy.vap_conformance`, and declares verification depth as three booleans (§5.5.2: `HashChainValidation`, `MerkleProofRequired`, `ExternalAnchorRequired`; untyped in the schema) rather than VAP's `sequence_mechanisms` list. Structural divergence for the clause-level mapping |
| §3.2.2; Annex §3.4, §3.4.3; `vcp-event-v1.2.json` `ErasureDetails` | VCP `ErasureDetails` has no published mapping to the VAP v1.2 §6.3.3 fields (`erasure_target_event_ids`, `erasure_reason`, `key_destruction_proof`, `retention_exemption`, `operator_id`). The canonical `ErasureDetails.Reason.Code` enum rejects `LEGAL_ORDER`, which is in the VAP base `erasure_reason` enum (Annex §3.4.3 maps it to `COURT_ORDER` only with court-order evidence). VAP §6.3.4 requires `retention_exemption` where a retention duty overrides erasure; VCP keeps `RetentionExemption` outside `ErasureDetails`, and Annex §3.4 says not to emit a successful ERASURE event for data that remains decryptable |
| §1.4; §1.5.2; §9.1.1, §9.1.2 (UID-001); §6.3.3 AnchorRecord | §1.4 lists `RSA_2048` as supported, while §1.5.1 marks it DEPRECATED. The schema `HashAlgo` enum accepts `SHA3_512`, which §1.5.2 marks FUTURE. UUID v7 is "Required" at every tier, while the schema comment requires it at Gold/Platinum only and accepts any string in the 8-4-4-4-12 hex pattern (not only RFC 9562 UUIDs), and v1.0 §4.1.1 allows v7 or v4. AnchorRecord `EventCount` is `int32`; VAP v1.2 §7.5 `event_count` is `int64` |
| §1.6 | The core module list omits `VCP-ANCHOR`, which §3.2.3 and Annex §1.4.10 use for `Payload.VCP-ANCHOR.MigrationDetails` / `FailoverDetails` (`SYS_ANCHOR_MIGRATION`, `SYS_ANCHOR_FAILOVER`) |
| JA / ZH translations | Partial translations. Omitted relative to the English text: §5.6.5 Cross-Reference Protocol, §5.6.6 Discrepancy Handling and §5.6.9 (JA/ZH §5.6.5–§5.6.6 correspond to English §5.6.7–§5.6.8); the bodies of §6.1–§6.2 (placeholders only), §6.3.1 and §6.3.2; the §6.3.3 subsections Acceptable Anchor Targets, Anchoring Record Schema and Silver Tier Anchoring Options; §6.4 and §6.4.1; §7.1 (placeholder only); §8.1.2 and §8.1.3; the Gold/Platinum steps of §10.2; Appendix E.3 AnchorRecord PQC Extension (JA/ZH E.3 corresponds to English E.4). The English text prevails |

Recorded 2026-11-08 (found while classifying the items above; informative, no requirement changed):

| Location | Issue |
|----------|-------|
| `README.md`; `spec/v1.2/README.md` | Precedence is defined only between the annex and the specification text, and between English and translations. No rule settles conflicts between normative text, the JSON Schema and code examples, although example docstrings state "REQUIRED for all VCP events" (§6.1.1), "REQUIRED for all VCP implementations" (§6.2.1, §6.3.1) and "REQUIRED for verification" (§6.2.3) |
| §6.1.1 | The EventHash input is `JCS(Header) + JCS(Payload)`. The top-level `PolicyIdentification` object (including `ConformanceTier` and `VerificationDepth`) is outside that input, and v1.2 defines no event-signature input (see the §6.3.1 / §7.1 row above), so no defined mechanism protects that object. `Header.PolicyID` is inside the hash input |
| §6.1.2 | `PrevHash` is appended to the hash input as a hex string, and the all-zero value `"0"*64` means "no chain". A chain start therefore cannot be distinguished from a non-chained event |
| §6.3.1 | The Ed25519 verification rule is not specified: cofactored versus cofactorless verification, and acceptance of small-order or non-canonical public keys. [RFC 8032 §5.1.7](https://www.rfc-editor.org/rfc/rfc8032#section-5.1.7) does not require a subgroup check. vcp-sdk records its own choice in [INTERPRETATIONS.md I-5](https://github.com/veritaschain/vcp-sdk/blob/3304affdbf9cc92a5358d9fcea628f3441c25af0/INTERPRETATIONS.md); that choice is not adopted by VSO |
| §2.1 tier table; §2.2.1 | Platinum lists SBE serialization, but no SBE schema or SBE-to-hash-input mapping is published. Hash inputs are defined only for JSON with JCS |
| §6.3.3 | The AnchorRecord has no machine-readable schema; it is given as annotated pseudo-JSON with type names such as `"int32"` |
| `tests/fixtures/v1.2/`; [GA-CONSISTENCY.md](GA-CONSISTENCY.md) "Scope" | No cryptographic test vectors are published for v1.2. Fixture hashes, signatures and certificates are placeholders, so the Merkle, EventHash and signature rules cannot be checked against published expected values |
| Revision History | v1.1 is attributed to "VSO Technical Committee". No membership or decision record of a VCP Technical Committee has been published |

Recorded 2026-11-10 (static source review at `5b042c73adc294e503f07451a18345165341372c`; informative, no requirement changed):

| Location | Issue |
|----------|-------|
| §3.2.1 (EN/JA/ZH); English §6.3.2 | The §3.2.1 integer `1735520400000000`, interpreted as microseconds, denotes `2024-12-30T01:00:00Z`, not the adjacent `2025-12-30T00:00:00.000000Z`. The English §6.3.2 nanosecond integer `1735128000123456789` denotes `2024-12-25T12:00:00.123456789Z`, not its 2025 ISO value. The latter section is omitted from the partial JA/ZH translations; it is not a three-language example. The first mismatch is also in the pinned v1.1 snapshot. The SDK's I-7 timestamp-agreement check does not make these a valid dual-format pair; §3.2.1 also uses the unsupported field `Timestamp` rather than schema field `TimestampInt`. Corrected examples need review and must not rewrite historical signed data. |
| Summary of Changes; §1.3; §10.1, §10.4, both §10.5 tables; Annex §4.3–§4.4 | Unconditional compatibility wording occurs beyond the previously listed §1.3 and Annex §4.3. Header/EventType rejection and the competing Merkle constructions prevent a blanket claim that all historical events or proofs verify under v1.2. §10.1 concerns v1.0→v1.1 and also requires separate assessment. The first-party SDK reports recognized legacy-tree cases as `INDETERMINATE` (`LEGACY_MERKLE_CONSTRUCTION`); that is an implementation interpretation, not an adopted universal migration rule. |
| §10.3; Annex Appendix D.2 and Appendix E | The March/June 2026 grace dates have passed. Appendix E's dated phases, named toolkits and test suite, certified-implementation upgrade targets and deployment percentages are a historical roadmap, not evidence that those deliverables or populations exist. Appendix D.2's cost estimate does not establish conformance or legal compliance. Do not use these passages as a current certification decision or proof of delivered tooling; no replacement deadline is set here. |
| §5.5.2, §6.1.1, §6.4; schema `Header.SCITTAlignment.Version`, `Security.Version`, `PolicyIdentification.Version` | `Header.SCITTAlignment.Version` is covered by EventHash when present and identifies the VCP version governing alignment semantics. The SCITTAlignment object is optional for the base profile and required under VCP_SCITT; it is not a required selector on every event. `Security.Version` and `PolicyIdentification.Version` are free strings outside the Header/Payload hash input; the Security example still says `1.1`. A required, unambiguous version/byte-contract/tree-scheme binding for all events is not specified, nor is a complete authenticated resolution through the hashed `Header.PolicyID`. Clarify the existing hashed selectors and trusted implementation context before proposing new fields. This is a specification gap, not a demonstrated downgrade exploit. |
| §2.1, §2.2.1, §6.3.1; Annex §6.3–§6.6 and §8.3–§8.4 | Platinum combines throughput, hardware signing and latency claims without a reproducible end-to-end signing-capacity demonstration. Annex §6.3 places signing outside the critical path, so the <10µs budget is not a completion time for all evidence. Its reference hardware includes an HSM, while the §8 test environment does not specify one. Per-event versus root-only signature scope, Ed25519 support/performance, HSM count, concurrency and sustained queue behavior need evidence. P-256 throughput for a particular HSM does not establish Ed25519 throughput or prove Platinum impossible. |
| §9.1.2; Annex §1, §7 | The critical-test table has only v1.0/v1.1 columns. No published v1.2 test-ID and acceptance-criteria mapping is supplied there for strengthened RECOVERY constraints or anchor-continuity obligations. Existing schema fixtures and an SDK verifier are not substitutes for a complete v1.2 certification matrix. |
| §6.3.3 anchor-target and attested-database tables; Annex §8.8 | RFC 3161 protocol support and legally qualified time-stamp status are distinct. The table limits TSA applicability to Platinum/Gold while the Silver options include FreeTSA, leaving the TSA/PUBLIC_SERVICE classification to clarify. A named database plus SOC 2 does not by itself document the required cryptographic integrity mechanism. The cost table headed Gold mixes ten-minute, hourly and daily frequencies. Target classification, qualification evidence and cost assumptions need separate review; no service is certified or rejected by this notice. |
| §6.1.1, §6.4.1, §7.1 | The example adds `Security.MerkleRoot`, `MerkleIndex` and `AnchorReference` after batch closure. These fields are outside the defined EventHash preimage; the SDK's I-5/I-6 interpretation signs EventHash and checks selected batch bindings separately. The specification needs to distinguish immutable captured/committed material from later evidence attachment, specify completion states and authenticate attachment associations. The anchor interval is not proof that all event content remains mutable, and append-only storage alone does not authenticate those attachments. |

Recorded 2026-11-20 (static source review at `6a198986a25f6841b6440f35d64896f6ef262148`; informative, no requirement changed):

| Location | Issue |
|----------|-------|
| §2.2.3 NOTE; §8.1.1 table; §8.1.2; §9.1.3 NOTE on HCH-002; §12 References (Regulations) | The text cites MiFID II RTS 25 (Delegated Regulation (EU) 2017/574) as the clock-synchronisation rule. That regulation was repealed with effect from 2 March 2026; business-clock synchronisation is now set by [Delegated Regulation (EU) 2025/1155](https://eur-lex.europa.eu/eli/reg_del/2025/1155/oj), Articles 11–16. The §8.1.2 example and its accuracy comparison have not been re-checked against the replacement text |
| Annex §2.4 NOTE | The note says VSO will publish updates at `https://veritaschain.org/anchor-recommendations`. No page is published at that address |

Recorded 2026-11-21 (static source review at `f7c9c2dd88f2e01841966a0743ad3f407e350322`; informative, no requirement changed):

| Location | Issue |
|----------|-------|
| [draft-kamimura-scitt-vcp-06](https://www.ietf.org/archive/id/draft-kamimura-scitt-vcp-06.txt), Acknowledgements | Revision -06 thanks "the members of the VeritasChain Standards Organization Technical Committee". No membership or decision record of a VCP Technical Committee has been published (see the Revision History entry above). A posted revision cannot be changed; [revision -07](https://www.ietf.org/archive/id/draft-kamimura-scitt-vcp-07.txt), posted 2026-11-24, removes the sentence |

Recorded 2026-12-05 (first-party, AI-assisted static review at `03bbfe5f68ec9a81f32108146a3ebe43d0800541`; informative, no requirement changed):

| Location | Issue |
|----------|-------|
| Appendix E.2; §1.5.1; schema `SignAlgo` | The High Assurance example recommends `DILITHIUM3`, which is not a registered VCP v1.2 SignAlgo value. It is an informative example, not an algorithm assignment. Selection of a replacement or new identifier needs separate registry and interoperability review. |
| §12, Cryptography | The title given for NIST SP 800-208 is not its actual title, *Recommendation for Stateful Hash-Based Signature Schemes* (LMS/HSS and XMSS/XMSS-MT). It is distinct from the stateless SLH-DSA standard, [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final). See the [NIST publication](https://csrc.nist.gov/pubs/sp/800/208/final). The FIPS 204 entry carries the pre-standard name "(Dilithium)". |
| §6.3.1 SignAlgo table ("Key Size"); Appendix E, opening paragraph | The "Key Size" column gives 2420 bytes for `DILITHIUM2`, which is the ML-DSA-44 signature size (its public key is 1,312 bytes), and 897 bytes for `FALCON512`, which is the Falcon-512 public-key size. See [NIST NCCoE PQC interoperability presentation, 2024, p. 9](https://csrc.nist.gov/csrc/media/Presentations/2024/panel-nccoe-interoperability-and-performance/images-media/panel-nccoe-interoperability-pqc2024.pdf#page=9) and [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final); this comparison does not settle the legacy identifier mapping or select an FN-DSA encoding. Appendix E's opening paragraph says its recommendations "do not constitute v1.1 requirements" in the v1.2 text. |
| §6.3.3 (anchor tiers; Acceptable Anchor Targets) | "Public Blockchain" names "Ethereum, Bitcoin, etc." as one target class. Ethereum mainnet transitioned on [15 September 2022](https://ethereum.org/roadmap/merge/); its [consensus specification](https://ethereum.github.io/consensus-specs/specs/phase0/beacon-chain/) checks signed validator attestations and finality from validator participation. PoW and PoS depend on distinct consensus and historical-trust assumptions. The text does not distinguish what each supplies when a signature algorithm is no longer acceptable. |
| §6.3.1, §6.3.3 (AnchorRecord, Silver example), Appendix E.1–E.3; Annex §7 | The specification requires event signatures, but does not specify their exact input (see existing rows above); the supplied root-signing code covers only the Merkle root. The Silver timestamp example commits the root, not the original signature, batch metadata or signer/key binding. A later forged or substituted signature is not thereby shown to have existed at the original anchor time. Appendix E's optional PQC fields do not resolve coverage, signature-set removal, trusted algorithm-policy selection or renewal of existing evidence. Availability failover is not cryptographic renewal. The surviving assurance depends on actual committed bytes and independently established trust. See [CP-004/007 preparation inputs](../../proposals/integrity-2026-10-24/long-term-evidence-renewal-inputs-2026-12-05.md). |

Recorded 2026-12-24 (first-party, AI-assisted static review at `5b4a307`, with the §5.6.5 function run on synthetic records; informative, no requirement changed):

| Location | Issue |
|----------|-------|
| §5.6.5, `verify_cross_reference`; §5.6.6 | The example compares `CrossReferenceID`, `SharedEventKey.Timestamp` and `SharedEventKey.OrderID`. Its comment reads "Check order details match", but it reads no price, quantity or side, so it returns `MATCHED` for two records that share an order ID and differ in price and quantity. §5.6.6 lists a price mismatch as CRITICAL; this function cannot report one. It also returns `DISCREPANCY` whenever the timestamps differ by more than the tolerance and has no inconclusive outcome, although Silver accepts a best-effort clock (§2.1) and the gap can come from the clocks alone. A `MATCHED` result from this example shows only that the three compared fields agree. |
| §5.6.7 threat table, "Denial of logging" (JA/ZH §5.6.5) | "Missing counterparty record is itself evidence" — absence alone does not show that the counterparty received the request, made a decision or withheld a record; a lost request or a recorder outage also fits. An earlier commitment by that party can show that a committed record is absent from what it later submits. The evidential weight is for competent authorities and courts (VAP v1.2 §1.6). This adds to the §5.6.1 / §5.6.2 / §5.6.7 row above. |

Recorded 2026-12-25 (first-party, AI-assisted review of regulatory and standards references at `05147b7e432cc5df8d8b8af5ad7288af973f8e9e`; [review record](../../maintenance/2026-12-25/regulatory-reference-review.md); informative, no requirement changed):

| Location | Issue |
|----------|-------|
| §8.1.1 table; §8.1.2; §2.2.3 NOTE | Follows the 2026-11-20 row. The replacement text has now been read. [Delegated Regulation (EU) 2025/1155](https://eur-lex.europa.eu/eli/reg_del/2025/1155/oj) repeals RTS 25 with effect from 2 March 2026 (Article 25) and applies Articles 11–16 from that date (Article 26). Annex IV, Table 2 (members, participants or users of a trading venue) sets, for high-frequency algorithmic trading, a maximum divergence from UTC of 100 microseconds and a timestamp granularity of 0.1 microseconds or better; RTS 25 required 1 microsecond or better. The same table sets 1 second for voice trading, request-for-quote systems that need human intervention or do not allow algorithmic trading, and negotiated transactions. The OJ text has no row for any other trading activity, which RTS 25 set at 1 millisecond. The §8.1.2 lines "exceeds RTS 25 microsecond requirement" and "NTP synced (~1ms) - acceptable for general trading", and the "(general)" class in the §8.1.1 table, therefore have no counterpart in the replacement table. Table 1 (trading venues and systematic internalisers) keeps the two latency classes: above 1 millisecond, 1 millisecond; 1 millisecond or less, 100 microseconds with a granularity of 0.1 microseconds or better. Articles 11, 14 and 15 extend the rule to systematic internalisers, designated publishing entities, approved publication arrangements and consolidated tape providers. No corrigendum was searched for |
| §2.2.3 NOTE | The note lists SEC Rule 17a-4 among "clock synchronization requirements". §12 of the same text describes Rule 17a-4 / 18a-6 as electronic recordkeeping. The two passages do not agree; Rule 17a-4 is cited elsewhere in this README as a retention regime |
| §8.1.1 table; §9.1.3 NOTE on HCH-002; §12 References (Regulations) | The text names CAT Rule 613 as a fixed reference. On 20 November 2026 the SEC proposed to rescind Rule 613 of Regulation NMS and to add a new Rule 17a-26, under which substantially the same information would be recorded and reported to the Commission or its designee ([Release No. 34-106950, File No. S7-2026-40](https://www.sec.gov/rules-regulations/2026/11/s7-2026-40); comments due 25 January 2027). It is a proposal: Rule 613 remains in force and these passages are accurate today. Only the SEC's page for the proposal was read, not the release |
| §1.5.1 (EN, JA, ZH); the "Post-quantum" paragraph above | These describe `FALCON512` as "FN-DSA (FIPS 206, draft)" or "FIPS 206 draft". NIST has published FIPS 203, 204 and 205. Its [project page](https://csrc.nist.gov/projects/post-quantum-cryptography) says standardization of the Falcon signature algorithm is under way, and [NIST IR 8547](https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf) §2.1.1 (final, 27 October 2026) says NIST is developing a FIPS for it. Neither records a published draft of FIPS 206. The identifier and its EXPERIMENTAL status are unaffected |
| §1.5.1; §6.3.1 SignAlgo table; Appendix E | `Ed25519` is the DEFAULT signature algorithm. [NIST IR 8547](https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf) (final, 27 October 2026), Table 2 (§4.1.1), lists EdDSA at 128 bits or more of classical security strength as deprecated after 2030 and disallowed after 2035. Its §3.2.2 says that verifying a dual signature requires every component signature to verify; Appendix E's optional PQC fields define no such rule (see the 2026-12-05 rows above). This is NIST's transition schedule, not evidence that Ed25519 is broken, and it changes no VCP requirement. VAP v1.2 records the same source in its [known issues](https://github.com/veritaschain/vap-spec/blob/main/spec/v1.2/README.md#known-issues-in-v12-informative) |

See the [CP-2026-007 triage draft](../../proposals/v1.2.1-errata-triage-2026-11-10/README.md)
for candidate classes, dependencies and evidence still needed. Its proposed
PATCH scope does not pre-classify byte, schema or signing changes as PATCH.
The [v1.1 historical snapshot and digests](../v1.1/README.md#historical-source-snapshot-and-digests)
provide a commit-pinned reference without creating or implying a v1.1 tag.

## Relationship to VAP

VCP is the first implementation profile of the VAP family. [The VAP status checked on 11 November 2026](https://github.com/veritaschain/vap-spec/blob/1ce71a66f55d9a20728213b7c3a8bb79270ae579/spec/v1.2/VAP_Framework_Specification.md) records VCP v1.1 and v1.2 integrity alignment under review, a mapping outstanding, and full conformance unestablished. Under VAP §1.7, that current status prevails over the historical compatibility claims in VSO-VAP-CHANGE-001 CH-11 / Annex A; the annex itself is preserved. VAP and VCP version numbers are assigned independently; matching version numbers do not establish conformance.

The VAP source used for the status check above is pinned to commit `1ce71a66f55d9a20728213b7c3a8bb79270ae579`, SHA-256 `a35d5e082fd4b2f9921a78b1a71df263018320375e09fa18cf81533a18a19998`. This dated reference does not rebase or adopt the separate mapping proposals.

## Relationship to v1.1

v1.2 extends v1.1 with the changes listed above, but the current schema does not accept every old event type or header layout. Use the known issues above and [GA-CONSISTENCY.md](GA-CONSISTENCY.md) when assessing producer and verifier migration; Section 10.4 and the compatibility tables contain the broad claims identified in those issues and are not a blanket migration assurance. Preserve original signed records and evaluate them in their original version/policy context; do not rewrite them simply to satisfy the v1.2 schema. Migration needs for future event production and verifier support are implementation-specific. The pre-GA v1.2 ERASURE migration is a separate, explicitly breaking case.

---

<p align="center">
  <strong>VeritasChain Standards Organization (VSO)</strong><br/>
  <em>"Verify, Don't Trust"</em><br/>
  <a href="https://veritaschain.org">veritaschain.org</a>
</p>
