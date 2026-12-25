"""Compare both evaluators with the hand-written expectations, then check that the cases detect missing rules."""
import json
import subprocess
from collections import Counter

import build
import holder as h
from holder import v

PINS = {
    "cases.json": "044eabd796929a240c8b3226faa624c4fa08dbe59371dea77692eca0a4090f90",
    "holder.schema.json": "a0f68ebb1a9607b3e593c52490d806cd320c1e13f27e4c2e65ad83b5dcc085a4",
    "../../proposals/integrity-split-2026-12-13/VCP-CP-2026-008-r2-draft.md": "cfa5fb310bcc79a80a4bb747c24050f1e7c47290b3556594df950065f55f4139",
}
# Each rule of the draft, and the reading or mistake that replaces it when the rule is off.
RULES = {
    "after-end-open": "seen at or after the end is a failure",
    "chaining": "an earlier holder statement may be listed",
    "claimed-time": "ClaimedAtNs is accepted as a lower bound",
    "cofactorless": "the equation is multiplied by the cofactor",
    "commitment": "a source receipt counts although the signed manifest does not list it",
    "contradiction": "a lower bound later than the upper bound is ignored",
    "duplicates": "a repeated artifact identity is accepted",
    "end-exclusive": "the interval includes its end",
    "key-check": "every decodable key is accepted",
    "key-subgroup": "only small-order and non-canonical keys are rejected",
    "latest-bound": "the first listed receipt is the lower bound, not the latest",
    "lower-after-end": "a lower bound after the end is ignored",
    "lower-bound": "an upper bound inside the interval is enough for signing",
    "receipt-checks": "a receipt time counts although another receipt check did not pass",
    "revocation": "revocation evidence is ignored",
    "revocation-time": "a revocation without an effective time is ignored",
    "s-range": "S is not compared with the group order",
    "schema": "the closed schema is not applied",
    "unstated-is-signing": "an unstated interval is read as acceptance",
}


def run():
    for name, pin in PINS.items():
        v.require(v.hx((h.HERE / name).read_bytes()) == pin, "input drift " + name)
    stored = (h.HERE / "vectors.json").read_bytes()
    v.require(build.rendered() == stored, "vector drift")
    data = json.loads(stored, object_pairs_hook=v.distinct)
    want = json.loads((h.HERE / "cases.json").read_text(encoding="utf-8"), object_pairs_hook=v.distinct)
    v.require(list(data["cases"]) == list(want), "case names")
    cases = {k: h.merge(data["base"], p) for k, p in data["cases"].items()}

    node = json.loads(subprocess.run(["node", str(h.HERE / "check.mjs")], check=True, capture_output=True).stdout)
    for name, z in cases.items():
        v.require(h.summary(z) == want[name], "Python " + name)
        v.require(node.get(name) == want[name], "Node.js " + name)
    v.require(len(node) == len(want), "Node.js case count")

    removed = {}
    for rule in RULES:
        changed = {}
        for name, z in cases.items():
            got = h.summary(z, (rule,))
            if got != want[name]:
                changed[name] = f"{want[name][0]} -> {got[0]}"
        v.require(changed, "no case detects the missing rule " + rule)
        removed[rule] = changed

    # OpenSSL accepts all three rejected keys, so a verifier must check the key itself.
    for name in ("key-identity-forgery", "key-noncanonical", "key-torsion"):
        env = cases[name]["Envelope"]
        message = v.frame(h.H, "sign", env["Statement"])
        v.require(build.backend(bytes.fromhex(cases[name]["Keys"]["holder"]), message, env["Signature"]), name)
    small = {h.encode(h.mul(k, build.order8())) for k in range(8)}
    v.require(len(small) == 8 and all(h.key_point(k) is None for k in small), "small-order keys")

    before = json.loads((h.HERE.parent / "cp-008-009-review-vectors/cases.json").read_text())["Witness3"]
    v.require(set(before) <= set(want), "carried cases")
    return dict(
        cases=want, totals=dict(Counter(x[0] for x in want.values())),
        carriedFromReviewVectors=len(before),
        carriedVerdictChanges={k: f"{x} -> {want[k][0]}" for k, x in before.items() if x != want[k][0]},
        rulesRemoved=removed, vectorSHA256=v.hx(stored))


if __name__ == "__main__":
    print(json.dumps(run(), indent=1, sort_keys=True))
