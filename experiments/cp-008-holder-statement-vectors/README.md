# Vectors for CP-008 revision 2

These cases test [revision 2 of VCP-CP-2026-008](../../proposals/integrity-split-2026-12-13/VCP-CP-2026-008-r2.md).
The proposal is unadopted. The [register](../../decisions/REGISTER.md) records its review status. The [vectors for revision 1](../cp-008-009-review-vectors/README.md) are unchanged.

All records, receipts and keys are synthetic, and the private keys are public. Both evaluators are first-party.
A pass says nothing about a real archive or about conformance to VCP.

## Run

```sh
python -m pip install -r requirements.txt
python -B run.py | cmp - results.json
```

`run.py` also needs Node.js. The results were produced with Python 3.12 and Node.js 24.

## Files

| File | Content |
|---|---|
| `cases.json` | Expected verdict, failed checks and unassessed checks for 49 cases, written by hand |
| `vectors.json` | One complete case, and an [RFC 7396](https://www.rfc-editor.org/rfc/rfc7396) patch for each other case. A `null` means the input was not supplied |
| `holder.schema.json` | Closed schema for the manifest and the envelope |
| `build.py` | Builds `vectors.json` |
| `holder.py`, `check.mjs` | Two evaluators. Each has its own Ed25519 arithmetic and interval logic |
| `run.py`, `results.json` | Compares both evaluators with `cases.json` and removes each rule in turn |

Both evaluators take JCS, tree and receipt helpers from the existing review vectors, so those parts are not independent of that set.

## What changes from revision 1

All 27 CP-008 cases of the review vectors are carried over. Only `outside-interval` changes its verdict, from `FAIL` to `UNASSESSED`.
The complete case now needs a listed receipt as a lower bound. With the old evidence it is `unstated-no-lower-bound`, which is `UNASSESSED`.
Every signed or hashed frame starts with the new identifier, so no signature, digest or external input carries over.

| Topic | Cases |
|---|---|
| What the interval governs | `acceptance-no-lower-bound`, `signing-no-lower-bound`, `unstated-no-lower-bound`, `unstated-with-lower-bound` |
| Position in the interval | `outside-interval`, `seen-at-end`, `seen-before-start`, `signed-after-end`, `signing-start-after-lower-bound` |
| Source of the lower bound | `new-receipt-before-signing`, `uncommitted-lower-bound`, `bounds-contradict`, `order-changed`, `duplicate-artifact` |
| Revocation | `revoked-key`, `revoked-without-time`, `revoked-before-seen`, `revoked-after-seen` |
| Ed25519 rule | `key-identity-forgery`, `key-noncanonical`, `key-torsion`, `signature-s-plus-l`, `signature-r-torsion` |
| Chaining and the earlier identifier | `earlier-statement-listed`, `old-identifier` |

OpenSSL accepts the signature in all three `key-*` cases. A verifier must therefore check the key itself.

## Limits

- `run.py` removes 19 rules one at a time from the Python evaluator only. Each removal changes at least one case. Removing `receipt-checks` changes the listed checks but no verdict.
- The clocks behind the two receipts are treated as one. No tolerance is tested.
- The authorization interval and the revocation time are taken from the trust configuration as given. How a verifier authenticates that configuration is not tested.
- CP-009 is not covered.
