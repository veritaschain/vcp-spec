# Log key history and point-in-time answers

**First-party experiment, 25 December 2026. AI-assisted and unadopted. Changes no VCP, VAP or SCITT requirement.**

A checkpoint verifies, a witness cosigned it at 1000, and the log has since changed keys.
Was the entry in the log by 1500? The answer depends on whose judgement the auditor accepts
for the old key. Ten synthetic cases vary only that evidence.

The question and answer behind this set are on ietf-wg-scitt/examples issue #9
([question](https://github.com/ietf-wg-scitt/examples/issues/9#issuecomment-8021904503),
[answer](https://github.com/ietf-wg-scitt/examples/issues/9#issuecomment-8031244782), 24 December 2026).
The published [point-in-time v1 vectors](https://github.com/ietf-wg-scitt/examples/tree/493b7373e573a8dea101698ec2ce3589415cf17b/test-vectors/point-in-time)
(PR #10) take both keys as trusted and model no rotation.

## The two policies

| Policy | A checkpoint counts when |
| --- | --- |
| **Witness delegation** | the auditor lets this witness authenticate checkpoints for this origin, and accepts its clock |
| **Key evidence** | a record from an authority the auditor already trusts, other than the log itself, covers the log key for that checkpoint. The witness supplies the time only |

Both need a valid cosignature and a valid inclusion proof. Tolerance is 0.

## The log

Origin `log.example.test/key-history`, 8 entries, question about entry 3.
Old key K1 signed size 5. New key K2 signed size 8, cosigned at 2000. A consistency proof links the two.
An exact record covers K2 at size 8 in every case. K1 retires at 1800 where a record says so.

## The cases

Each cell gives the upper bound, then whether presence by T is established.
`no` means the supplied evidence does not establish it. It is never evidence of absence.

| Case | T | What the auditor holds about K1 | Witness delegation | Key evidence |
| --- | ---: | --- | --- | --- |
| KH-01 | 1500 | Public key, no record | 1000, yes | 2000, **no** |
| KH-02 | 2500 | Same as KH-01 | 1000, yes | 2000, yes |
| KH-03 | 1500 | Exact record for size 5, issued at 2200 | 1000, yes | 1000, yes |
| KH-04 | 1500 | As KH-03, but the witness is delegated for another origin only | none, **no** | 1000, yes |
| KH-05 | 1500 | Valid until 1800, no start limit | 1000, yes | 1000, yes |
| KH-06 | 1950 | Valid until 1800, but the cosignature is dated 1900 | 1900, yes | 2000, **no** |
| KH-07 | 1500 | Valid only from 1200 | **open** (1000) | 2000, **no** |
| KH-08 | 1500 | Exact record signed by K2, the log's own new key | 1000, yes | 2000, **no** |
| KH-09 | 1500 | K1's public key was not kept | 1000, yes | 2000, **no** |
| KH-10 | 1500 | Valid from 900 to 1800 | 1000, yes | **open** (1000) |

`open` marks a question the sources do not settle. It is not a pass.

- **KH-07.** The answer in #9 covers a *missing* record. Here a trusted record says K1 was not yet
  authorised when the witness cosigned. Does the delegation still stand?
- **KH-10.** An Ed25519 log signature carries no time. The cosignature shows it existed by 1000, not that it
  was made after 900. Does "authorised for that checkpoint" mean at signing or when the witness saw it?

KH-06 differs from KH-07. A signature seen at 1900 may have been made before 1800, so the record does not contradict
the signature. A reviewer who reads a witness still accepting a retired key as a conflict would mark KH-06 open too.

## Where each expectation comes from

| Case | Basis |
| --- | --- |
| KH-01 | Stated in the answer: both bullets under "Your two policies" |
| KH-02 | Same rule at a later T. Same shape as the omitted-checkpoint pair in [#9](https://github.com/ietf-wg-scitt/examples/issues/9#issuecomment-7950536923) |
| KH-03 | PR #10 README: the stricter auditor "would need an additional input". This supplies one |
| KH-04 | PR #10 README names two separate conditions, authentication for this origin and the clock |
| KH-05, 06, 07, 10 | Point 3 in #9 (an anchor time is an upper bound) and [tlog-checkpoint v1.1.0](https://c2sp.org/tlog-checkpoint@v1.1.0) (Ed25519 log signatures have no timestamp) |
| KH-08 | The policy asks for *independent* evidence. Point 4 in #9 labels a service's own claim as such |
| KH-09 | [signed-note v1.1.0](https://c2sp.org/signed-note@v1.1.0) (ignore unknown keys) and [tlog-witness v1.1.0](https://c2sp.org/tlog-witness@v1.1.0#add-checkpoint) (verify the log signature before cosigning) |

Only KH-01 was answered directly in #9. The rest are our derivations and need review.
KH-09 also departs from the v1 field definition, where `inclusion_verified` needs both signatures.

## Run

Tested with Python 3.12.3 and 3.13.18, `cryptography` 50.0.0 and 50.0.1, Node.js 22.24.0 and 24.24.0. Offline after installation.

```sh
python3 -m pip install -r requirements.txt
sha256sum -c SHA256SUMS
python3 -B run.py | cmp - results.json
python3 upstream.py <checkout of PR #10>/test-vectors/point-in-time/v1
```

| Check | Result |
| --- | --- |
| Python and Node.js against `expected.json`, fixed before either evaluator was written | 10 of 10 each |
| Twelve wrong policy rules | All change at least one policy answer. KH-02, 04, 06, 07, 08, 09 and 10 are each the only case that catches one of them |
| Fifteen controls: eight damaged inputs, four valid but mismatched ones, three local rules | Expected answers, same in both languages |
| Eleven checks removed from `check.py` one at a time | Every removal is caught by a control. **None is caught by the ten cases** |
| `data/artifacts.json` rebuilt | Byte-identical |
| Our evaluator on the five published v1 vectors, and on the two omitted-checkpoint figures | Agrees. `at_or_after_T_answer` and `not_before` were not compared. Their tools were not run |

Applied to the published v1 bytes, the key-evidence policy returns no bound for any of the five cases,
because v1 supplies no key record. The two policies therefore cannot be told apart beyond "all or nothing" there.

KH-01, KH-03 and KH-05 are reference points: the stated answer, the exact record and the interval record.

The ten cases separate policies. They do not show that a verifier binds a record to the right key, origin and
checkpoint. An implementation that passes only the ten cases could still accept a record about something else,
so run the controls in `run.py` as well.

## What existing work already covers

| Left out here | Already in |
| --- | --- |
| Authority named only by the presenter, successor denied, record for another exact Receipt | [PR #60](https://github.com/veritaschain/vcp-spec/pull/60), T1 to T3 |
| Historical key kept, lost, compromised or unproven for a **Receipt** | [PR #45](https://github.com/veritaschain/vcp-spec/pull/45), CX-09, 10, 14, 19, 21 |
| Wrong service or wrong entry in a record | PR #45, CX-15, CX-20 |
| Policy cutover, compromise bounds, boundary instants | [vap-spec LTEP](https://github.com/veritaschain/vap-spec/tree/a5643b6ddbf698991a543a2b828ea839b14d5077/experiments/ltep), H and J series |
| Rewritten log, omitted checkpoint | PR #10 and issue #9 |
| The two policies in prose | [vap-spec note, 24 December](https://github.com/veritaschain/vap-spec/blob/a5643b6ddbf698991a543a2b828ea839b14d5077/disclosures/2026-12-24-vcp-witness-time.md) |

None of these asks what a cosigned checkpoint establishes at a time T when the log key's history is in doubt.

## Limits

- **Two meanings of "witness".** Here it is a C2SP witness, which checks the log's signature before cosigning.
  The witness in [VCP-CP-2026-008](../../proposals/integrity-split-2026-12-13/VCP-CP-2026-008.md) is an evidence holder signing later. That text says it cannot confer missing
  authorization on a source, so it can never supply the delegation basis used here.
- The key record format, its field names and the status labels are local to this test. So are three rules: a conflict
  between trusted records outranks coverage, an interval includes its start instant, and it excludes its end instant.
- A cosignature does not name the log key the witness accepted. The witness monitoring endpoint must return the log
  signature it verified, but only for a recent checkpoint and in an unsigned HTTP response. No case uses it.
- No Receipt, COSE, live witness, RFC 3161 token, revocation, second witness or non-zero tolerance.
- One author wrote both evaluators and the expectations. This is not independent reproduction.
- All signing seeds are public. Never reuse them.
