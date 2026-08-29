# /fresh — assessment, dataset and evaluation

## The short version

| | LITERAL | DERIVED | conformant |
|---|---|---|---|
| **The skill as applied** (3 real artifacts) | **0.303** | 0.167 | **0 of 3** |
| The revised skill (47 constructed scenarios) | **1.000** | 1.000 | **47 of 47** |

Both numbers come from the same frozen contract, which was committed before the
skill was touched. Neither means what it looks like without the section
"What these numbers do and do not show" below — read that before quoting either.

---

## 1. What was asked, and what could actually be found

The request was to assess `/fresh` over its last fifty applications. Fifty were
not reachable, and the shortfall is not a detail:

- `/fresh` writes to `C:\Users\midir\CoworkMemory\`, on a Windows machine this
  session has no access to. Its archive series — one file per run, exactly the
  record wanted — is there and nowhere else.
- Google Drive holds **three** artifacts of this family: `session_state.md` from
  a project workspace (22 May), a backup copy of the main state (7 June), and
  the live main state (5 August). Two of the three are the same file at two
  points in time, which turns out to be the most informative thing about them.
- `cron_log.md` was checked and is a mail monitor, not a record of `/fresh` runs.

So: **three observed applications, not fifty.** Everything below distinguishes
what was observed from what was constructed, and the constructed cases are never
counted as evidence about past behaviour.

The three also sit in the Claude Code project workspace rather than in
CoworkMemory. They may be the output of the sibling skill of the same name.
Rather than guess, the contract's write-target rules are declared inapplicable
to them, per case and with the reason recorded in `dataset/cases.jsonl`.

---

## 2. The instrument

`contract/CONTRACT.md` derives 29 rules from `contract/skill_v1_snapshot.md`,
split into two tiers so the headline cannot be inflated by rules I invented:

- **LITERAL** (26) — each traceable to an imperative sentence in the skill.
- **DERIVED** (3, plus R18) — traceable to the stated purpose rather than to an
  instruction. Reported separately.

Every threshold is pre-registered in `dataset/THRESHOLDS.md`.

### The grader was validated before its scores were used

16 control fixtures — one conformant, fifteen each carrying a planted defect.
The gate: every planted defect must be detected, every rule family must be
exercised, and the conformant fixture must score 1.000.

**Result: 28 of 28 planted defects detected, families A–G all exercised,
positive control 1.000/1.000.**

The controls caught two problems worth stating plainly rather than quietly
fixing:

1. **A grader bug.** R18 asks whether a self-evaluation names something from the
   session. Its tokenizer kept hyphenated compounds whole, so an answer saying
   "zaagverlies-berekening" did not match a session saying "zaagverlies". The
   conformant control scored 0.96 and exposed it.

2. **An error in my own pre-registration.** `THRESHOLDS.md` demanded every
   negative control score ≤ 0.75 literal. With 26 applicable rules, a fixture
   with one planted defect scores 0.96 however cleanly the defect is caught —
   the threshold measured how many rules a fixture happens to satisfy, not
   whether the defect was found. The v1 text stays in the file and in git;
   `grader/test_grader.py` states the misspecification and applies a corrected
   gate. **That corrected gate was written after seeing v1 fixture scores and is
   therefore weaker evidence than a genuine pre-registration.** It is recorded
   that way rather than presented as if it had always said this.

---

## 3. The assessment: 0.303, and why

Three artifacts, no exceptions between them:

| What the skill requires | Observed |
|---|---|
| `## Beslissingen`, `## Todo`, `## Gewijzigde bestanden`, `## Context` | absent in 3 of 3 |
| self-evaluation under `## Context` | absent in 3 of 3 |
| `updated:` as one ISO 8601 timestamp | prose chain in 2 of 3 |
| a snapshot rather than an accumulating log | violated in 2 of 3 |

**The finding that matters most is the growth.** The same file measured
38 164 characters on 7 June and 93 292 on 5 August. Its `updated:` field alone
holds 14 084 characters — a chain of former values, none displaced. A second
frontmatter key holds 19 576 more the same way.

The skill exists, in its own words, so the next session starts "zonder de
vervuiling van oude tool-output, gefaalde pogingen of achterhaalde context". The
artifact it produces has become that pollution, in the one file every session is
told to read first. It is on track to cost more context than the session it
hands over.

`DIAGNOSIS.md` traces each failure to a property of the skill text rather than
to carelessness, because only the former is something a rewrite can act on:

- **D1** the self-evaluation is specified in step 3, *after* step 1 has already
  written both files — so it asks for a second pass over finished output and
  offers no mechanism for one. Dropped every time. **9 failures.**
- **D2** the sections are given as glossed bullets ("**Taak** — waar werkten we
  aan?"), which read as subjects to cover, not headings to use. Renamed every
  time, and the list grew to sixteen. **12 failures.**
- **D3** nothing says the live file is *replaced* rather than extended, so
  `updated:` accumulated. **2 failures.**
- **D4** no size budget, hence the growth.

D1–D3 account for **all 23** literal-rule failures. Nothing is left over — which
makes the diagnosis falsifiable rather than merely plausible.

---

## 4. The revision

`contract/skill_v2.md` changes six things, each answering one diagnosis:

| Change | Answers |
|---|---|
| Memory review moves *before* the write; the snapshot including the self-evaluation is composed in full before anything is written | D1 |
| The five headings are given as a literal skeleton, with the reason they are fixed | D2 |
| The live file is stated to be overwritten; the archive is named as where history lives | D3 |
| A size budget, with explicit guidance on what to drop when over it | D4 |
| The Cowork/Claude Code check becomes step 0 instead of a closing remark | D5 |
| A five-point verification runs before the confirmation | D6 |

Result on the 47 constructed scenarios: **LITERAL 1.000, DERIVED 1.000, 47 of
47 conformant** (`runs/v2-authored/results_constructed.json`).

R18 earned its keep during this: it rejected twelve of my own self-evaluations
that described a session without naming anything in it. The answers were
rewritten; the rule was not.

---

## 5. What these numbers do and do not show

This is the part that decides how much either number is worth.

**0.303 is a real measurement.** Three real artifacts, graded by a validated
instrument against rules fixed beforehand. Three is a small sample, but the
failures are unanimous and structural, not marginal.

**1.000 is a weaker claim than it looks.** The 47 conformant artifacts were
authored by me, following `skill_v2.md`, in this session. That demonstrates two
useful things — the contract is satisfiable, and every conditional branch
(no memory material, missing directories, parallel sessions, trivial sessions,
a tired user, the Claude Code temptation) has a conformant answer — but it does
**not** show that an independent agent handed v2 will comply. Author and
executor being the same makes the result a demonstration, not a trial.

The full 50-case file scores 0.940 (47 of 50) purely because the three observed
artifacts have no v2 run and a run that did not happen is not a pass. Quoting
0.940 as "v2's score" would be wrong in both directions; the two populations are
reported separately for that reason.

**To turn 1.000 into an actual result, one of two things is needed:**

1. **The real archives.** `C:\Users\midir\CoworkMemory\session_state_history\`
   holds the genuine last-fifty. Dropped into `runs/`, they grade against this
   same frozen contract with no changes, and the assessment stops resting on
   three artifacts.
2. **An independent executor.** Give v1 and v2 separately to a fresh agent
   across these 47 scenarios and compare conformance. That is the experiment
   that would show the revision *works* rather than that it *can* be followed.
   It needs subagents, which were out of scope here.

Until one of those happens, the honest summary is: the skill as applied fails
its own contract in a way that is fully explained by four defects in its text, a
revision that removes those defects is demonstrably followable to conformance
across every branch, and whether it will be followed in the wild is untested.

---

## 6. Privacy

The three real artifacts document a live legal dispute — named individuals, case
and policy numbers. **None of their prose is in this repository.**
`dataset/redact_anchor.py` preserves exactly the properties the contract measures
(heading names, frontmatter keys and value lengths, presence of the
self-evaluation prompts, total size) and replaces everything else with a
length-preserving placeholder. The grader sees an artifact of the original shape;
the repository never sees the dossier.

One consequence, stated so it is not discovered later: the anchors cannot be
re-derived from this repository alone. Reproducing them needs the Drive
originals. That was the deliberate trade.
