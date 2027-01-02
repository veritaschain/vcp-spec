# Supplemental first-party replay observation — 30 November 2026

**Status:** measured experimental results, unadopted; no external reproduction.
**Exact tested source:** [`d72cab8546a2022c831fc36fc74355085a26e68c`](https://github.com/veritaschain/vcp-spec/commit/d72cab8546a2022c831fc36fc74355085a26e68c).
**Hosted run:** [46343152538](https://github.com/veritaschain/vcp-spec/actions/runs/46343152538),
job [141599256095](https://github.com/veritaschain/vcp-spec/actions/runs/46343152538/job/141599256095).
**Retained CI artifact:** [15343340885](https://github.com/veritaschain/vcp-spec/actions/runs/46343152538/artifacts/15343340885),
artifact digest `sha256:88aa315c084536848685ae227a3aa6977ac2afa8c8f2a946f4edddc60ddc1eba`.
The workflow retains generated exact fixture bytes, separate Python and Go JSON
reports, environment and checksums for 30 days. The artifact digest identifies
the uploaded archive, not a claim that the archive has independent provenance.

## Observed execution

The job completed successfully, including the original input hash check,
original two-language replay, comparison with the original recorded
transcripts, supplemental generation, both supplemental verifiers, and the
oracle/report comparator. The job log contains these two summary lines:

```text
7 cases, 8 receipt assessments: both replays and recorded outputs agree
15 additional cases, 24 assessments match the oracle and both implementations
```

The supplemental comparison verifies full parsed report equality across both
implementations and compares the per-assessment outcome, diagnostic signature
math and number of matching rules against the separately committed oracle.
Accordingly the following expected-label counts are also the observed counts
for each supplemental implementation, within that tested fixture corpus:

| Result label | Expected | Observed Python | Observed Go |
| --- | ---: | ---: | ---: |
| `context_insufficient_rule` | 6 | 6 | 6 |
| `rejected_context_conflict` | 1 | 1 | 1 |
| `verified_inclusion` | 4 | 4 | 4 |
| `rejected_receipt_proof_or_signature` | 5 | 5 | 5 |
| `rejected_restricted_input` | 5 | 5 | 5 |
| `context_ambiguous_rule` | 1 | 1 | 1 |
| `context_insufficient_key` | 1 | 1 | 1 |
| `rejected_service` | 1 | 1 | 1 |

Together the original and supplemental corpora now exercise all 22 matrix
case IDs, 32 assessments per implementation. This is coverage of the chosen
variants, not exhaustive testing or conformance. Both implementations were
prepared by the same organization with AI assistance. Rerunning their code
does not establish independent authorship or independent external reproduction.
No original fixture, transcript, manifest, normative artifact or published
Internet-Draft has been changed. The supplemental oracle and deterministic
generator are retained in this directory; the original seven-case result files
remain the 27 November record. Tree position/size, issuance time, history
consistency, source completeness and local VCP batch integrity remain
unassessed. No open issue is closed or rule selected for adoption here.
