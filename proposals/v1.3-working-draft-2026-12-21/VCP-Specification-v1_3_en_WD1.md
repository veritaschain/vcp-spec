# VeritasChain Protocol (VCP) Specification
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

---

## Revision History

| Version | Date | Changes | Author |
|---------|------|---------|--------|
| 1.3 WD1 | 2026-12-21 | Working draft. Adopted precedence clause (VCP-CP-2026-002). Integrity notices (VCP-CP-2026-003) and optional detached witness (VCP-CP-2026-008) shown as under review. Candidate errata and editorial corrections drawn from the v1.2 known issues. Unadopted; no tag | VSO Editor (first-party, AI-assisted) |
| 1.2 (editorial) | 2026-11-02 | Record the 1 November status and §1.1 clarification; describe the §3.2.2 record as append-only and tamper-evident. No normative requirement, schema, algorithm or tagged artifact changed | VSO |
| 1.2 | 2026-07-06 | RECOVERY operational constraints, ERASURE event (GDPR / crypto-shredding), Version Compatibility Matrix, SCITT alignment fields, latency budgets, anchor continuity, multi-actor XREF, Silver-tier guidance | VSO Technical Committee |
| 1.1 | 2025-12-30 | Three-layer architecture, External Anchor mandatory, Policy Identification, VCP-XREF, Completeness Guarantees | VSO Technical Committee |
| 1.0 | 2025-11-25 | Initial release | VSO Technical Committee |

> The rows for 1.0, 1.1 and 1.2 are reproduced as published. They attribute those versions to a "VSO Technical Committee"; no membership or decision record of a VCP Technical Committee has been published (v1.2 known issues, 2026-11-08). Decisions since 2026-12-13 are taken by the Editor under VCP-PROC-001 and recorded in `decisions/`.

---

## Summary of Changes from v1.2 (Working Draft 1)

VCP-DR-2026-002 adopted a Class M change, the precedence clause, and recorded that "publication in a versioned specification is a separate step" with the target "MINOR release, version unassigned". This draft uses the number 1.3 because the next MINOR release after 1.2 is 1.3 under §1.3. The version number itself is assigned only when a release is made.

A MINOR release holds backward-compatible additions, with eligible errata batched in (VCP-PROC-001 §4). It cannot change the bytes a conforming producer hashes or signs, a wire type or a required field, and it cannot narrow what is accepted. Changes of that kind are listed under "Not eligible for v1.3" below.

### Change register (status on 2026-12-21)

| ID | Change | Class | Status | Proposal or record | Sections |
|---|---|---|---|---|---|
| W-01 | Normative precedence among VCP artifacts | M | **ADOPTED** — VCP-DR-2026-002, merged 2026-12-13 06:05:01 UTC | VCP-CP-2026-002 | §1.7 |
| W-02 | Integrity notices: Merkle examples, AnchorRecord coverage, exact numbers | P / S (Merkle, AnchorRecord); P (numbers) | **UNDER REVIEW** — closes no earlier than 2026-12-27 06:11 UTC | VCP-CP-2026-003, issue #51 | §6.1.1, §6.2.1, §6.3.1–§6.3.3 |
| W-03 | Optional detached witness for retained evidence | M | **UNDER REVIEW** — closes no earlier than 2027-01-12 06:41 UTC | VCP-CP-2026-008, issue #54 | §6.5, Appendix G |
| W-04 | Merkle examples corrected to RFC 6962 §2.1; size- and index-aware inclusion check; legacy construction kept for historical verification | P (examples); M (verification rule and vectors) | **CANDIDATE** — no proposal number | VCP-CP-2026-002 §3; VCP-CP-2026-003 §3 ("separate repair decision"); VCP-CP-2026-004 §3.3, §7 | §6.2, Appendix H |
| W-05 | Legal scope and non-guarantee statement (VAP v1.2 §1.6, verbatim) | P | **CANDIDATE** — no proposal number | VAP v1.2 §1.6 ("Profiles SHOULD adopt this statement verbatim") | §1.8 |
| W-06 | Inherited v1.0 text pinned by file and digest | E | **CANDIDATE** | v1.2 known issues (§4 "unchanged from v1.0") | §1.9 |
| W-07 | Unsupported compatibility statements withdrawn or qualified | P | **CANDIDATE** — VCP-CP-2026-007 A-3 (draft; no review opened) | v1.2 known issues, 2026-11-10 | §1.3, §6.0.2, §10.1, §10.4–§10.6 |
| W-08 | Example timestamp pairs corrected | P | **CANDIDATE** — VCP-CP-2026-007 A-2 | v1.2 known issues, 2026-11-10 | §3.2.1, §6.3.2 |
| W-09 | Elapsed grace dates marked as historical | P | **CANDIDATE** — VCP-CP-2026-007 A-4 | v1.2 known issues, 2026-11-10 | §10.3 |
| W-10 | Post-quantum table and bibliography corrected; unregistered `DILITHIUM3` example removed | P | **CANDIDATE** — VCP-CP-2026-007 A-5 | v1.2 known issues, 2026-12-05 | §6.3.1, Appendix E, §12 |
| W-11 | Capability wording: omission detectability, VCP-XREF, per-event chain checks | P | **CANDIDATE** — no proposal number | v1.2 known issues (§1.1 note, §2.2.3, §5.6, §6.0, Appendix D) | §1.4, §2.2.3, §5.6, §6.0–§6.2, Appendix D |
| W-12 | CAB wording ("accredited" becomes "registered") with the current-state disclosure | P | **CANDIDATE** — no proposal number | v1.2 known issues, 2026-10-25 | §6.3.3, §9.2 |
| W-13 | References and regulatory citations updated | E / P | **CANDIDATE** — no proposal number | v1.2 known issues (§12; 2026-11-20) | §2.2.3, §8.1, §9.1.3, §12 |
| W-14 | Editorial alignment: module list, algorithm status, withdrawn database example, inherited event-type table shown | E / P | **CANDIDATE** — no proposal number | v1.2 known issues | §1.4, §1.6, §3.2, §6.3.3 |

### Open items with no proposed text in this draft

Each item needs its own proposal and class. None is decided here.

| ID | Open item | Likely class | Record |
|---|---|---|---|
| OI-1 | `REJ`, `PRT`, `SNC`, `ALG`, `AUD` and `REC` are in the inherited v1.0 registry but not in the v1.2 schema `EventType` enum. Annex §1.4.10 calls event names in workflow diagrams "conceptual shorthand". VCP-DR-2026-002 records that a diagram alone does not establish that an event type outranks the schema | M if the schema is widened | v1.2 known issues; VCP-CP-2026-002 §3 |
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
- Normative test vectors for every new or changed mechanism (W-03, W-04), reproduced by at least two implementations. If all of them are maintained inside VeritasChain Co., Ltd., the release is labelled "first-party implementations only".
- CI passing on the exact commit to be tagged, repository-root mirrors byte-identical to the `spec/` copies, and SHA-256 values recorded in the release notes.

### Normative annexes (candidate statement, to be fixed at release)

- **VSO-SPEC-CHANGE-001** continues to apply to v1.3 for the changes it introduced in v1.2.
- A v1.3 annex for adopted Class M changes has no number assigned. VCP-PROC-001 §5 reserves the `VSO-SPEC-CHANGE-NNN` series for such annexes. That series is distinct from the VAP series `VSO-VAP-CHANGE-NNN`.

---

## Summary of Changes from v1.1 (historical, as published in v1.2)

> This summary is reproduced from v1.2. Its compatibility statements are qualified by §1.3 and §10.5 of this draft (W-07).

VCP v1.2 is a **protocol-compatible / certification-stricter** update. It introduces **zero breaking changes**: all v1.0 and v1.1 event data remains fully interoperable with v1.2 verifiers. v1.2 tightens VC-Certified requirements (notably VCP-RECOVERY constraints) and adds opt-in capabilities for GDPR erasure, SCITT interoperability, and multi-party audit chains.

> The complete normative specification of every v1.2 change is provided in the companion document **[VSO-SPEC-CHANGE-001](../../spec/v1.2/VSO-SPEC-CHANGE-001.md)** ("VCP v1.2 Change Proposal"), included in this directory as a **normative annex**. This section summarizes those changes; where this summary and the annex differ in detail, the annex prevails.

### Change Classification

| Category | Count | Impact |
|----------|-------|--------|
| Normative (REQUIRED) | 7 | VC-Certified requirements tightened |
| Informative (RECOMMENDED) | 2 | Documentation / guidance |
| Breaking Changes | 0 | Full backward compatibility maintained |

### Changes at a Glance

| # | Change | Type | Module / Section | Annex |
|---|--------|------|------------------|-------|
| 1 | VCP-RECOVERY constraint strengthening (SKIP/REBUILD/MERGE/CHECKPOINT bounds, Emergency Override) | Normative | VCP-RECOVERY | §1 |
| 2 | External Anchor blockchain selection criteria | Normative | Layer 3 (§6.3) | §2 |
| 3 | ERASURE event type (GDPR Art. 17 / crypto-shredding) | Normative | VCP-PRIVACY, Event Registry (§3.2.2) | §3 |
| 4 | Version Compatibility Matrix | Informative | Migration (§10.5) | §4 |
| 5 | SCITT alignment fields (COSE Receipts, transparency service) | Normative (opt-in) | VCP-CORE / §6 | §5 |
| 6 | Latency budget clarification | Informative | Tiers (§2) / §7 | §6 |
| 7 | Anchor target continuity plan | Normative | Layer 3 (§6.3) | §7 |
| 8 | Reference implementation benchmarks | Informative | §7 | §8 |
| 9 | Multi-actor chain linking (cross-party VCP-XREF) | Normative (when used) | VCP-XREF (§5.6) | §9 |

> **Note**: Multi-Actor Chain Linking (#9) is classified as Normative because, when used, it imposes MUST-level requirements; its adoption itself remains OPTIONAL.

### Certification & Algorithm Notes

- **VC-Certified v1.2** additionally requires conformance to the strengthened VCP-RECOVERY constraints (Annex §1) and a documented anchor continuity plan (Annex §7). v1.0/v1.1-certified implementations remain protocol-compatible but must meet these constraints for v1.2 certification.
- **Post-quantum signatures** (`DILITHIUM2`, `FALCON512`) advance from *FUTURE* (reserved) to *EXPERIMENTAL* in v1.2 — available for testing and hybrid (classical + PQC) deployments, **not yet a certification requirement**. `Ed25519` remains the DEFAULT. See §1.5.1 and Appendix E.

---

## Summary of Changes from v1.0 (historical, as published in v1.1)

### Breaking Changes

**Certification-level breaking changes only.**

VCP v1.1 introduces new mandatory certification requirements (External Anchor and Policy Identification) that affect VC-Certified status.

| Change | Protocol Compatibility | Certification Impact |
|--------|----------------------|---------------------|
| PrevHash → OPTIONAL | ✅ Fully compatible | No impact (relaxation) |
| External Anchor → REQUIRED | ✅ Fully compatible | ⚠️ Silver tier must add anchoring |
| Policy Identification → REQUIRED | ✅ Fully compatible | ⚠️ All tiers must add field |

**Summary**: Existing v1.0 implementations remain **protocol-compatible** (can interoperate with v1.1 systems), but may require additional components to obtain **v1.1 VC-Certified status**.

> ※ v1.1 is a **protocol-compatible / certification-stricter** update.

### Major Changes

| # | Change | Impact | Migration |
|---|--------|--------|-----------|
| 1 | **Three-Layer Architecture** | Section 6 restructured | Documentation only |
| 2 | **PrevHash now OPTIONAL** | Hash chain linking no longer required | None (relaxation) |
| 3 | **External Anchor REQUIRED for all tiers** | Silver tier must implement daily anchoring | Implementation required |
| 4 | **Policy Identification added** | New Section 5.5 | Implementation required |
| 5 | **VCP-XREF Dual Logging added** | New Section 5.6 | OPTIONAL extension |

### Rationale

The v1.0 specification prioritized flexibility for Silver tier implementations by making External Anchor optional. However, community feedback identified that without mandatory external anchoring, the "Verify, Don't Trust" principle could not be fully realized—log producers could theoretically modify Merkle Roots before anchoring.

v1.1 strengthens this by:
1. Making External Anchor REQUIRED for all tiers (with tier-appropriate frequencies and lightweight options for Silver)
2. Clarifying that hash chains (PrevHash) are an OPTIONAL local integrity mechanism that complements, but does not replace, external verifiability
3. Establishing a clear three-layer architecture that separates concerns and clarifies where integrity guarantees originate

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Compliance Tiers](#2-compliance-tiers)
3. [Event Lifecycle](#3-event-lifecycle)
4. [Data Model](#4-data-model)
5. [Extension Modules](#5-extension-modules)
6. [Integrity and Security Layer (Three-Layer Architecture)](#6-integrity-and-security-layer-three-layer-architecture)
7. [Implementation Guidelines](#7-implementation-guidelines)
8. [Regulatory Compliance](#8-regulatory-compliance)
9. [Testing Requirements](#9-testing-requirements)
10. [Migration](#10-migration)
11. [Appendices](#11-appendices)
12. [References](#12-references)

---

## 1. Introduction

### 1.1 Purpose

The VeritasChain Protocol (VCP) is a published specification for recording algorithmic-trading decisions and execution results in a tamper-evident, verifiable form. Its cryptographic records support examination of recorded actions within a declared scope and trust model. They do not establish that the recorded facts are true, prevent unrecorded actions, or establish compliance with MiFID II, GDPR, the EU AI Act or other legal requirements.

> **Recorded-batch verification:** Merkle proofs and authenticated batch metadata can support checks of the events committed to a declared batch. Omission or split-view detection depends on authenticated scope, count and ordering, appropriate key trust, and independent anchor or checkpoint comparison. Hashes alone do not establish that every real-world event was collected. See the notices in §6.1.1, §6.2.1 and §6.3.1 on numeric canonicalization, the former odd-node tree examples and AnchorRecord signature coverage before relying on the examples.

### 1.2 Scope

VCP applies to:
- **High-Frequency Trading (HFT)** systems
- **Algorithmic and AI-driven trading** platforms
- **Retail trading systems** (MT4/MT5)
- **Cryptocurrency exchanges**
- **Regulatory reporting systems**

### 1.3 Versioning

VCP adopts Semantic Versioning 2.0.0:
- **MAJOR** version: Incompatible API changes
- **MINOR** version: Backwards-compatible functionality additions
- **PATCH** version: Backwards-compatible bug fixes

Change classes and their version effect are defined in VCP-PROC-001 §4. A MINOR release contains backward-compatible additions and does not change the bytes a conforming producer hashes or signs. A change to a hash or signature preimage, a wire type or a required field, and any change that narrows what is accepted, requires a MAJOR release.

> **[W-07 · CANDIDATE · Class P · VCP-CP-2026-007 A-3]** The v1.2 sentence "Full backward compatibility is guaranteed within the v1.x series." is withdrawn. Historical v1.0, v1.1 and v1.2 records keep their original validation context and signed bytes. Whether an older record is accepted by a later schema or verifier is a separate question (§10.5). Known Header, EventType and Merkle-construction divergences rule out a blanket statement.

### 1.4 Crypto Agility

VCP supports algorithm agility, so that an algorithm can be replaced over time:
- **Current Default**: Ed25519 (performance and security optimized)
- **Supported Algorithms**: Ed25519, ECDSA_SECP256K1. RSA_2048 is DEPRECATED (§1.5.1)
- **Experimental (since v1.2)**: Post-quantum algorithms (DILITHIUM2 / ML-DSA, FALCON512 / FN-DSA) — available for testing and hybrid (classical + PQC) deployments; not yet a certification requirement
- **Migration Path**: See Appendix E (non-normative guidance). Appendix E does not define how existing evidence is renewed when an algorithm is no longer acceptable (v1.2 known issues, 2026-12-05)

> **[W-11, W-14 · CANDIDATE]** Wording aligned with §1.5.1. No algorithm, status or requirement is changed.

### 1.5 Standard Enumerations

#### 1.5.1 SignAlgo Enum

| Value | Algorithm | Description | Status |
|-------|-----------|-------------|---------|
| **ED25519** | Ed25519 | Edwards-curve Digital Signature | DEFAULT |
| **ECDSA_SECP256K1** | ECDSA secp256k1 | Bitcoin/Ethereum compatible | SUPPORTED |
| **RSA_2048** | RSA 2048-bit | Legacy systems | DEPRECATED |
| **DILITHIUM2** | ML-DSA (FIPS 204) | Post-quantum (NIST Level 2) | EXPERIMENTAL |
| **FALCON512** | FN-DSA (FIPS 206, draft) | Post-quantum (NIST Level 1) | EXPERIMENTAL |

#### 1.5.2 HashAlgo Enum

| Value | Algorithm | Description | Status |
|-------|-----------|-------------|---------|
| **SHA256** | SHA-256 | SHA-2 family, 256-bit | DEFAULT |
| **SHA3_256** | SHA3-256 | SHA-3 family, 256-bit | SUPPORTED |
| **BLAKE3** | BLAKE3 | High-performance hash | SUPPORTED |
| **SHA3_512** | SHA3-512 | SHA-3 family, 512-bit | FUTURE |

#### 1.5.3 ClockSyncStatus Enum

| Value | Description | Tier Applicability |
|-------|-------------|-------------------|
| **PTP_LOCKED** | PTP synchronized with lock | Platinum |
| **NTP_SYNCED** | NTP synchronized | Gold |
| **BEST_EFFORT** | Best-effort synchronization | Silver |
| **UNRELIABLE** | No reliable synchronization | Silver (degraded) |

#### 1.5.4 TimestampPrecision Enum

| Value | Description | Decimal Places |
|-------|-------------|----------------|
| **NANOSECOND** | Nanosecond precision | 9 |
| **MICROSECOND** | Microsecond precision | 6 |
| **MILLISECOND** | Millisecond precision | 3 |

### 1.6 Core Modules

- **VCP-CORE**: Standard header and security layer
- **VCP-TRADE**: Trading data payload schema
- **VCP-GOV**: Algorithm governance and AI transparency
- **VCP-RISK**: Risk management parameter recording
- **VCP-PRIVACY**: Privacy protection with crypto-shredding
- **VCP-RECOVERY**: Chain disruption recovery mechanism
- **VCP-XREF**: Cross-reference and dual logging (NEW in v1.1)
- **VCP-ANCHOR**: Anchor migration and failover details (`SYS_ANCHOR_MIGRATION`, `SYS_ANCHOR_FAILOVER`; §3.2.3, Annex §1.4.10)

> **[W-14 · CANDIDATE · Class E]** VCP-ANCHOR is used by §3.2.3 and Annex §1.4.10 and was missing from this list in v1.2.

### 1.7 Precedence (NEW in v1.3)

> **[W-01 · ADOPTED · Class M]** VCP-CP-2026-002, accepted without changes by decision record VCP-DR-2026-002, merged 2026-12-13 06:05:01 UTC. The block between the two comment markers is the reviewed clause, reproduced byte for byte: 765 bytes of UTF-8 including the quote markers and one final line feed, SHA-256 `5c2d2ac5199a64d4f1a6638ba6333f276781c2f112ddcd3399024033d19001b4`.

<!-- BEGIN VCP-CP-2026-002 clause (verbatim) -->
> **Precedence.** Where VCP artifacts of the same version conflict, the following order applies, from highest to lowest:
> 1. the normative annex(es) of that version;
> 2. normative statements in the English specification text, meaning statements using the key words of RFC 2119 and RFC 8174 in capitals, together with the definitions they depend on;
> 3. the JSON Schema(s) published in `spec/vX.Y/`;
> 4. code examples, diagrams, tables of examples and other illustrative material, including docstrings such as "REQUIRED for all VCP implementations", which are informative;
> 5. translations.
>
> A conflict is an erratum against the lower-ranked artifact. Schema validity is necessary for conformance only where the text requires it, and it is never sufficient.
<!-- END VCP-CP-2026-002 clause (verbatim) -->

**Limits recorded in the decision (informative).** The decision adopts the clause above and nothing else. It authorizes no repair that the clause makes possible; each repair needs its own proposal and class. The decision record also notes that:

- the mixed-case word "Required" in the §9.1.1 matrix does not, by its spelling alone, meet the capitalized key-word test in item 2 of the clause, and the matrix is a requirements table, so treating it as an example would also need justification;
- a diagram alone cannot establish that an event type outranks the schema;
- the decision waives no tier test and adds no event type.

Implementations that followed an example where it conflicts with a normative statement may need an explicitly labelled legacy verification path. Historical signed bytes and their original validation context are preserved.

### 1.8 Legal Scope and Non-Guarantee Statement (NEW in v1.3)

> **[W-05 · CANDIDATE · Class P · no proposal number]** VAP v1.2.0 Draft 3 §1.6 says "Profiles SHOULD adopt this statement verbatim." VCP v1.2 does not carry it. The quoted statement below is VAP §1.6 word for word, from `spec/v1.2/VAP_Framework_Specification.md` (SHA-256 `a35d5e082fd4b2f9921a78b1a71df263018320375e09fa18cf81533a18a19998`).

> VAP and its domain profiles define mechanisms for producing **cryptographically verifiable evidence** of AI system decisions. Conformance to VAP or any profile: (a) does **not** constitute compliance with the EU AI Act, GDPR, MiFID II/III, CAT Rule 613, NIS2, FDA SaMD guidance, or any other law or regulation; (b) does **not** constitute a legal determination that any technical mechanism (including crypto-shredding) satisfies a specific legal obligation; (c) does **not** warrant the correctness, fairness, or safety of the underlying AI decisions — only the integrity, completeness (at anchor granularity), and attributability of their records. VAP generates evidence; competent authorities and courts evaluate it.

In this specification, "tier", "conformance" and "VC-Certified" describe conformance to VCP requirements. They are not findings of regulatory compliance, and the regulatory tables in §8 are informative.

**Relationship to VAP (informative).** The VAP status checked on 11 November 2026 records the integrity alignment of VCP v1.1 and v1.2 as under review, a clause-level mapping as outstanding, and full conformance as not established. Adopting the statement above does not change that status. VAP and VCP version numbers are assigned independently.

### 1.9 Document Structure and Inherited Text (NEW in v1.3)

> **[W-06 · CANDIDATE · Class E]** VCP v1.1, v1.2 and this draft are written as differences from VCP v1.0. This section fixes which text the placeholders refer to. It resolves none of the conflicts between that text and the v1.2 schema.

Where a section below reads "unchanged from v1.0" or "inherited from v1.0", it refers to the following text of `VCP-Specification-v1_0_en.md` at tag `v1.0.0` (SHA-256 `30289d062edacae448a45aca4395e34457530763e4012d70b6c3068ce2e1d013`), and to no other text.

| Placeholder in this document | Inherited text (v1.0) | Notes |
|---|---|---|
| §3 Event Lifecycle; §3.2 core event types | §3.1; §3.2.1 Fixed Event Type Codes; §3.2.2 Event Type Table | This document reuses the numbers 3.2.1 to 3.2.3 for sections added in v1.1 and v1.2. A reference to "v1.0 §3.2.1" always means the v1.0 file |
| §4 Data Model | §4.1 VCP-CORE: Standard Header; §4.2 VCP-TRADE: Trading Payload | Six v1.0 header fields are rejected in `Header` by the closed v1.2 schema (v1.2 known issues, 2026-10-25). Observed while preparing this draft: v1.0 §4.1.1 names the time field `Timestamp` and types `EventType` as an Int8 code, while the v1.2 schema uses `TimestampInt` and string codes |
| §5.1 to §5.4 | §5.1 VCP-GOV; §5.2 VCP-RISK; §5.3 VCP-PRIVACY; §5.4 VCP-RECOVERY | Amended by Annex §1 (RECOVERY) and Annex §3 (ERASURE). The v1.2 schema defines no `LastApprovalBy`, `TestingRecordLink` or `OperatorID` in VCP-GOV |
| §7 Implementation Guidelines | §7.1 to §7.3 | §7.1 of this document has the same number as v1.0 §7.1 (Language-Specific Recommendations). v1.1 did not say whether it replaces or supplements that section |
| §8 Regulatory Compliance (core) | §8.1 to §8.4 | Informative. The v1.0 headings read "MiFID II Compliance", "GDPR Compliance" and "EU AI Act Compliance". Under §1.8 those tables relate VCP records to the subject matter of the cited provisions; they are not findings of compliance. v1.0 §8.1 cites RTS 25, which has been repealed (§8.1.1). §8.1 of this document has the same number as v1.0 §8.1 |
| Appendices A to C | Appendix A, B and C | — |

A consolidated, self-contained text is not attempted in this draft (OI-12). Writing one requires decisions on the field-layout conflicts recorded in the v1.2 known issues and in the draft VCP-CP-2026-006.

---

## 2. Compliance Tiers

### 2.1 Tier Definitions

| Tier | Target | Clock Sync | Serialization | Signature | External Anchor | Precision |
|------|--------|------------|---------------|-----------|-----------------|-----------|
| **Platinum** | HFT/Exchange | PTPv2 (<1µs) | SBE | Ed25519 (Hardware) | **REQUIRED (10 min)** | NANOSECOND |
| **Gold** | Prop/Institutional | NTP (<1ms) | JSON | Ed25519 (Client) | **REQUIRED (1 hour)** | MICROSECOND |
| **Silver** | Retail/MT4/5 | Best-effort | JSON | Ed25519 (Delegated) | **REQUIRED (24 hours)** | MILLISECOND |

> **Open (OI-10):** The table lists "Ed25519 (Delegated)" for Silver. This specification does not define delegated signing: who holds the key, what is delegated, and how the delegation is recorded. It also publishes no SBE schema or SBE-to-hash-input mapping for Platinum; hash inputs are defined only for JSON with JCS (v1.2 known issues).

> **CHANGE FROM v1.0**: External Anchor is now REQUIRED for all tiers to ensure externally verifiable integrity. For Silver tier, lightweight mechanisms (e.g., OpenTimestamps, FreeTSA) are explicitly acceptable. This change aligns all tiers with VCP's "Verify, Don't Trust" principle.

### 2.2 Tier-Specific Requirements

#### 2.2.1 Platinum Tier
```yaml
Requirements:
  Clock:
    Protocol: PTPv2 (IEEE 1588-2019)
    Accuracy: <1 microsecond
    Status: PTP_LOCKED required
  Performance:
    Throughput: >1M events/second
    Latency: <10µs per event
    Storage: Binary (SBE/FlatBuffers)
  ExternalAnchor:
    Frequency: Every 10 minutes
    Target: Blockchain or RFC 3161 TSA
    ProofType: Full Merkle proof
  Implementation:
    Languages: [C++, Rust, FPGA]
    Techniques: [Kernel bypass, RDMA, Zero-copy]
```

#### 2.2.2 Gold Tier
```yaml
Requirements:
  Clock:
    Protocol: NTP/Chrony
    Accuracy: <1 millisecond
    Status: NTP_SYNCED required
  Performance:
    Throughput: >100K events/second
    Latency: <100µs per event
    Persistence: WAL/Queue required (Kafka, Redis)
  ExternalAnchor:
    Frequency: Every 1 hour
    Target: RFC 3161 TSA or Database with third-party attestation
    ProofType: Merkle root + audit path
  Implementation:
    Languages: [Python, Java, C#]
    Deployment: Cloud-ready (AWS/GCP/Azure)
```

#### 2.2.3 Silver Tier
```yaml
Requirements:
  Clock:
    Protocol: System time
    Accuracy: Best-effort
    Status: BEST_EFFORT/UNRELIABLE accepted
  Performance:
    Throughput: >1K events/second
    Latency: <1 second
    Communication: Async recommended
  ExternalAnchor:
    Frequency: Every 24 hours (daily)
    Target: Database with integrity proof or public timestamping service
    ProofType: Merkle root only
  Implementation:
    Languages: [MQL5, Python]
    Compatibility: MT4/MT5 DLL integration
```

> **NOTE**: Silver tier is NOT intended for regulatory-grade algorithmic trading systems subject to the EU business-clock synchronisation rules (Articles 11–16 of Delegated Regulation (EU) 2025/1155, which replaced MiFID II RTS 25 from 2 March 2026), SEC Rule 17a-4, or equivalent clock synchronization requirements. Silver tier is appropriate for development, testing, backtesting analysis, and non-regulated trading scenarios.

> **GUIDANCE on Silver Tier for Semi-Regulatory Use Cases**: In practice, Silver tier logs may be used in contexts with indirect regulatory implications (e.g., presenting backtesting results to supervisory authorities, internal audit documentation). In such cases:
> 
> | Aspect | Silver Tier Capability | Reasonable Assurance Level |
> |--------|----------------------|---------------------------|
> | **Timestamp accuracy** | BEST_EFFORT (system clock) | Indicative only; not suitable for latency disputes |
> | **Event completeness** | Daily Merkle anchor | Batch-level integrity; gaps possible within 24h window |
> | **Chain continuity** | PrevHash OPTIONAL | No per-event gap detection unless enabled |
> 
> For higher assurance within the 24-hour window, implementations MAY perform **intraday manual anchoring** (e.g., at end of trading session) or reduce the anchor interval to 12 hours. This does not change the tier classification but improves auditability.
>
> **Scope of omission detectability:** At Silver tier, omission is detectable only at batch granularity and only after the batch is anchored. An event that never entered an anchored batch is not revealed by the anchor (§1.1).
>
> **[W-11, W-13 · CANDIDATE · Class P]** Wording and citation corrected as recorded in the v1.2 known issues. No tier requirement is changed.
>
> Organizations using Silver tier logs for regulatory explanations should clearly disclose these limitations to authorities. For higher assurance, upgrade to Gold tier.

---

## 3. Event Lifecycle

*[Section 3 unchanged from v1.0; see §1.9]*

### 3.1 Event State Diagram

```mermaid
stateDiagram-v2
    [*] --> INIT: System Start
    INIT --> SIG: Signal Generated
    
    SIG --> ORD: Order Sent
    SIG --> REJ: Rejected (Risk)
    
    ORD --> ACK: Acknowledged
    ORD --> REJ: Rejected (Broker)
    
    ACK --> EXE: Filled (Full)
    ACK --> PRT: Partial Fill
    ACK --> CXL: Cancelled
    
    PRT --> EXE: Remaining Filled
    PRT --> CXL: Remaining Cancelled
    
    EXE --> MOD: Modified
    EXE --> CLS: Position Closed
```

### 3.2 Event Type Registry

*[Core event types inherited from v1.0 §3.2.1–§3.2.2; see §1.9]*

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

> **Open (OI-6):** A rejection by risk controls is recorded (the transition from `SIG` to `REJ` in §3.1, and the `ERR_RISK` error type in §3.2.1). Acceptance by pre-trade risk controls has no event of its own; it is implicit in the transition from `SIG` to `ORD`, whose VCP-RISK snapshot is inherited from v1.0 §5.2. This asymmetry was recorded on 2026-10-06 as an input for v1.3. No text is proposed here.

#### 3.2.1 Error Event Types (NEW in v1.1)

VCP v1.1 introduces standardized error event types to ensure consistent error recording across implementations.

| EventType | Category | Description | Severity |
|-----------|----------|-------------|----------|
| **ERR_CONN** | Connection | Connection failure (broker, exchange, data feed) | CRITICAL |
| **ERR_AUTH** | Authentication | Authentication/authorization failure | CRITICAL |
| **ERR_TIMEOUT** | Timeout | Operation timeout (order, query, heartbeat) | WARNING |
| **ERR_REJECT** | Rejection | Order/request rejected by counterparty | WARNING |
| **ERR_PARSE** | Data | Message parsing or validation failure | WARNING |
| **ERR_SYNC** | Synchronization | Clock sync lost, sequence gap detected | WARNING |
| **ERR_RISK** | Risk | Risk limit breach, position limit exceeded | CRITICAL |
| **ERR_SYSTEM** | System | Internal system error, resource exhaustion | CRITICAL |
| **ERR_RECOVER** | Recovery | Recovery action initiated (reconnect, resync) | INFO |

##### Error Event Schema Extension

```json
{
  "Header": {
    "EventType": "ERR_CONN",
    "TimestampInt": 1767052800000000000,
    "TimestampISO": "2025-12-30T00:00:00.000000Z"
  },
  "ErrorDetails": {
    "ErrorCode": "string",           // Implementation-specific code
    "ErrorMessage": "string",        // Human-readable description
    "Severity": "enum",              // CRITICAL | WARNING | INFO
    "AffectedComponent": "string",   // e.g., "broker-gateway", "price-feed"
    "RecoveryAction": "string",      // OPTIONAL: Action taken or recommended
    "CorrelatedEventID": "uuid"      // OPTIONAL: Related event that caused error
  }
}
```

> **[W-08 · CANDIDATE · Class P · VCP-CP-2026-007 A-2]** The v1.2 example used the field `Timestamp` with the value `1735520400000000`. Read as microseconds, that value denotes 2024-12-30T01:00:00Z, not the adjacent ISO value. The example now uses the schema field `Header.TimestampInt` in nanoseconds, and the pair agrees. Stored signed events are not modified.
>
> **Open (OI-2):** The example still places `ErrorDetails` at the top level of the event. The closed v1.2 schema allows only `Header`, `Payload`, `Security` and `PolicyIdentification` there and defines no `ErrorDetails`, so a schema-valid event cannot carry it in this position. The requirement in the table below stands (§1.7); the schema location needs its own Class M proposal.

##### Requirements

| Requirement | Level | Notes |
|-------------|-------|-------|
| Error event logging | REQUIRED | All tiers must log error events |
| ErrorDetails.Severity | REQUIRED | Must classify all errors |
| ErrorDetails.ErrorMessage | REQUIRED | Human-readable description |
| ErrorDetails.RecoveryAction | RECOMMENDED | Aids incident analysis |
| CorrelatedEventID | OPTIONAL | Link to triggering event |

> **Implementation Note**: Error events follow the same integrity requirements as all VCP events (EventHash, Merkle inclusion, anchoring). Error events MUST NOT be filtered from anchor batches.

#### 3.2.2 ERASURE Event Type (NEW in v1.2)

VCP v1.2 introduces the **ERASURE** event type to reconcile the GDPR right to erasure (Art. 17) with append-only, tamper-evident audit trails. ERASURE does **not** delete or rewrite any prior event. It records, as a new append-only, tamper-evident event, that the *plaintext* of specified protected fields has been rendered irrecoverable via **crypto-shredding** (destruction of the per-subject data-encryption key), while the original EventHash, Merkle inclusion, and external anchor of the target events remain verifiable.


The canonical structured encoding is `Payload.VCP-PRIVACY.ErasureDetails`. All seven members below are REQUIRED. Annex §3.4 defines nested fields and §3.4.3 defines historical migration; the compact pre-GA form is not a GA encoding.

| ErasureDetails member | Requirement |
|---|---|
| `Version` | REQUIRED — Annex §3.4 |
| `TargetIdentifier` | REQUIRED — Annex §3.4 |
| `Scope` | REQUIRED — Annex §3.4 |
| `Reason` | REQUIRED — Annex §3.4 |
| `Authorization` | REQUIRED — Annex §3.4 |
| `CryptoShredding` | REQUIRED — Annex §3.4 |
| `Verification` | REQUIRED — Annex §3.4 |

> **Scope & legal note (honest scoping):** ERASURE provides a *technical* mechanism (crypto-shredding) that supports erasure obligations; it is **not** a legal determination. Whether crypto-shredding qualifies as "erasure" under GDPR is jurisdiction- and case-dependent (cf. EDPB Guidelines 01/2025 on pseudonymisation; CJEU C-413/23 P, judgment of 4 September 2025, confirming a "relative" approach to personal data for pseudonymised data — supportive of, but not dispositive for, crypto-shredding as Article 17 erasure). Note also the tension with reproducibility-style requirements such as SEC Rule 17a-4 audit-trail controls: once a DEK is destroyed, the original plaintext is, by design, **not re-creatable**. See **Annex §3** for the complete specification, including retention-exemption handling.

#### 3.2.3 System Event Registry (v1.2 GA correction)

| Header.EventType | Required payload location | Meaning |
|---|---|---|
| `SYS_RECOVERY_ANNOUNCE` | `Payload.VCP-RECOVERY.Announcement` | Planned CHECKPOINT notice |
| `SYS_CHECKPOINT` | `Payload.VCP-RECOVERY` | Recorded chain reset with authorized RecoveryAction |
| `SYS_AUDIT` | `Payload.VCP-GOV.AuditDetails` | Post-incident review |
| `SYS_ANCHOR_MIGRATION` | `Payload.VCP-ANCHOR.MigrationDetails` | Anchor transition and phase |
| `SYS_ANCHOR_FAILOVER` | `Payload.VCP-ANCHOR.FailoverDetails` | Anchor failover and queued-event inventory |

Normative structured encoding and runtime requirements: Annex §1.4.10. These five codes are additive; strict pre-GA validators require an update.

---

## 4. Data Model

*[Section 4 unchanged from v1.0; see §1.9]*

---

## 5. Extension Modules

*[Sections 5.1-5.4 unchanged from v1.0, as amended by Annex §1 and §3; see §1.9]*

> **Open (OI-7):** v1.0 §5.1 records human approval as `Governance.LastApprovalBy`, an operator identifier. The v1.2 schema defines no such member in VCP-GOV. A typed reference from an approval to the authority record it relies on is a VAP candidate that is not adopted. VCP would follow it only after it is adopted there and after the field layout is settled (VCP-CP-2026-006). No text is proposed here.

### 5.5 Policy Identification (NEW in v1.1)

#### 5.5.1 Purpose

Policy Identification ensures that every VCP event explicitly declares its conformance tier and registration policy. This enables verifiers to apply appropriate validation rules and supports multi-tier deployments.

#### 5.5.2 Schema Definition

```json
{
  "PolicyIdentification": {
    "Version": "1.1",
    "PolicyID": "string",           // REQUIRED: Unique policy identifier
    "ConformanceTier": "enum",      // REQUIRED: SILVER | GOLD | PLATINUM
    "RegistrationPolicy": {
      "Issuer": "string",           // Organization operating the policy
      "PolicyURI": "string",        // URI to policy document
      "EffectiveDate": "int64",     // Policy effective timestamp
      "ExpirationDate": "int64"     // Policy expiration (optional)
    },
    "VerificationDepth": {
      "HashChainValidation": "boolean",   // Whether hash chain is used
      "MerkleProofRequired": "boolean",   // Always true in v1.1
      "ExternalAnchorRequired": "boolean" // Always true in v1.1
    }
  }
}
```

#### 5.5.3 Requirements

| Field | Requirement | Description |
|-------|-------------|-------------|
| PolicyID | REQUIRED | Unique identifier for the registration policy |
| ConformanceTier | REQUIRED | Must be one of: SILVER, GOLD, PLATINUM |
| RegistrationPolicy.Issuer | REQUIRED | Organization name or identifier |
| VerificationDepth | REQUIRED | Declares verification capabilities |

#### 5.5.4 PolicyID Naming Convention (NEW in v1.1)

To ensure global uniqueness without requiring a central registry, PolicyID SHOULD follow the **Issuer Domain + Local ID** format:

```
PolicyID = <reverse_domain>:<local_identifier>

Examples:
  org.veritaschain.prod:hft-system-001
  com.example.trading:gold-algo-v2
  jp.co.broker:silver-mt5-bridge
```

| Component | Format | Example |
|-----------|--------|---------|
| **Reverse Domain** | Reverse DNS notation of Issuer's domain | `org.veritaschain` |
| **Separator** | Colon (`:`) | `:` |
| **Local Identifier** | Issuer-defined, alphanumeric with hyphens | `prod-hft-001` |

> **NOTE**: VSO does not operate a PolicyID registry. Uniqueness is achieved through domain ownership. Organizations without domains MAY use `local:<organization_name>:<local_id>` format, but this provides weaker uniqueness guarantees.

#### 5.5.5 Relationship to Conformance Tiers

Conformance tiers (Silver/Gold/Platinum) represent **verification depth**, not separate registration policies. A single organization may operate multiple policies at different tiers for different use cases:

- **Platinum**: Production HFT systems
- **Gold**: Standard algorithmic trading
- **Silver**: Development, testing, backtesting

The Registration Policy identifier MUST be explicitly included in the payload or metadata of every VCP event.

### 5.6 VCP-XREF: Cross-Reference and Dual Logging (NEW in v1.1)

#### 5.6.1 Purpose

VCP-XREF enables **Dual Logging**—independent VCP event streams from multiple parties that can be cross-referenced to detect discrepancies. This provides a higher level of assurance than single-party logging: when both parties record, undetected manipulation requires collusion between them.

```
┌──────────────────┐          ┌──────────────────┐
│  Trading Algo    │─────────▶│     Broker       │
└────────┬─────────┘          └────────┬─────────┘
         │                             │
         ▼                             ▼
┌──────────────────┐          ┌──────────────────┐
│   VCP Sidecar    │          │   Broker VCP     │
│  (Trader-side)   │          │  (Broker-side)   │
└────────┬─────────┘          └────────┬─────────┘
         │                             │
         └───────────┬─────────────────┘
                     ▼
            ┌─────────────────┐
            │ Cross-Reference │
            │   Verification  │
            └─────────────────┘

Property: When both parties record and do not collude,
          omission or modification by one party
          is detectable by the other.
```

#### 5.6.2 Use Cases

| Scenario | Party A | Party B | Benefit |
|----------|---------|---------|---------|
| **Prop Firm Trading** | Trader | Prop Firm | Evidence for payout disputes |
| **Broker Execution** | Algo Provider | Broker | Verify best execution |
| **Multi-Venue** | Smart Order Router | Exchange | Cross-venue audit |
| **Regulatory Audit** | Trading Firm | Regulator | Independent verification |

#### 5.6.3 Schema Definition

```json
{
  "VCP-XREF": {
    "Version": "1.1",
    "CrossReferenceID": "uuid",          // REQUIRED: Shared reference ID
    "PartyRole": "enum",                  // REQUIRED: INITIATOR | COUNTERPARTY | OBSERVER
    "CounterpartyID": "string",           // REQUIRED: Identifier of the other party
    "SharedEventKey": {
      "OrderID": "string",                // Primary correlation key
      "AlternateKeys": ["string"],        // Additional correlation keys
      "Timestamp": "int64",               // Event timestamp for matching
      "ToleranceMs": "int32"              // Timestamp matching tolerance
    },
    "ExpectedCounterpartyHash": "string", // OPTIONAL: Expected hash from counterparty
    "ReconciliationStatus": "enum",       // PENDING | MATCHED | DISCREPANCY | TIMEOUT
    "DiscrepancyDetails": {
      "Field": "string",
      "LocalValue": "string",
      "CounterpartyValue": "string",
      "Severity": "enum"                  // INFO | WARNING | CRITICAL
    }
  }
}
```

#### 5.6.4 Party Roles

| Role | Description | Responsibilities |
|------|-------------|------------------|
| **INITIATOR** | Party that initiates the transaction | Generate CrossReferenceID, log first |
| **COUNTERPARTY** | Party that receives/executes the transaction | Reference CrossReferenceID, log response |
| **OBSERVER** | Third-party observer (e.g., regulator) | Read-only cross-reference access |

#### 5.6.5 Cross-Reference Protocol

**Step 1: Initiator Logs Event**

```json
{
  "Header": {
    "EventID": "019abc...",
    "EventType": "ORD"
  },
  "VCP-XREF": {
    "CrossReferenceID": "550e8400-e29b-41d4-a716-446655440000",
    "PartyRole": "INITIATOR",
    "CounterpartyID": "broker.example.com",
    "SharedEventKey": {
      "OrderID": "ORD-2025-001234",
      "Timestamp": 1735084800123456789,
      "ToleranceMs": 100
    },
    "ReconciliationStatus": "PENDING"
  }
}
```

**Step 2: Counterparty Logs Event**

```json
{
  "Header": {
    "EventID": "019def...",
    "EventType": "ACK"
  },
  "VCP-XREF": {
    "CrossReferenceID": "550e8400-e29b-41d4-a716-446655440000",
    "PartyRole": "COUNTERPARTY",
    "CounterpartyID": "trader.example.com",
    "SharedEventKey": {
      "OrderID": "ORD-2025-001234",
      "Timestamp": 1735084800123789012,
      "ToleranceMs": 100
    },
    "ExpectedCounterpartyHash": "sha256:abc123...",
    "ReconciliationStatus": "MATCHED"
  }
}
```

**Step 3: Cross-Reference Verification**

Either party (or a third-party auditor) can verify:

```python
def verify_cross_reference(initiator_event, counterparty_event):
    """
    Verify that both parties logged consistent events
    """
    # Check CrossReferenceID matches
    if initiator_event["VCP-XREF"]["CrossReferenceID"] != \
       counterparty_event["VCP-XREF"]["CrossReferenceID"]:
        return "DISCREPANCY: CrossReferenceID mismatch"
    
    # Check SharedEventKey matches within tolerance
    time_diff = abs(
        initiator_event["VCP-XREF"]["SharedEventKey"]["Timestamp"] -
        counterparty_event["VCP-XREF"]["SharedEventKey"]["Timestamp"]
    )
    tolerance = initiator_event["VCP-XREF"]["SharedEventKey"]["ToleranceMs"] * 1_000_000
    
    if time_diff > tolerance:
        return "DISCREPANCY: Timestamp outside tolerance"
    
    # Check order details match
    if initiator_event["VCP-XREF"]["SharedEventKey"]["OrderID"] != \
       counterparty_event["VCP-XREF"]["SharedEventKey"]["OrderID"]:
        return "DISCREPANCY: OrderID mismatch"
    
    return "MATCHED"
```

#### 5.6.6 Discrepancy Handling

When cross-reference verification detects a discrepancy:

| Severity | Example | Action |
|----------|---------|--------|
| **INFO** | Timestamp diff within 2x tolerance | Log for monitoring |
| **WARNING** | Minor field difference (e.g., rounding) | Alert operations |
| **CRITICAL** | Order existence dispute, price mismatch | Escalate to dispute resolution |

#### 5.6.7 Security Considerations

| Threat | Mitigation |
|--------|------------|
| **Single-party manipulation** | Counterparty log provides independent evidence |
| **Collusion** | External anchoring makes post-hoc collusion detectable |
| **Replay attacks** | CrossReferenceID + Timestamp uniqueness |
| **Denial of logging** | Missing counterparty record is itself evidence |

> **KEY PROPERTY**: If Party A claims an event occurred and Party B denies it, the presence or absence of VCP-XREF records from both parties is evidence that each party can check against the other's anchored records. Undetected manipulation requires collusion between both parties and compromise of the external anchors. VCP-XREF does not prevent disputes, and the evidential weight of the records is for competent authorities and courts (§1.8).
>
> **[W-11 · CANDIDATE · Class P]** v1.2 wording "Guarantee", "Prevent payout disputes" and "KEY GUARANTEE … non-repudiable evidence" replaced as recorded in the v1.2 known issues. No VCP-XREF requirement is changed.

#### 5.6.8 Requirements

| Requirement | Level | Notes |
|-------------|-------|-------|
| VCP-XREF Extension | OPTIONAL | RECOMMENDED for dispute-prone scenarios |
| CrossReferenceID format | UUID v4 or v7 | MUST be globally unique |
| SharedEventKey | At least one key | OrderID recommended as primary |
| External Anchor | REQUIRED | Both parties must anchor independently |
| Retention | Match regulatory minimum | Typically 7 years |

#### 5.6.9 Relationship to External Anchor

VCP-XREF is **complementary** to External Anchoring, not a replacement:

| Mechanism | Provides | Limitation |
|-----------|----------|------------|
| **External Anchor** | Tamper evidence for single party | Single party could omit events before anchoring |
| **VCP-XREF** | Cross-party verification | Requires counterparty cooperation |
| **Both combined** | Maximum assurance | Collusion + anchor compromise required to manipulate |

---

## 6. Integrity and Security Layer (Three-Layer Architecture)

### 6.0 Architectural Overview (NEW in v1.1)

VCP v1.1 introduces a clear three-layer architecture for integrity and security. This structure clarifies the relationship between different cryptographic mechanisms and their roles in ensuring audit trail integrity.

```
┌─────────────────────────────────────────────────────────────────────┐
│                                                                     │
│  LAYER 3: External Verifiability                                    │
│  ─────────────────────────────────                                  │
│  Purpose: Third-party verification without trusting the producer    │
│                                                                     │
│  Components:                                                        │
│  ├─ Digital Signature (Ed25519/Dilithium): REQUIRED                │
│  ├─ Timestamp (dual format ISO+int64): REQUIRED                    │
│  └─ External Anchor (Blockchain/TSA): REQUIRED                     │
│                                                                     │
│  Frequency: Tier-dependent (10min / 1hr / 24hr)                    │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  LAYER 2: Collection Integrity    ← Core for external verifiability │
│  ────────────────────────────────                                   │
│  Purpose: Commit to the ordered events of a batch                   │
│                                                                     │
│  Components:                                                        │
│  ├─ Merkle Tree (RFC 6962): REQUIRED                               │
│  ├─ Merkle Root: REQUIRED                                          │
│  └─ Audit Path (for verification): REQUIRED                        │
│                                                                     │
│  Note: Lets a third party check events committed to a batch        │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  LAYER 1: Event Integrity                                           │
│  ────────────────────────                                           │
│  Purpose: Integrity of each individual event                        │
│                                                                     │
│  Components:                                                        │
│  ├─ EventHash (SHA-256 of canonical event): REQUIRED               │
│  └─ PrevHash (link to previous event): OPTIONAL                    │
│                                                                     │
│  Note: PrevHash supports per-event chain checks (OPTIONAL)         │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

> **[W-11 · CANDIDATE · Class P]** Diagram wording corrected as recorded in the v1.2 known issues. The property provided is detectability, at batch granularity, of omission after anchoring and of split-view presentation. An event that never entered an anchored batch is not revealed (§1.1). Layers, components and requirement levels are unchanged.

#### 6.0.1 Layer Responsibilities

| Layer | Purpose | REQUIRED Components | OPTIONAL Components |
|-------|---------|---------------------|---------------------|
| **Layer 3** | External Verifiability | Signature, Timestamp, External Anchor | Dual signatures (PQC) |
| **Layer 2** | Collection Integrity | Merkle Tree, Merkle Root, Audit Path | - |
| **Layer 1** | Event Integrity | EventHash | PrevHash (hash chain) |

#### 6.0.2 Why This Architecture?

**Question**: Why is hash chain (PrevHash) OPTIONAL in v1.1 while it was REQUIRED in v1.0?

**Answer**: 

PrevHash-based hash chaining was REQUIRED in v1.0 to prioritize per-event, in-process detection of chain breaks. This remains a valid and valuable integrity mechanism.

In v1.1, PrevHash is OPTIONAL because comparable or stronger integrity properties can be obtained through Merkle-based collection integrity (Layer 2) combined with mandatory external anchoring (Layer 3).

This change:
1. **Simplifies Silver tier implementations** without sacrificing external verifiability
2. **Aligns with the "Verify, Don't Trust" principle** by emphasizing externally verifiable proofs
3. **Keeps hash chains usable**: v1.0 implementations that use hash chains can continue to do so (limits of compatibility statements: §10.5)

Implementations that benefit from per-event chain checks (e.g., HFT systems) SHOULD continue to use PrevHash.

---

### 6.1 Layer 1: Event Integrity

#### 6.1.1 EventHash Calculation (REQUIRED)

Every VCP event MUST include an EventHash computed over its canonical form.

```python
def calculate_event_hash(header: dict, payload: dict, algo: str = "SHA256") -> str:
    """
    Calculate event hash with RFC 8785 canonicalization
    
    REQUIRED for all VCP events
    """
    # Step 1: Canonicalize JSON (RFC 8785 JCS)
    canonical_header = canonicalize_json(header)
    canonical_payload = canonicalize_json(payload)
    
    # Step 2: Concatenate components
    hash_input = canonical_header + canonical_payload
    
    # Step 3: Apply hash function
    if algo == "SHA256":
        return hashlib.sha256(hash_input.encode()).hexdigest()
    elif algo == "SHA3_256":
        return hashlib.sha3_256(hash_input.encode()).hexdigest()
    elif algo == "BLAKE3":
        return blake3(hash_input.encode()).hexdigest()
    else:
        raise ValueError(f"Unsupported hash algorithm: {algo}")
```

> **Notice on exact numbers and JCS — [W-02 · UNDER REVIEW · Class P · VCP-CP-2026-003 §5]** Proposed wording, line breaks removed, from the text pinned for review (commit `161974a31a445b5e8f6049404d39b110a240d72a`, SHA-256 `08f2b3bff3b16a1ce6b3718be14ba1b6dea68352f095980884b13543e3c514e0`). Not adopted.
>
> The published integer wire type, exact-nanosecond intent, and JCS processing need a single interoperable contract. The observed library rejection and potential rounding are distinct findings. Schema-valid JSON alone does not establish portable canonical bytes or preservation of an arbitrary timestamp's exact value.

> **Known limits of this section (v1.2 known issues, 2026-11-08; no change proposed in v1.3).** The EventHash input is `JCS(Header) + JCS(Payload)`. The top-level `PolicyIdentification` object, including `ConformanceTier` and `VerificationDepth`, is outside that input; `Header.PolicyID` is inside it. `Security.MerkleRoot`, `MerkleIndex` and the anchor reference are attached after batch closure and are also outside it. A change to the hash input is Class X.

#### 6.1.2 Hash Chain Linking (OPTIONAL)

Implementations MAY include PrevHash to create a hash chain for per-event, in-process detection of chain breaks.

```python
def calculate_event_hash_with_chain(
    header: dict, 
    payload: dict, 
    prev_hash: str,  # OPTIONAL: "0"*64 if not using chain
    algo: str = "SHA256"
) -> str:
    """
    Calculate event hash with optional chain linking
    
    OPTIONAL: Use when per-event chain checks are desired
    """
    canonical_header = canonicalize_json(header)
    canonical_payload = canonicalize_json(payload)
    
    # Include prev_hash in calculation if provided
    if prev_hash and prev_hash != "0" * 64:
        hash_input = canonical_header + canonical_payload + prev_hash
    else:
        hash_input = canonical_header + canonical_payload
    
    return hash_function(hash_input, algo)
```

> **Known limit (v1.2 known issues, 2026-11-08; no change proposed in v1.3).** `PrevHash` is appended to the hash input as a hex string, and the all-zero value means "no chain". A chain start therefore cannot be distinguished from a non-chained event. Changing this is Class X.

#### 6.1.3 When to Use Hash Chains

| Use Case | Hash Chain Recommended? | Rationale |
|----------|------------------------|-----------|
| HFT Systems | Yes | Per-event detection of a broken chain |
| Regulatory Submission | Yes | Familiar to auditors |
| Development/Testing | No | Simplifies implementation |
| Backtesting Analysis | No | Events may be generated out of order |
| MT4/MT5 Integration | No | Reduces DLL complexity |

---

### 6.2 Layer 2: Collection Integrity

#### 6.2.1 Merkle Tree Construction (REQUIRED)

All VCP implementations MUST construct Merkle Trees over event batches.

**MANDATORY**: Merkle tree construction MUST follow RFC 6962. Its distinct leaf and internal-node prefixes give the tree second-preimage resistance.

> **Notice on the examples published in v1.1 and v1.2 — [W-02 · UNDER REVIEW · Class P / S · VCP-CP-2026-003 §3]** Proposed wording, line breaks removed, from the text pinned for review (commit `161974a31a445b5e8f6049404d39b110a240d72a`). Not adopted.
>
> The published builder and path examples do not implement the required RFC 6962 construction consistently. The quickstart verifier is also incompatible with those prefixed hashes. Do not infer RFC conformance or authenticated batch cardinality solely from successful root comparison using these examples. The finite test counts above are not a universal failure rate.

> **[W-04 · CANDIDATE · Class P for the examples, Class M for the verification rule and its vectors · no proposal number]** The examples below replace the v1.1 and v1.2 examples, which duplicated the last node on an odd level and so did not implement the construction the text requires. Under §1.7 the requirement outranks the example. VCP-DR-2026-002 does not authorize this repair; it needs its own proposal, review and vectors. The former example code is kept in Appendix H for the verification of historical data only.

The leaf input for an event is the decoded digest bytes of its EventHash. The tree is the Merkle Tree Hash of RFC 6962 §2.1 over the ordered list of leaf inputs: leaf prefix `0x00`, internal-node prefix `0x01`, and a split at the largest power of two smaller than the number of leaves. An odd node is never duplicated. The list keeps the producer's order. An empty batch is not anchored (§7.1).

```python
import hashlib
from typing import List


def leaf_hash(leaf_input: bytes) -> bytes:
    """RFC 6962 §2.1 leaf hash: SHA-256(0x00 || leaf_input)"""
    return hashlib.sha256(b"\x00" + leaf_input).digest()


def node_hash(left: bytes, right: bytes) -> bytes:
    """RFC 6962 §2.1 internal node hash: SHA-256(0x01 || left || right)"""
    return hashlib.sha256(b"\x01" + left + right).digest()


def split_point(n: int) -> int:
    """Largest power of two smaller than n, for n >= 2"""
    k = 1
    while k * 2 < n:
        k *= 2
    return k


def merkle_root(leaf_inputs: List[bytes]) -> bytes:
    """RFC 6962 §2.1 Merkle Tree Hash over an ordered, nonempty list"""
    n = len(leaf_inputs)
    if n == 0:
        raise ValueError("an empty batch is not anchored")
    if n == 1:
        return leaf_hash(leaf_inputs[0])
    k = split_point(n)
    return node_hash(merkle_root(leaf_inputs[:k]), merkle_root(leaf_inputs[k:]))


def leaf_inputs_from_event_hashes(event_hashes: List[str]) -> List[bytes]:
    """Decode each EventHash (hex digest) to its digest bytes, in batch order"""
    return [bytes.fromhex(h) for h in event_hashes]
```

> **Open points of W-04.** (1) The v1.2 example applies `bytes.fromhex` to the EventHash string. That fails for the algorithm-prefixed form (`sha256:` followed by 64 hex characters) described in the v1.2 schema. Reading the leaf input as the 32 decoded digest bytes is the candidate in VCP-CP-2026-004 §3.3 and is not adopted. (2) No tree-scheme identifier is assigned. The unadopted byte-contract candidate v0 uses the research label `rfc6962-sha256-digest-leaf-v0`. (3) No normative vectors exist yet. The examples in this section were run against the RFC 6962 vectors of that candidate (`proposals/integrity-2026-10-24/byte-contract-candidate-v0/data/merkle-vectors.jsonl`): all 68 tree sizes in the file (1 to 64, 65, 127, 128 and 129) and all 2,529 indexed paths agree. That is a first-party check against first-party vectors, not a release vector set and not an independent reproduction.

#### 6.2.2 Merkle Root (REQUIRED)

Every batch of VCP events MUST produce a Merkle Root that is externally anchored according to the tier requirements.

```python
def get_merkle_root(event_hashes: List[str]) -> str:
    """
    Get the Merkle root as hex string

    REQUIRED for external anchoring
    """
    return merkle_root(leaf_inputs_from_event_hashes(event_hashes)).hex()
```

#### 6.2.3 Audit Path Generation (REQUIRED)

Implementations MUST be able to generate audit paths for individual event verification.

An audit path is the list of sibling hashes of RFC 6962 §2.1.1, from the leaf towards the root. It carries no left or right flags. A verifier checks it with the leaf index and the tree size, following RFC 9162 §2.1.3.2. A generic tree-depth bound or caller-supplied left/right flags is not a substitute for the size-aware check.

```python
def audit_path(leaf_inputs: List[bytes], index: int) -> List[bytes]:
    """RFC 6962 §2.1.1 audit path for the leaf at a zero-based index"""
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
    """RFC 9162 §2.1.3.2 inclusion check using the leaf index and tree size"""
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

---

### 6.3 Layer 3: External Verifiability

#### 6.3.1 Digital Signatures (REQUIRED)

All VCP events MUST be digitally signed.

| SignAlgo Enum | Use Case | Key Size | Performance | Quantum-Resistant | Status (§1.5.1) |
|---------------|----------|----------|-------------|-------------------|-----------------|
| **ED25519** | Default | 256-bit | Fastest | No | DEFAULT |
| **ECDSA_SECP256K1** | Bitcoin compatibility | 256-bit | Fast | No | SUPPORTED |
| **RSA_2048** | Legacy systems | 2048-bit | Slow | No | DEPRECATED |
| **DILITHIUM2** | Testing and hybrid deployments | 1,312-byte public key (2,420-byte signature) | Medium | Yes | EXPERIMENTAL |
| **FALCON512** | Testing and hybrid deployments | 897-byte public key | Fast | Yes | EXPERIMENTAL |

> **NOTE on Quantum Resistance**: Post-quantum mechanisms are OPTIONAL. DILITHIUM2 and FALCON512 are EXPERIMENTAL (§1.5.1): available for testing and for hybrid (classical + PQC) deployments, and not a certification requirement.

> **[W-10 · CANDIDATE · Class P · VCP-CP-2026-007 A-5]** v1.2 showed both post-quantum values as "Future (reserved)", gave a signature size for `DILITHIUM2` and a public-key size for `FALCON512` in one "Key Size" column. The sizes above are those of ML-DSA-44 and Falcon-512. This table does not settle how the registry values map to final FIPS parameter sets or select an FN-DSA encoding. No algorithm is added or removed.

> **Open (OI-4, OI-5):** "All VCP events MUST be digitally signed" stands, but v1.2 defines only the Merkle-root signature below. The bytes an event signature covers are defined only in v1.0 §6.2.2. The Ed25519 verification rule (cofactored or cofactorless; small-order and non-canonical keys) is not specified. No text is proposed here.

```python
def sign_merkle_root(merkle_root: str, private_key: bytes, algo: str = "ED25519") -> str:
    """
    Sign the Merkle root for external anchoring
    
    REQUIRED for all VCP implementations
    """
    if algo == "ED25519":
        signing_key = Ed25519SigningKey(private_key)
        signature = signing_key.sign(bytes.fromhex(merkle_root))
        return base64.b64encode(signature).decode()
    else:
        raise ValueError(f"Unsupported signature algorithm: {algo}")
```

> **Notice on AnchorRecord coverage — [W-02 · UNDER REVIEW · Class P / S · VCP-CP-2026-003 §4]** Proposed wording, line breaks removed, from the text pinned for review (commit `161974a31a445b5e8f6049404d39b110a240d72a`). Not adopted.
>
> Validity of the example's root signature does not establish the authenticity of the other AnchorRecord fields. Claims based on count, endpoints, or policy need an explicit authenticated binding. The general requirement to sign events and the optional SCITT encoding do not specify that this particular signature covers the full record. An implementation with separately signed metadata is outside this root-only demonstration until its binding is examined.

#### 6.3.2 Timestamps (REQUIRED)

VCP requires dual-format timestamps for maximum compatibility:

```json
{
  "TimestampISO": "2025-12-25T12:00:00.123456789Z",
  "TimestampInt": 1766664000123456789
}
```

> **[W-08 · CANDIDATE · Class P · VCP-CP-2026-007 A-2]** The v1.2 integer `1735128000123456789` denotes 2024-12-25T12:00:00.123456789Z, not the 2025 ISO value beside it. The integer above agrees with the ISO value. It is larger than 2^53 and is not exactly representable as an IEEE 754 binary64 number, which is the case the notice in §6.1.1 describes.

> **Precision vs. Accuracy**: This specification distinguishes timestamp resolution from clock accuracy. Nanosecond-resolution timestamps represent the storage format capability, while actual clock accuracy is explicitly recorded in the ClockSyncStatus field and enforced per tier.

#### 6.3.3 External Anchoring (REQUIRED - Changed in v1.1)

**CRITICAL CHANGE**: External Anchoring is REQUIRED for all tiers to achieve externally verifiable integrity.

For Silver tier, lightweight or delegated anchoring mechanisms are explicitly acceptable and expected. The requirement ensures that even the simplest VCP implementation provides third-party verifiable proof of integrity.

| Tier | Frequency | Anchor Target | Proof Type |
|------|-----------|---------------|------------|
| **Platinum** | 10 minutes | Blockchain (Ethereum, etc.) or RFC 3161 TSA | Full Merkle proof |
| **Gold** | 1 hour | RFC 3161 TSA or attested database | Merkle root + audit path |
| **Silver** | 24 hours | Public timestamping service or attested database | Merkle root only |

##### Acceptable Anchor Targets

| Target Type | Description | Tier Applicability |
|-------------|-------------|-------------------|
| **Public Blockchain** | Ethereum, Bitcoin, etc. | Platinum |
| **RFC 3161 TSA** | Qualified Time Stamp Authority | Platinum, Gold |
| **Attested Database** | Database with third-party attestation | Gold, Silver |
| **Public Timestamping Service** | Free/public services (e.g., OpenTimestamps) | Silver |

##### Attested Database Requirements (NEW in v1.1)

For "Attested Database" to qualify as an anchor target, it MUST meet the following minimum criteria:

| Criterion | Requirement | Verification |
|-----------|-------------|--------------|
| **Third-Party Audit** | Annual audit by independent party | Audit report available |
| **Tamper Detection** | Cryptographic integrity checks (hash chain, Merkle, or equivalent) | Technical documentation |
| **Access Controls** | Role-based access with audit logging | SOC 2 Type II or equivalent |
| **Retention Policy** | Data retention ≥ regulatory minimum (typically 7 years) | Policy documentation |
| **Availability SLA** | ≥ 99.9% uptime commitment | SLA documentation |

> **NOTE**: "Public Timestamping Service" (Silver tier) has no attestation requirement but provides weaker assurance. For regulatory use cases, Attested Database or higher is recommended.

##### Attested Database Examples (Non-Exhaustive)

| Example | Attestation Level | Notes |
|---------|------------------|-------|
| Azure SQL Ledger + SOC 2 | High | Cryptographic verification built-in |
| Google Cloud Spanner + SOC 2 | High | Distributed database with audit trail |
| Self-hosted PostgreSQL + annual crypto audit | Medium | Requires third-party hash verification |
| Internal database without attestation | **Not acceptable** | Does not meet "Attested" criteria |

For detailed attestation acceptance criteria, see: **VSO-CAB-REQ-001** (published under the title "CAB Accreditation Requirements"; VSO approval of a CAB is not accreditation in the ISO/IEC 17000 sense, see §9.2)

> **[W-12, W-14 · CANDIDATE · Class P]** The v1.2 example "AWS QLDB + SOC 2 Type II" is removed: AWS QLDB reached end of support on 2025-07-31 (v1.2 known issues). A product name together with a SOC 2 report does not by itself document the cryptographic integrity mechanism that the criteria above require.
>
> **Open (OI-9):** An attested database is not among the anchor-target classes of VAP v1.2 INT-006. The tables above limit an RFC 3161 TSA to Platinum and Gold while the Silver options below include FreeTSA. RFC 3161 protocol support and legally qualified time-stamp status are distinct. No target is accepted or rejected by this note.

##### Anchor Target Unavailability (NEW in v1.1)

Implementations MUST handle anchor target unavailability:

| Scenario | Required Action |
|----------|-----------------|
| **Temporary outage** | Queue anchoring requests; retry with exponential backoff |
| **Permanent discontinuation** | Migrate to alternative anchor target within 30 days |
| **Anchor verification failure** | Retain local AnchorRecord copy as backup proof |

Implementations SHOULD maintain a local complete copy of all AnchorRecords to enable verification even if the original anchor target becomes unavailable.

##### Anchoring Record Schema

```json
{
  "AnchorRecord": {
    "MerkleRoot": "string",           // REQUIRED: Hex-encoded root
    "Signature": "string",            // REQUIRED: Base64-encoded signature
    "SignAlgo": "ED25519",            // REQUIRED: Signature algorithm
    "Timestamp": "int64",             // REQUIRED: Anchor time
    "AnchorTarget": {
      "Type": "enum",                 // BLOCKCHAIN | TSA | DATABASE | PUBLIC_SERVICE
      "Identifier": "string",         // Chain ID, TSA URL, etc.
      "Proof": "string"               // Transaction hash, TSA token, etc.
    },
    "EventCount": "int32",            // Number of events in batch
    "FirstEventID": "uuid",           // First event in batch
    "LastEventID": "uuid",            // Last event in batch
    "PolicyID": "string"              // Reference to Policy Identification
  }
}
```

> The AnchorRecord above is annotated pseudo-JSON; no machine-readable schema is published (OI-10). Its `Signature` covers the Merkle root only. `EventCount`, `FirstEventID`, `LastEventID`, `PolicyID` and `Timestamp` are not covered by it (notice in §6.3.1).

##### Silver Tier Anchoring Options

For Silver tier implementations with limited infrastructure, the following simplified anchoring options are acceptable:

1. **OpenTimestamps**: Free, Bitcoin-backed timestamping
2. **FreeTSA**: Free RFC 3161 compliant service
3. **OriginStamp**: Commercial service with free tier
4. **Self-hosted with attestation**: Database with periodic third-party audit

```python
def anchor_silver_tier(merkle_root: str, signature: str) -> AnchorRecord:
    """
    Example: Silver tier anchoring with OpenTimestamps
    """
    import opentimestamps
    
    # Create timestamp
    timestamp = opentimestamps.create_timestamp(bytes.fromhex(merkle_root))
    
    return AnchorRecord(
        merkle_root=merkle_root,
        signature=signature,
        anchor_target={
            "type": "PUBLIC_SERVICE",
            "identifier": "opentimestamps.org",
            "proof": timestamp.serialize().hex()
        }
    )
```

---

### 6.4 Security Object Schema (Updated in v1.1)

```json
{
  "Security": {
    "Version": "1.1",
    "EventHash": "string",            // REQUIRED: SHA-256 of canonical event
    "PrevHash": "string",             // OPTIONAL: Hash of previous event (v1.1 change)
    "HashAlgo": "SHA256",             // REQUIRED: Hash algorithm used
    "Signature": "string",            // REQUIRED: Base64-encoded signature
    "SignAlgo": "ED25519",            // REQUIRED: Signature algorithm
    "MerkleRoot": "string",           // REQUIRED: Current batch Merkle root
    "MerkleIndex": "int32",           // REQUIRED: Position in Merkle tree
    "AnchorReference": "string"       // REQUIRED: Reference to anchor record
  }
}
```

#### 6.4.1 Field Requirements by Version

| Field | v1.0 | v1.1 | Notes |
|-------|------|------|-------|
| EventHash | REQUIRED | REQUIRED | No change |
| PrevHash | REQUIRED (except INIT) | **OPTIONAL** | Relaxed in v1.1 |
| HashAlgo | REQUIRED | REQUIRED | No change |
| Signature | REQUIRED | REQUIRED | No change |
| SignAlgo | REQUIRED | REQUIRED | No change |
| MerkleRoot | OPTIONAL (Gold/Platinum) | **REQUIRED** | Strengthened in v1.1 |
| MerkleIndex | OPTIONAL | **REQUIRED** | New in v1.1 |
| AnchorReference | OPTIONAL | **REQUIRED** | Strengthened in v1.1 |

### 6.5 Optional Detached Witness for Retained Evidence (proposed for v1.3)

> **[W-03 · UNDER REVIEW · Class M · VCP-CP-2026-008]** Public review opened on 2026-12-13 at 06:41 UTC and closes no earlier than 2027-01-12 06:41 UTC. No decision exists. Until an accepted decision record is merged, nothing in this section or in Appendix G is a requirement or an option of VCP.

The proposal lets an evidence holder issue a new, separately verifiable statement about a preserved batch. The statement is carried in an envelope kept outside the original event, AnchorRecord and receipt, and it leaves every historical verification result as it was. A reader that does not implement the proposal is unaffected, and the absence of an envelope leaves the evaluation of the source unchanged.

The proposal states its own limit: the witness asserts what its signer committed at the time of the new statement. It cannot confer an earlier signature, an external timestamp, a completeness property or a missing authorization on the source.

The proposed text is reproduced in Appendix G from the pinned proposal. The pinned file prevails over the reproduction.

Open before any release (proposal §5 and the first-party review comment of 2026-12-13 on issue #54): no annex number, closed schema or native test vectors exist; the relation to evidence renewal and the reference to an earlier witness; the fixed use of SHA-256, which means the profile is not a hash-renewal mechanism; the Ed25519 acceptance rule (OI-4); and the vocabulary for results.

---

## 7. Implementation Guidelines

*[Section 7 largely unchanged from v1.0, with updates for three-layer architecture; see §1.9]*

### 7.1 Minimum Viable Implementation by Tier

#### 7.1.1 Silver Tier Minimum

```python
class SilverTierVCP:
    """
    Minimum viable Silver tier implementation
    
    REQUIRED:
    - EventHash calculation
    - Merkle Tree construction (daily)
    - Digital signature
    - External anchor (daily)
    
    OPTIONAL:
    - Hash chain (PrevHash)
    """
    
    def __init__(self, private_key: bytes, policy_id: str):
        self.private_key = private_key
        self.policy_id = policy_id
        self.pending_events = []
        self.last_anchor_time = None
    
    def log_event(self, header: dict, payload: dict) -> dict:
        # Calculate EventHash (REQUIRED)
        event_hash = calculate_event_hash(header, payload)
        
        # Create security object (no PrevHash - OPTIONAL)
        security = {
            "Version": "1.1",
            "EventHash": event_hash,
            "HashAlgo": "SHA256",
            "SignAlgo": "ED25519"
        }
        
        event = {
            "Header": header,
            "Payload": payload,
            "Security": security,
            "PolicyIdentification": {
                "PolicyID": self.policy_id,
                "ConformanceTier": "SILVER"
            }
        }
        
        # Sign event (REQUIRED)
        event["Security"]["Signature"] = sign_event(event_hash, self.private_key)
        
        self.pending_events.append(event)
        return event
    
    def anchor_batch(self) -> AnchorRecord:
        """
        REQUIRED: Must be called at least daily for Silver tier
        """
        if not self.pending_events:
            return None
        
        # Build Merkle tree (REQUIRED)
        event_hashes = [e["Security"]["EventHash"] for e in self.pending_events]
        merkle_root = get_merkle_root(event_hashes)
        
        # Sign Merkle root (REQUIRED)
        root_signature = sign_merkle_root(merkle_root, self.private_key)
        
        # External anchor (REQUIRED in v1.1)
        anchor = anchor_silver_tier(merkle_root, root_signature)
        
        # Update events with Merkle info
        for i, event in enumerate(self.pending_events):
            event["Security"]["MerkleRoot"] = merkle_root
            event["Security"]["MerkleIndex"] = i
            event["Security"]["AnchorReference"] = anchor.id
        
        self.pending_events = []
        self.last_anchor_time = time.time()
        
        return anchor
```

> **Notes on this example.** It calls `sign_event`, which this specification does not define (OI-5). It attaches `MerkleRoot`, `MerkleIndex` and `AnchorReference` after the batch is closed; these members are outside the EventHash input (§6.1.1). The Merkle call follows §6.2 of this draft (W-04, candidate).

---

## 8. Regulatory Compliance

*[Core requirements unchanged from v1.0; see §1.9. Informative; see §1.8]*

### 8.1 ClockSyncStatus Usage in Regulatory Context (NEW in v1.1)

VCP distinguishes between timestamp **precision** (storage format) and **accuracy** (clock synchronization). Regulatory evaluation should consider both:

#### 8.1.1 Interpreting ClockSyncStatus for Compliance

| ClockSyncStatus | Regulatory Interpretation | Applicable Standards |
|-----------------|--------------------------|---------------------|
| **PTP_LOCKED** | Authoritative timestamp; suitable for latency disputes | EU business-clock rules¹ (gateway-level) |
| **NTP_SYNCED** | Reliable timestamp; suitable for order sequencing | EU business-clock rules¹ (general), CAT Rule 613 |
| **BEST_EFFORT** | Indicative timestamp; not suitable for precise sequencing | Internal audit only |
| **UNRELIABLE** | Timestamp may be significantly inaccurate | Development/testing only |

¹ Articles 11–16 of Delegated Regulation (EU) 2025/1155 apply from 2 March 2026, when MiFID II RTS 25 (Delegated Regulation (EU) 2017/574) was repealed. v1.2 cited RTS 25 in this table.

> **[W-13 · CANDIDATE · Class P]** Citation updated as recorded in the v1.2 known issues (2026-11-20). The interpretations in the table are informative and are not a finding of compliance (§1.8).

#### 8.1.2 Example: Clock-Accuracy Illustration (written against the former RTS 25)

```
Event Log:
  Timestamp: 2025-12-25T10:30:00.123456789Z
  TimestampPrecision: NANOSECOND
  ClockSyncStatus: NTP_SYNCED

Assessment:
  ✓ Precision: Nanosecond (exceeds RTS 25 microsecond requirement)
  ✓ Accuracy: NTP synced (~1ms) - acceptable for general trading
  ⚠ Note: For gateway timestamps, PTP_LOCKED may be required
```

> This example was written against MiFID II RTS 25, which has been repealed. It has not been re-checked against Articles 11–16 of Delegated Regulation (EU) 2025/1155 and is not a current compliance assessment.

#### 8.1.3 Accuracy Degradation Handling

When ClockSyncStatus degrades (e.g., NTP_SYNCED → BEST_EFFORT), implementations SHOULD:

1. Log a SNC (Clock Sync) event with the status change
2. Continue logging events with the degraded status
3. Alert operations team for remediation
4. Document the degradation period for regulatory inquiry

> **Open (OI-1):** `SNC` is in the inherited v1.0 registry but not in the v1.2 schema `EventType` enum, so an `SNC` event fails validation against that schema.

---

## 9. Testing Requirements

### 9.1 Conformance Test Suite (Updated for v1.1)

#### 9.1.1 Tier Requirements Matrix

| Test Category | Silver | Gold | Platinum |
|--------------|--------|------|----------|
| Schema Validation | Required | Required | Required |
| UUID v7 Format | Required | Required | Required |
| Timestamp (MILLISECOND) | Required | Required | Required |
| Timestamp (MICROSECOND) | Optional | Required | Required |
| Timestamp (NANOSECOND) | Optional | Optional | Required |
| EventHash Calculation | Required | Required | Required |
| Hash Chain (PrevHash) | **Optional** | **Optional** | **Optional** |
| Digital Signature | Required | Required | Required |
| Merkle Tree Construction | Required | Required | Required |
| Merkle Proof Verification | Required | Required | Required |
| **External Anchor** | **Required** | **Required** | **Required** |
| **Policy Identification** | **Required** | **Required** | **Required** |
| Clock Sync (BEST_EFFORT) | Required | Required | Required |
| Clock Sync (NTP_SYNCED) | Optional | Required | Required |
| Clock Sync (PTP_LOCKED) | Optional | Optional | Required |

> **CHANGES FROM v1.0**:
> - Hash Chain: Changed from Required to Optional for all tiers
> - External Anchor: Changed from Optional/Recommended/Required to Required for all tiers
> - Policy Identification: New requirement for all tiers

> **NOTE on Merkle Proof Verification for Silver Tier**: For Silver tier, "Merkle Proof Verification" refers to the ability to verify that a given EventHash is included in the anchored Merkle Root (batch-level verification). Per-event audit path **storage** MAY be omitted; however, implementations MUST retain sufficient data to **generate audit paths on-demand** when requested for audit or regulatory inquiry. Gold and Platinum tiers MUST support full per-event audit path generation and storage.

#### 9.1.2 Critical Tests

Some tests are marked **CRITICAL**. Any failure in a critical test results in automatic certification failure.

Critical tests in v1.1:

| Test ID | Description | v1.0 | v1.1 |
|---------|-------------|------|------|
| SCH-001 | Event structure validation | Critical | Critical |
| UID-001 | UUID v7 format | Critical | Critical |
| HCH-001 | Genesis event prev_hash | Critical | **Removed** |
| HCH-003 | Hash calculation algorithm | Critical | Critical (EventHash only) |
| SIG-001 | Signature algorithm compliance | Critical | Critical |
| **MKL-001** | Merkle tree construction | - | **Critical (New)** |
| **MKL-002** | Merkle proof verification | - | **Critical (New)** |
| **ANC-001** | External anchor presence | - | **Critical (New)** |
| **POL-001** | Policy Identification | - | **Critical (New)** |

> **Open (OI-8):** The table above has columns for v1.0 and v1.1 only. No test identifiers or acceptance criteria are published for the strengthened RECOVERY constraints and the anchor-continuity obligations of v1.2 (Annex §1, §7), and this draft adds none for v1.3. Schema fixtures and an SDK verifier are not a substitute for a certification matrix.

#### 9.1.3 Non-Critical Tests (NEW in v1.1)

Non-critical tests do not cause automatic certification failure but are reported in the certification report. Repeated non-critical failures may affect certification renewal.

| Test ID | Description | Silver | Gold | Platinum | Notes |
|---------|-------------|--------|------|----------|-------|
| **HCH-002** | Hash chain enabled (PrevHash) | Optional | Recommended | Recommended | For RTS25/CAT alignment |
| **ANC-002** | Anchoring delay threshold | Warning >24h | Warning >1h | Warning >10min | Violation at 2x threshold |
| **ANC-003** | Anchor target availability | Check | Check | Check | Backup anchor recommended |
| **CLK-001** | Clock sync status consistency | Report | Verify NTP | Verify PTP | See Section 8.1 |
| **XREF-001** | Cross-reference ID uniqueness | Optional | Optional | Optional | If VCP-XREF enabled |
| **XREF-002** | Cross-reference reconciliation | Optional | Optional | Optional | If VCP-XREF enabled |

> **NOTE on HCH-002**: While PrevHash is OPTIONAL in v1.1, implementations targeting regulatory use cases (the EU business-clock rules in Articles 11–16 of Delegated Regulation (EU) 2025/1155, formerly MiFID II RTS 25; SEC CAT Rule 613) SHOULD enable hash chain linking. Gold and Platinum tier implementations are RECOMMENDED to enable this feature.

### 9.2 Certification Governance

> **[W-12 · CANDIDATE · Class P]** v1.2 described CABs as "VSO-accredited". VSO approval of a CAB is not accreditation in the ISO/IEC 17000 sense (v1.2 known issues, 2026-10-25). The roles are unchanged.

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

---

## 10. Migration

### 10.1 Backward Compatibility

The following table is the v1.0 to v1.1 statement as published. It needs separate assessment against the divergences listed in §10.5 (W-07).

VCP v1.1 is described as backward compatible with v1.0:

| v1.0 Feature | v1.1 Behavior |
|--------------|---------------|
| Events with PrevHash | Fully supported, continues to work |
| Events without External Anchor | **Must add anchoring** (grace period available) |
| Events without Policy ID | **Must add Policy ID** (grace period available) |

### 10.2 Migration Steps

#### For Silver Tier Implementations

1. **Add External Anchoring** (REQUIRED)
   - Implement daily Merkle root anchoring
   - Choose anchor target (OpenTimestamps recommended for simplicity)
   - Update Security object with MerkleRoot and AnchorReference

2. **Add Policy Identification** (REQUIRED)
   - Define PolicyID for your implementation
   - Add PolicyIdentification to all events

3. **Optional: Remove Hash Chain**
   - If hash chain adds complexity, it can now be removed
   - Set PrevHash to null or omit entirely

#### For Gold/Platinum Tier Implementations

1. **Update External Anchoring**
   - Ensure anchoring meets frequency requirements
   - Add AnchorReference to Security object

2. **Add Policy Identification** (REQUIRED)
   - Define PolicyID for your implementation
   - Add PolicyIdentification to all events

3. **Update Conformance Tests**
   - Remove HCH-001 (Genesis prev_hash) from critical tests
   - Add MKL-001, MKL-002, ANC-001, POL-001 to test suite

### 10.3 Grace Period

> **[W-09 · CANDIDATE · Class P · VCP-CP-2026-007 A-4]** The dates below have passed. The table is kept as a historical record of the v1.1 transition. It is not a current certification decision, and this draft sets no replacement deadline.

Implementations had the following grace period to comply with v1.1:

| Requirement | Grace Period | Hard Deadline |
|-------------|--------------|---------------|
| External Anchor (Silver) | 6 months | 2026-06-25 |
| Policy Identification | 3 months | 2026-03-25 |
| Merkle fields in Security | 3 months | 2026-03-25 |

After the hard deadline, VCP v1.0-only implementations will not receive VC-Certified status.

### 10.4 Migration from v1.1 to v1.2

> **[W-07 · CANDIDATE · Class P · VCP-CP-2026-007 A-3]** v1.2 stated here that it "introduces no breaking changes" and that "all v1.1 events remain valid v1.2 events". Those sentences are withdrawn. The v1.2 schema does not accept every earlier event type or header layout, and the migration from the untagged pre-GA ERASURE encoding is explicitly breaking (Annex §3.4.3). The certification steps below are unchanged.

To obtain **VC-Certified v1.2**, implementations must additionally:

1. **Adopt VCP-RECOVERY constraints** (REQUIRED) — enforce tier-specific SKIP / REBUILD / MERGE / CHECKPOINT bounds and Emergency Override approval (Annex §1).
2. **Document anchor continuity** (REQUIRED) — declare a fallback anchor target and failover procedure (Annex §7).
3. **Optionally adopt** ERASURE (GDPR), SCITT alignment fields, and multi-actor XREF as needed (Annex §3, §5, §9).

Original signed records are preserved and evaluated in their original version and policy context. They are not rewritten to satisfy a later schema.

### 10.5 Version Compatibility Matrix

> **[W-07 · CANDIDATE · Class P · VCP-CP-2026-007 A-3]** The v1.2 tables said "Full" for every earlier producer against a v1.2 consumer and for every earlier proof against a v1.2 verifier. The tables below replace them. They separate four questions that v1.2 merged: verification of historical records, production of new records, schema validity, and certification. Annex §4.3 and §4.4 carry the same broad statements; under §1.7 the annex outranks this text, so those annex statements need their own erratum.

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
| v1.2 producer that copied the former Merkle examples | Diverges from §6.2.1 ("MUST follow RFC 6962"). New batches follow §6.2; earlier batches are preserved |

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

---

## 11. Appendices

*[Appendices A to C unchanged from v1.0; see §1.9]*

### Appendix D: Three-Layer Architecture Summary (NEW)

```
┌─────────────────────────────────────────────────────────────┐
│  VCP v1.1 Three-Layer Architecture                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  "Verify, Don't Trust"                                      │
│                                                             │
│  Layer 3: EXTERNAL VERIFIABILITY                           │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ • Signature: REQUIRED                               │   │
│  │ • Timestamp: REQUIRED                               │   │
│  │ • External Anchor: REQUIRED (Tier-dependent freq)   │   │
│  │                                                     │   │
│  │ → Third-party can verify without trusting producer  │   │
│  └─────────────────────────────────────────────────────┘   │
│                           │                                 │
│                           ▼                                 │
│  Layer 2: COLLECTION INTEGRITY ← Core for external verifiability   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ • Merkle Tree (RFC 6962): REQUIRED                  │   │
│  │ • Merkle Root: REQUIRED                             │   │
│  │ • Audit Path: REQUIRED                              │   │
│  │                                                     │   │
│  │ → Commits to the ordered events of a batch          │   │
│  └─────────────────────────────────────────────────────┘   │
│                           │                                 │
│                           ▼                                 │
│  Layer 1: EVENT INTEGRITY                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ • EventHash: REQUIRED                               │   │
│  │ • PrevHash (hash chain): OPTIONAL                   │   │
│  │                                                     │   │
│  │ → Integrity of each individual event                │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Appendix E: Post-Quantum Cryptography Migration Guidance (Non-Normative)

This appendix provides non-binding guidance for implementations planning post-quantum cryptography (PQC) migration. These recommendations are informational and do not constitute requirements of this version.

> **[W-10 · CANDIDATE · Class P · VCP-CP-2026-007 A-5]** The v1.2 text said "v1.1 requirements" here and listed `DILITHIUM3` in E.2. `DILITHIUM3` is not a registered SignAlgo value (§1.5.1), so that row is removed; no replacement value is assigned. The optional fields in this appendix do not define signature coverage, removal of a signature set, selection of a trusted algorithm policy or renewal of existing evidence (v1.2 known issues, 2026-12-05).

#### E.1 Dual Signature Strategy

During the PQC transition period, implementations MAY use dual signatures to maintain backward compatibility while adding quantum resistance:

```json
{
  "Security": {
    "Signature": "base64(Ed25519_signature)",
    "SignAlgo": "ED25519",
    "PQCSignature": "base64(Dilithium2_signature)",
    "PQCSignAlgo": "DILITHIUM2"
  }
}
```

#### E.2 Recommended Algorithm Combinations

| Use Case | Classical | Post-Quantum | Notes |
|----------|-----------|--------------|-------|
| **Standard** | ED25519 | DILITHIUM2 | Balanced security/performance |
| **Compact** | ED25519 | FALCON512 | Smaller signatures |

#### E.3 AnchorRecord PQC Extension

For external anchoring with PQC, extend the AnchorRecord schema:

```json
{
  "AnchorRecord": {
    "MerkleRoot": "string",
    "Signature": "string",
    "SignAlgo": "ED25519",
    "PQCSignature": "string",
    "PQCSignAlgo": "DILITHIUM2",
    "Timestamp": "int64",
    "AnchorTarget": { ... }
  }
}
```

#### E.4 Migration Timeline Recommendation

| Phase | Timeline | Action |
|-------|----------|--------|
| **Preparation** | 2025-2026 | Implement dual-signature capability |
| **Hybrid** | 2027-2029 | Deploy dual signatures in production |
| **Transition** | 2030+ | Phase out classical-only signatures |

> **NOTE**: This timeline is advisory. Actual migration should be aligned with NIST PQC standardization progress and regulatory guidance.

---

### Appendix F: Sidecar Architecture Reference (NEW in v1.1)

VCP is designed as a **sidecar** component that runs alongside existing trading systems without requiring modifications to core trading logic or infrastructure.

#### F.1 Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        EXISTING TRADING INFRASTRUCTURE                       │
│                          (NO MODIFICATIONS REQUIRED)                         │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│  │  Trading    │    │   Risk      │    │   Order     │    │   Market    │  │
│  │  Algorithm  │    │  Management │    │  Management │    │    Data     │  │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘    └──────┬──────┘  │
│         │                  │                  │                  │         │
│         └──────────────────┴────────┬─────────┴──────────────────┘         │
│                                     │                                       │
│                            [Event Stream / API]                             │
│                                     │                                       │
├─────────────────────────────────────┼───────────────────────────────────────┤
│                                     │                                       │
│                                     ▼                                       │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                         VCP SIDECAR                                  │   │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌────────────┐  │   │
│  │  │   Event     │  │  Canonical  │  │   Merkle    │  │  External  │  │   │
│  │  │  Capture    │→ │  Transform  │→ │    Tree     │→ │  Anchor    │  │   │
│  │  │             │  │  + Hash     │  │  Builder    │  │  Service   │  │   │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └────────────┘  │   │
│  │         │                                                ↓          │   │
│  │         │         ┌─────────────┐              ┌────────────────┐   │   │
│  │         └────────→│   Local     │              │   Blockchain   │   │   │
│  │                   │  Storage    │              │   / TSA        │   │   │
│  │                   └─────────────┘              └────────────────┘   │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                             │
│                              VCP LAYER                                      │
└─────────────────────────────────────────────────────────────────────────────┘
```

#### F.2 Integration Patterns

##### Pattern A: API Interception (Recommended)

```
Trading System ──[REST/FIX]──> Broker
       │
       └──[Copy]──> VCP Sidecar ──> Audit Trail
```

- **Pros**: Zero latency impact on trading path
- **Cons**: Requires API access or network tap
- **Best for**: Gold/Platinum tier, latency-sensitive systems

##### Pattern B: In-Process Hook

```
┌─────────────────────────────────┐
│  Trading Application            │
│  ┌───────────┐  ┌────────────┐  │
│  │  Trading  │──│ VCP Hook   │  │──> Audit Trail
│  │  Logic    │  │ (Library)  │  │
│  └───────────┘  └────────────┘  │
└─────────────────────────────────┘
```

- **Pros**: Simplest integration, single deployment
- **Cons**: Adds in-process dependency
- **Best for**: Silver tier, MT4/MT5 EA integration

##### Pattern C: Message Queue Tap

```
Trading System ──> [Kafka/Redis] ──> Broker
                        │
                        └──> VCP Consumer ──> Audit Trail
```

- **Pros**: Decoupled, scalable, replay capability
- **Cons**: Requires message infrastructure
- **Best for**: Gold/Platinum tier, institutional systems

#### F.3 Platform-Specific Integration

| Platform | Integration Method | VCP Component |
|----------|-------------------|---------------|
| **MT4/MT5** | DLL + EA Hook | vcp-mql-bridge |
| **cTrader** | cBot Plugin | vcp-ctrader-plugin |
| **FIX Engine** | FIX Adapter | vcp-fix-sidecar |
| **Custom Algo** | REST/gRPC API | vcp-core-py / vcp-core-cpp |

#### F.4 Key Design Principles

| Principle | Description |
|-----------|-------------|
| **Non-invasive** | No changes to existing trading logic or database schema |
| **Fail-safe** | VCP failure must not impact trading operations |
| **Async-first** | Event capture should be asynchronous where possible |
| **Idempotent** | Duplicate event handling must be safe |
| **Recoverable** | Support replay and gap-fill after outages |

> **Critical**: VCP sidecar failure MUST NOT cause trading system failure. Implement circuit breakers and fallback modes.

#### F.5 Deployment Checklist

```
[ ] Event capture point identified
[ ] Network/API access confirmed
[ ] Storage provisioned (local + anchor target)
[ ] Clock synchronization configured (per tier requirements)
[ ] Failover/recovery procedures documented
[ ] Performance impact measured (<1% latency overhead target)
[ ] Key management procedures established
```

---

### Appendix G: Optional Detached Witness — Proposed Text (VCP-CP-2026-008, under review)

> **[W-03 · UNDER REVIEW · Class M]** Sections G.1 to G.4 reproduce sections 1 to 4 of the proposal as pinned for public review: commit `a47ab58df57993f8567a130ceabd9b257ee91d28`, file `proposals/integrity-split-2026-12-13/VCP-CP-2026-008.md`, SHA-256 `5c08e5955d3dcea40ee6b61055a53e1bb22cef843daef48d2a24fb22cdfd02cb`. Only the four headings are renumbered; every other line is unchanged. The pinned file prevails. The text is not adopted. A substantive change to it would restart the review period.

#### G.1 Applicability

A holder MAY publish a detached witness envelope for a retained batch and target. Each issuance uses a unique StatementID. It MUST preserve the source and keep the envelope outside the original event, AnchorRecord and receipt. An existing reader need not parse this extension. Absence of the envelope MUST leave the source evaluation unchanged. A verifier that evaluates a supplied envelope MUST report its outcome separately, even when the source passes.

The witness asserts what its signer committed at the time of the new statement. It cannot confer an earlier signature, external timestamp, completeness guarantee or missing authorization on a source. Preserve original evidence, original reports and any recorded gaps. If only a subset survives, a holder MUST NOT issue the full-batch envelope defined here for that subset.

#### G.2 Objects and bytes

The profile identifier is `VCP-CP008-WITNESS-1` for this proposal. It fixes SHA-256, pure Ed25519 and UTF-8 [JCS](https://www.rfc-editor.org/rfc/rfc8785.html). A different suite requires a distinct reviewed profile. All objects are closed. Every listed member is required. Duplicate keys, malformed Unicode, default insertion, normalization, type coercion and unknown members are forbidden. Identifiers are nonempty JSON strings compared exactly. Digests are 64 lowercase hexadecimal characters. Raw evidence and policy files are hashed byte for byte without JSON parsing.

Define `frame(label, value)` as the ASCII bytes of `VCP-CP008-WITNESS-1/` followed by the ASCII label, one zero byte and JCS(value), with no trailing newline. Define `D(label, value)` as lowercase hex SHA-256 of that frame.

**SourceManifest.** This object contains exactly `Entries` and `BatchArtifacts`. Entries is a nonempty array in original batch order. Each entry contains exactly `EventID`, `RecordDigest` and `Signatures`. RecordDigest commits the exact stored event bytes. Signatures lists the original signature artifacts in source-profile order, including the original approval material when separate. BatchArtifacts lists the source AnchorRecord, receipts and any other retained batch-level evidence in source-profile order. Each array element in Signatures and BatchArtifacts is an object with exactly `Role`, `ArtifactID` and `Digest`. Role and ArtifactID are identifiers. Reject duplicate artifact identities within an array. An empty array asserts no artifacts supplied in that category. It does not satisfy an independently required artifact. The new witness and its own receipt MUST NOT appear in this manifest.

**Statement.** The following rows define the complete member set.

| Fields | Rule |
|---|---|
| `Profile`, `StatementID`, `WitnessID`, `KeyID` | Exact profile above and three identifiers. Witness identity is distinct in meaning from producer identity. |
| `SourceProfile`, `ProducerID`, `StreamID`, `BatchID`, `TreeScheme` | Identifiers bound to the independently selected historical rules and batch. This profile covers one stream and one policy per batch. |
| `SourceRoot`, `ManifestDigest` | SourceRoot is the original 32-byte tree root in lowercase hex. ManifestDigest is D(`manifest`, SourceManifest). No new root may stand in for the old one. |
| `EventCount`, `FirstEventID`, `LastEventID` | Count is a decimal string in 1…2147483647. The two event IDs refer to the first and last entries. They coincide for a single entry. |
| `PolicyID`, `PolicyDigest` | Source policy identifier and SHA-256 of the exact historical policy bytes. |
| `ClaimedAtNs`, `TargetID` | Claimed Unix epoch nanoseconds in 0…9223372036854775807 and the intended external service identifier. |

Both decimal fields use ASCII digits only, with no leading zero except the single digit `0`. An unavailable source selection, ambiguous ordering, incomplete archive or unsupported historical root format precludes issuance under this profile. Retain the evidence for limited historical evaluation.

#### G.3 Signing, attachment and verification

1. The envelope contains exactly `Statement` and `Signature`. Sign frame(`sign`, Statement) with the authorized witness key. Signature is the canonical padded standard Base64 encoding of the 64 signature bytes without whitespace. Check exact spelling by decoding and re-encoding.
2. The external input is the **32 raw bytes** of SHA-256 over frame(`external`, envelope). A receipt remains detached. For a historical source with additional mandatory signature algorithms, preserve and check each under the historical policy. Check the authenticated target identity against TargetID and the committed bytes under an independently trusted service policy. A change of target requires a new StatementID and new signature. Retain the prior statement and the authorized relationship separately.
3. Resolve the key and its role, authorization interval and revocation evidence from an independent trust configuration. Check the signer under the configured time policy. ClaimedAtNs cannot supply its own trusted time. Check the signature, manifest digest and source policy digest.
4. Reconcile StreamID, BatchID, source scheme, original root, exact ordered list, count, endpoints and policy with the retained batch under the selected historical contract. Verify original signatures and approvals separately. A signature over the witness cannot stand in for any of these checks. A membership proof alone cannot validate the complete manifest.
5. A verifier MUST NOT select a historical interpretation by trying alternatives until one succeeds. Preserve differences between the source result, the witness signature, permission to sign, consistency with source data and external anchoring.

#### G.4 Observable outcomes

Report each applicable check as pass, fail or unassessed with its evidence reference. Record absence of the optional envelope separately. A required contradiction dominates unresolved checks in a summary, while each unresolved check remains visible. A full witness claim requires every check for that claim to pass. Report receipt identity, time and finality separately from the signed local assertion.

| Situation | Required effect |
|---|---|
| No witness supplied | Keep the historical result. Make no witness claim. |
| Source passes, witness signature fails | Preserve source pass. Report witness signature failure. |
| A valid witness covers different retained bytes | Report a binding failure even if key authorization passes. |
| Historical policy or full list unavailable | Leave the affected comparisons unassessed. A signature check may still succeed. |
| Required receipt absent or target contradicted | External claim unassessed for absence, failed for a confirmed mismatch. |
| Only a locally claimed time exists | Do not assert an independently established time. |

---

### Appendix H: Legacy Tree Construction of the v1.1 and v1.2 Examples (for historical verification only)

> **[W-04 · CANDIDATE]** This appendix keeps the former example code so that data produced with it can still be checked. It is not a construction for new batches.

The code below is the example published in v1.1 and v1.2 §6.2.1 and §6.2.3, unchanged. On an odd level it concatenates the last node with itself.

```python
def merkle_hash(data: bytes, leaf: bool = True) -> bytes:
    """
    RFC 6962 compliant Merkle tree hashing
    
    REQUIRED for all VCP implementations
    """
    if leaf:
        # Leaf nodes: 0x00 prefix
        return hashlib.sha256(b'\x00' + data).digest()
    else:
        # Internal nodes: 0x01 prefix
        return hashlib.sha256(b'\x01' + data).digest()


def build_merkle_tree(event_hashes: List[str]) -> MerkleTree:
    """
    Build RFC 6962 compliant Merkle tree from event hashes
    
    REQUIRED for all VCP implementations
    """
    # Convert hex strings to bytes
    leaves = [bytes.fromhex(h) for h in event_hashes]
    
    # Build tree with domain separation
    tree = []
    current_level = [merkle_hash(leaf, leaf=True) for leaf in leaves]
    tree.append(current_level)
    
    while len(current_level) > 1:
        next_level = []
        for i in range(0, len(current_level), 2):
            if i + 1 < len(current_level):
                combined = current_level[i] + current_level[i + 1]
            else:
                combined = current_level[i] + current_level[i]  # Duplicate odd node
            next_level.append(merkle_hash(combined, leaf=False))
        tree.append(next_level)
        current_level = next_level
    
    return MerkleTree(root=current_level[0], levels=tree)
```

```python
def generate_audit_path(tree: MerkleTree, leaf_index: int) -> List[str]:
    """
    Generate RFC 6962 audit path for a specific event
    
    REQUIRED for verification
    """
    path = []
    index = leaf_index
    
    for level in tree.levels[:-1]:  # Exclude root level
        sibling_index = index ^ 1  # XOR to get sibling
        if sibling_index < len(level):
            path.append({
                "hash": level[sibling_index].hex(),
                "position": "left" if sibling_index < index else "right"
            })
        index //= 2
    
    return path
```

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

## 12. References

### Standards
- **RFC 9562**: Universally Unique IDentifier (UUID) v7
- **RFC 8785**: JSON Canonicalization Scheme (JCS)
- **RFC 6962**: Certificate Transparency
- **RFC 9162**: Certificate Transparency Version 2.0
- **RFC 3161**: Time-Stamp Protocol (TSP)
- **IEEE 1588-2019**: Precision Time Protocol (PTP)
- **ISO 20022**: Universal financial industry message scheme
- **RFC 2119** and **RFC 8174** (BCP 14): requirement key words, used by §1.7
- **RFC 9943**: An Architecture for Trustworthy and Transparent Digital Supply Chains (SCITT; June 2026; formerly draft-ietf-scitt-architecture)
- **RFC 9942**: CBOR Object Signing and Encryption (COSE) Receipts (June 2026; formerly draft-ietf-cose-merkle-tree-proofs)
- **draft-kamimura-scitt-vcp**: A SCITT Profile for Verifiable Audit Trails in Algorithmic Trading: The VeritasChain Protocol (VCP) (revision -07, 2026-11-24; individual Internet-Draft, not adopted by a working group, no IETF standing)

### Regulations
- **MiFID II / MiFIR**: Markets in Financial Instruments Directive / Regulation (incl. 2024 MiFID III / MiFIR II review)
- **RTS 6 / RTS 24**: Regulatory Technical Standards (algorithmic trading organisational requirements; order record-keeping)
- **Delegated Regulation (EU) 2025/1155**, Articles 11–16: synchronisation of business clocks, applying from 2 March 2026; it repealed MiFID II RTS 25 (Delegated Regulation (EU) 2017/574) — https://eur-lex.europa.eu/eli/reg_del/2025/1155/oj
- **CAT Rule 613**: Consolidated Audit Trail
- **SEC Rule 17a-4 / 18a-6**: Electronic recordkeeping (WORM or audit-trail alternative; 2022 amendments)
- **GDPR**: General Data Protection Regulation (incl. Art. 17 right to erasure)
- **EU AI Act**: Regulation (EU) 2024/1689 (incl. Art. 12 record-keeping)

### Cryptography
- **FIPS 186-5**: Digital Signature Standard
- **FIPS 204**: Module-Lattice-Based Digital Signature Standard (ML-DSA)
- **NIST SP 800-208**: Recommendation for Stateful Hash-Based Signature Schemes (LMS/HSS and XMSS/XMSS-MT; distinct from the stateless SLH-DSA of FIPS 205)
- **RFC 8032**: Edwards-Curve Digital Signature Algorithm (EdDSA)

### Implementation
- **FIX Protocol**: Financial Information eXchange
- **SBE**: Simple Binary Encoding
- **FlatBuffers**: Memory Efficient Serialization Library
- **Apache Kafka**: Distributed Event Streaming
- **Redis Streams**: In-memory data structure store

### VSO Normative Annexes
- **VSO-SPEC-CHANGE-001**: VCP v1.2 Change Proposal — complete normative specification of all v1.2 changes (`spec/v1.2/VSO-SPEC-CHANGE-001.md`)
- A v1.3 annex for adopted Class M changes: number not assigned

### VSO Procedure and Decision Records
- **VCP-PROC-001**: VCP Change Control — Interim Procedure (`CHANGE-CONTROL.md`)
- **VCP-DR-2026-001**: decision record for VCP-CP-2026-001 (the procedure)
- **VCP-DR-2026-002**: decision record for VCP-CP-2026-002 (normative precedence)
- `decisions/REGISTER.md`: register of change proposals VCP-CP-2026-001 to VCP-CP-2026-009

> **[W-13 · CANDIDATE · Class E / P]** Reference entries updated as recorded in the v1.2 known issues. `FALCON512` is still described in §1.5.1 as "FN-DSA (FIPS 206, draft)"; whether FIPS 206 has been published in final form was not confirmed for this draft.

---

## Contact Information

**VeritasChain Standards Organization (VSO)**  
Website: https://veritaschain.org  
Email: standards@veritaschain.org  
GitHub: https://github.com/veritaschain  
Technical Support: support@veritaschain.org

---

## License

This specification is licensed under Creative Commons Attribution 4.0 International (CC BY 4.0).

You are free to:
- **Share**: Copy and redistribute the material in any medium or format
- **Adapt**: Remix, transform, and build upon the material

Under the following terms:
- **Attribution**: You must give appropriate credit to VSO

---

## Acknowledgments

The VeritasChain Protocol v1.1 was developed with valuable feedback from:
- Dick Brooks (IETF SCITT WG feedback on Policy Identification)
- Financial industry practitioners
- Regulatory compliance experts
- Cryptography researchers
- Open-source community contributors

Special thanks to the early adopters and beta testers who identified the logical inconsistency in v1.0's External Anchor requirements.

---

*End of VeritasChain Protocol (VCP) Specification v1.3 — Working Draft 1 (unadopted)*
