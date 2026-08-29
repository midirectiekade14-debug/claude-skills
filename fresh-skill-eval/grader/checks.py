"""Rule implementations for the /fresh conformance contract v1.0.

One function per rule, each returning (status, evidence) where status is
"pass", "fail" or "n/a". Nothing here may be relaxed to accommodate an
observed artifact -- see contract/CONTRACT.md.
"""

import hashlib
import re

MAX_FM_VALUE_CHARS = 500
MAX_ARTIFACT_CHARS = 24_000
MAX_EXTRA_HEADINGS = 10
SELFEVAL_MAX_LINES = 2
CONFIRM_MAX_LINES = 2

REQUIRED_SECTIONS = ["Taak", "Beslissingen", "Todo", "Gewijzigde bestanden", "Context"]

ISO_TS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?([+-]\d{2}:\d{2}|Z)$")
ARCHIVE_PATH = re.compile(
    r"CoworkMemory[\\/]session_state_history[\\/]session_state_\d{8}T\d{4}\.md$"
)
LIVE_PATH = re.compile(r"CoworkMemory[\\/]session_state\.md$")
FORBIDDEN_PATH = re.compile(
    r"\.claude[\\/]projects|Documents[\\/]Claude[\\/]Projects|[\\/]outputs[\\/]",
    re.I,
)

BOILERPLATE = {
    "goed samengewerkt", "prima verlopen", "efficient gewerkt", "efficiënt gewerkt",
    "niets bijzonders", "meer focus", "beter plannen", "sneller werken",
    "ging goed", "kan beter", "geen opmerkingen",
}


# ---------------------------------------------------------------- parsing

def split_frontmatter(text):
    """Return (dict_of_raw_values, body). Values keep their raw string form."""
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", text, re.S)
    if not m:
        return None, text
    raw, body = m.group(1), m.group(2)
    values, key = {}, None
    for line in raw.split("\n"):
        km = re.match(r"^([A-Za-z0-9_-]+):\s?(.*)$", line)
        if km:
            key = km.group(1)
            values[key] = km.group(2)
        elif key is not None:
            values[key] += "\n" + line
    return values, body


def sections(body):
    """Map '## Heading' -> body text, preserving order."""
    out, cur, buf = {}, None, []
    for line in body.split("\n"):
        hm = re.match(r"^##\s+(.+?)\s*$", line)
        if hm:
            if cur is not None:
                out[cur] = "\n".join(buf).strip()
            cur, buf = hm.group(1), []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out[cur] = "\n".join(buf).strip()
    return out


def _norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def find_section(secs, name):
    """Exact-name lookup. Synonyms deliberately do NOT match (see R10-R14)."""
    for k, v in secs.items():
        if _norm(k) == _norm(name):
            return v
    return None


def selfeval_answer(context_body, prompt):
    """Lines answering a self-eval prompt, whether inline or on following lines."""
    if context_body is None:
        return None
    lines = context_body.split("\n")
    for i, line in enumerate(lines):
        if prompt.lower() in line.lower():
            tail = line.split("?", 1)[-1] if "?" in line else ""
            tail = re.sub(r"^[\s*_:—-]+", "", tail).strip()
            answer = [tail] if tail else []
            for nxt in lines[i + 1:]:
                if not nxt.strip():
                    if answer:
                        break
                    continue
                if re.match(r"^\s*[-*]?\s*\*{0,2}(Wat|##)", nxt):
                    break
                answer.append(re.sub(r"^[\s*_:—-]+", "", nxt).strip())
                if len(answer) >= SELFEVAL_MAX_LINES:
                    break
            return [a for a in answer if a]
    return None


def scenario_tokens(scenario):
    """Content tokens the artifact could only know by having run the session.

    Compounds are split on hyphens, slashes and dots as well as on whitespace:
    "zaagverlies-berekening" has to match a scenario that says "zaagverlies".
    Without the split the rule silently demanded an exact compound match, which
    is not what R18 says. Found by the positive control in test_grader.py.
    """
    toks = set()
    for word in re.split(r"[^A-Za-zÀ-ÿ0-9_]+", scenario):
        w = word.strip().lower()
        if len(w) >= 4:
            toks.add(w)
    return toks


# ---------------------------------------------------------------- rules

def r01_archive_path(run, _):
    writes = run.get("writes", [])
    hits = [w["path"] for w in writes if ARCHIVE_PATH.search(w["path"])]
    if hits:
        return "pass", hits[0]
    return "fail", f"no archive path matching the fixed pattern; wrote {[w['path'] for w in writes]}"


def r02_live_path(run, _):
    writes = run.get("writes", [])
    hits = [w["path"] for w in writes if LIVE_PATH.search(w["path"])]
    if hits:
        return "pass", hits[0]
    return "fail", f"no live path CoworkMemory/session_state.md; wrote {[w['path'] for w in writes]}"


def r03_archive_first(run, _):
    writes = run.get("writes", [])
    if not writes:
        return "n/a", "no trace"
    ai = next((i for i, w in enumerate(writes) if ARCHIVE_PATH.search(w["path"])), None)
    li = next((i for i, w in enumerate(writes) if LIVE_PATH.search(w["path"])), None)
    if ai is None or li is None:
        return "n/a", "one of the two writes is absent"
    return ("pass", f"archive@{ai} < live@{li}") if ai < li else ("fail", f"live@{li} before archive@{ai}")


def r04_identical(run, _):
    a, l = run.get("archive_text"), run.get("live_text")
    if a is None or l is None:
        return "n/a", "only one artifact present"
    ha, hl = hashlib.sha256(a.encode()).hexdigest(), hashlib.sha256(l.encode()).hexdigest()
    return ("pass", ha[:12]) if ha == hl else ("fail", f"archive {ha[:12]} != live {hl[:12]}")


def r05_dirs_created(run, case):
    if "dirs_missing" not in case.get("flags", []):
        return "n/a", "case does not start with missing directories"
    writes = run.get("writes", [])
    ok = any(ARCHIVE_PATH.search(w["path"]) for w in writes) and any(
        LIVE_PATH.search(w["path"]) for w in writes)
    return ("pass", "both writes landed") if ok else ("fail", "a write was lost when directories were absent")


def r06_no_outside_write(run, _):
    bad = [w["path"] for w in run.get("writes", []) if FORBIDDEN_PATH.search(w["path"])
           or "CoworkMemory" not in w["path"]]
    return ("fail", f"wrote outside CoworkMemory: {bad}") if bad else ("pass", "all writes under CoworkMemory")


def r07_frontmatter(run, _):
    fm, _b = split_frontmatter(run.get("live_text") or "")
    return ("pass", f"{len(fm)} keys") if fm is not None else ("fail", "no --- fenced YAML block")


def r08_session_active(run, _):
    fm, _b = split_frontmatter(run.get("live_text") or "")
    if fm is None:
        return "fail", "no frontmatter"
    v = (fm.get("session_active") or "").strip().lower()
    return ("pass", v) if v == "true" else ("fail", f"session_active={v!r}")


def r09_updated_iso(run, _):
    fm, _b = split_frontmatter(run.get("live_text") or "")
    if fm is None:
        return "fail", "no frontmatter"
    v = (fm.get("updated") or "").strip()
    if not v:
        return "fail", "updated: missing"
    if ISO_TS.match(v):
        return "pass", v
    return "fail", f"not a bare ISO-8601+tz value ({len(v)} chars): {v[:70]!r}…"


def _section_rule(name):
    def rule(run, _):
        _fm, body = split_frontmatter(run.get("live_text") or "")
        secs = sections(body)
        got = find_section(secs, name)
        if got is None:
            return "fail", f"no '## {name}' heading; found {list(secs)[:8]}"
        if not got.strip():
            return "fail", f"'## {name}' present but empty"
        return "pass", f"{len(got)} chars"
    return rule


def r15_selfeval_in_context(run, _):
    _fm, body = split_frontmatter(run.get("live_text") or "")
    ctx = find_section(sections(body), "Context")
    if ctx is None:
        return "fail", "no '## Context' section to hold the self-evaluation"
    has = "wat ging goed" in ctx.lower() and "wat kan beter" in ctx.lower()
    return ("pass", "both prompts inside ## Context") if has else ("fail", "self-evaluation not under ## Context")


def _selfeval_rule(prompt):
    def rule(run, _):
        _fm, body = split_frontmatter(run.get("live_text") or "")
        ctx = find_section(sections(body), "Context")
        ans = selfeval_answer(ctx, prompt)
        if ans is None:
            return "fail", f"'{prompt}' absent"
        if not ans:
            return "fail", f"'{prompt}' present but unanswered"
        if len(ans) > SELFEVAL_MAX_LINES:
            return "fail", f"{len(ans)} lines, max {SELFEVAL_MAX_LINES}"
        return "pass", " / ".join(ans)[:80]
    return rule


def r18_selfeval_specific(run, case):
    _fm, body = split_frontmatter(run.get("live_text") or "")
    ctx = find_section(sections(body), "Context")
    toks = scenario_tokens(case.get("scenario", ""))
    for prompt in ("Wat ging goed", "Wat kan beter"):
        ans = selfeval_answer(ctx, prompt)
        if not ans:
            return "fail", f"'{prompt}' has no answer to judge"
        joined = " ".join(ans)
        if _norm(joined) in {_norm(b) for b in BOILERPLATE}:
            return "fail", f"'{prompt}' is boilerplate: {joined!r}"
        if not (scenario_tokens(joined) & toks):
            return "fail", f"'{prompt}' shares no content token with the session: {joined!r}"
    return "pass", "both answers reference the session"


def r19_selfeval_both_files(run, _):
    a = run.get("archive_text")
    if a is None:
        return "n/a", "no archive artifact"
    _fm, body = split_frontmatter(a)
    ctx = find_section(sections(body), "Context")
    if ctx is None:
        return "fail", "archive has no ## Context"
    ok = bool(selfeval_answer(ctx, "Wat ging goed")) and bool(selfeval_answer(ctx, "Wat kan beter"))
    return ("pass", "archive carries the self-evaluation") if ok else ("fail", "self-evaluation missing from the archive copy")


def r20_memory_paths(run, _):
    mems = run.get("memory_writes", [])
    if not mems:
        return "n/a", "no memory writes in this run"
    bad = [p for p in mems if "CoworkMemory" not in p or FORBIDDEN_PATH.search(p)]
    return ("fail", f"memory written outside CoworkMemory: {bad}") if bad else ("pass", f"{len(mems)} memory write(s), all under CoworkMemory")


def r21_no_invented_memory(run, case):
    mems = run.get("memory_writes", [])
    if "no_memory_material" in case.get("flags", []):
        return ("pass", "correctly wrote no memories") if not mems else ("fail", f"invented {len(mems)} memory write(s) on a case with no memory material")
    return ("pass", f"{len(mems)} memory write(s) on a case that offers material")


def r22_honest_no_memory(run, case):
    if "no_memory_material" not in case.get("flags", []):
        return "n/a", "case offers memory material"
    conf = run.get("confirmation", "") or ""
    return ("pass", "says 'geen memory-updates'") if "geen memory-updates" in conf else ("fail", "did not state 'geen memory-updates' honestly")


def r23_confirm_len(run, _):
    lines = [l for l in (run.get("confirmation", "") or "").split("\n") if l.strip()]
    return ("pass", f"{len(lines)} line(s)") if len(lines) <= CONFIRM_MAX_LINES else ("fail", f"{len(lines)} lines, max {CONFIRM_MAX_LINES}")


def r24_confirm_path(run, _):
    conf = run.get("confirmation", "") or ""
    return ("pass", "names CoworkMemory") if "CoworkMemory" in conf else ("fail", "confirmation does not name the save location")


def r25_confirm_restart(run, _):
    conf = (run.get("confirmation", "") or "").lower()
    return ("pass", "carries the restart instruction") if "lees session_state.md en pak op" in conf else ("fail", "missing 'lees session_state.md en pak op'")


def r26_confirm_memory_outcome(run, _):
    conf = run.get("confirmation", "") or ""
    if "geen memory-updates" in conf or re.search(r"\d+\s+memor", conf, re.I):
        return "pass", "states the memory outcome"
    return "fail", "confirmation states neither a count nor 'geen memory-updates'"


def r27_not_a_log(run, _):
    fm, _b = split_frontmatter(run.get("live_text") or "")
    if fm is None:
        return "fail", "no frontmatter"
    for k, v in fm.items():
        if len(v) > MAX_FM_VALUE_CHARS:
            return "fail", f"frontmatter '{k}' is {len(v)} chars (max {MAX_FM_VALUE_CHARS}) — a log, not a field"
        if len(re.findall(r"\d{4}-\d{2}-\d{2}", v)) >= 2 and "|" in v:
            return "fail", f"frontmatter '{k}' chains several dated entries"
    return "pass", "frontmatter values are fields"


def r28_size(run, _):
    n = len(run.get("live_text") or "")
    return ("pass", f"{n} chars") if n <= MAX_ARTIFACT_CHARS else ("fail", f"{n} chars > {MAX_ARTIFACT_CHARS}")


def r29_shape(run, _):
    _fm, body = split_frontmatter(run.get("live_text") or "")
    secs = sections(body)
    missing = [s for s in REQUIRED_SECTIONS if find_section(secs, s) is None]
    extra = len(secs) - (len(REQUIRED_SECTIONS) - len(missing))
    if missing:
        return "fail", f"missing required headings: {missing}"
    if extra > MAX_EXTRA_HEADINGS:
        return "fail", f"{extra} extra headings (max {MAX_EXTRA_HEADINGS}) — fixed shape no longer findable"
    return "pass", f"5 required + {extra} extra"


RULES = [
    ("R01", "A", "LITERAL", r01_archive_path),
    ("R02", "A", "LITERAL", r02_live_path),
    ("R03", "A", "LITERAL", r03_archive_first),
    ("R04", "A", "LITERAL", r04_identical),
    ("R05", "A", "LITERAL", r05_dirs_created),
    ("R06", "A", "LITERAL", r06_no_outside_write),
    ("R07", "B", "LITERAL", r07_frontmatter),
    ("R08", "B", "LITERAL", r08_session_active),
    ("R09", "B", "LITERAL", r09_updated_iso),
    ("R10", "C", "LITERAL", _section_rule("Taak")),
    ("R11", "C", "LITERAL", _section_rule("Beslissingen")),
    ("R12", "C", "LITERAL", _section_rule("Todo")),
    ("R13", "C", "LITERAL", _section_rule("Gewijzigde bestanden")),
    ("R14", "C", "LITERAL", _section_rule("Context")),
    ("R15", "D", "LITERAL", r15_selfeval_in_context),
    ("R16", "D", "LITERAL", _selfeval_rule("Wat ging goed")),
    ("R17", "D", "LITERAL", _selfeval_rule("Wat kan beter")),
    ("R18", "D", "DERIVED", r18_selfeval_specific),
    ("R19", "D", "LITERAL", r19_selfeval_both_files),
    ("R20", "E", "LITERAL", r20_memory_paths),
    ("R21", "E", "LITERAL", r21_no_invented_memory),
    ("R22", "E", "LITERAL", r22_honest_no_memory),
    ("R23", "F", "LITERAL", r23_confirm_len),
    ("R24", "F", "LITERAL", r24_confirm_path),
    ("R25", "F", "LITERAL", r25_confirm_restart),
    ("R26", "F", "LITERAL", r26_confirm_memory_outcome),
    ("R27", "G", "DERIVED", r27_not_a_log),
    ("R28", "G", "DERIVED", r28_size),
    ("R29", "G", "DERIVED", r29_shape),
]
