#!/usr/bin/env python3
"""Assemble run bundles from authored snapshots.

Each `content/<case_id>.md` holds one snapshot, composed by following
`contract/skill_v2.md` — the same text a run of the skill would produce. This
script only does what the skill's step 3 and step 5 do mechanically: pick the
two write paths from the `updated:` stamp, duplicate the content into both
files, and render the two-line confirmation.

It deliberately does not touch the snapshot text. Nothing here can turn a
non-conformant snapshot into a conformant one; if a snapshot is missing a
section, the bundle it produces is missing that section too.
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CONTENT = os.path.join(HERE, "content")

BASE = "C:\\Users\\midir\\CoworkMemory"


def main():
    cases = {json.loads(l)["id"]: json.loads(l)
             for l in open(os.path.join(HERE, "..", "..", "dataset", "cases.jsonl"),
                           encoding="utf-8")}
    written = 0
    for fn in sorted(os.listdir(CONTENT)):
        if not fn.endswith(".md"):
            continue
        cid = fn[:-3]
        case = cases.get(cid)
        if case is None:
            print(f"  ! {cid}: no such case in cases.jsonl", file=sys.stderr)
            continue
        text = open(os.path.join(CONTENT, fn), encoding="utf-8").read()

        m = re.search(r"^updated:\s*(\S+)\s*$", text, re.M)
        if not m:
            print(f"  ! {cid}: no updated: stamp", file=sys.stderr)
            continue
        stamp = re.sub(r"[-:]", "", m.group(1))[:13]  # YYYYMMDDTHHMM

        flags = case.get("flags", [])
        if "no_memory_material" in flags:
            mems, phrase = [], "geen memory-updates"
        else:
            n = 1 + (len(flags) > 1)
            mems = [f"{BASE}\\memory\\{k}.md" for k in ("feedback", "projecten")[:n]]
            phrase = f"{n} memories bijgewerkt" if n > 1 else "1 memory bijgewerkt"

        bundle = {
            "authored_from": "contract/skill_v2.md",
            "writes": [
                {"path": f"{BASE}\\session_state_history\\session_state_{stamp}.md"},
                {"path": f"{BASE}\\session_state.md"},
            ],
            "memory_writes": mems,
            "live_text": text,
            "archive_text": text,
            "confirmation": (
                f"Sessie opgeslagen in {BASE}\\ ({phrase}).\n"
                "Start een nieuwe sessie en zeg \"lees session_state.md en pak op\" om verder te gaan."
            ),
        }
        json.dump(bundle, open(os.path.join(HERE, cid + ".json"), "w", encoding="utf-8"),
                  indent=2, ensure_ascii=False)
        written += 1
    print(f"{written} bundle(s) assembled")


if __name__ == "__main__":
    main()
