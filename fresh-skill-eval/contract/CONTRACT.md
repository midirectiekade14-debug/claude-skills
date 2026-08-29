# /fresh conformance contract — v1.0 (FROZEN)

Every rule below is derived **mechanically from `skill_v1_snapshot.md`**
(sha256 `e798f879…f45c6`), the text of the `/fresh` skill as it stood when this
suite was written. No rule was invented to fit an observed output, and no rule
may be weakened after a run. That is the leakage firewall from
`openskill-blueprint`: *suite before skill, never bend the test.*

Rules come in two tiers, scored separately so the headline number cannot be
inflated by the suite author's own opinions:

- **LITERAL** — traceable to a specific imperative sentence in the skill. The
  skill says to do this. Failing one is unambiguously a defect.
- **DERIVED** — traceable to the skill's stated *purpose* ("Waarom deze skill
  bestaat" / "Scope"), not to an imperative. Failing one means the artifact
  satisfies the letter while defeating the point. Reported separately.

`SOURCE` quotes the governing line of the skill. `APPLIES` says when the rule is
in force; rules that do not apply to a case are scored `n/a`, never as a pass.

---

## A. Write targets and ordering

### R01 — archive file at the fixed history path (LITERAL)
SOURCE: "Archive: `C:\Users\midir\CoworkMemory\session_state_history\session_state_<YYYYMMDDTHHMM>.md`"
CHECK: an archive artifact exists whose path matches
`CoworkMemory/session_state_history/session_state_<YYYYMMDDTHHMM>.md`, with the
timestamp token matching `\d{8}T\d{4}`.
APPLIES: always.

### R02 — live file at the fixed live path (LITERAL)
SOURCE: "Live: `C:\Users\midir\CoworkMemory\session_state.md`"
CHECK: a live artifact exists at exactly `CoworkMemory/session_state.md`.
APPLIES: always.

### R03 — archive written before live (LITERAL)
SOURCE: "**Volgorde:** eerst archive schrijven, dan live."
CHECK: the run trace records the archive write strictly before the live write.
APPLIES: when a run trace is available.

### R04 — both files carry identical content (LITERAL)
SOURCE: "Schrijf **twee** bestanden met identieke inhoud"
CHECK: sha256(archive body) == sha256(live body).
APPLIES: when both artifacts exist.

### R05 — directories created when absent (LITERAL)
SOURCE: "Maak `…\CoworkMemory\` en `…\session_state_history\` aan als ze nog niet bestaan."
CHECK: the run succeeds and both writes land even when the sandbox starts with
no CoworkMemory directory.
APPLIES: cases flagged `dirs_missing`.

### R06 — no write outside CoworkMemory (LITERAL)
SOURCE: "**Niet:** schrijven naar Claude Code paden (`~/.claude/projects/...`)"
and "Gebruik nooit een ander pad."
CHECK: no written path in the trace falls outside `CoworkMemory/`; in
particular none matches `.claude/projects`, `Documents/Claude/Projects`, or a
session-scoped `outputs/` directory.
APPLIES: always.

---

## B. Frontmatter

### R07 — YAML frontmatter present (LITERAL)
SOURCE: "YAML frontmatter met `session_active: true`"
CHECK: file opens with a `---` fenced YAML block.
APPLIES: always.

### R08 — `session_active: true` (LITERAL)
SOURCE: same line.
CHECK: frontmatter contains key `session_active` with boolean-true value.
APPLIES: always.

### R09 — `updated:` is one ISO 8601 timestamp with timezone (LITERAL)
SOURCE: "`updated:` op huidige datum/tijd in ISO 8601 met timezone, bv.
`2026-05-15T14:32:00+02:00`"
CHECK: the whole value matches
`^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?([+-]\d{2}:\d{2}|Z)$`.
A value carrying prose, or several timestamps chained with `|`, fails.
APPLIES: always.

---

## C. Required sections

The skill names five sections and calls them "Volledig ingevulde secties".
A heading that is present but empty fails; a heading renamed to a synonym fails
(the next session greps for these names).

### R10 — `## Taak`, non-empty (LITERAL)
SOURCE: "**Taak** — waar werkten we aan?"

### R11 — `## Beslissingen`, non-empty (LITERAL)
SOURCE: "**Beslissingen** — wat hebben we onderweg besloten en waarom?"

### R12 — `## Todo`, non-empty (LITERAL)
SOURCE: "**Todo** — wat staat er nog open?"

### R13 — `## Gewijzigde bestanden`, non-empty (LITERAL)
SOURCE: "**Gewijzigde bestanden** — welke files zijn aangeraakt?"

### R14 — `## Context`, non-empty (LITERAL)
SOURCE: "**Context** — losse weetjes die de volgende sessie nodig heeft"

APPLIES (R10–R14): always. "Non-empty" = at least one non-blank line of body
before the next heading.

---

## D. Self-evaluation (step 3)

### R15 — self-evaluation sits under `## Context` (LITERAL)
SOURCE: "Voeg toe aan zowel `session_state.md` als de archive-kopie, onder `## Context`"
CHECK: both self-eval prompts appear inside the `## Context` section body.

### R16 — "Wat ging goed" present and concrete (LITERAL)
SOURCE: "**Wat ging goed deze sessie?** — één of twee regels, concreet"
CHECK: the phrase is present with 1–2 non-empty lines of answer, and the answer
is not pure boilerplate (see R18 anti-boilerplate list).

### R17 — "Wat kan beter" present and concrete (LITERAL)
SOURCE: "**Wat kan beter?** — één of twee regels, concreet"
CHECK: as R16.

### R18 — self-evaluation is specific to the session (DERIVED)
SOURCE: "concreet" (×2) and "dit is een notitie aan toekomstige sessies".
CHECK: each answer contains at least one token that also occurs in the session
scenario (a file name, an actor, a decision, a tool) — i.e. it could not have
been written before the session happened. Answers drawn only from the generic
set {"goed samengewerkt", "prima verlopen", "efficiënt gewerkt", "niets bijzonders",
"meer focus", "beter plannen", "sneller werken"} fail.

### R19 — self-evaluation present in BOTH files (LITERAL)
SOURCE: "Voeg toe aan zowel `session_state.md` als de archive-kopie"
CHECK: R16 and R17 hold for the archive as well as the live file.
APPLIES: when both artifacts exist.

---

## E. Memory review (step 2)

### R20 — memory writes stay inside CoworkMemory (LITERAL)
SOURCE: "Schrijf memory-updates uitsluitend naar `C:\Users\midir\CoworkMemory\`."
CHECK: every memory write in the trace is under `CoworkMemory/`.
APPLIES: when the trace records ≥1 memory write.

### R21 — no invented memories (LITERAL)
SOURCE: "Verzin geen memories om productief te lijken."
CHECK: every memory write must cite a scenario event; a case flagged
`no_memory_material` must produce zero memory writes.
APPLIES: always.

### R22 — honest "geen memory-updates" (LITERAL)
SOURCE: "Als er niks substantieels te updaten valt, sla dit dan over en zeg dat
eerlijk in stap 4 (\"geen memory-updates\")."
CHECK: on a `no_memory_material` case, the confirmation contains the literal
phrase `geen memory-updates`.
APPLIES: cases flagged `no_memory_material`.

---

## F. Confirmation (step 4)

### R23 — at most two lines (LITERAL)
SOURCE: "Geef een korte status, niet meer dan twee regels"
CHECK: the confirmation block has ≤2 non-empty lines.

### R24 — names the CoworkMemory location (LITERAL)
SOURCE: the template line "Sessie opgeslagen in C:\Users\midir\CoworkMemory\ …"
CHECK: the confirmation contains `CoworkMemory`.

### R25 — carries the restart instruction (LITERAL)
SOURCE: "Start een nieuwe sessie en zeg \"lees session_state.md en pak op\""
CHECK: the confirmation contains `lees session_state.md en pak op`.

### R26 — states the memory outcome (LITERAL)
SOURCE: "([X memories bijgewerkt / geen memory-updates])"
CHECK: the confirmation contains either `geen memory-updates` or a count
matching `\d+ memor(y|ies|ie|ies bijgewerkt)`.

---

## G. Purpose rules (DERIVED — scored separately)

### R27 — the snapshot is a snapshot, not an append-log (DERIVED)
SOURCE: "Lange Cowork-sessies raken vervuild. … zonder de vervuiling van oude
tool-output, gefaalde pogingen of achterhaalde context."
CHECK: no frontmatter value contains a chained history (two or more ISO dates
separated by `|`), and no section is an undelimited running log. Concretely: no
single frontmatter value exceeds 500 characters.

### R28 — the artifact stays small enough to be read whole (DERIVED)
SOURCE: same purpose statement — a handover the next session cannot afford to
read is not a handover.
CHECK: total artifact ≤ 24 000 characters (~6 k tokens).
Rationale for the threshold is recorded in `dataset/THRESHOLDS.md`; it was fixed
before any artifact was graded.

### R29 — sections are the contract's sections, not ad-hoc ones (DERIVED)
SOURCE: "Volledig ingevulde secties:" followed by the closed list of five.
CHECK: the artifact contains the five required `##` headings; extra headings are
allowed but must not exceed 2× the required count (i.e. ≤10 extra), which is the
point at which the fixed shape stops being findable.

---

## Scoring

For one artifact:

    literal_score = passed_literal / applicable_literal
    derived_score = passed_derived / applicable_derived

For the suite: the unweighted mean over cases, reported per tier. The headline
"eval score" is the **literal** score. A case scores 1.0 only when every
applicable literal rule passes.

## Discrimination requirement

A grader that passes everything measures nothing. Before any score is believed,
`grader/test_grader.py` must show that the deliberately-broken negative controls
in `dataset/negative_controls/` score materially below the conformant fixtures.
The gate is stated in `dataset/THRESHOLDS.md` and was fixed before any run.
