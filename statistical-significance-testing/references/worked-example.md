# Worked example: Gate 2 from honest-negative to prospectively confirmed

This is the complete history of one statistical claim across three experiments: EXP-0002 (honest-negative), an incorrectly-combined intermediate result that nearly made it into the record as evidence, and EXP-0003 (the redesigned, prospectively confirmed follow-up). Use this as reference material when you're substantiating a significance claim yourself — every pitfall below is a pitfall that actually happened here, not a hypothetical scenario.

Terminology: "Gate 2" below is the name the source project gave to its held-out-eval/statistical-significance gate — the gate tested in this example. The naming itself isn't otherwise important to the lesson that follows.

## Phase 1 — EXP-0002: the honest negative

Preregistered primary criterion (a) for Gate 2: "p≤0.05 at f=1.00" (f = the full signal, no dose dilution). Measured via three independent battery-tie-decision runs at tiers/shuffle-counts 50/200/800:

| Run | Measured p at f=1.00 |
|---|---|
| tier 50 | 0.126 |
| tier 200 | 0.102 |
| tier 800 | 0.120 |

None of the three reaches the 0.05 threshold. Verdict: **honest prereg-negative.**

The reason isn't a weak signal but a resolution floor: with only three independent tie-decisions, the smallest possible p-value the battery could ever produce is `resolution_floor(3) = 0.5**3 = 0.125` — just above the 0.05 threshold, mathematically almost unreachable no matter how strong the real signal is. This is exactly the first pitfall from the main skill (`resolution floor not calculated in advance`): the criterion was preregistered without checking whether the chosen measurement method could reach the required significance level at all.

Secondary, tertiary, and dose-response criteria were met, however — the signal was visibly present; only the primary criterion was unsuited to this measurement setup.

## Phase 2 — the naive-product anecdote

During review, a critic informally cited a combined result as "p≈1.5e-3" in the internal verdict document — at first glance a strong signal that seemed to contradict the honest-negative outcome.

On closer inspection, this turned out to be the **naive product** of the three p-values:

```
0.126 × 0.102 × 0.120 ≈ 0.00154
```

This is not a valid way to combine p-values. The product of p-values under the null hypothesis is not itself a p-value — it has no known reference distribution, and the naive product systematically becomes too small the more values you multiply together, even when nothing real is going on. This is the second pitfall from the main skill (`naive product instead of fisher_combined_p`), and exactly why `scripts/stats.py` contains an explicit `fisher_combined_p()` function instead of computing the combination by hand every time.

The anecdote was later corrected with a footnote in that same verdict document. The point here isn't that someone was careless — it's how easily an informal combination produces a wrong, overly optimistic number that appears to override a false-negative preregistration.

## Phase 3 — the correct post-hoc Fisher combination (still insufficient)

With the correct method — Fisher's combined-probability test — on those same three EXP-0002 values:

```
chi2, p_combined = fisher_combined_p([0.126, 0.102, 0.120])
# chi2 ≈ 12.949, df = 2*3 = 6
# p_combined ≈ 0.0439
```

That's below 0.05 — and yet this is **not proof**. The three p-values were already known before anyone thought of combining them; criterion (a) had been preregistered as "p≤0.05 on the individual measurement," not as "Fisher combination of three post-hoc chosen measurements." A significance test run after you've already seen the data, on a criterion you only came up with after seeing the data, is p-hacking/seed-shopping in its classic form — regardless of how correct the arithmetic step itself is. The calculation method was fine here, but the order (data first, criterion after) was wrong. See the fifth building block in the main skill: preregistration must come before the code, not after results that are already in.

This result was therefore explicitly flagged as post-hoc and methodologically insufficient as final proof — a good intermediate step, not an endpoint.

## Phase 4 — EXP-0003: redesign and prospective confirmation

Honestly restoring criterion (a) required a gate redesign — and a gate redesign is exactly the kind of decision the self-evaluating system is not allowed to make on its own (see "Boundaries" in the main skill). This was therefore submitted to an explicit human-in-the-loop authorization step, with the outcome: the redesign was approved, human authorization recorded in advance.

EXP-0003 revised only criterion (a):

- **New criterion (a)**: Fisher-combined test over the three f=1.00 battery permutation p-values. χ² = −2·Σln(p_i), df=6. Passes if p_combined ≤ 0.05.
- **Frozen and untouched**: the full 12/12 anchor suite and the VERIFY-GEN firewall — the scope was strictly limited to the one criterion, nothing else was touched along the way.
- **Fresh seeds**: 21/22/23, deliberately different from EXP-0002's 11/12/13, to avoid reusing already-seen data — this is what "prospective" concretely means here: new measurements on a criterion that was already fixed before the measurements ran.

Prospective final result:

```
chi2 = 12.6599, df = 6
p_combined = 0.0488   →  PASSED (margin 0.0012 below the 0.05 threshold)
```

All 18 anchor runs scored 12/12; all secondary criteria remained met. Note that this number (χ²=12.6599, p=0.0488) is a different number from the post-hoc result in Phase 3 (χ²≈12.949, p≈0.0439) — two different measurements on different seeds that happen to reach a similar conclusion. They are not interchangeable and must not be confused with each other: the first is prospective proof, the second was a methodologically insufficient post-hoc indication.

## Lesson

One claim, three attempts, two wrong turns taken before it held up:

1. A preregistration that doesn't calculate its own measurement method's resolution limit in advance can wrongly report a real signal as negative (Phase 1).
2. An informal combination of p-values (product) looks convincing but is mathematically invalid — always use `fisher_combined_p()`, never the product (Phase 2).
3. Even the correct calculation method is not proof if it's applied post-hoc to already-seen data — the order preregistration-before-data matters just as much as the formula itself (Phase 3).
4. A gate redesign is a human decision, followed by a prospective retest on fresh seeds — that's what lifts a claim from "honest negative" to "prospectively confirmed" (Phase 4).

See the five building blocks and the "Two pitfalls" table in `../SKILL.md` for the condensed version of this lesson.
