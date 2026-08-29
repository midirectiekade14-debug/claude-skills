#!/usr/bin/env python3
"""Score /fresh run bundles against the frozen contract v1.0.

Usage:
    python3 grader/grade.py --cases dataset/cases.jsonl --runs runs/<variant> [--json out.json]

A run bundle is runs/<variant>/<case_id>.json:
    {"writes":[{"path":...}, ...],   # in write order
     "memory_writes":[path, ...],
     "live_text":"...", "archive_text":"...",
     "confirmation":"..."}

A case listed in cases.jsonl with no bundle scores 0 for every applicable rule:
a run that did not happen is not a pass.
"""

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from checks import RULES  # noqa: E402


PAD = re.compile(r"@@PAD:(\d+)@@")


def expand_pads(obj):
    """Expand @@PAD:n@@ directives written by dataset/redact_anchor.py."""
    if isinstance(obj, str):
        return PAD.sub(lambda m: "x" * (int(m.group(1)) - 0), obj)
    if isinstance(obj, dict):
        return {k: expand_pads(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [expand_pads(v) for v in obj]
    return obj


def load_bundle(path):
    return expand_pads(json.load(open(path, encoding="utf-8")))


def grade_one(case, run):
    rows = []
    for rid, family, tier, fn in RULES:
        skip = case.get("skip_rules", {})
        if rid in skip:
            rows.append({"rule": rid, "family": family, "tier": tier,
                         "status": "n/a", "evidence": "declared out of scope: " + skip[rid]})
            continue
        if run is None:
            status, evidence = "fail", "no run bundle produced for this case"
        else:
            try:
                status, evidence = fn(run, case)
            except Exception as exc:  # a rule that crashes is a failed rule
                status, evidence = "fail", f"rule raised {type(exc).__name__}: {exc}"
        rows.append({"rule": rid, "family": family, "tier": tier,
                     "status": status, "evidence": evidence})
    return rows


def score(rows, tier):
    considered = [r for r in rows if r["tier"] == tier and r["status"] != "n/a"]
    if not considered:
        return None, 0, 0
    passed = sum(1 for r in considered if r["status"] == "pass")
    return passed / len(considered), passed, len(considered)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--json", default=None)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    cases = [json.loads(l) for l in open(args.cases, encoding="utf-8") if l.strip()]
    results, failures = [], {}

    for case in cases:
        path = os.path.join(args.runs, case["id"] + ".json")
        run = load_bundle(path) if os.path.exists(path) else None
        rows = grade_one(case, run)
        lit, lp, ln = score(rows, "LITERAL")
        der, dp, dn = score(rows, "DERIVED")
        results.append({"id": case["id"], "origin": case.get("origin"),
                        "literal": lit, "literal_passed": lp, "literal_total": ln,
                        "derived": der, "derived_passed": dp, "derived_total": dn,
                        "rows": rows})
        for r in rows:
            if r["status"] == "fail":
                failures.setdefault(r["rule"], []).append(case["id"])

    lits = [r["literal"] for r in results if r["literal"] is not None]
    ders = [r["derived"] for r in results if r["derived"] is not None]
    summary = {
        "cases": len(results),
        "literal_mean": sum(lits) / len(lits) if lits else None,
        "derived_mean": sum(ders) / len(ders) if ders else None,
        "perfect_cases": sum(1 for r in results if r["literal"] == 1.0),
        "failures_by_rule": {k: len(v) for k, v in sorted(failures.items())},
    }

    if not args.quiet:
        print(f"cases            : {summary['cases']}")
        print(f"LITERAL mean     : {summary['literal_mean']:.4f}" if lits else "LITERAL mean     : n/a")
        print(f"DERIVED mean     : {summary['derived_mean']:.4f}" if ders else "DERIVED mean     : n/a")
        print(f"cases at 1.000   : {summary['perfect_cases']}/{summary['cases']}")
        if failures:
            print("\nfailing rules (rule: how many cases)")
            for rule, ids in sorted(failures.items()):
                print(f"  {rule}: {len(ids):3d}  e.g. {', '.join(ids[:3])}")

    if args.json:
        json.dump({"summary": summary, "results": results},
                  open(args.json, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    return 0


if __name__ == "__main__":
    sys.exit(main())
