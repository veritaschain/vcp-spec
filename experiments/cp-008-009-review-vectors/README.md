# CP-008 and CP-009 review vectors

This experiment lets reviewers reproduce a detached witness and a migration from the same synthetic archive. CP-008 and CP-009 run as separate protocols. Neither consumes the other proposal's envelope. The cases exercise proposed byte encodings, signature scopes and evidence limits. They confer no adoption, release status, certification or VCP v1.x verdict.

| Review | Pinned text | SHA-256 of the complete Markdown file |
| --- | --- | --- |
| [CP-008, Class M](https://github.com/veritaschain/vcp-spec/issues/54#issuecomment-7667596157) | [a47ab58](https://github.com/veritaschain/vcp-spec/blob/a47ab58df57993f8567a130ceabd9b257ee91d28/proposals/integrity-split-2026-12-13/VCP-CP-2026-008.md) | `5c08e5955d3dcea40ee6b61055a53e1bb22cef843daef48d2a24fb22cdfd02cb` |
| [CP-009, Class X](https://github.com/veritaschain/vcp-spec/issues/55#issuecomment-7667596809) | [4a2efd2](https://github.com/veritaschain/vcp-spec/blob/4a2efd2249447e71844bd70faa753317eb319ed5/proposals/integrity-split-2026-12-13/VCP-CP-2026-009.md) | `76b96861e6e7e85c8412bbc8de551bf298f66fc9328f90ce9d067cc0ff9ce55c` |

Both runners read the two files under [proposals](../../proposals/integrity-split-2026-12-13/). A change to those bytes requires explicit review of these fixtures. Preserve LF endings.

## Reproduce

From the repository root, with Python 3.12, Node.js 24 and a POSIX shell, run the following commands. Only the Python dependency installation needs package access. Node.js uses built-in modules.

```sh
cd experiments/cp-008-009-review-vectors
tmp=$(mktemp -d)
python3 -m venv "$tmp/venv"
"$tmp/venv/bin/python" -m pip install --only-binary=:all: -r requirements.txt
"$tmp/venv/bin/python" -B verify.py
node verify.mjs
```

Each runner reconstructs [vectors.json](vectors.json) byte for byte, checks the case expectations and compares its report with [results.json](results.json). To inspect newly computed results separately, keep the temporary directory from the previous step and run

```sh
"$tmp/venv/bin/python" -B verify.py --report > "$tmp/python.json"
node verify.mjs --report > "$tmp/node.json"
cmp "$tmp/python.json" "$tmp/node.json"
cmp results.json "$tmp/python.json"
```

The [workflow](../../.github/workflows/cp-008-009-review-vectors.yml) runs the comparison on relevant pull requests and pushes to main. It also checks [SHA256SUMS](SHA256SUMS). The checksum list detects accidental drift. Check the Git revision and review any changes to the pins themselves. No production keys, real events or external service calls are needed.

## Read the results

[cases.json](cases.json) defines the expected outcomes. The two `checks` modules apply named changes to a copy of a fixed fixture, or change which evidence the test policy makes available. Each report row records the outcome, failed checks and unresolved checks, in that order. Indices start at zero. A contradiction takes precedence over missing evidence. The runners keep both lists for mixed cases. `ABSENT` applies to the optional envelope only.

| Suite | Cases | PASS | FAIL | UNASSESSED | ABSENT |
| --- | ---: | ---: | ---: | ---: | ---: |
| Witness3 | 27 | 1 | 18 | 7 | 1 |
| Migration | 40 | 1 | 31 | 8 | 0 |
| Total | 67 | 2 | 49 | 15 | 1 |

A successful test run includes every expected rejection. Three particularly useful controls are

- `Witness3/bad-signature` preserves the historical signature result while rejecting the detached signature. The re-signed controls also check the contents of a cryptographically valid statement.
- `Migration/event-signature-changed` keeps the event Merkle root intact while invalidating the submitted package list and the affected event signature.
- `Migration/subset` verifies a signed anchor and one membership proof. The full batch remains unassessed.

Additional assertions cover empty and single-entry batches, duplicate event IDs, invalid Base64, malformed Unicode, UTF-16 ordering, exact nanoseconds around 2^53, maximum timestamps, index and count bounds, and path length. The in-memory transition rehearsal uses distinct original and target keys in a local store. It checks that a mismatch halts issuance, rejects a producer-signed restart, accepts a separately authorized recovery and retains both sets of evidence. The signed journal digest appears in both reports. This is a simulation of a local policy.

## Reconstruct the inputs

- [vectors.py](vectors.py) and [vectors.mjs](vectors.mjs) contain the complete deterministic recipes. Each test role uses the 32-byte SHA-256 of UTF-8 `PUBLIC cp008-009 test/` followed by its role name as the Ed25519 seed. **All keys are public test material.** Never reuse them outside this experiment. `Keys` stores the raw public keys in standard Base64.
- `Witness1` and `Witness3` contain one or three retained rows with detached original and approval signatures. Decode `Raw` from Base64 to recover the exact source bytes. Keep the final LF, the spelling of each price and the two distinct Unicode spellings of the accented label. The source contract `lab-archive-1` uses the tree of decoded record digests. The batch attachment includes that root as raw bytes and the exact registration policy bytes.
- `Capture` contains one capture. `Migration` contains three derived events, the reserved final `@batch` entry, one-to-one mapping, source and output commitments, authorization fixtures, signed anchor, converter attestation and exact report text. The report digest covers its UTF-8 bytes including line endings. `ExternalInput` displays the 32-byte external input in hex. Decode it before submission to a test adapter.
- [cp008.schema.json](cp008.schema.json) and [cp009.schema.json](cp009.schema.json) cover the local `Wire` objects. The surrounding container, proof paths, mock receipts, policies and transition journal are test conventions. The CP-009 schema digest covers that entire self-contained schema file. Its nested `LAB` event layout is one experimental choice. Numeric bounds, identity, mapping, signature and digest checks require code in addition to schema validation.
- Protected data in these fixtures uses a restricted [JCS](https://www.rfc-editor.org/rfc/rfc8785.html) domain with no JSON numbers. Each frame concatenates the profile, slash, label, one zero byte and canonical UTF-8. Pure [Ed25519](https://www.rfc-editor.org/rfc/rfc8032.html) signs the specified frame. SHA-256 supplies the labeled digests. The pretty-printed JSON container is never signed.
- `Trees` contains 71 rows for counts 1 through 65, 127–129 and 255–257. Each row stores the decimal count, the root, SHA-256 of canonical JSON for all bottom-up proof arrays in index order, and the external input in hex. The runners rebuild every proof for all 3,297 positions. Python splits at the largest lower power of two and checks [RFC 9162 §2.1.3.2](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1.3.2). Node.js carries odd nodes forward and tracks row widths. Both use [RFC 6962 §2.1](https://www.rfc-editor.org/rfc/rfc6962.html#section-2.1) hashing.

## Limits and next evidence

These are first-party, AI-assisted known-answer tests. Both implementations share the fixture design, expected outcomes and OpenSSL family of cryptographic backends. Independent maintainer reproduction remains open. Python validates Draft 2020-12 schemas. Node.js implements only the keywords used by the pinned schemas. The runners accept fixed inputs and use byte comparisons against the reconstructed archive. They do not implement a general parser for untrusted submissions.

Historical trust, authorization intervals, receipt identity, time and finality use synthetic evidence and test policy decisions. No live receipt adapter, operational rollback, complete native field matrix, production history, or authorization to migrate real records is provided. A release still requires decisions on outstanding profile and policy questions, independent evidence and the applicable [change-control gates](../../CHANGE-CONTROL.md#65-release).
