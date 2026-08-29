#!/usr/bin/env python3
"""Turn a real session_state.md into a committable anchor bundle.

The real artifacts document a live legal dispute (named individuals, case and
policy numbers). None of that belongs in a git repository, and none of it is
needed to grade: every property the contract measures is structural. This
redactor preserves exactly those properties and nothing else.

Preserved verbatim  : the five contract heading names; any frontmatter value
                      short enough to be a field (<=80 chars) and free of
                      digits-heavy identifiers; presence of the self-evaluation
                      prompts; write paths with the user directory generalised.
Preserved as shape  : every other heading (renamed, body length kept), every
                      other frontmatter value (length kept), total size.
Dropped             : all dossier prose.

Run:  python3 dataset/redact_anchor.py <real.md> <out.json> --live-path P [--archive-path P]
"""

import argparse
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "grader"))
from checks import REQUIRED_SECTIONS, split_frontmatter, sections, _norm  # noqa: E402

SAFE_VALUE = re.compile(r"^[\w :+\-./]{0,80}$")
FILLER = "x"


def pad_directive(n):
    """Compact stand-in for n filler characters; expanded again at load time.

    Keeps the committed anchor a few kB instead of 90 kB of literal padding,
    while the grader still sees an artifact of exactly the original length.
    """
    if n <= 0:
        return ""
    marker = "@@PAD:%d@@" % n
    return marker if len(marker) <= n else FILLER * n


def safe_fm_value(value):
    """Keep a short, identifier-free value; otherwise keep only its length."""
    v = value.strip()
    if len(v) <= 80 and SAFE_VALUE.match(v) and len(re.findall(r"\d", v)) <= 20:
        return v
    head = f"[redacted body preserved at {len(value)} chars] "
    return head + pad_directive(max(0, len(value) - len(head)))


def redact(text):
    fm, body = split_frontmatter(text)
    secs = sections(body)

    out = ["---"]
    for k, v in (fm or {}).items():
        out.append(f"{k}: {safe_fm_value(v)}")
    out.append("---")
    out.append("")

    extra = 0
    for heading, sec_body in secs.items():
        if any(_norm(heading) == _norm(r) for r in REQUIRED_SECTIONS):
            name = heading
        else:
            extra += 1
            name = f"Overige sectie {extra}"
        out.append(f"## {name}")
        out.append("")
        keep = []
        for probe in ("Wat ging goed", "Wat kan beter"):
            if probe.lower() in sec_body.lower():
                keep.append(f"- **{probe}?** [redacted]")
        out.extend(keep)
        pad = max(0, len(sec_body) - sum(len(k) + 1 for k in keep))
        if pad:
            head = "[redacted section body, %d chars] " % len(sec_body)
            out.append(head + pad_directive(max(0, pad - len(head))))
        out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("out")
    ap.add_argument("--live-path", required=True)
    ap.add_argument("--archive-path", default=None)
    ap.add_argument("--confirmation", default="")
    ap.add_argument("--memory-write", action="append", default=[])
    args = ap.parse_args()

    raw = open(args.source, encoding="utf-8").read()
    red = redact(raw)

    writes = []
    if args.archive_path:
        writes.append({"path": args.archive_path})
    writes.append({"path": args.live_path})

    bundle = {
        "provenance": {
            "source_sha256": hashlib.sha256(raw.encode()).hexdigest(),
            "source_chars": len(raw),
            "redacted_chars": len(red),
            "note": "redacted from a real Google Drive artifact; dossier prose removed",
        },
        "writes": writes,
        "memory_writes": args.memory_write,
        "live_text": red,
        "archive_text": red if args.archive_path else None,
        "confirmation": args.confirmation,
    }
    json.dump(bundle, open(args.out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"{os.path.basename(args.source)}: {len(raw)} -> {len(red)} chars")


if __name__ == "__main__":
    main()
