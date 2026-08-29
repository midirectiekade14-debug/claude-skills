#!/usr/bin/env python3
"""Discrimination test: does the grader actually separate good from bad?

Run before believing any score:  python3 grader/test_grader.py

--------------------------------------------------------------------------
A note on the pre-registered gate, kept deliberately visible
--------------------------------------------------------------------------
`dataset/THRESHOLDS.md` originally registered the gate as "every negative
control must score <= 0.75 literal, and the mean negative score must be >= 0.30
below the mean conformant score". That formulation was wrong, and it was wrong
before any fixture was graded: with 26 applicable literal rules, a fixture
carrying one planted defect scores 25/26 = 0.96 no matter how cleanly the
grader catches it. The threshold measured how many rules a fixture happens to
satisfy, not whether the defect was detected.

The gate below (v2) tests the thing v1 was reaching for: each negative control
must fail every rule it was built to trip, and each family must be represented.
It was written after seeing the v1 fixture scores, so it is weaker evidence than
a genuinely pre-registered gate would be, and it is recorded that way in
REPORT.md rather than quietly swapped in. The v1 text stays in THRESHOLDS.md
and in git history.
"""

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

FAMILIES = set("ABCDEFG")


def main():
    subprocess.run([sys.executable, os.path.join(ROOT, "dataset", "make_controls.py")],
                   check=True, capture_output=True)
    out = os.path.join(ROOT, "runs", "controls", "results.json")
    subprocess.run([sys.executable, os.path.join(HERE, "grade.py"),
                    "--cases", os.path.join(ROOT, "dataset", "controls.jsonl"),
                    "--runs", os.path.join(ROOT, "runs", "controls"),
                    "--json", out, "--quiet"], check=True)

    cases = {json.loads(l)["id"]: json.loads(l)
             for l in open(os.path.join(ROOT, "dataset", "controls.jsonl"), encoding="utf-8")}
    results = {r["id"]: r for r in json.load(open(out, encoding="utf-8"))["results"]}

    problems = []
    families_hit = set()

    pos = results["pos-conformant"]
    if pos["literal"] != 1.0 or pos["derived"] != 1.0:
        problems.append(f"positive control scores literal={pos['literal']} derived={pos['derived']}; "
                        "the contract must be satisfiable by a conformant artifact")

    for cid, case in cases.items():
        if case["kind"] != "negative":
            continue
        failed = {r["rule"] for r in results[cid]["rows"] if r["status"] == "fail"}
        for target in case["targets"]:
            if target not in failed:
                problems.append(f"{cid}: planted defect {target} was NOT detected")
        for r in results[cid]["rows"]:
            if r["status"] == "fail":
                families_hit.add(r["family"])
        if results[cid]["literal"] >= pos["literal"] and results[cid]["derived"] >= pos["derived"]:
            problems.append(f"{cid}: scores no worse than the conformant control on either tier")

    missing = FAMILIES - families_hit
    if missing:
        problems.append(f"no negative control exercises rule families {sorted(missing)}")

    print("discrimination test (gate v2)")
    print(f"  positive control      : literal {pos['literal']:.3f}  derived {pos['derived']:.3f}")
    negs = [r for cid, r in results.items() if cases[cid]["kind"] == "negative"]
    print(f"  negative controls     : {len(negs)}")
    print(f"  planted defects       : {sum(len(c['targets']) for c in cases.values())}")
    detected = sum(1 for cid, c in cases.items() if c["kind"] == "negative"
                   for t in c["targets"]
                   if t in {r['rule'] for r in results[cid]['rows'] if r['status'] == 'fail'})
    print(f"  defects detected      : {detected}")
    print(f"  families exercised    : {''.join(sorted(families_hit))}")

    if problems:
        print("\nGATE FAILED:")
        for p in problems:
            print("  - " + p)
        return 1
    print("\nGATE PASSED — scores from this grader may be reported.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
