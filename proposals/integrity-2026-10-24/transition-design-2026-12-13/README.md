# CP-004 · Preserving original evidence across a contract change

**Discussion draft · 13 December 2026 · unadopted.** No review period, decision, new identifier or release is requested by this document. M and X below refer to proposed change classes. All format names in the example are local test labels.

**Recommendation.** Give evidence holders an optional, separately signed statement first. For a new producer format, move to a new contract and a new chain at an explicit boundary. Historical verification continues under the original rules to the extent that trust and historical evidence permit. No conversion is required to preserve it.

## 1. Two decisions for the Editor

| Question | Proposed disposition | Boundary that changes the classification |
|---|---|---|
| Can a holder make a new assertion about existing signed bytes? | **M** for a detached, opt-in statement. Keep the original event, signature, root and receipt intact. A legacy reader need never open the new object. | Requiring the statement for an existing v1.x record to remain valid, changing its message or adding mandatory fields would require X review. |
| Can a producer change the committed event, signed context and numeric representation? | **X** for a versioned new format. Give it separate schema, contract, chain and domain identifiers. Publish no in-place upgrade. | Moving a timestamp from a JSON number to a string or changing the event preimage already crosses this boundary, even if a sample value is exact. |
| Can a correction to an example authorize either change? | No. Keep the [three CP-003 notices](https://github.com/veritaschain/vcp-spec/issues/51) separate. | Neither an errata notice nor a successful experiment authorizes new acceptance rules. |

The [register](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/decisions/REGISTER.md) lists CP-004 as a draft. [DR-002](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/decisions/VCP-DR-2026-002.md) settles precedence only. The [procedure](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/CHANGE-CONTROL.md) permits a split. If the Editor chooses it, allocate linked proposal IDs and pin each text separately before opening review. The respective minima are 30 and 60 days. If kept together, use the X process. No clock starts here.

## 2. What a verifier can actually conclude

### Optional M statement

1. **Freeze the source.** Preserve the original artifact bytes, ordered event IDs, event and approval signatures, historical scheme selection, schema and policy versions, anchors, receipts, trust material and prior findings. Name the scope and unavailable objects. A digest or locator cannot restore missing content.
2. **Separate possession from verification.** Record the source contract and the exact evidence list. Check historical signatures against their own messages and historical trust policy. If those rules are unavailable, retain that limit even if a new witness can sign today.
3. **Sign a detached statement.** Bind the witness identity and key, statement version, producer and stream, batch identity, source scheme and root, count and endpoint IDs, exact ordered source manifest digest, policy bindings, claimed creation time and intended external target. A custodian may attest to retained bytes only within its own authority. Do not represent the custodian as the original signer.
4. **Anchor the signed statement.** Commit the complete protected statement and its signature under a separate domain. Keep the receipt outside that commitment. Independently authenticate the receipt, service, commitment match, time and applicable finality. A different target requires a new linked statement. Preserve both records and apply the existing recovery policy.
5. **Report claims separately.** Count and endpoints are signer assertions until compared with the full list or appropriate authenticated evidence. Membership of one event does not prove batch completeness. A missing optional statement leaves the old result unchanged. An invalid presented statement remains a separate failure.

This approach adds evidence without reopening the old signature. It cannot establish who signed an original event at an earlier time or recover previously unsigned context. The cost is another artifact plus the policies, keys and associations needed to check it.

### New X contract

Use [CP-006’s native layout](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/proposals/native-layout-migration-2026-10-25/field-layout-candidate.md) for the proposed event boundary. Retain complete admitted Header and Payload content, PolicyIdentification, chain mode and predecessor, registration and numeric policy bindings, and protected origin. Keep inner approvals in the committed content. Reissue them only through the relevant approval authority. Never project a native record by dropping fields until a sample schema accepts it.

**Design choice for discussion.** Keep the ordered tree over decoded event digests. In addition, sign an ordered output-manifest digest in the new anchor statement. The manifest covers the exact submitted event and protected signature material, including required signatures and their order. The tree alone cannot distinguish two signature packages over the same event. A manifest comparison requires the full list or an independently defined disclosure proof. It adds storage and verification work. It avoids redefining event membership to include a signature produced only after the event hash exists.

| Stage | Immutable inputs and outputs |
|---|---|
| Source snapshot | Preserve exact bytes and a stable entry ID for every item. Attestations added later have separate identities. |
| Derivation plan | Bind the source manifest, target contract, new IDs and order, chain, rules and both policy digests. Allocate no output digests yet. |
| Target events | A derived Origin commits the plan digest and source entry. Use a fresh chain start followed by target predecessors. A native capture has a different origin. Never insert an old digest as a new-contract predecessor. |
| Target signing | Compute the event digest, then the protected event signature. Compute the tree and ordered output digest, then sign the anchor. External receipts are detached. |
| Migration attestation | A separate converter binds plan, source, target manifest and signed-anchor commitment. Include transformation evidence, authority, time and unresolved items in a production design. Never feed this later object back into an input it commits. |

The X plan consumes the original source manifest directly. Its identity cannot depend on whether a holder opted into M. A future profile requiring different signed material needs its own explicit classification.

## 3. Numeric and migration rules to resolve

The [CP-005 inventory](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/proposals/numeric-fields-2026-10-25/inventory.json) has 74 review entries. The [placement draft](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/proposals/native-layout-migration-2026-10-25/field-layout-candidate.md) keeps 63 logical paths and separates 11. This is an accounting of proposals, not a complete schema.

| Paths | Proposed treatment |
|---|---|
| N001–016, N018–035, N041–069 | Preserve the 63 contexts and their requiredness. Bind units and interpretation by full path. For N001/N002 compare a UTC nine-digit timestamp with exact decimal nanoseconds in 0…9223372036854775807 under a selected no-leap policy. Preserve accepted financial lexemes. |
| N017, N036–037 | Separate inclusion position, claimed anchor time and authenticated batch count. Bound count to 1…2147483647 and index to 0…count−1. Never infer the meaning of a legacy timestamp from its length. |
| N038–040, N070 | Keep subsequent observations and configuration separate, even when field names coincide. |
| N071–072, N073–074 | Preserve the external service's receipt encoding and the original context of legacy aliases. |

Read exact integers before canonicalization. Reject coercion or silent rounding. If the original value was lost, retain the bytes and record the limitation. A new attestation cannot recover a missing nanosecond. An unknown time basis, unsupported extension or unapproved mapping prevents a claim of exact conversion. Never restore erased data. Where only committed ciphertext survives, limit conclusions to the retained scope.

## 4. Cutover and rollback rehearsal

| Phase | Entry condition | Action and observable exit condition |
|---|---|---|
| Archive | Original objects and provenance inventoried | Snapshot immutable bytes, fingerprints and historical results. Recheck under an explicitly selected historical policy. Account for missing or restricted artifacts. |
| Read first | Candidate formats and trusted selectors available | Enable isolated readers and test routing. Unknown or conflicting selectors never trigger trial verification under another format. Old readers still see the original namespace. |
| Shadow | Mapping, authority and source semantics resolved | Emit separately named trial outputs. Reconcile every ordered source ID to one target ID or an explicit exclusion. No partial set counts as a complete migration. Check order, count, policies, approvals and both manifests. |
| Activate | Separate adoption, release gates, recovery exercise and operational authorization complete | Seal the last old batch. Record an authorized transition referencing its evidence and the new chain identity. Start a new batch and chain. Keep the transition separate from a recovery event or renewal predecessor. |
| Pause or roll back | Any unexplained mismatch, missing required evidence or unsupported reader | Stop new issuance on the affected route. Keep issued objects and results readable. Resume writes only under a separately authorized route and boundary. Never delete outputs, move a tag or silently downgrade. |

For every run keep source checks, conversion eligibility, target checks, trust, receipt, time and submission scope separate. A known failure dominates unresolved required checks while those unresolved checks remain visible. Neither an absent source approval nor unresolved trust is cured by a valid converter signature. See [migration decisions](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/proposals/native-layout-migration-2026-10-25/decisions-and-migration.md) and [renewal inputs](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/proposals/integrity-2026-10-24/long-term-evidence-renewal-inputs-2026-12-05.md) for the remaining policy choices.

## 5. Reproducible example

Run from this directory using Python with `cryptography` and Node.js. Neither command reaches the network or writes evidence. The [Python reconstruction](check.py) and [Node reconstruction](check.mjs) each rebuild the entire [frozen example](vector.json) from fixed inputs and compare its exact bytes.

```sh
python3 -I -B check.py
node check.mjs
```

**Synthetic data only.** Public Ed25519 test seeds consist of a repeated byte, 32 copies of 1 through 5 for source, witness, producer, converter and target anchor respectively. Never use them outside tests. The three original rows are ASCII `id|nanoseconds|price` with final LF, signed exactly as stored. They are synthetic inputs with no claim to v1.2 validity.

- All structured inputs use sorted ASCII keys, compact JSON, printable ASCII strings, arrays, objects and null. Hashes use SHA-256 shown in lowercase hex. Signatures use standard padded base64. This restricted serializer does not implement general JCS.
- For structured messages concatenate ASCII `CP004-LAB-20261213/`, the indicated label, one zero byte and the canonical bytes. Source row digests, raw signature digests, policy and rule fingerprints use exact bytes without this prefix. The ordered list uses `source-list`. M uses `m-sign` and `m-external`. X uses `plan`, `x-event`, `x-sign`, `output-list`, `x-anchor`, `x-external` and `attest`.
- Both trees use [RFC 6962 §2.1](https://www.rfc-editor.org/rfc/rfc6962.html#section-2.1) over decoded digests. Python splits recursively. Node carries an unpaired last node to the next level. The three rows exercise one odd size. The earlier [CP-004 draft](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/proposals/integrity-2026-10-24/normative-change-draft.md) calls for much wider coverage.
- The example materializes the two signed statements and their external **inputs**. No receipt is issued. The toy plan uses labels in place of complete policy and authority documents. Target events are reduced records, not a native schema or a converter for customer data.

### Expected observations

| Check | Result for these inputs |
|---|---|
| Original numeric distinction | Adjacent timestamps differ by 1 ns. The output keeps the price strings `10.00` and `10.0` distinct. |
| Change M's target | M external input changes. X attestation stays identical. |
| Change numeric policy bytes | X attestation changes. M stays identical for this source. |
| Change the order | Both signed results change. A repeated source identifier or empty batch is rejected. |
| Remove event signature material in the comparison | Event tree stays the same. Ordered output digest differs. This is a binding check, not an attempted repair. |
| Change signed count while retaining the signature | The witness signature fails verification. |
| Bounds | Epoch and the signed 64-bit upper endpoint are accepted. Overflow, booleans, JSON numbers and invalid decimal spellings are rejected by the Python scalar check. |

Internal run on 2026-12-13 with Python 3.12.16, cryptography 50.0.0 and Node.js 24.24.0. Both reconstructions generated the same fixture bytes. Python runs the relationship controls above. Node separately checks nanosecond precision and the upper bound. To inspect the Python output use `python3 -I -B check.py --emit` without overwriting the reviewed fixture.

| File | SHA-256 |
|---|---|
| `vector.json` | `b0f859caca4b6622c70e72017c0af3175d9eee82d759432808a4637e5d6325d7` |
| `check.py` | `772d3eb601c998afc64f7c006ec6d987452d4bbaa65c0f359c2f0f161ea3d70e` |
| `check.mjs` | `39438da97a16466d228036e15cfb255668c649b00d708e9725f26e39062e3be1` |

## 6. Remaining decisions

Before requesting normative review, fix each proposal's scope and exact target text, including native profiles, scheme identifiers, field presence, policy authority, historical selection and signature-set rules. Resolve mixed policies, partial disclosure, recovery, receipt targets, COSE mappings and renewal separately. In particular, a manifest alone provides no per-signature disclosure path.

Before release, apply §6.5 to the actual target commit. Require mechanism-specific vectors, two implementations reproducing them, maintainer disclosures, mirror and release digest checks, known-issue updates and a tested migration guide. Include nonempty sizes 1–64 and power-of-two boundaries, partial submissions, real approval semantics, reader rollback and retained-evidence checks. Both internal programs use OpenSSL through different bindings and share an authoring context. They do not establish independent reproduction, native interoperability or release readiness. The [prior subset experiment](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/experiments/native-layout-migration-v0/README.md) retains its own scope.

<details>
<summary>Source fingerprints at 486ce836d90b10bd9f4237734dd5fcdced0d3230</summary>

| Pinned input | SHA-256 |
|---|---|
| [`proposals/integrity-2026-10-24/normative-change-draft.md`](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/proposals/integrity-2026-10-24/normative-change-draft.md) | `2fa4c656744bd5fc9dbcba81ac27c6d6af978303563f7303384534b63c2709ef` |
| [`proposals/numeric-fields-2026-10-25/inventory.json`](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/proposals/numeric-fields-2026-10-25/inventory.json) | `28645bbdeb1da72a2cb71a703ecc1dab2a54f4f23971b65498e921699568cc63` |
| [`proposals/native-layout-migration-2026-10-25/field-layout-candidate.md`](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/proposals/native-layout-migration-2026-10-25/field-layout-candidate.md) | `93365fda98726f13adc1373fee1c668fa77d751e1334aa1379e9a75239cb840f` |
| [`proposals/native-layout-migration-2026-10-25/decisions-and-migration.md`](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/proposals/native-layout-migration-2026-10-25/decisions-and-migration.md) | `081f349b012fa8a0cd6815b24845c0f851133b1f891589a5474e932733728527` |
| [`proposals/integrity-2026-10-24/long-term-evidence-renewal-inputs-2026-12-05.md`](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/proposals/integrity-2026-10-24/long-term-evidence-renewal-inputs-2026-12-05.md) | `1a4059661bd6447489a76a54685dbc7d04871212e70504ff887083b7f17e778f` |
| [`CHANGE-CONTROL.md`](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/CHANGE-CONTROL.md) | `0613dbe62f99172ac11c2cae0ffb689547ebd42ee32fe6d5ca7c3e62957e9cce` |
| [`decisions/VCP-DR-2026-002.md`](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/decisions/VCP-DR-2026-002.md) | `7a2f0a550a4dd3f254fa0025609b396812d7c33e4754188aca411a670c235177` |
| [`decisions/REGISTER.md`](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/decisions/REGISTER.md) | `88fed1e92758ebb9d8f5d659bbb28fccbc13ddc39e842704c4bbdcdddc69230b` |
| [`experiments/native-layout-migration-v0/README.md`](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/experiments/native-layout-migration-v0/README.md) | `f31db779fba3fd8b224ce6d8efcfad228acb2ab730aab0e19d88fe601fc7b02d` |
| [`spec/v1.2/VCP-Specification-v1_2_en.md`](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/spec/v1.2/VCP-Specification-v1_2_en.md) | `fed1ef2d06bc39f06b4d642dd1b6859cb06dde427b2727a4e284aba67ce45030` |
| [`spec/v1.2/vcp-event-v1.2.json`](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/spec/v1.2/vcp-event-v1.2.json) | `fa73e3e76ebd939f84f6ac28dd6aadd08007aa753feb25f278d58ff02a74eac4` |
| [`spec/v1.2/VSO-SPEC-CHANGE-001.md`](https://github.com/veritaschain/vcp-spec/blob/486ce836d90b10bd9f4237734dd5fcdced0d3230/spec/v1.2/VSO-SPEC-CHANGE-001.md) | `3a828e8164e5a16cb803e31c682e577386cb6120190b0437cd9e1016180664cd` |

</details>
