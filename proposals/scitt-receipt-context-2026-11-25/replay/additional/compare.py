"""Compare the independently recorded case oracle to actual reports."""
import argparse
import json
from pathlib import Path


def require(ok, reason):
    if not ok:
        raise SystemExit(reason)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("fixtures", type=Path)
    p.add_argument("python_report", type=Path)
    p.add_argument("go_report", type=Path, nargs="?")
    a = p.parse_args()
    expected = json.loads(Path(__file__).with_name("expected.json").read_bytes())
    actual = json.loads(a.python_report.read_bytes())
    require(len(actual) == len(expected), "assessment count differs")
    selected = [{key: row[key] for key in oracle}
                for oracle, row in zip(expected, actual)]
    require(selected == expected, "oracle mismatch: " + json.dumps([
        {"expected": e, "actual": r} for e, r in zip(expected, selected) if e != r
    ]))
    if a.go_report:
        require(json.loads(a.go_report.read_bytes()) == actual, "Python/Go output disagreement")
    lookup = {(r["case"], r["variant"]): r for r in actual}
    first = lookup["CX-05", "unprotected_map_added"]
    changed = lookup["CX-06", "retained_length_changed"]
    require(first["entry_sha256"] != changed["entry_sha256"], "retained length did not alter E")
    same = [lookup["CX-18", v] for v in ("original_size_4", "mutated_size_3")]
    require(same[0]["computed_root"] == same[1]["computed_root"]
            and same[0]["receipt_sha256"] != same[1]["receipt_sha256"],
            "tree-size experiment did not preserve root while changing Receipt bytes")
    fixed = json.loads(Path(__file__).resolve().parents[1].joinpath("bundle.json").read_bytes())
    import hashlib
    require(first["entry_sha256"] == hashlib.sha256(bytes.fromhex(fixed["statement"])).hexdigest(),
            "unprotected map change did not preserve E")
    for row in actual:
        require(all(row[k] == "unassessed" for k in (
            "position_and_size", "issuance_time", "history_consistency",
            "source_completeness", "local_vcp_batch_integrity")), "claim scope expanded")
    print(f"{len({row['case'] for row in actual})} additional cases, {len(actual)} assessments match the oracle"
          + (" and both implementations" if a.go_report else " (Python only)"))


if __name__ == "__main__":
    main()
