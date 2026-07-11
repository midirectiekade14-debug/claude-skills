# claude-skills

Two [Claude Code](https://code.claude.com/docs) skills for building and validating things that are hard to validate: new agent/code skills without labeled ground truth, and statistical claims about whether a metric actually beats chance.

## Skills

### [`openskill-blueprint`](openskill-blueprint/SKILL.md)

Build a new skill (deterministic code-skill or agentic prompt-skill) that you can **prove**, without a labeled test set.

The method: split skill knowledge (`k`) from verification knowledge (`k^v`), have a mechanically isolated verifier build a test suite from `k^v` that the skill itself never sees, commit that suite before the skill exists (git history becomes the leakage proof), then never bend the test afterward. Two pluggable oracle types — `code` (pytest, deterministic) and `agentic` (tiered contract + quorum judge for stochastic prompt-skills) — behind one abstracted oracle slot. Ships a scaffold generator (`scaffold/scaffold.py`) that lays down the shared firewall mechanics and per-skill stubs, plus a 5-phase lifecycle: ACQUIRE → VERIFY-GEN → SYNTHESIZE → REFINE → FREEZE/QUARANTINE.

### [`statistical-significance-testing`](statistical-significance-testing/SKILL.md)

Prove — not just claim — that a metric, evaluation gate, or A/B-style comparison actually discriminates real signal from chance.

Covers permutation testing against dual null models (label-shuffle plus a domain-plausible heuristic null), dose-response checks across multiple sample-size tiers, and Fisher's combined-probability method for merging several independent p-values into one preregistered verdict. Flags two common mistakes: the **resolution-floor trap** (a battery with only k independent tie-decisions has a p-floor near (1/2)^k, so it can never reach significance no matter how real the signal is) and the **naive-product-instead-of-Fisher** error (multiplying p-values together is not valid combination). Enforces preregister-before-code discipline so results can't be seed-shopped or hindsight-fitted after the fact. Ships a dependency-free `stats.py` (chi-squared survival function + Fisher combination), unit tests, a preregistration template, and a worked example distilled from a real case that failed twice before it held up.

The two are complementary: `openskill-blueprint` builds a frozen suite without ground truth; `statistical-significance-testing` proves that an existing gate or comparison actually discriminates signal from noise. Typical order: build the frozen suite first, then prove it discriminates.

## Install

Claude Code skills live under `~/.claude/skills/<name>/`. Clone or copy either directory in:

```bash
git clone https://github.com/<owner>/claude-skills.git
cp -r claude-skills/openskill-blueprint ~/.claude/skills/
cp -r claude-skills/statistical-significance-testing ~/.claude/skills/
```

Restart Claude Code (or start a new session) and the skills' trigger phrases (see each `SKILL.md` frontmatter) become active.

## License

MIT — see [LICENSE](LICENSE).
