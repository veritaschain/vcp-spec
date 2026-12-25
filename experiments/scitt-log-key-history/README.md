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
| KH-06 | 1950 | Valid until 1800, but the cosignature is dated 1900 | **open** (1900) | 2000, **no** |
| KH-07 | 1500 | Valid only from 1200 | **open** (1000) | 2000, **no** |
| KH-08 | 1500 | Exact record signed by K2, the log's own new key | 1000, yes | 2000, **no** |
| KH-09 | 1500 | K1's public key was not kept | **open** (1000) | 2000, **no** |
| KH-10 | 1500 | Valid from 900 to 1800 | 1000, yes | **open** (1000) |

`open` marks a question the sources do not settle for a log checkpoint. It is not a pass.

## The three open questions

[readings.json](readings.json) gives the answer under either reading. Both evaluators check both. Nothing here chooses one.

| Question | Cases | If yes | If no |
| --- | --- | --- | --- |
| Does the delegation stand when a trusted record says the key was not authorised at the witness time? | KH-06, KH-07 | 1900, yes. 1000, yes | 2000, no |
| Is the witness enough when the auditor cannot verify the log signature? | KH-09 | 1000, yes | 2000, no |
| Is the key's interval compared with the time the signature was *seen*, rather than made? | KH-10 | 1000, yes | 2000, no |

What we found in published sources, none of which addresses this exact situation:

- **KH-06 and KH-07.** The answer in #9 covers a *missing* record, not an adverse one.
  [ETSI EN 319 102-1 V1.4.1](https://www.etsi.org/deliver/etsi_en/319100_319199/31910201/01.04.01_60/en_31910201v010401p.pdf)
  makes the two differ for certificates. A signature known to exist before the certificate was issued fails (§5.5.4, step 4 b).
  One first seen after expiry is indeterminate (Table 6). It says nothing about delegating to a witness.
  A witness that still accepts a retired key need not be at fault: [witness-network.org](https://github.com/transparency-dev/witness-network/blob/5fa5dec3ebb5fb55fcdce7b5aef3a336b9ba3618/site/content/participate.md)
  tells witnesses not to change a configured log because a shared list changed.
- **KH-09.** [tlog-proof](https://github.com/C2SP/C2SP/blob/036496465e60816d209d67dbf550e5f3d7c79d81/tlog-proof.md#verifying-a-tlog-proof), step 2, and
  [tlog-policy](https://github.com/C2SP/C2SP/blob/036496465e60816d209d67dbf550e5f3d7c79d81/tlog-policy.md#what-is-a-policy) require a signature by a configured log key
  as well as the cosignatures. Against that, [tlog-witness v1.1.0](https://c2sp.org/tlog-witness@v1.1.0#add-checkpoint) has the witness verify that signature first.
- **KH-10.** Two precedents compare the interval with the time the signature was seen and ask for no lower bound: ETSI §5.5.4, and
  [sigstore-go](https://github.com/sigstore/sigstore-go/blob/6d9f61911c6ffc67472e1ca3f80451492b10a39d/pkg/verify/signed_entity.go#L738-L745) for a long-lived signing key.
  For a Rekor v2 checkpoint, which has no log time, sigstore-go [checks no interval at all](https://github.com/sigstore/sigstore-go/blob/6d9f61911c6ffc67472e1ca3f80451492b10a39d/pkg/verify/tlog.go#L118-L145).
  VSO's candidate text [P13 §4](https://github.com/veritaschain/vap-spec/blob/a5643b6ddbf698991a543a2b828ea839b14d5077/proposals/anchor-statement-candidates/README.md#4-the-signature-set)
  treats an anchor time as an upper bound only, unless a policy explicitly governs registration time. This record does not say
  what its interval governs, so the answer stays open. An independent lower bound at or after 900, such as a covered entry with a
  proven not-before time, would settle it under either reading. No case tests that yet.

## Where each expectation comes from

| Case | Basis |
| --- | --- |
| KH-01 | Stated in the answer: both bullets under "Your two policies" |
| KH-02 | Same rule at a later T. Same shape as the omitted-checkpoint pair in [#9](https://github.com/ietf-wg-scitt/examples/issues/9#issuecomment-7950536923) |
| KH-03 | PR #10 README: the stricter auditor "would need an additional input". This supplies one |
| KH-04 | PR #10 README names two separate conditions, authentication for this origin and the clock |
| KH-05, 06, 07, 10 | Point 3 in #9 (an anchor time is an upper bound) and [tlog-checkpoint v1.1.0](https://c2sp.org/tlog-checkpoint@v1.1.0) (Ed25519 log signatures have no timestamp). Open answers as above |
| KH-08 | The policy asks for *independent* evidence. Point 4 in #9 labels a service's own claim as such |
| KH-09 | Key evidence: no key, nothing to authorise. Witness delegation: open as above |

Only KH-01 was answered directly in #9. The rest are our derivations and need review.

**Changed after merge.** KH-06 and KH-09 first gave a plain yes under witness delegation. A source review the same day
found nothing that settles them, so both are now open. The first version also listed one reading of KH-07, KH-09 and KH-10
as a wrong rule. Those three entries are gone. Inputs and signed bytes are unchanged.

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
| Python and Node.js against `expected.json` | 10 of 10 each |
| Six readings, two for each open question | Expected answers in both languages. With every question closed, nothing stays open |
| Nine wrong policy rules | All change at least one policy answer. KH-02, 04, 06 and 08 are each the only case that catches one of them |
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
- The set assumes one origin with two successive keys. The witness protocol allows several keys for an origin, but a C2SP
  [log list](https://github.com/C2SP/C2SP/blob/036496465e60816d209d67dbf550e5f3d7c79d81/tlog-list.md#list-of-logs) gives each log one key. A log that rotates by starting a new origin is a different situation.
- No Receipt, COSE, live witness, RFC 3161 token, revocation, second witness or non-zero tolerance.
- One author wrote both evaluators and the expectations. This is not independent reproduction.
- All signing seeds are public. Never reuse them.
