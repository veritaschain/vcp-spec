# Supplemental Receipt-context cases (30 November 2026)

> **Supplemental execution, 30 November 2026 (JST):** The remaining 15 case IDs now have 24 bounded synthetic assessments. Both Python and Go reports matched the separately committed oracle; the original seven cases/eight assessments also reproduced the recorded outputs. See [the dated result record](observations-2026-11-30.md) and [CI run 46343152538](https://github.com/veritaschain/vcp-spec/actions/runs/46343152538). The earlier statements about 15 unexecuted cases describe the 27 November baseline, not the current draft branch. No independent implementation, normative adoption or full SCITT/VCP conformance is established.


**Unadopted experimental candidate.** The original seven-case fixture, hashes,
expected outputs and captured 27 November transcripts remain untouched. This
separate corpus covers the fifteen other case IDs (24 assessments including
encoding and mutation variants). The generator uses only public synthetic keys
and fixed inputs. The oracle is authored from ../cases.md independently of the
verifier. No real service or legal/operational conclusion is implied.

The new fixture file is generated deterministically and retained with SHA-256
and actual reports in a separate CI artifact. The first successful measured result is recorded in the dated observation above; the oracle remains separate from each verifier. The Python implementation checks
exact encoded retained CBOR elements, role-signed context, and cryptographic
proofs. Unknown protected label -65537 is purely a local test label. A1 and A2
are unregistered candidate names. Restricted CBOR rejection is not a statement
about all valid COSE encodings.

CX-13 uses distinct rule/epoch identities with identical A1 byte construction:
two mathematical matches are not proof of unique historical authorization.
CX-18 uses an identical signed root and signature with two different unsigned
tree-size inputs; the fixture makes no authenticated position/size claim.
CX-12 changes only unsigned metadata, so a per-Receipt context binding fails
even though the mathematical signature still verifies. CX-14 assumes a policy
requiring authenticated evidence of pre-compromise authorization; a self-asserted
time is insufficient. For CX-16 the separate fixture key authority authorizes
the exact mutated Receipt bytes so context is complete, without asserting
that its signature is valid.

Reproduce from the replay directory:
```sh
work=$(mktemp -d)
sha256sum -c additional/inputs.sha256
python additional/generate.py --output "$work/fixtures.json"
(cd "$work" && sha256sum -c "$OLDPWD/additional/generated.sha256")
python additional/verify.py "$work/fixtures.json" > "$work/python.json"
(cd go && go run -mod=readonly ./extra "$work/fixtures.json") > "$work/go.json"
python additional/compare.py "$work/fixtures.json" "$work/python.json" "$work/go.json"
sha256sum "$work/fixtures.json" "$work/python.json" "$work/go.json"
```

The two `sha256sum -c` lines were added on 2 January 2027. They check the
generator, the module it imports and the oracle, and then the generated corpus,
against digests committed on that day
([note](../external-replay-2026-12-31.md)).

The output records source, statement/entry/Receipt digests, the diagnostic
signature math, rule matches and scoped outcome. An execution error is not a
successful negative vector. Five additional properties remain unassessed.
The Go implementation decodes the same raw fixtures with fxamacker CBOR, uses the
standard-library Ed25519 implementation, and computes the proof and context
outcomes without loading the oracle. Both complete parsed reports must agree.
Independent external reproduction is a separate completion gate; this supplement
is not a full SCITT/VCP implementation.
