# Preregistration Template

Copy this template to a new file (e.g. `EXPERIMENT-LOG-<name>.md` in the repo root) and fill it in. The point of preregistration isn't the document itself — it's the **commit order**: this document is locked into git before any experiment code exists, so that no one (not even you, by accident) can adjust the criteria after the fact to match the outcome.

## Required commit order

1. **prereg commit** — only this document, only the sections up to and including "End of preregistration." No code.
2. **code commit** — the measurement/generation scripts (null generator, measurement script, stats module).
3. **logs commit** — the generated null-model data (raw logs, not the results).
4. **results commit** — only now do you add `## RESULTS` and `### VERDICT` to this same document.

If you notice you want to reverse the order ("let me just quickly check whether this can even work before I lock it in") — that's exactly the moment preregistration matters most. Do that exploration in a disposable scratch file that you don't commit, not in this document.

---

## Template

```markdown
# <Experiment name> — <short description of what is being tested>

## Context

<Why this experiment is needed. Which earlier attempt (if applicable)
failed or was ambiguous, and why. Link to an earlier prereg/result
if this is a follow-up.>

## PREREGISTRATION

### Design

<What is being compared (system X against null model Y)? Which null models —
name them explicitly Null A (label permutation) and Null B (domain-plausible
heuristic), see ../SKILL.md building block 2? Which dose-response tiers and
how many replicates per tier (see building block 3)? Has the data generator
been verified as open-loop (building block 1)?>

### Criteria

What counts as "passed"? Number each criterion (a), (b), (c)... so you can
refer to it unambiguously later. At least one criterion must be the main
significance test; the rest may be secondary/descriptive.

- **(a)** <Primary significance criterion — e.g. "Fisher-combined
  p-value over the N tiers is <= 0.05". Calculate the resolution floor in
  advance (`resolution_floor(k)` in ../scripts/stats.py) and confirm that
  this criterion is achievable given your number of independent
  tie-decisions.>
- **(b)** <Secondary criterion, e.g. an effect-size threshold>
- **(c)** <Tertiary criterion, e.g. robustness under perturbation>
- **(d)** <Dose-response: monotonic trend expected across the tiers>
- **(e)** <Stop rule: what you will NOT do if the criterion isn't met
  — no retuning, no seed-shopping, no after-the-fact threshold adjustment.
  Explicitly state here that an honest-negative outcome is a valid
  and informative result.>
- **(f)** <Other, if relevant>

### Expected outcome

<An honest estimate made in advance, including a margin of uncertainty. If
you expect a specific number (e.g. from a post-hoc calculation on earlier
data), say so explicitly AND note that it's post-hoc and therefore
methodologically weaker than a prospective confirmation on fresh seeds.
"Barely passing, real chance of not passing" is a perfectly fine and honest
expectation — it is not a sign of weakness.>

*(End of preregistration — commit this block before any experiment code exists.)*

## RESULTS

<Fill in only AFTER the code commit and logs commit, in a separate
results commit. Raw figures per tier/criterion.>

### VERDICT

<For each criterion (a)-(f): met or not, with the figure. Final conclusion.
If something isn't met: state that explicitly as an honest-negative result,
not as a reason to adjust the criteria after all (see criterion e).>
```

---

## Common mistakes when filling this in

- **Finalizing criterion (a) only after the first run.** Then it's no longer a preregistration, even if it's "at the top" of the document — the git commit timestamp counts, not the reading order.
- **Not calculating the resolution floor in advance.** If your battery has k=3 independent tie-decisions and you require p<=0.05 per tier, that criterion is mathematically unachievable (floor ≈0.125) — better to discover that before the prereg commit than after. See ../SKILL.md "Two pitfalls".
- **Combining multiple p-values with a naive product** instead of `fisher_combined_p()`. See ../scripts/stats.py.
- **Running a second experiment on the same data** when the first one just missed significance, without explicitly preregistering it as a "prospective reconfirmation on fresh seeds." Post-hoc figures on already-seen data are suggestive, not proof — see ../references/worked-example.md for how this was resolved in practice (new experiment, fresh seeds, separately preregistered).
