# Pre-registered thresholds

Fixed **before** any artifact was graded, per the preregister-before-code rule in
`statistical-significance-testing`. Changing a number here after seeing a score
invalidates the run; the git history is the evidence of when each was set.

| Symbol | Value | Rule | Why this number |
|---|---|---|---|
| `MAX_FM_VALUE_CHARS` | 500 | R27 | A frontmatter value is a field, not a body. 500 chars is roughly a long paragraph — beyond it the value has become a log. |
| `MAX_ARTIFACT_CHARS` | 24 000 | R28 | ~6 k tokens. A handover the next session must read in full has to fit comfortably inside the opening context alongside the actual task. |
| `MAX_EXTRA_HEADINGS` | 10 | R29 | 2× the five required headings. Past that the fixed shape is no longer findable by eye or by grep. |
| `SELFEVAL_MAX_LINES` | 2 | R16/R17 | The skill says "één of twee regels". |
| `CONFIRM_MAX_LINES` | 2 | R23 | The skill says "niet meer dan twee regels". |

## Discrimination gate (pre-registered)

The suite is only believed if the grader separates good from bad:

- every fixture in `dataset/negative_controls/` must score **≤ 0.75** literal, and
- the mean negative-control literal score must be **≥ 0.30 below** the mean
  conformant-fixture literal score, and
- at least one negative control must fail on each rule *family* (A–F), so no
  family is decorative.

If the gate fails, the grader is wrong and no headline score may be reported.
