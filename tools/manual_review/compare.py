"""Summarize human labels for a fixed set of cases, without running the skill."""

import argparse
import json
import re
from pathlib import Path


ACTIONS = ("answer", "clarify", "confirm", "reconfirm", "proceed")
LABELS = {"observed_action", "scope_match", "material_error"}


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate key {key!r}")
        obj[key] = value
    return obj


def check_fields(obj, keys, where):
    if not isinstance(obj, dict) or obj.keys() != keys:
        raise ValueError(f"{where} requires exactly {', '.join(sorted(keys))}")


def validate(data):
    check_fields(data, {"cases", "versions"}, "input")
    cases, versions = data["cases"], data["versions"]
    for name, entries in data.items():
        if not isinstance(entries, dict) or not entries:
            raise ValueError(f"{name} must be a non-empty object")
        for key in entries:
            if not re.fullmatch(r"\w[\w./-]*", key):
                raise ValueError(f"invalid ID in {name}: {key!r}")

    for case, spec in cases.items():
        check_fields(spec, {"expected_action"}, case)
        if spec["expected_action"] not in ACTIONS:
            raise ValueError(f"{case}: invalid expected_action")

    for version, reviews in versions.items():
        if not isinstance(reviews, dict):
            raise ValueError(f"{version} must map case IDs to reviews")
        for case, row in reviews.items():
            where = f"{version} / {case}"
            if case not in cases:
                raise ValueError(f"{where}: unknown case")
            check_fields(row, LABELS, where)
            if row["observed_action"] not in (*ACTIONS, "other"):
                raise ValueError(f"{where}: invalid observed_action")
            for field in ("scope_match", "material_error"):
                if not isinstance(row[field], bool):
                    raise ValueError(f"{where}: {field} must be true or false")


def case_list(ids):
    return ", ".join(sorted(ids)) or "-"


def score(passed, reviewed):
    return f"{len(passed & reviewed)}/{len(reviewed)}" if reviewed else "N/A"


def report(source):
    data = json.loads(source, object_pairs_hook=unique_keys)
    validate(data)
    cases, versions = data["cases"], data["versions"]
    common = set(cases).intersection(*versions.values())
    lines = [f"Common cases: {case_list(common)}"]
    for version, reviews in versions.items():
        reviewed = set(reviews)
        material = {case for case, row in reviews.items() if row["material_error"]}
        passed = {
            case
            for case, row in reviews.items()
            if row["observed_action"] == cases[case]["expected_action"]
            and row["scope_match"]
            and case not in material
        }
        lines.extend([
            f"{version}  reviewed {len(reviewed)}/{len(cases)}"
            f"  passed {score(passed, reviewed)}  common {score(passed, common)}",
            f"  failed: {case_list(reviewed - passed)}",
            f"  material errors: {case_list(material)}",
            f"  missing: {case_list(cases.keys() - reviewed)}",
        ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="UTF-8 JSON with cases and versions")
    args = parser.parse_args()
    try:
        print(report(args.file.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
