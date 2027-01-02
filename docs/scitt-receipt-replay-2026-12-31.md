# External replay of SCITT Receipts with pq-scitt 0.6.0

**31 December 2026 · Corrected 2 January 2027 · Received, not counted**

[Roberto Locatelli][report], the maintainer of pq-scitt, used a separately
written verifier on VSO’s synthetic inputs. [VSO checked][reply] the
[31 lines he published][output] against the two pinned fixture sets.
K1 and K2 both match the original root. Three other Receipts match R4. Of the 24
supplemental cases, **19** have a VSO Receipt calculation to compare.
The other five stop earlier in VSO’s verifier. VSO did not run pq-scitt.

## Which runs does the output cover?

Locatelli corrected the platform claim in his initial report. The single
published block is his saved macOS output from 31 December. It contains
no host, date or interpreter metadata.

| Environment reported by Locatelli | Lines | Scope |
| --- | ---: | --- |
| macOS arm64, Python 3.10.22, 3.11.18 and 3.13.18 | 31 each | He reports identical output for all three runs. |
| Linux x86_64, Python 3.11.2 | 29 | An earlier script omitted K1 and K2. He reports the same results as lines 3–31. |

There is no separate Linux transcript. The correction supplies the output
requested in the [earlier note on PR #45][note]. It adds no new run.

## Comparison by line

| Lines | Input | Reported by pq-scitt | What VSO could compare |
| --- | --- | --- | --- |
| 1–2 | K1 and K2 | Both `PASS` | Both roots match the [original root][original]. The output covers macOS only. |
| 3–26 | 24 supplemental inputs | 14 `PASS`, 10 `REFUSED` | All 24 case names, variants and expected `receipt_math` labels match the [published rows][expected45] in order. The 14 valid cases passed and the 5 invalid cases were refused. See CX-08 below. |
| 27–29 | I, M, M1only | All `PASS` | Each root matches [R4][tree]. The reported digest and signature results agree with [S1, M1 and M4][expected60] for these Receipts. |
| 30 | Mtwo | `REFUSED`, `leaf_differs` | Consistent with the M5 digest mismatch. pq-scitt stopped before the signature check. |
| 31 | C34 alone | `REFUSED`, `vdp_fuori_profilo` | Version 0.6.0 does not check consistency-only Receipts. This line gives no consistency verdict. |

The expected labels in lines 3–26 come from VSO’s file. The verifier
supplied the result after `pq-scitt:`. For PR #60, the report covers
`digest` for four Receipts and `signature_math` for three. It leaves the
other fields and the full 12-case comparison open. The transcript contains
no rows for C14, C35, I together with C34, or the reported single-bit tests.

### Why CX-08 has five refusals and no comparable VSO result

VSO stops at its input restrictions and records `not_checked` for all five.
The reason codes below appear in the saved output. Locatelli attributed
the stopping points to his reading of the pq-scitt 0.6.0 source.

| Variant | pq-scitt reason | Reported stopping point |
| --- | --- | --- |
| `indefinite_array`, `indefinite_protected_bstr` | `cbor_indefinito` | Statement encoding |
| `duplicate_unprotected_label` | `cbor_chiave_ripetuta` | Statement encoding |
| `detached_statement` | `content_missing` | Missing statement payload, before the Receipt |
| `nonminimal_tag` | `firma_receipt_non_valida` | Receipt signature check |

Only the last variant reached the Receipt signature check according to
the reporter. The five refusals contribute no matches or mismatches to
the comparison of Receipt calculations.

## Which bytes were checked?

[The input question][input] concerned two different files. VSO generated the
24 inputs twice at `32776ffd` and reported the same 64,518 bytes both times.
The reporter’s digest matches that output. The generator has its own digest.

| Artifact | SHA-256 |
| --- | --- |
| [Generator at `32776ffd`][script] | `a51ea1ae59f195887330b023b6d512e3545c44204e1b07c3bd80e1ecd53fc319` |
| [Generated input file][inputs] | `7b18cf711979466979b795a152f8bf43728081a3db5b295eaa368ba961f0006d` |
| [Saved macOS output][output], 2,668 bytes | `136f8a8170ee75268fbd044c6fe824a60b8f2085c02ff7f3e5eccc252f7ed78d` |

To check the output digest, read the raw comment body. Keep the final LF
and the trailing space on each of the 14 supplemental `PASS` lines.
This command reads the text without executing anything from the comment.

```sh
gh api repos/veritaschain/vcp-spec/issues/comments/8305082137 | python3 -c '
import hashlib, json, sys
body = json.load(sys.stdin)["body"]
data = body.split("```text\n", 1)[1].split("```", 1)[0].encode("utf-8")
print(len(data.splitlines()), len(data), hashlib.sha256(data).hexdigest())
'
```

## Scope and disclosure

Locatelli reports that AI tools wrote pq-scitt, an agent he operates ran
the checks, and he had VSO’s expected results. VSO supplied the fixtures.
The output establishes no key authorisation, service trust, context
decision or log consistency. [Issue #37][intake] stays open. This report
does not change any VCP requirement or add to either count under the
[proposed criteria][counts].

*First-party comparison by VeritasChain Standards Organization (VSO), prepared with AI assistance.*

[report]: https://github.com/veritaschain/vcp-spec/issues/37#issuecomment-8250672689
[output]: https://github.com/veritaschain/vcp-spec/issues/37#issuecomment-8305082137
[reply]: https://github.com/veritaschain/vcp-spec/issues/37#issuecomment-8305159741
[input]: https://github.com/veritaschain/vcp-spec/issues/37#issuecomment-8303802096
[intake]: https://github.com/veritaschain/vcp-spec/issues/37
[counts]: https://github.com/veritaschain/vap-spec/issues/271
[original]: https://github.com/veritaschain/vcp-spec/blob/32776ffd65f191b487cde21277723451f41ad083/proposals/scitt-receipt-context-2026-11-25/replay/README.md#fixed-inputs-and-trust
[expected45]: https://github.com/veritaschain/vcp-spec/blob/32776ffd65f191b487cde21277723451f41ad083/proposals/scitt-receipt-context-2026-11-25/replay/additional/expected.json
[script]: https://github.com/veritaschain/vcp-spec/blob/32776ffd65f191b487cde21277723451f41ad083/proposals/scitt-receipt-context-2026-11-25/replay/additional/generate.py
[inputs]: https://github.com/veritaschain/vcp-spec/blob/e464a1c623b2ecbd319a6892f3e0df63111e6d9d/proposals/scitt-receipt-context-2026-11-25/replay/additional/generated.sha256
[note]: https://github.com/veritaschain/vcp-spec/blob/e464a1c623b2ecbd319a6892f3e0df63111e6d9d/proposals/scitt-receipt-context-2026-11-25/replay/external-replay-2026-12-31.md
[tree]: https://github.com/veritaschain/vcp-spec/blob/8b6c14cc85a9a1263a07302dfee4d7bee0c50577/experiments/scitt-ccf08-receipt-context/data/tree.json
[expected60]: https://github.com/veritaschain/vcp-spec/blob/8b6c14cc85a9a1263a07302dfee4d7bee0c50577/experiments/scitt-ccf08-receipt-context/expected.json
