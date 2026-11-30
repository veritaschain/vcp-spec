# Supplemental Receipt-context cases (30 November 2026)

**Unadopted experimental candidate.** The original seven-case fixture, hashes,
expected outputs and captured 27 November transcripts remain untouched. This
separate corpus covers the fifteen other case IDs (24 assessments including
encoding and mutation variants). The generator uses only public synthetic keys
and fixed inputs. The oracle is authored from ../cases.md independently of the
verifier. No real service or legal/operational conclusion is implied.

The new fixture file is generated deterministically and retained with SHA-256
and actual reports in a separate CI artifact. Until CI runs successfully, these
are expected outcomes, not measured results. The Python implementation checks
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
python additional/generate.py --output "$work/fixtures.json"
python additional/verify.py "$work/fixtures.json" > "$work/python.json"
(cd go && go run -mod=readonly ./extra "$work/fixtures.json") > "$work/go.json"
python additional/compare.py "$work/fixtures.json" "$work/python.json" "$work/go.json"
sha256sum "$work/fixtures.json" "$work/python.json" "$work/go.json"
```

The output records source, statement/entry/Receipt digests, the diagnostic
signature math, rule matches and scoped outcome. An execution error is not a
successful negative vector. Five additional properties remain unassessed.
The Go implementation decodes the same raw fixtures with fxamacker CBOR, uses the
standard-library Ed25519 implementation, and computes the proof and context
outcomes without loading the oracle. Both complete parsed reports must agree.
Independent external reproduction is a separate completion gate; this supplement
is not a full SCITT/VCP implementation.
