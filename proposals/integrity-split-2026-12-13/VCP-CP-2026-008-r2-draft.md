# VCP-CP-2026-008 — Optional detached holder statement for retained evidence

**Draft of revision 2 · Proposed Class M · derived from VCP-CP-2026-004 · 25 December 2026**

> **Not under review.** The text under public review is still [the version pinned at `a47ab58`](https://github.com/veritaschain/vcp-spec/blob/a47ab58df57993f8567a130ceabd9b257ee91d28/proposals/integrity-split-2026-12-13/VCP-CP-2026-008.md). Opening a review of this draft is the Editor's decision and would restart the 30-day period. [Section 6](#6-changes-from-the-text-under-review) lists every change.

**Question for the Editor.** May an evidence holder issue a new, verifiable statement about a preserved batch while leaving every historical verification result intact?

The [source proposal](https://github.com/veritaschain/vcp-spec/blob/9bbeacbd18932550461956f4b37cae37d639f0b0/proposals/integrity-2026-10-24/normative-change-draft.md) and [transition design](https://github.com/veritaschain/vcp-spec/blob/9bbeacbd18932550461956f4b37cae37d639f0b0/proposals/integrity-2026-10-24/transition-design-2026-12-13/README.md) motivate this split. The [register](https://github.com/veritaschain/vcp-spec/blob/9bbeacbd18932550461956f4b37cae37d639f0b0/decisions/REGISTER.md) identifies an additive signature as a possible MINOR change. Making it compulsory for any existing record, changing an existing signature input or narrowing v1.x acceptance would require separate Class X consideration.

**Decision scope.** Sections 1–4 are the proposed text for a separate optional annex alongside English specification [§§6.3.1–6.3.3](https://github.com/veritaschain/vcp-spec/blob/9bbeacbd18932550461956f4b37cae37d639f0b0/spec/v1.2/VCP-Specification-v1_2_en.md#L926-L1080) and §9.1. Section 5 is review guidance. No annex number, version, release date or conformance verdict is assigned. The existing [event schema](https://github.com/veritaschain/vcp-spec/blob/9bbeacbd18932550461956f4b37cae37d639f0b0/spec/v1.2/vcp-event-v1.2.json), AnchorRecord, anchoring deadlines and [annex](https://github.com/veritaschain/vcp-spec/blob/9bbeacbd18932550461956f4b37cae37d639f0b0/spec/v1.2/VSO-SPEC-CHANGE-001.md) remain intact. The proposal is independent of CP-009.

## 1. Applicability

A holder MAY publish a detached holder-statement envelope for a retained batch and target. Each issuance uses a unique StatementID. It MUST preserve the source and keep the envelope outside the original event, AnchorRecord and receipt. An existing reader need not parse this extension. Absence of the envelope MUST leave the source evaluation unchanged. A verifier that evaluates a supplied envelope MUST report its outcome separately, even when the source passes.

The statement asserts what the holder committed when it was made. It cannot confer an earlier signature, external timestamp, completeness guarantee or missing authorization on a source. Preserve original evidence, original reports and any recorded gaps. If only a subset survives, a holder MUST NOT issue the full-batch envelope defined here for that subset.

The holder is whoever keeps the evidence. The holder is not a witness in the sense of [C2SP tlog-witness](https://c2sp.org/tlog-witness@v1.1.0), which checks a log's signature and consistency before it cosigns. Nothing in this profile lets a holder statement stand in for such a cosignature.

This profile does not renew a hash. It adds a signature and a receipt over SHA-256 digests. Where the source also relies on SHA-256, the statement does not move the content binding to another hash, and it MUST NOT be reported as long-term preservation of that binding.

## 2. Objects and bytes

The profile identifier is `VCP-CP008-HOLDER-1` for this proposal. It fixes SHA-256, pure Ed25519 and UTF-8 [JCS](https://www.rfc-editor.org/rfc/rfc8785.html). A different suite requires a distinct reviewed profile. All objects are closed. Every listed member is required. Duplicate keys, malformed Unicode, default insertion, normalization, type coercion and unknown members are forbidden. Identifiers are nonempty JSON strings compared exactly. Digests are 64 lowercase hexadecimal characters. Raw evidence and policy files are hashed byte for byte without JSON parsing.

Define `frame(label, value)` as the ASCII bytes of `VCP-CP008-HOLDER-1/` followed by the ASCII label, one zero byte and JCS(value), with no trailing newline. Define `D(label, value)` as lowercase hex SHA-256 of that frame.

**SourceManifest.** This object contains exactly `Entries` and `BatchArtifacts`. Entries is a nonempty array in original batch order. Each entry contains exactly `EventID`, `RecordDigest` and `Signatures`. RecordDigest commits the exact stored event bytes. Signatures lists the original signature artifacts in source-profile order, including the original approval material when separate. BatchArtifacts lists the source AnchorRecord, receipts and any other retained batch-level evidence in source-profile order. Each array element in Signatures and BatchArtifacts is an object with exactly `Role`, `ArtifactID` and `Digest`. Role and ArtifactID are identifiers. Reject duplicate artifact identities within an array. An empty array asserts no artifacts supplied in that category. It does not satisfy an independently required artifact. The new envelope and its own receipt MUST NOT appear in this manifest. Chaining is outside this profile. The Role values `holder-statement` and `holder-receipt` are reserved, and an entry with either value MUST be rejected. A holder that keeps an earlier statement retains it, and reports it, separately.

**Statement.** The following rows define the complete member set.

| Fields | Rule |
|---|---|
| `Profile`, `StatementID`, `HolderID`, `KeyID` | Exact profile above and three identifiers. Holder identity is distinct in meaning from producer identity. |
| `SourceProfile`, `ProducerID`, `StreamID`, `BatchID`, `TreeScheme` | Identifiers bound to the independently selected historical rules and batch. This profile covers one stream and one policy per batch. |
| `SourceRoot`, `ManifestDigest` | SourceRoot is the original 32-byte tree root in lowercase hex. ManifestDigest is D(`manifest`, SourceManifest). No new root may stand in for the old one. |
| `EventCount`, `FirstEventID`, `LastEventID` | Count is a decimal string in 1…2147483647. The two event IDs refer to the first and last entries. They coincide for a single entry. |
| `PolicyID`, `PolicyDigest` | Source policy identifier and SHA-256 of the exact historical policy bytes. |
| `ClaimedAtNs`, `TargetID` | Claimed Unix epoch nanoseconds in 0…9223372036854775807 and the intended external service identifier. |

Both decimal fields use ASCII digits only, with no leading zero except the single digit `0`. An unavailable source selection, ambiguous ordering, incomplete archive or unsupported historical root format precludes issuance under this profile. Retain the evidence for limited historical evaluation.

## 3. Signing, attachment and verification

1. The envelope contains exactly `Statement` and `Signature`. Sign frame(`sign`, Statement) with the authorized holder key. Signature is the canonical padded standard Base64 encoding of the 64 signature bytes without whitespace. Check exact spelling by decoding and re-encoding.
2. The external input is the **32 raw bytes** of SHA-256 over frame(`external`, envelope). A receipt remains detached. For a historical source with additional mandatory signature algorithms, preserve and check each under the historical policy. Check the authenticated target identity against TargetID and the committed bytes under an independently trusted service policy. A change of target requires a new StatementID and new signature. Retain the prior statement and the authorized relationship separately.
3. Verify Ed25519 under one rule. The public key MUST be the canonical encoding of a point in the prime-order subgroup other than the identity. S MUST be below the group order. The check is cofactorless: the encoding of `[S]B − [k]A` MUST equal the R bytes. A key that fails the first condition is not established, and the signature check is unassessed. A signature that fails either of the others fails.
4. Resolve the key, its role, its authorization interval and any revocation evidence from an independent trust configuration. An interval includes its start and excludes its end. The configuration MUST state whether the interval governs **signing** or **acceptance**. Treat an unstated choice as signing. A revocation with an authenticated effective time ends the interval at that time. A policy that excludes the key outright fails the authority check.
5. Judge the interval from independently authenticated times only. ClaimedAtNs is not one.
   - The receipt time of the envelope is an upper bound U on the signing time. Use it only when the receipt's identity, target, input and finality checks pass.
   - The authenticated time of an artifact to which the manifest commits is a lower bound L, provided its bytes could not have been known earlier. Use it only when the supplied manifest matches ManifestDigest and lists that artifact. If several qualify, L is the latest. A source receipt qualifies but is often older than the holder key. The holder can then obtain a new receipt for SourceRoot before signing and list it in BatchArtifacts.
   - If L is later than U, the time check fails and the interval check is unassessed.

   | Evidence | Interval check |
   |---|---|
   | U is before the start, or L is at or after the end | fail |
   | U is inside the interval, and the interval governs acceptance | pass |
   | U and L are both inside the interval | pass |
   | Anything else, including no U or a revocation without an effective time | unassessed |

6. Check the manifest digest and source policy digest. Reconcile StreamID, BatchID, source scheme, original root, exact ordered list, count, endpoints and policy with the retained batch under the selected historical contract. Verify original signatures and approvals separately. A signature over the statement cannot stand in for any of these checks. A membership proof alone cannot validate the complete manifest.
7. A verifier MUST NOT select a historical interpretation by trying alternatives until one succeeds. Preserve differences between the source result, the holder signature, permission to sign, consistency with source data and external anchoring.

## 4. Observable outcomes

Report each applicable check as pass, fail or unassessed with its evidence reference. A report that uses the three-valued words writes them as `VALID`, `INVALID` and `INDETERMINATE`, in that order. Record absence of the optional envelope separately. A required contradiction dominates unresolved checks in a summary, while each unresolved check remains visible. A full holder claim requires every check for that claim to pass. Report receipt identity, time and finality separately from the signed local assertion.

| Situation | Required effect |
|---|---|
| No envelope supplied | Keep the historical result. Make no holder claim. |
| Source passes, holder signature fails | Preserve source pass. Report holder signature failure. |
| A valid statement covers different retained bytes | Report a binding failure even if key authorization passes. |
| Historical policy or full list unavailable | Leave the affected comparisons unassessed. A signature check may still succeed. |
| Required receipt absent or target contradicted | External claim unassessed for absence, failed for a confirmed mismatch. |
| Only a locally claimed time exists | Do not assert an independently established time. Leave the interval check unassessed. |
| The key was authorized, but only an upper bound falls inside its interval | Pass if the interval governs acceptance. Otherwise unassessed. |

## 5. Review and release evidence

Reviewers should test whether a v1.x application can ignore this object without losing its previous result and whether every claimed binding has an independently checkable input. Report any case that would force a legacy producer to change its bytes or a verifier to revise historical acceptance.

The [PR #53 fixture](https://github.com/veritaschain/vcp-spec/blob/9bbeacbd18932550461956f4b37cae37d639f0b0/proposals/integrity-2026-10-24/transition-design-2026-12-13/vector.json) illustrates separation of the two tracks. It uses different labels and reduced objects. Its hashes and keys are ineligible as native vectors. Before a release, provide a closed schema and exact vectors for this proposal, including empty and single-entry boundaries, altered order, metadata and evidence, missing trust, wrong target and preservation of old results. Exercise key and target policy semantics, including unavailable time evidence, both meanings of an interval and the key encodings of section 3, item 3. Apply [§6.5](https://github.com/veritaschain/vcp-spec/blob/9bbeacbd18932550461956f4b37cae37d639f0b0/CHANGE-CONTROL.md#65-release) to the actual release commit, with two implementations and maintainer disclosures.

The [CP-003 notices](https://github.com/veritaschain/vcp-spec/issues/51) retain their own scope and schedule. Adoption of this text would authorize neither a conversion nor the replacement of any historical material.

## 6. Changes from the text under review

This section is informative and would be removed on adoption.

| Section | Change | Reason |
|---|---|---|
| Title, §§1–4 | "Witness" becomes "holder statement". `WitnessID` becomes `HolderID`. The identifier becomes `VCP-CP008-HOLDER-1` | In C2SP a witness checks a log and cosigns it. Here the signer is the evidence holder. Every signed frame changes, so no signature carries over |
| §1 | The statement is not a hash renewal | First-party comment of 13 December, point 2 |
| §2 | Chaining is excluded, with two reserved Role values | Same comment, point 1. The renewal predecessor is still an open design item. Allowing it later is easier than withdrawing it |
| §3, item 3 | One Ed25519 rule, the one [vcp-sdk already applies](https://github.com/veritaschain/vcp-sdk/blob/adc72f0eadd3fb30e462b7d4ed51ec225e178c81/INTERPRETATIONS.md#i-5-what-is-signed-and-how-signatures-are-verified) | Same comment, point 3. VAP candidate P12 §3 differs in three ways. It would accept a key with a small-order component, it would reject R equal to the identity, and it reads a rejected key as `INVALID` where this text leaves the check unassessed |
| §3, items 4 and 5 | An interval must say what it governs. Only authenticated times count. The end is exclusive | [VSO research note, 25 December](https://github.com/veritaschain/vap-spec/blob/099eb42fbaff83446b5ee2f0834983001e05c8ea/maintenance/2026-12-25/key-interval/README.md) |
| §4 | Words map to the three-valued vocabulary | Same comment, point 4 |

Three outcomes change for evidence that the [current review vectors](../../experiments/cp-008-009-review-vectors/README.md) use or allow. None of them becomes a pass.

- A receipt dated after the end of the key's interval used to fail. It is now unassessed, because the signature may have been made earlier.
- A receipt dated exactly at the end used to pass. It is now unassessed.
- The complete case used to pass with an interval that did not say what it governs and with no lower bound. That evidence is now unassessed. To pass, the configuration must state acceptance, or the verifier must have a lower bound inside the interval.

Three points need the Editor's decision:

1. whether chaining should be allowed instead;
2. whether an unstated interval should be read as signing. ETSI EN 319 102-1 and sigstore-go compare a trusted time with the validity period and do not require a lower bound, so this reading is stricter. It matters most in the main use of this profile, where the holder key is newer than the source evidence. Such a statement then passes only with a new receipt obtained before signing;
3. whether to allow a tolerance between the clocks behind L and U. This text allows none.
