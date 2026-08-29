# /fresh skill evaluation

An assessment of the `/fresh` Cowork session-handover skill, a frozen
conformance suite built from it, and the record of grading real outputs against
that suite.

Method follows the two skills already in this repository:
[`openskill-blueprint`](../openskill-blueprint/SKILL.md) supplies the leakage
firewall (contract committed before the skill is touched, never bent
afterwards), and
[`statistical-significance-testing`](../statistical-significance-testing/SKILL.md)
supplies the discipline that a gate must be shown to discriminate before its
score is believed.

## Layout

| Path | What it is |
|---|---|
| `contract/skill_v1_snapshot.md` | the skill under test, frozen (sha256 `e798f879…`) |
| `contract/CONTRACT.md` | 29 rules, each traced to a line of the snapshot |
| `dataset/THRESHOLDS.md` | every numeric threshold, pre-registered |
| `dataset/cases.jsonl` | 50 cases: 3 observed, 47 constructed |
| `dataset/anchors/` | the observed artifacts, redacted |
| `dataset/redact_anchor.py` | the redactor that produced them |
| `dataset/build_cases.py` | regenerates `cases.jsonl` deterministically |
| `grader/checks.py` | one function per rule |
| `grader/grade.py` | scores run bundles against the contract |
| `runs/<variant>/` | run bundles plus their `results.json` |

## Running it

```bash
python3 dataset/build_cases.py                       # regenerate the case set
python3 grader/grade.py --cases dataset/cases.jsonl \
                        --runs runs/<variant> \
                        --json runs/<variant>/results.json
```

## On the observed artifacts

Only three real outputs of this artifact family were reachable, all from Google
Drive; the skill's own archive series lives on a Windows machine this evaluation
cannot see. They document a live legal dispute, so **none of their prose is
committed**. `dataset/redact_anchor.py` keeps exactly the properties the contract
measures — heading names, frontmatter keys and value lengths, presence of the
self-evaluation prompts, total size — and replaces everything else with a
length-preserving placeholder. The grader sees an artifact of the original
length and shape; the repository never sees the dossier.

The three artifacts also sit in the Claude Code project workspace rather than in
CoworkMemory, so the contract's write-target rules (R01–R03, R05, R06) are
declared inapplicable to them, with the reason recorded per case in
`cases.jsonl`. Declaring a rule inapplicable and recording why is not the same as
weakening it: the rule still binds every case that can be judged by it.

Findings and scores: see [`REPORT.md`](REPORT.md); the defect analysis behind the revision is in [`DIAGNOSIS.md`](DIAGNOSIS.md).
