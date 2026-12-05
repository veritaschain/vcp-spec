# Long-term evidence preservation — CP-004 / CP-007 review inputs

**Recorded:** 5 December 2026 (JST). **Status:** informative, unadopted
first-party, AI-assisted static review. No new CP identifier, review period,
algorithm assignment or adoption decision.

**Baseline:** [VCP main at `03bbfe5f68ec9a81f32108146a3ebe43d0800541`](https://github.com/veritaschain/vcp-spec/tree/03bbfe5f68ec9a81f32108146a3ebe43d0800541).
Companion: [VAP renewal/registry preparation PR #97](https://github.com/veritaschain/vap-spec/pull/97)
(unmerged draft at preparation time). See also the current [VAP preparation
register](https://github.com/veritaschain/vap-spec/blob/main/proposals/CHANGE-002-CANDIDATES.md).
The frameworks have separate governance; neither decides the other's changes.

## 1. Observations and dependencies

| Location | Observation | Review route |
| --- | --- | --- |
| §6.1.1, §6.3.1, §6.4, §7.1 | Event signing is required but exact event-signature input is unspecified; the example signs decoded Merkle root bytes. Do not infer that no implementation signs events. | CP-004; existing SDK interpretation is not an adopted rule. |
| §6.3.3 AnchorRecord and Silver example | Root-only signature omits count, endpoints and PolicyID. The illustrative external timestamp request carries the root, not the signature or all metadata. A root inclusion/existence claim is narrower than historical attribution. | CP-003/004; SCITT/VCP -07 §9 item 2. |
| Appendix E.1–E.3, §1.5.1 | Optional PQC fields do not settle common signed-message coverage, protected suite, trusted key identity, or removal of a required signature. E.2 uses an unregistered DILITHIUM3 example. | CP-004 and separate registry/policy work; CP-007 for potential non-normative example correction. |
| §12 Cryptography | NIST SP 800-208 is *Recommendation for Stateful Hash-Based Signature Schemes*, not the generic title used in the reference. The FIPS 204 entry carries the pre-standard name "(Dilithium)". | CP-007 potential bibliography correction. |
| §6.3.1 SignAlgo table, "Key Size" column | `DILITHIUM2` is given as 2420 bytes and `FALCON512` as 897 bytes. For ML-DSA-44, 2,420 bytes is the signature size and the public key is 1,312 bytes; 897 bytes is the Falcon-512 public-key size, and its signature is about 666 bytes. The column mixes two quantities. Sizes were checked against the [Open Quantum Safe ML-DSA parameter table](https://openquantumsafe.org/liboqs/algorithms/sig/ml-dsa); the FIPS 204 PDF was not re-read, and FIPS 206 is not final. | CP-007 potential P correction of an informative table; the identifiers themselves belong to registry work. |
| Appendix E, opening paragraph | The v1.2 text says the recommendations "do not constitute v1.1 requirements". | CP-007 potential P correction. |
| §6.3.3 anchor tiers and target table | "Public Blockchain" names "Ethereum, Bitcoin, etc." as one class. Ethereum uses proof of stake, where finality is reached by validator votes ([ethereum.org, Gasper](https://ethereum.org/developers/docs/consensus-mechanisms/pos/gasper/)), which are signatures; a proof-of-work chain rests on accumulated work. The two do not give the same property once a signature algorithm fails. | Input to question 5 below; no target is added or removed here. |
| Annex §7; §6.3.3 | Target availability and retention do not establish how existing evidence is renewed before its signature, hash, timestamp or trust assumptions deteriorate. | Input to CP-004's migration discussion, with separate change classification before any renewal rule is adopted. |

The published -07 uses Receipts for inclusion only; its §9 item 6 leaves
entry-rule and trusted-service context open. Do not infer authenticated
position, tree size, consistency or time from a bare inclusion Receipt.
This note does not amend the existing receipt-context draft or PR #45.

## 2. Questions to resolve before candidate text

1. Specify original event bytes, signature input, signer/key identity and
   trusted policy; establish whether and how local event leaves cover the
   original signature, or a separately authenticated association. Determine
   precisely which AnchorRecord fields the producer signs and which signed
   statement/signature material is externally committed. Avoid a circular
   commitment over its own receipt. Resolve this with CP-004, not by
   upgrading the root-only signature algorithm.
2. Separate batch-sequence linkage, external proof attachment, and the
   predecessor of a renewal record. Preserve original evidence and rule
   identifiers; never recanonicalize historical signed data merely to
   satisfy a new schema. Retain independently established service and
   signer trust inputs, historical policy, relevant certificates/status
   evidence and exact proof/statement bytes.
3. Consider the distinction in RFC 4998 §§1.2 and 5 between timestamp
   renewal (protect prior proof before deterioration, while underlying
   hash commitments remain adequate) and hash-tree renewal (access
   retained original data and previous evidence under the new hash).
   A stronger hash over an old weak root alone does not renew the
   underlying data. ERS is an informative model here, not a claim of
   format compatibility or conformance. Do not restore erased data;
   partial renewal proves only the retained scope.
4. Separate prospective producer migration and historical verification.
   Evaluate effective dates, trusted policies by role, required signature
   sets and algorithm status, independent time/checkpoint evidence and
   missed renewal deadlines. A later renewal cannot establish earlier
   attribution or time without sufficient earlier evidence. Allow
   evidence holders to renew retained bytes without purporting to sign on
   behalf of the original actor. Missing trust/renewal evidence should not
   yield a pass for the affected claim; distinguish insufficient evidence
   from demonstrated contradiction. No new VCP verdict is assigned here.
5. Assess anchor classes separately. Signed tokens/checkpoints/Receipts
   depend on their own cryptographic and trust context; PoW commitments
   depend on chain security and independently authenticated historical
   context. Neither type confers unconditional survival. Algorithm
   deterioration may be classical, quantum, operational or policy-related.
   No claim of a present break of SHA-256 or ML-DSA is made.
6. Consider profile-level interoperable choices only after reviewing VAP
   registry proposals, exact variants, algorithm identifiers, encodings,
   key validation, roles, performance and migration. SLH-DSA is a distinct
   NIST-standardized signature family; SHA-384 and SHA-512 are candidates
   for wider-output hashes, not mandatory or assigned here. P-256 is
   classical. Do not introduce unregistered DILITHIUM3 or otherwise select
   a new identifier in this intake.

### Supplemental LTEP design inputs (5 December 2026)

Long-Term Evidence Preservation (LTEP) is the working name for a VAP
Shared Assurance Core candidate under VAP PR #97 / R7, not a VCP module,
adopted capability or conformance requirement. Review it across the
VCP/VAP boundary without treating a VAP decision as VCP adoption.

- Co-design P12 §2, R1, R3, R5 and R7 with CP-004: protected statement,
  event/leaf and signature coverage, batch linkage and a separately
  typed renewal predecessor, trusted policy, and the external
  commitment. Aim for a single versioned transition of the envelope
  for new evidence; preserve original bytes and legacy rule selection.
  Later algorithm additions should use the reviewed envelope if suitable,
  not assume indefinite layout compatibility. Review classes separately.
- For VCP-PRIVACY, §3.2.2 ERASURE and the Annex, hash-tree renewal over
  exact retained committed ciphertext and prior proofs is a new
  detached commitment, not replacement of the original EventHash.
  Plaintext unavailability is not itself an integrity failure; valid
  ciphertext integrity/existence says nothing by itself about plaintext
  contents, confidentiality or actual DEK destruction. Evaluate
  destruction evidence independently. If ciphertext or required bytes
  were lawfully deleted, delimit the retained scope; an old hash alone
  is not sufficient. Do not recover keys, regenerate erased data or
  introduce a new verifier status. Proposed cases: valid/altered
  ciphertext after ERASURE, unavailable key without destruction proof,
  retained key copy despite assertion, removed ciphertext and partial
  scope. Not executed.
- [NIST IR 8547 Final](https://doi.org/10.6028/NIST.IR.8547), released
  27 October 2026, §4.1.1 Tables 2–3 (printed pp. 15–16): EdDSA is
  deprecated after 2030 and disallowed after 2035 under NIST's
  guidance; ML-DSA and SLH-DSA (SHA2/SHAKE 128/192/256 s/f) are listed.
  §4.1 separates legacy processing from new protection. The dates
  are not VCP deadlines or a conclusion about any historical signature;
  earlier US federal deadlines may apply separately. The table text
  was checked; page-image retrieval was unavailable.
- The [UK NCSC statement of 1 December 2026](https://www.ncsc.gov.uk/news/ncsc-statement-on-recent-post-quantum-cryptography-research)
  regards the recent lattice research as theoretical rather than a
  practical break of ML-KEM/ML-DSA and retains its migration advice.
  Consider signature-family diversification, not emergency replacement.
- [draft-ietf-cose-sphincs-plus-11](https://datatracker.ietf.org/doc/draft-ietf-cose-sphincs-plus/11/),
  §§3/7.1, proposes category-1 SLH-DSA-SHA2-128s and
  SLH-DSA-SHAKE-128s only; -51/-52 are requested, not final values in
  that draft. It is listed for the [17 December 2026 telechat](https://datatracker.ietf.org/iesg/agenda/documents/).
  FIPS 205 is distinct from the unfinished COSE registration; no
  VCP algorithm or higher-category COSE identifier is selected.
- [The Merge](https://ethereum.org/roadmap/merge/) dates Ethereum's
  mainnet PoS transition to 15 September 2022. The [consensus spec](https://ethereum.github.io/consensus-specs/specs/phase0/beacon-chain/)
  verifies aggregate BLS attestations in `is_valid_indexed_attestation`
  and derives checkpoint finality from participation in
  `process_justification_and_finalization`. Distinguish PoS signature
  assumptions, PoW chain assumptions, and independently trusted
  checkpoints from proof of the exact committed bytes and time.
- The size-table finding in §6.3.1 is also corroborated by the
  [NIST NCCoE 2024 PQC interoperability presentation, p. 9](https://csrc.nist.gov/csrc/media/Presentations/2024/panel-nccoe-interoperability-and-performance/images-media/panel-nccoe-interoperability-pqc2024.pdf#page=9)
  (ML-DSA-44 public key 1,312 bytes, signature 2,420 bytes;
  Falcon-512 public key 897 bytes, illustrative signature 666 bytes).
  The presentation is not a final FN-DSA encoding specification.
  The FIPS 204 standard's naming and exact parameters, the historical
  enum and signature encodings need separate review; do not silently
  equate pre-standard and standardized encodings.

## 3. Proposed review evidence (not executed)

- Positive and negative protected statement/signature/anchor-binding
  examples; changed batch metadata, signer/key substitution, missing
  required hybrid member; exact-byte agreement across implementations.
- Timely and late renewal; root-only rehash after hash deterioration;
  missing original bytes or earlier proof; wrong predecessor, policy or
  trusted service context; pre- and post-cutover verification.
- Independent holder renewal, partial packs, lawful deletion and
  externally retained checkpoints; report inclusion/existence, attribution,
  binding and completeness separately.
- Existing vectors and historical artifacts unchanged. New vectors require
  a reviewed byte contract and independently specified expected results.
  No cryptographic tests, interoperability measurements or independent
  reproduction were performed for this intake.

## 4. Change-control boundary

The [register](../../decisions/REGISTER.md) and CP-007 triage describe
provisional work. CP-2026-001's public review is not due to close before
2026-12-08 04:00 UTC, and DR-2026-001 remains pending at the reviewed
baseline. Keep this input outside the normative specification, schema,
release tags, signed evidence and pinned public-review text. Do not
classify new byte or acceptance rules as PATCH. No review clock is opened
or reset, and no IETF submission or new release is authorized by this note.

## Sources

- [VCP v1.2 canonical English text at baseline](https://github.com/veritaschain/vcp-spec/blob/03bbfe5f68ec9a81f32108146a3ebe43d0800541/spec/v1.2/VCP-Specification-v1_2_en.md)
- [SCITT/VCP -07, official archive](https://www.ietf.org/archive/id/draft-kamimura-scitt-vcp-07.txt) (the review read a mirror copy; a follow-up check on 5 December 2026 found the official archive text, the mirror copy and the copy stored in this repository byte-identical, SHA-256 `9c96f008cfef43173947ade282277642fee974c8492e6a70e37cb600a7c600df`)
- [RFC 4998](https://www.rfc-editor.org/rfc/rfc4998) §§1.2, 5
- [RFC 3161](https://www.rfc-editor.org/rfc/rfc3161) §1
- [RFC 9942](https://www.rfc-editor.org/rfc/rfc9942) §§5, 7
- [NIST SP 800-208](https://csrc.nist.gov/pubs/sp/800/208/final)
- [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final)
