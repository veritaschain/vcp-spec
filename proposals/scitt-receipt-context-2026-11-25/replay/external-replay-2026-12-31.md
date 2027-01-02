# External replay of Receipt arithmetic with a separately written verifier

**2 January 2027 · Research note for [PR #45](https://github.com/veritaschain/vcp-spec/pull/45)**

On 31 December 2026 the maintainer of
[pq-scitt](https://pypi.org/project/pq-scitt/0.6.0/) (GitHub
`robertolocatelli81-dev`)
[reported](https://github.com/veritaschain/vcp-spec/issues/37#issuecomment-8250672689)
a replay of this corpus, and of the 12 CCF -08 cases in
[PR #60](https://github.com/veritaschain/vcp-spec/pull/60), with pq-scitt 0.6.0.
VSO has not installed or run pq-scitt. This note records what was reported,
what VSO checked on its own side, and the digests that the report showed were
missing from this directory.

## What was reported

| Fixtures | VSO expectation | Reported pq-scitt result |
| --- | --- | --- |
| This corpus at `32776ffd`: original Receipts K1 and K2 | Verified, root `c64e66d0…a868a` | PASS, same root |
| This corpus: 24 supplemental assessments, field `receipt_math` | 14 `valid`, 5 `invalid`, 5 `not_checked` | 14 PASS, 5 REFUSED. The 5 `not_checked` inputs also REFUSED |
| PR #60 at `8b6c14cc`: Receipts I, M and M1only | `signature_math` and `digest` pass, root R4 | PASS, root `c9ea8b6a…a904` |
| PR #60: Receipt Mtwo | `digest` mismatch (case M5) | REFUSED, `leaf_differs` |

The reporter found no mismatch in what was compared. The report also describes
a control in which every single-bit change of six inputs was refused (15,336
changes).

The reporter states these limits:

- pq-scitt uses the keys it is given. It decides no rule, key authorization or
  service context, so it decides none of the `outcome` labels of this corpus.
- Of the eight fields of PR #60 it gives `digest` for four Receipts and
  `signature_math` for three of them.
- It has no check for a consistency-only Receipt, so cases M2, M3 and S1 to S4
  of PR #60 are not addressed.

The reporter discloses that AI tools wrote pq-scitt, that an AI agent operated
by the reporter did the run, that VSO's expected results were at hand during
it, that version 0.6.0 was published before the fixtures were downloaded, and
that the reporter and VSO have exchanged only public comments on ITU FG-TIDA
use case 92. These are the reporter's statements.

## What VSO checked (first-party, 2 January 2027)

- `32776ffd` was the head of PR #45 and `8b6c14cc` the head of PR #60 on that
  day.
- The "VSO expectation" column matches the files at those commits: the root in
  [README.md](README.md#fixed-inputs-and-trust), the 24 rows of
  [additional/expected.json](additional/expected.json), and cases S1, M1, M4
  and M5 with root R4 in PR #60.
- The five `not_checked` inputs are the five CX-08 variants. VSO's replay
  stops them at the restricted-input check and records no Receipt arithmetic,
  so there is nothing on VSO's side to compare with the reported refusals.
- The report gave one SHA-256 value for the supplemental inputs. It is the
  digest of the generated corpus, listed below. VSO generated the corpus twice
  at `32776ffd` with CPython 3.13.18, cbor2 5.6.5 and cryptography 50.0.0 and
  got that value both times.

VSO has not checked the right-hand column, the single-bit control, or the
output of the reported commands, which is not attached to the report. VSO
[asked for that output](https://github.com/veritaschain/vcp-spec/issues/37#issuecomment-8303802096)
on 2 January 2027.

## Digests

The report noted that no digest was committed for the supplemental generator
or its output. They are now in
[additional/inputs.sha256](additional/inputs.sha256) and
[additional/generated.sha256](additional/generated.sha256), and the workflow of
this pull request checks both.

| What | SHA-256 |
| --- | --- |
| `make_fixtures.py`, imported by the generator | `05fadb4f50022cecdd2433d8e21080ea6fb33d414dd237b26ddad8cd53dfe40a` |
| `additional/generate.py` | `a51ea1ae59f195887330b023b6d512e3545c44204e1b07c3bd80e1ecd53fc319` |
| `additional/expected.json` | `0930f928b41db2ce59e6c63d5ad30aa1a8dc4b8025e5de320a545bf1231a28b7` |
| Output of `additional/generate.py`: 24 inputs, 64,518 bytes | `7b18cf711979466979b795a152f8bf43728081a3db5b295eaa368ba961f0006d` |

From this directory:

```sh
work=$(mktemp -d)
sha256sum -c additional/inputs.sha256
python additional/generate.py --output "$work/fixtures.json"
(cd "$work" && sha256sum -c "$OLDPWD/additional/generated.sha256")
```

## Scope

The reported replay covers Receipt arithmetic: inclusion proofs and
signatures. It leaves every context decision of this corpus unassessed, and
VSO has not repeated it. It is recorded as received and is not counted. The
counting criteria are
[under comment](https://github.com/veritaschain/vap-spec/issues/271).
[Issue #37](https://github.com/veritaschain/vcp-spec/issues/37) remains open.
This result changes no protocol requirement and establishes no profile
conformance or standards adoption.

*First-party note, prepared with AI assistance.*
