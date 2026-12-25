"""Run every check in this directory. Offline. Exit status 0 only if all of them hold."""
import base64, copy, json, subprocess, sys, tempfile, types
from pathlib import Path
import build, check

HERE = Path(__file__).resolve().parent
read = lambda p: json.loads((HERE / p).read_text("utf-8"))

# Wrong policy rules. The ten cases must catch each one.
WRONG_RULES = {
    "supplied_key_is_authorised": "a key that verifies is treated as authorised",
    "consistency_carries_key_authority": "a later authorised head authorises the earlier one through the consistency proof",
    "one_bound_for_both_policies": "the earliest cosigned time is reported whatever the policy",
    "record_issue_time_is_the_bound": "the record's issue time replaces the witness time",
    "clock_trust_is_delegation": "trusting the witness clock is taken as trusting it for this origin",
    "retired_key_is_void": "a retired key counts for nothing, even before its end date",
    "interval_ignores_time": "an interval record is accepted without comparing it to the witness time",
    "interval_end_is_ignored": "only the start of an interval is compared with the witness time",
    "successor_is_authority": "the log's own new key may authorise the old one",
}
# Checks removed from the source of check.py. The ten cases do not see these. A control must.
REMOVED_CHECKS = {
    "record scope": ('if scope["note_sha256"] != sha(note["text"].encode()).hex():', "if False:"),
    "record log key": (' or body["log_vkey"] != note["log_vkey"]:', ":"),
    "record origin": ('body["origin"] != note["origin"] or ', ""),
    "record signature": ('if not verifies(bytes.fromhex(rec["signer"]), unb64(rec["signature"]), RECORD_PREFIX + rec["body"].encode()):', "if False:"),
    "checkpoint origin": ('n["origin"] == meta["origin"] and inc', "inc"),
    "inclusion proof": ('and inc and n["cosignature"]', 'and n["cosignature"]'),
    "cosignature": ('and n["cosignature"] == "valid" and', "and"),
    "log signature of a known key": (' and n["log_signature"] != "invalid":', ":"),
    "conflict before coverage": ('("contradicts", "covers", "open", "not_shown")', '("covers", "contradicts", "open", "not_shown")'),
    "interval end is exclusive": ('t >= scope["to"]', 't > scope["to"]'),
    "interval start is inclusive": ('t < scope["from"]', 't <= scope["from"]'),
}


def node(meta, art, reading=None):
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "input.json"
        p.write_text(json.dumps({"cases": meta, "artifacts": art, "reading": reading or {}}), "utf-8")
        return json.loads(subprocess.check_output(["node", str(HERE / "check.mjs"), str(p)]))


def without(old, new):
    """check.py with one check removed."""
    source = (HERE / "check.py").read_text("utf-8")
    if source.count(old) != 1:
        raise SystemExit(f"check.py no longer contains exactly one: {old}")
    module = types.ModuleType("edited")
    module.__file__ = str(HERE / "check.py")
    exec(compile(source.replace(old, new), "edited", "exec"), module.__dict__)
    return module


def flip_hex(s):
    return ("0" if s[0] != "0" else "1") + s[1:]


def flip_blob(note, line_index, byte):
    lines = note.split("\n")
    dash, name, blob = lines[line_index].split(" ")
    raw = bytearray(base64.b64decode(blob))
    raw[byte] ^= 1
    lines[line_index] = f"{dash} {name} {base64.b64encode(raw).decode()}"
    return "\n".join(lines)


def controls(meta, art):
    """name -> (case, cases, artifacts, expected (witness, key)), each side (not_after, open_not_after, held_at_T)."""
    out = {}
    lost, yes = (2000, None, False), (1000, None, True)

    def add(name, case, want, change, extra_records=()):
        m, a = copy.deepcopy(meta), copy.deepcopy(art)
        change(a)
        next(c for c in m["cases"] if c["id"] == case)["records"] += list(extra_records)
        out[name] = (case, m, a, want)

    cp = lambda *flip: lambda a: a["checkpoints"].update({"cp5-1000": flip_blob(a["checkpoints"]["cp5-1000"], *flip)})
    swap = lambda kind, name, value: lambda a: a[kind].update({name: value})
    rec = lambda f: lambda a: f(a["records"]["K1-exact-cp5"])
    other = "other.example.test/log"

    add("damaged: log signature", "KH-03", (lost, lost), cp(4, 20))
    add("damaged: cosignature", "KH-03", (lost, lost), cp(5, 40))
    add("damaged: cosignature timestamp", "KH-03", (lost, lost), cp(5, 11))
    add("damaged: inclusion proof", "KH-03", (lost, lost), lambda a: a["inclusion"]["5"].__setitem__(0, flip_hex(a["inclusion"]["5"][0])))
    add("damaged: record signature", "KH-03", (yes, lost), rec(lambda r: r.update(signature="AA" + r["signature"][2:])))
    add("damaged: record body", "KH-03", (yes, lost), rec(lambda r: r.update(body=r["body"].replace('"issued_at":2200', '"issued_at":2201'))))
    add("damaged: entry bytes", "KH-03", ((None, None, False),) * 2, lambda a: a.update(entry_hex=flip_hex(a["entry_hex"])))
    add("damaged: consistency proof", "KH-03", (yes, yes), lambda a: a["consistency_5_8"].__setitem__(0, flip_hex(a["consistency_5_8"][0])))

    # Validly signed by the trusted authority, but about something else.
    add("mismatch: record covers another checkpoint", "KH-03", (yes, lost), swap("records", "K1-exact-cp5", build.record("K1", build.exact(8))))
    add("mismatch: record names the other log key", "KH-03", (yes, lost), swap("records", "K1-exact-cp5", build.record("K2", build.exact(5))))
    add("mismatch: record is for another origin", "KH-03", (yes, lost), swap("records", "K1-exact-cp5", build.record("K1", build.exact(5), origin=other)))
    add("mismatch: checkpoint is for another origin", "KH-03", (lost, lost), swap("checkpoints", "cp5-1000", build.checkpoint(5, "K1", 1000, other)))

    # Local choices of this test, not taken from a source.
    add("local rule: two trusted records conflict", "KH-03", ((2000, 1000, "open"), lost), lambda a: None, ["K1-1200-to-1800"])
    add("local rule: cosigned at the end instant", "KH-06", ((2000, 1800, "open"), lost), swap("checkpoints", "cp5-1900", build.checkpoint(5, "K1", 1800)))
    add("local rule: cosigned at the start instant", "KH-07", ((1200, None, True), (2000, 1200, "open")), swap("checkpoints", "cp5-1000", build.checkpoint(5, "K1", 1200)))
    return out


def main():
    failed = []
    def ok(name, cond):
        if not cond:
            failed.append(name)
        return bool(cond)
    meta, art, expected = read("cases.json"), read("data/artifacts.json"), read("expected.json")
    side = lambda r: (r["not_after"], r["open_not_after"], r["held_at_T"])
    answers = lambda r: (side(r["witness_delegation"]), side(r["key_evidence"]))
    report = {"artifacts_rebuilt_identically": ok("rebuild", (json.dumps(build.artifacts(), indent=1, ensure_ascii=False) + "\n").encode()
                                                 == (HERE / "data/artifacts.json").read_bytes())}
    py, js = check.run(), node(meta, art)
    ok("case list", set(py) == set(js) == set(expected))
    report["cases"] = {c: {"python": ok(c + " python", py[c] == e), "node": ok(c + " node", js[c] == e)} for c, e in expected.items()}

    # Each open question, closed either way. Then every question at once: nothing may stay open.
    questions = read("readings.json")["readings"]
    report["readings"] = {}
    for q, body in questions.items():
        for choice, changes in body.items():
            if choice == "question":
                continue
            want = copy.deepcopy(expected)
            for case, sides in changes.items():
                want[case].update(sides)
            p, n = check.run(reading={q: choice}), node(meta, art, {q: choice})
            report["readings"][f"{q}={choice}"] = {"changes": sorted(c for c in want if want[c] != expected[c]),
                                                   "python": ok(f"{q}={choice} python", p == want), "node": ok(f"{q}={choice} node", n == want)}
    for i, name in enumerate(("first", "second")):
        every = {q: [c for c in body if c != "question"][i] for q, body in questions.items()}
        closed = check.run(reading=every)
        ok(f"all {name} readings leave nothing open", all(s["held_at_T"] != "open" for r in closed.values() for s in (r["witness_delegation"], r["key_evidence"])))
        ok(f"all {name} readings parity", closed == node(meta, art, every))

    # A rule counts as caught only if a policy answer changes, not merely a diagnostic label.
    caught = {m: [c for c, r in check.run((m,)).items() if answers(r) != answers(expected[c])] for m in WRONG_RULES}
    for m, cases in caught.items():
        ok("undetected " + m, cases)
    report["wrong_rules"] = {m: {"meaning": WRONG_RULES[m], "caught_by": c} for m, c in caught.items()}
    report["cases_that_alone_catch_a_rule"] = sorted({c[0] for c in caught.values() if len(c) == 1})

    ctl = controls(meta, art)
    report["controls"] = {}
    for name, (case, m, a, want) in ctl.items():
        p, n = check.run(art=a, meta=m), node(m, a)
        report["controls"][name] = {"on": case, "as_expected": ok(name, answers(p[case]) == want),
                                    "python_equals_node": ok(name + " parity", p == n)}
    report["removed_checks"] = {}
    for name, edit in REMOVED_CHECKS.items():
        broken = without(*edit)
        hits = [c for c, (case, m, a, want) in ctl.items() if answers(broken.run(art=a, meta=m)[case]) != want]
        report["removed_checks"][name] = {"seen_by_the_ten_cases": any(answers(r) != answers(expected[c]) for c, r in broken.run().items()),
                                          "caught_by_control": hits}
        ok("unguarded " + name, hits)
    report["failed"] = failed
    print(json.dumps(report, indent=1))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
