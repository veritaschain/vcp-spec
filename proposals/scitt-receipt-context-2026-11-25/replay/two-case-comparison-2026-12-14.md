# One Receipt, two trust inputs

**14 December 2026 · Research note for [PR #45](https://github.com/veritaschain/vcp-spec/pull/45)**

Laurent Lemonnier (iSoluce) reported the following two results for the
[frozen fixture](https://github.com/veritaschain/vcp-spec/tree/f9f10e3edf0a31bce14718ac030288d2a2fa3e88/proposals/scitt-receipt-context-2026-11-25/replay).
VSO reproduced both with the same version of the
[iSoluce reader](https://github.com/Laurent-Lemonnier/dps-scitt-decision-layer/blob/e444fffb5a6488e9898061bc02c3c52ebdbf97b8/interop/receipt-size/verify_receipt.py).

| Case | Signed authorizations available | Keys passed to the reader | Reader result |
| --- | --- | --- | --- |
| CX-09 | K1 and K2 | K1 | Inclusion verified under the root signed by K1. |
| CX-10 | K2 only | None | Key lookup stopped at `no key for kid 'K1'`. |

Both cases use the same Signed Statement, A1 entry rule and K1 Receipt.
The K2 authorization binds a different Receipt digest. The caller checks
the signed authorizations and selects applicable keys before calling the
reader. The reader checks the Receipt using the supplied keys.

In CX-10 the reader returned before computing the root or checking the
Receipt signature. The [VSO replay](README.md#observations) records
`context_insufficient_key` for that condition. An invalid signature would
require a different observation.

## Repeat the two checks

This example uses VSO's existing [fixture helpers](replay_python.py) for
authorization selection. It exercises the external reader on the two fixed
inputs only. Start in the [replay directory](README.md#reproduce) of the
linked revision with its Python requirements installed. Save the linked
reader as `verify_receipt.py` in a temporary copy of that directory.
Verify the file hashes before importing the reader.

```sh
sha256sum -c inputs.sha256
echo 'e0fa74e789d75abae352c7e7f53a1eb2cd28f1e2eb32815e5ad328d9ccef142b  verify_receipt.py' | sha256sum -c -
```

Run the following with Python assertions enabled.

```python
import json
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
import replay_python as fixture
import verify_receipt as reader

def read(path):
    return json.loads(Path(path).read_bytes())

bundle, trust = read("bundle.json"), read("trust.json")
entry = bytes.fromhex(bundle["statement"])
receipt = bytes.fromhex(bundle["receipts"]["K1"])
digest = fixture.sha(receipt).hex()
assert digest == "4b8ace1361eca65f11badb80008d2ea018cffec5b959d1f7a8cdf2406e0af378"
subject = fixture.inspect_statement(entry, trust["issuer_public_key"])
headers = fixture.sign1(receipt)[0]
assert headers[15] == {1: trust["service"], 2: subject}
assert headers[4] == b"K1"
for case in ("CX-09", "CX-10"):
    view = trust["views"][case]
    assert view["receipts"] == ["K1"]
    rules = fixture.eligible_rules(bundle, trust, view, fixture.sha(entry).hex())
    assert rules == {("A1", "epoch-1")}
    record = fixture.eligible_key(bundle, trust, view["keys"], "K1", digest)
    keys = {}
    if record:
        keys["K1"] = Ed25519PublicKey.from_public_bytes(bytes.fromhex(record["public_key"]))
    result = reader.verify(entry, receipt, keys)
    if case == "CX-09":
        assert result["ok"] and list(keys) == ["K1"]
        assert result["root_hex"] == read("results/python.json")["root_sha256"]
    else:
        assert not keys and not result["ok"] and result["error"] == "no key for kid 'K1'"
    print(case, list(keys), result.get("root_hex", result.get("error")))
```

Expected output

```text
CX-09 ['K1'] c64e66d077ff1987c94c2d2935a6a1e5fadefc19d24c28a3ca992620d62a868a
CX-10 [] no key for kid 'K1'
```

## Scope

The comparison covers two of the 22 synthetic cases. It leaves issuance
time, historical key policy, tree size, leaf position, log consistency
and source completeness unassessed. The reader also flagged the fixture's
legacy EdDSA algorithm identifier and the absence of a signed checkpoint
binding size and position. The full corpus still needs external replay.
[Issue #37](https://github.com/veritaschain/vcp-spec/issues/37) remains open.
This result changes no protocol requirement and establishes no profile
conformance or standards adoption.
