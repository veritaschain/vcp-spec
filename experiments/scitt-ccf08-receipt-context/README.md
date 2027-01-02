# SCITT CCF -08 Receipt checks for VCP issue #37

Can a verifier report inclusion when the evidence for continuity is missing?
This experiment varies the evidence available to the verifier across **12 cases**
using seven signed Receipts and two synthetic Signed Statements. It accompanies
[the results in issue #37](https://github.com/veritaschain/vcp-spec/issues/37#issuecomment-7859312562)
and the [IETF Last Call comment](https://mailarchive.ietf.org/arch/msg/last-call/PSJ9YCQnT4-XD-Blt3Hi7YDeU24/)
on [CCF -08](https://datatracker.ietf.org/doc/html/draft-ietf-scitt-receipts-ccf-profile-08).

## Reproduce the results

Run from this directory with Node.js 24. The replay uses only built-in modules.

```sh
node replay.mjs
```

The command prints JSON with `"matched": 12` and exits with a nonzero status
on a mismatch. A match means the observed result agrees with the expected
outcome, including failures and open questions. Only **M1 and S3** advance
the simulated checkpoint. Each case starts with fresh local state.

For a full check, use Node.js and a Python 3.12 environment with `cryptography`
installed. The recorded runs used Node.js 24.24.0, Python 3.12.16 and
`cryptography` 50.0.0. Keep Python assertions enabled.

```sh
# In a virtual environment, if needed
python3 -m pip install 'cryptography==50.0.0'
python3 check.py
```

[check.py](check.py) verifies [SHA256SUMS](SHA256SUMS), runs both checks,
compares their output with the recorded transcripts and regenerates [data/](data/)
in a temporary directory for byte comparison. All checks run offline once
dependencies are installed. The checksum list covers the distributed files
except itself and does not authenticate the publisher.

## How to read the cases

R3 denotes the latest previously verified root when available. R4 is the
requested target. The R labels identify roots in this synthetic tree.
The verifier checks that all proofs **within each Receipt** yield the same
newer root and verifies the signature over that root. Every signature passes
this mathematical check. Key authorization and the evidence for each claim
are evaluated separately.

| Case | Receipt(s) | Evidence tested | Inclusion | Continuity |
| --- | --- | --- | --- | --- |
| M1 | M | Only the second proof starts at R3. Both end at R4. | pass | pass |
| M2 | M | Only the presenter supplies R3. | open | insufficient |
| M3 | M | The candidate Signed Statement is unavailable. | insufficient | open |
| M4 | M1only | The only consistency proof starts at R1. | withheld | failed |
| M5 | Mtwo | A second inclusion proof covers a different statement. | failed | withheld |
| S1 | I | No separate consistency Receipt is available. | pass | insufficient |
| S2 | I + C14 | The separate proof links R1 to R4. | pass | failed |
| S3 | I + C34 | The separate proof links R3 to R4. | pass | pass |
| S4 | I + C35 | The separate proof links R3 to R5. | pass | failed |
| T1 | M | Only the presenter supplies the configuration signer. | insufficient | insufficient |
| T2 | M | Local policy explicitly denies the successor. | denied | denied |
| T3 | I + C34 | Authorization covers the exact digest of I only. | pass | insufficient |

- **M1–M3** use identical Receipt bytes with inclusion (`-1`) and consistency
  (`-2`) proofs. `open` marks the two single-claim questions sent to the IETF.
  Neither counts as a successful claim.
- **M4–M5** use `withheld` when the local policy declines partial success
  after another check on the same mixed Receipt fails.
- **S1–S4** keep the standalone inclusion Receipt fixed. In S4 the separate
  Receipt is correctly signed over a different target.
- **S3 and T3** use the same pair of Receipts. I and C34 share a protected
  header, signature and root. Their unprotected proofs differ, so only I
  matches the digest authorized in T3.

## Files and provenance

- [cases.json](cases.json) selects inputs for each case.
  [expected.json](expected.json) records the expected checks and local decisions.
  [local.json](data/local.json) supplies the starting trust configuration.
  [presented.json](data/presented.json) holds the presenter's claims.
- [replay.mjs](replay.mjs) computes the results before comparing them with the
  expectations and [reference roots](data/tree.json). See [results.json](results.json).
- [crosscheck.py](crosscheck.py) separately recomputes signatures, digests,
  roots, links and authorization scope, then compares those facts with the
  Node.js transcript. It leaves reporting policy to the Node.js replay.
  See [python-facts.json](python-facts.json).
- [build.py](build.py) constructs the tree and emits the fixture files.
  To inspect a separate build, run `python3 build.py NEW_DIRECTORY` with
  a path that does not exist.

The only inputs reused from [PR #45 at 32776ffd](https://github.com/veritaschain/vcp-spec/tree/32776ffd65f191b487cde21277723451f41ad083/proposals/scitt-receipt-context-2026-11-25/replay)
are `statement` and `sibling_statement` from `bundle.json` and
`issuer_public_key` from `trust.json`. The Signed Statements already have empty
unprotected headers and use the original algorithm identifier `-8`. The new
Receipts use Ed25519 (`-19`) and the requested VDS value `2` from CCF -08 §2.

These AI-assisted, first-party tests cover a fixed CBOR subset. All key
material and evidence strings used to generate fixtures are public test
constants. Never use them in production. The local outcomes add no VCP
requirements and establish no independent reproduction, live-service
interoperability or completeness of source records.
