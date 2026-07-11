---
name: statistical-significance-testing
description: Use when you need to prove — not just claim — that a metric, evaluation gate, or A/B-style comparison actually discriminates real signal from chance, rather than measuring noise. Covers permutation testing against dual null models (label-shuffle plus a domain-plausible heuristic null), dose-response checks across multiple sample-size tiers, and Fisher's combined-probability method for merging several independent p-values into one preregistered verdict. Flags two common statistics mistakes: the resolution-floor trap (a battery with only k independent tie-decisions has a p-floor near (1/2)^k, so it can never reach significance no matter how real the signal is) and the naive-product-instead-of-Fisher error (multiplying p-values together is NOT valid combination). Also enforces preregister-before-code discipline so results can't be seed-shopped or hindsight-fitted after the fact. Use whenever a promotion gate, learned-vs-baseline comparison, self-improving-system claim, or "does this actually work better" question needs statistical backing instead of a single anecdotal run. Trigger phrases: "is dit verschil toeval of echt", "bewijs dat dit significant is", "permutatietest", "nulmodel" / "null model", "Fisher's method", "Fisher-gecombineerde p-waarde", "p-waarden combineren", "promotion gate valideren", "dosis-respons check", "preregistratie voor experiment", "statistically significant", "beats random baseline", or any request to statistically validate a learned/tuned system against chance.
---

# Statistical Significance Testing

Een metric die omhoog ging is geen bewijs. Een suite die 12/12 groen draait is geen bewijs. Beide kunnen kloppen bij toeval, bij een systematische bias in je nulmodel, of bij een battery die simpelweg te grof is om ooit significant te kunnen zijn — ongeacht hoe echt het signaal is. Deze skill dwingt het onderscheid af tussen "het getal bewoog" en "het getal bewoog méér dan kans zou verklaren", met een methode die zelf ook weer tegen z'n eigen valkuilen bestand is.

De methode hieronder is niet theoretisch bedacht — hij is drie keer stukgelopen (EXP-0001, EXP-0002) voordat hij een keer klopte (EXP-0003), en elke stuk-loop leverde een regel op die hieronder staat. Zie [references/worked-example.md](references/worked-example.md) voor het volledige verhaal.

## Wanneer gebruiken

Gebruik dit zodra iemand (inclusief jezelf) een claim wil maken van de vorm "X presteert beter dan Y" op basis van een vergelijking — een geleerd gewichtsprofiel tegen een baseline, een promotion gate voor een self-improving systeem, een A/B-test, een nieuwe heuristiek tegen de oude. Niet nodig voor eenmalige exploratieve metingen zonder besluit eraan vast, en niet nodig als er al een gevestigde, gevalideerde statistische toets in de codebase draait die hetzelfde doet.

Complementair aan [openskill-blueprint](../openskill-blueprint/SKILL.md): die skill bouwt een bevroren testsuite *zonder* ground truth. Deze skill bewijst dat een *bestaande* gate of vergelijking daadwerkelijk signaal van ruis onderscheidt. Gebruik ze samen: eerst een bevroren suite bouwen (openskill-blueprint), dan bewijzen dat die suite discrimineert (deze skill).

## Kernidee in één zin

Genereer data onder een nulhypothese die je zelf niet kunt vervalsen (open-loop), meet je metric daaronder net zo vaak als op de echte data, en bereken hoe extreem de echte uitkomst is ten opzichte van die nulverdeling — nooit andersom (nooit de nulverdeling ná het zien van de echte uitkomst bijstellen).

## De vijf bouwstenen

### 1. Open-loop nulmodel-generatie

De data waarop je het nulmodel test moet gegenereerd worden door een proces dat het echte signaal *niet kan zien*. Een generator die feedback krijgt van eerdere runs, of die gewichten/parameters deelt met het systeem dat je test, lekt signaal in je "null" — en dan meet je je eigen bias, niet toeval.

Concreet: gebruik uniform-random sampling with replacement voor taken/scenario's, en een gewichtloze, niet-lerende keuze voor elke stap die normaal door het geleerde systeem gestuurd wordt (`rng.choice`, geen `rng.choices(weights=...)`). Als je generator ooit een resultaat van een eerdere run gebruikt om de volgende run te sturen, is hij closed-loop en ongeldig voor dit doel.

### 2. Dubbele nulmodellen

Eén nulmodel is zelden genoeg, omdat het maar één manier van "toeval" beproeft. Gebruik er minimaal twee, en noem ze consistent **Null A** en **Null B** — die labels zijn niet cosmetisch: ze maken de analyse auditeerbaar (iedereen die het document later leest ziet in één oogopslag welke twee latten zijn gebruikt) en dwingen af dat je ook echt twee aparte toetsen rapporteert in plaats van er stilzwijgend een te laten vallen.

- **Null A — label-permutatie**: schud de labels/uitkomsten willekeurig en meet dezelfde metric. Toetst puur "zou willekeurige toewijzing dit ook kunnen opleveren?"
- **Null B — domein-plausibele heuristiek**: een nulmodel dat een naïeve-maar-redelijke strategie simuleert (bijv. "kies altijd de kortste plan-lengte", of bij een promotion gate: het huidige productiesysteem zelf op dezelfde battery). Toetst "verslaat het systeem ook een simpele, niet-domme concurrent, niet alleen witte ruis?"

Een systeem dat Null A verslaat maar niet Null B, heeft waarschijnlijk geen echt signaal — het wint alleen van willekeur, wat een lagere lat is dan hij lijkt. Rapporteer beide uitkomsten expliciet, ook als er maar één van de twee de "hoofd"-toets is.

### 3. Dosis-respons tiers

Meet bij meerdere fracties van je volledige signaal (bijv. 25%, 50%, 75%, 100% van de trainingsdata of iteraties), niet alleen bij 100%. Echt signaal vertoont een monotone trend: meer dosis → sterker effect. Ruis of een toevalstreffer bij 100% vertoont geen consistente trend over de tiers. Gebruik meer shuffles/replicaties bij de duurdere, informatievere tiers (bijv. N=200 bij lagere fracties, N=500 bij 100%) — dat is waar de precisie er het meest toe doet.

### 4. Fisher's gecombineerde p-waarde — nooit een naief product

Als je op meerdere onafhankelijke niveaus (tiers, seeds, metrics) elk een p-waarde hebt en wilt weten of het geheel significant is, **vermenigvuldig de p-waarden nooit met elkaar**. Dat lijkt intuïtief ("elke kans op zich is klein, dus samen extreem klein") maar is statistisch ongeldig en geeft een veel te optimistisch getal.

De correcte combinatie is Fisher's method:
```
chi2 = -2 * Σ ln(p_i)          # over k onafhankelijke p-waarden
df   = 2k
p_combined = chi2_sf(chi2, df) # chi-kwadraat overlevingsfunctie
```
Zie [scripts/stats.py](scripts/stats.py) voor een kant-en-klare, dependency-vrije implementatie (`chi2_sf` + `fisher_combined_p`) — puur `math`-stdlib, geen scipy/numpy nodig. Concreet verschil uit een echt geval: drie p-waarden {0.126, 0.102, 0.120} naïef vermenigvuldigd geven ≈0.0015 (fout, veel te sterk); Fisher-gecombineerd geven ze χ²≈12.95, p≈0.044 (correct — nog steeds significant bij α=0.05, maar terecht minder overtuigend dan het naïeve getal deed vermoeden). Zie [references/worked-example.md](references/worked-example.md) voor de volledige casus inclusief hoe deze fout ontstond.

### 5. Preregistratie vóór code

Leg je criteria (a, b, c, ... — wat telt als "geslaagd") en je verwachte uitkomst vast in een document, en **commit dat document voordat er ook maar een regel experiment-code bestaat**. Daarna: code schrijven, logs genereren, resultaten toevoegen — als aparte, opeenvolgende commits. De git-historie zelf wordt zo het bewijs dat de criteria niet achteraf zijn aangepast aan de uitkomst.

Waarom dit ertoe doet: zonder deze discipline is het verleidelijk om na het zien van een net-niet-significant resultaat de p-drempel, de tiers, of de seeds "een beetje" aan te passen tot het wél lukt (seed-shopping / p-hacking) — vaak zonder kwade opzet, gewoon omdat het brein patroonzoekend is. Een vooraf vastgelegd, gecommit criterium maakt die verleiding onmogelijk om onopgemerkt toe te geven. Zie [references/preregistration-template.md](references/preregistration-template.md) voor een direct te gebruiken sjabloon + de exacte commit-volgorde.

## Twee valkuilen om vooraf te herkennen

| Valkuil | Wat er gebeurt | Hoe je het voorkomt |
|---|---|---|
| **Resolution floor** | Een battery met maar k onafhankelijke tie-beslissingen (bijv. 3 losse "wint/verliest"-uitkomsten) heeft een theoretische p-ondergrens van ongeveer (1/2)^k — bij k=3 dus ≈0.125. Zo'n battery kan een per-tier-criterium van p≤0.05 **nooit** halen, hoe sterk het echte signaal ook is. | Reken de resolution-floor van je battery uit vóórdat je een criterium vastlegt (preregistratie). Is de vloer hoger dan je gewenste α? Combineer dan over tiers via Fisher (bouwsteen 4) in plaats van een per-tier-OR-criterium te eisen. |
| **Naïef product i.p.v. Fisher** | p-waarden worden met elkaar vermenigvuldigd om "de kans dat het toeval is" te schatten. Geeft een veel te laag (te overtuigend) getal. | Gebruik altijd `fisher_combined_p()` uit het bundled script, nooit `p1 * p2 * p3`. |

Beide valkuilen kwamen in dezelfde casus voor — zie de worked example voor hoe ze elkaar raakten (de eerste valkuil dwong de zoektocht naar combinatie, de tweede was de eerste, foute poging tot die combinatie).

## Bundled materiaal

- **[scripts/stats.py](scripts/stats.py)** — `chi2_sf(x, df)` (gesloten-vorm chi-kwadraat overlevingsfunctie, Abramowitz & Stegun 26.4.19, exact voor even df) en `fisher_combined_p(p_values)`. Pure `math`-stdlib, geen dependencies. Kopieer dit bestand direct in je project. De logica, functiesignaturen en berekeningen mogen niet wijzigen; docstrings en comments mag je vertalen naar de proceestaal van je project — dat is geen aanpassing van de toets zelf, alleen van de documentatie erover.
- **[scripts/test_stats.py](scripts/test_stats.py)** — unit-tests die `chi2_sf` verifiëren tegen gepubliceerde kritieke waarden (df=6: 0.10↔10.645, 0.05↔12.592, 0.01↔16.812) en tegen scipy als die toevallig beschikbaar is (`pytest.importorskip`, skipt netjes als scipy ontbreekt). Draai deze na het kopiëren van `stats.py` om te bevestigen dat de overname klopt.
- **[references/preregistration-template.md](references/preregistration-template.md)** — invulbaar sjabloon voor het preregistratie-document uit bouwsteen 5, plus de exacte git-commit-volgorde.
- **[references/worked-example.md](references/worked-example.md)** — het volledige, concrete verhaal van een battery die eerlijk faalde, waarom hij faalde, en hoe de herziene toets alsnog (en dit keer correct) tot een significant resultaat kwam. Lees dit als je wilt zien hoe alle vijf bouwstenen in de praktijk samenkomen, inclusief de rommelige tussenstappen.

## Grenzen — wat dit niet is

- **Geen vervanging voor een bevroren testsuite.** Deze skill neemt aan dat er al een metric/gate/suite bestaat om te toetsen. Voor het bouwen van die suite zelf (zonder gelabelde ground truth): [openskill-blueprint](../openskill-blueprint/SKILL.md).
- **Geen garantie tegen een té grove meetlat.** Als de resolution-floor van een battery hoger ligt dan wat je Fisher-combinatie ooit kan bereiken, is de conclusie "deze battery is te bot om dit te meten" — géén reden om de toets te blijven herhalen tot hij toevallig lukt.
- **Een gate-herontwerp is geen technische beslissing die deze skill zelfstandig mag doorvoeren.** Als de uitkomst van een toepassing van deze skill is "het huidige criterium moet veranderen" (bijv. van per-tier-OR naar Fisher-combinatie), is dat een besluit over wat "geslaagd" betekent — dat hoort bij een mens met eigenaarschap over de gate, nooit bij het systeem dat zichzelf evalueert. Leg zo'n voorstel voor als expliciete keuze, implementeer het niet stilzwijgend binnen dezelfde loop die het voorstelde.

## Changelog
- 2026-07-11 [handmatig] Eerste versie — gedistilleerd uit drie iteratieve validatierondes tegen een echte promotion-gate (EXP-0001/EXP-0002/EXP-0003: permutatietoetsen, dosis-respons, Fisher-combinatie, preregistratie-discipline).
- 2026-07-11 [iteratie 2, uit eval-benchmark] Bouwsteen 2: expliciete Null A/Null B-naamgeving (was impliciet in de twee bullets) — bleek in eval de daadwerkelijke discriminator tussen een met-skill- en baseline-run op dezelfde inhoudelijke conclusie. `scripts/stats.py`-instructie: "niets aan te passen" contradicteerde legitieme NL→EN-vertaling van comments/docstrings bij 3/3 evals; verduidelijkt dat alleen logica/berekeningen vaststaan.
