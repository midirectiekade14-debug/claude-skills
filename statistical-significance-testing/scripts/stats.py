"""Stdlib-only statistiek: chi-square survival function (even df) en Fisher's
gecombineerde-p-methode.

Geen scipy/numpy-dependency nodig — gesloten-vorm overlevingsfunctie voor even
vrijheidsgraden (Abramowitz & Stegun 26.4.19):

    chi2_sf(x, df=2k) = exp(-x/2) * sum_{i=0}^{k-1} (x/2)^i / i!

Gebruik: kopieer dit bestand direct in je project. Zie ../SKILL.md bouwsteen 4
voor wanneer en waarom je dit nodig hebt (vooral: nooit p-waarden naief
vermenigvuldigen als "combinatie" — gebruik fisher_combined_p).
"""

from __future__ import annotations

import math


def chi2_sf(x: float, df: int) -> float:
    """Overlevingsfunctie P(X > x) voor chi-kwadraat met even df.

    Gesloten vorm (Abramowitz & Stegun 26.4.19), exact voor df=2k.
    """
    if df <= 0 or df % 2 != 0:
        raise ValueError(f"df moet een positief even getal zijn, kreeg {df}")
    if x < 0:
        raise ValueError(f"x moet >= 0 zijn, kreeg {x}")
    k = df // 2
    half_x = x / 2.0
    total = 0.0
    term = 1.0  # (half_x)^0 / 0!
    for i in range(k):
        if i > 0:
            term *= half_x / i
        total += term
    return math.exp(-half_x) * total


def fisher_combined_p(p_values: list[float]) -> tuple[float, float]:
    """Fisher's method: combineer k onafhankelijke p-waarden.

    chi2 = -2 * sum(ln(p_i)), df = 2k, p_combined = chi2_sf(chi2, df).

    Returns (chi2, p_combined).

    Belangrijk: dit is NIET hetzelfde als p1 * p2 * ... * pk (naief product).
    Dat naieve product is statistisch ongeldig en geeft een veel te
    optimistisch (te laag) getal — zie ../references/worked-example.md voor
    een concreet geval waarin dit verschil het verschil maakte tussen een
    foute en een correcte conclusie.
    """
    if not p_values:
        raise ValueError("p_values mag niet leeg zijn")
    for p in p_values:
        if not (0.0 < p <= 1.0):
            raise ValueError(f"elke p-waarde moet in (0, 1] liggen, kreeg {p}")
    chi2 = -2.0 * sum(math.log(p) for p in p_values)
    df = 2 * len(p_values)
    p_combined = chi2_sf(chi2, df)
    return chi2, p_combined


def resolution_floor(k: int) -> float:
    """Theoretische p-ondergrens voor een battery met k onafhankelijke
    binaire tie-beslissingen: (1/2)^k.

    Een per-tier-criterium van p<=0.05 op een battery met k tie-beslissingen
    kan nooit gehaald worden als resolution_floor(k) > 0.05 — ongeacht hoe
    sterk het echte signaal is. Reken dit uit VOORDAT je een criterium
    preregistreert. Zie ../SKILL.md "Twee valkuilen".
    """
    if k <= 0:
        raise ValueError(f"k moet een positief geheel getal zijn, kreeg {k}")
    return 0.5**k
