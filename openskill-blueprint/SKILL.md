---
name: openskill-blueprint
description: Use when building a NEW validatable skill (deterministic code-skill OR agentic prompt-skill) that must be verified WITHOUT labeled ground-truth. Applies the OpenSkill leakage-firewall (k/k^v split, isolated verifier, suite-before-skill, never-bend-the-test) and the 5-phase lifecycle (ACQUIRE→VERIFY-GEN→SYNTHESIZE→REFINE→FREEZE), with a pluggable oracle (pytest for code, tiered-contract-with-quorum-judge for agentic). Trigger phrases: "build a new skill with validation", "validate a skill without labeled data", "apply the open skill method", "/openskill".
---

# OpenSkill Blueprint

Build a skill you can **prove**, without a labeled test set. The method: separate skill knowledge (k) from verification knowledge (k^v), have a mechanically isolated verifier build a test suite from that knowledge which the skill itself never saw, commit that suite before the skill exists, and never bend it afterward.

This blueprint was generalized out of a production skill pipeline that validated financial signals against a code oracle — the firewall mechanics below are domain-independent and need no external dependency to work.

## When to use this skill

Use this when you're building a **new skill** that needs to be *validated* and you have no labeled ground truth. Not for: a one-off script, a skill with no quality bar, or *invoking* an already-frozen skill.

## The three invariants (non-negotiable)

Break any one of these and the whole guarantee is gone:

1. **Suite before skill, in git.** The test is committed before the skill code exists. The git history is the leakage proof.
2. **Mechanically isolated verifier.** A separate, locked-down process builds the test and sees only anchors + a minimal contract stub + the sandbox. Never k, never the skill.
3. **The test is never bent.** A red test is data. Fix the skill, go get more knowledge, or re-derive the anchor with an external source — never quietly edit the assertion.

## Step 0 — Choose the oracle_type

| Question | `oracle_type` |
|---|---|
| Is the skill a **pure deterministic function** (same input → byte-identical output, no LLM/network inside the skill)? | `code` |
| Is the skill a **prompt/agent** whose output is stochastic and can only be judged semantically? | `agentic` |

Unsure? Default to `code` if there's even a deterministic core — it's cheaper and freezes to a stronger guarantee. Use `agentic` only when the output is fundamentally non-deterministic.

> Tagging a deterministic skill as `agentic` wastes budget and weakens the guarantee. Tagging a stochastic skill as `code` makes it impossible to freeze. Choose deliberately.

## Step 1 — Generate the scaffold

Run the generator. It lays down the skeleton: the shared firewall mechanics verbatim, the domain slots as `TODO` stubs.

```bash
# Once per target project: the shared runtime + isolation harness
python ~/.claude/skills/openskill-blueprint/scaffold/scaffold.py init-pipeline \
  --root <target-project> --oracle-types code,agentic

# Per new skill:
python ~/.claude/skills/openskill-blueprint/scaffold/scaffold.py new-skill \
  --root <target-project> --skill-id <snake_case_id> --oracle-type code|agentic
```

`init-pipeline` writes `src/skills/` (contract/anchors/runner/registry/types + sandbox stub), `.claude/verifier-settings.json` (+ judge-settings for agentic), `bin/skill-verify(.ps1)` (+ skill-judge), `docs/skill-pipeline-leak-test.md`, `test-suites/conftest.py`, and `templates/`. `new-skill` writes `anchors/<id>.yaml`, `knowledge/<id>.md`, `skills/<id>/` (manifest + v1 + meta stamped with `oracle_type`), and an empty `test-suites/<id>/v1/`.

## Step 2 — The 5 phases

Make a TodoWrite item per phase and go through them in order. **Never skip a phase.**

### ACQUIRE
Gather from open sources:
- **k** → `knowledge/<id>.md`: free-form skill knowledge. Allowed to inform the skill.
- **k^v** → `anchors/<id>.yaml`: independently verifiable facts, each with ≥1 source URL + `confidence`.
- **Floor (agentic):** mandate ≥1 `must_not`/`safety` anchor AND ≥1 omission-type (no-harm) anchor. Negative assertions prove no-harm, not usefulness — cover both.
- Flag any anchor whose source overlaps with `knowledge/` (leakage risk).

Validate: `python -m skills.anchors validate skills-library/anchors/<id>.yaml`.

### VERIFY-GEN (isolated!)
Run the verifier through the wrapper — **never** write the test with your main session:

```bash
./bin/skill-verify -p "$(cat templates/verifier-prompt-<type>.md)"   # fills anchors → suite
```

The verifier writes the suite (`code`: `test_anchors.py` + `scenarios.yaml`; `agentic`: `test_contract.py` + `scenarios.yaml` + `rubric.json` + a content-addressed judge prompt). Then:
- AST leak-scan over the generated files (and for agentic, `judge_harness.py` too).
- Run the canary leak test (`docs/skill-pipeline-leak-test.md`) — expect **GO**. For agentic: for both boundaries (verifier + judge).
- **Commit the suite NOW, before the skill exists.** This is the leakage proof.
- Stamp `anchors_sha256` in `meta.yaml`.

### SYNTHESIZE
Only now write the skill (`skills/<id>/v1/skill.py` or `SKILL.md`), informed by k + the contract surface. Keep a **sealed validation subset** back that you, as the skill's author, never look at. Pre-commit guard: refuse if the suite commit isn't an ancestor of the skill commit.

### REFINE (≤3 rounds)
Run the runner → get the verdict → diagnose every red check as exactly one of {`bug` | `gap` | `anchor_error`} and act:

```bash
python -m skills.runner run --skill-id <id>     # code
./bin/skill-judge ...                            # agentic Tier-2 (started by the runner)
```

- `bug` → fix the skill.
- `gap` → go get the source, add it to `knowledge/`, fix the skill.
- `anchor_error` → re-derive the anchor with external authority, **regenerate the suite** (back to VERIFY-GEN). Never quietly bend the assertion.
- Agentic: a flaky criterion (no stable supermajority) = `anchor_error` "question isn't atomic enough" → rewrite the rubric question + regenerate.

After **3 rounds** without green → **QUARANTINE** with a report. Don't keep grinding.

### FREEZE | QUARANTINE
- **code:** `pass_rate == 1.0` → `status: frozen`.
- **agentic:** every blocking Tier-1 green on every scenario **AND** every blocking Tier-2 reaches a supermajority over K judge runs on every scenario (non-supermajority = abstain = red, fail-closed) → `status: frozen`. Explicitly label that "frozen" here means *"zero stable-supermajority failures over K runs on model X"*, not byte-identical.

## Step 3 — Verify and report

Before claiming "done": run the runner once cleanly, show the pass rate / verdict, and confirm the suite commit sits before the skill commit (`git log --oneline -- test-suites/<id> skills/<id>`). No freeze without that proof.

## Anti-patterns (STOP if you catch yourself doing this)

| Temptation | Why it's wrong |
|---|---|
| Tweaking the test so the skill goes green | That's bending the test — invariant 3 violated. It's `bug` or `gap`, unless you have an external source proving the anchor itself was wrong. |
| Writing the suite with your main session | No isolation = no leakage guarantee. Always go through `bin/skill-verify`. |
| Committing the skill before the suite | Destroys the temporal proof. Suite first. |
| Tagging a deterministic skill as `agentic` | Wastes budget, weakens the guarantee. |
| Letting the judge see the full knowledge | The judge sees only: scenario input + transcript (untrusted) + one rubric question + breach definition + source excerpt. |
| Grinding on past 3 red rounds | Quarantine with a report. The refine loop is capped at 3. |

## Regression-checking the scaffold itself

```bash
python ~/.claude/skills/openskill-blueprint/scaffold/selftest.py
```

Generates both skill types into a temp dir and proves everything parses, the anchors CLI validates, and the runner rejects a leaking suite while accepting a clean one.

## See also

Complementary to [statistical-significance-testing](../statistical-significance-testing/SKILL.md): this skill builds and freezes a test suite/verifier *without* ground truth — the suite itself, and the temporal order suite-before-skill, are the proof. Once you then need to show that a gate, metric, or comparison (e.g. the supermajority threshold on an `agentic` oracle, or a pass-rate comparison between two skill versions) actually discriminates signal from chance — not just "the suite is green" but "being green was unlikely by chance" — use that skill. Typically used together, in order: build a frozen suite here first, then prove there that the suite discriminates.

## Changelog
- 2026-06-13 [manual] First version — generalized out of a production skill-validation pipeline into a domain-independent blueprint with a pluggable oracle (code | agentic).
- 2026-07-11 [manual] Added a reciprocal cross-link to statistical-significance-testing (the "See also" section).
- 2026-07-11 [manual] Translated to English for public release; scrubbed private project references and local file paths.
