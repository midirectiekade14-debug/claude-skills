# Preregistratie-sjabloon

Kopieer dit sjabloon naar een nieuw bestand (bijv. `EXPERIMENT-LOG-<naam>.md` in de repo-root) en vul in. Het punt van preregistratie is niet het document zelf — het is de **commit-volgorde**: dit document staat vast in git voordat er experiment-code bestaat, zodat niemand (ook niet jij, per ongeluk) de criteria achteraf kan bijstellen aan de uitkomst.

## Verplichte commit-volgorde

1. **prereg-commit** — alleen dit document, alleen de secties tot en met "Einde preregistratie". Geen code.
2. **code-commit** — de meet-/generatiescripts (null-generator, meet-script, stats-module).
3. **logs-commit** — de gegenereerde nulmodel-data (ruwe logs, niet de resultaten).
4. **results-commit** — pas nu voeg je `## RESULTATEN` en `### VERDICT` toe aan ditzelfde document.

Als je merkt dat je de reeks wilt omdraaien ("laat ik eerst even snel checken of het uberhaupt kan werken voor ik het vastleg") — dat is precies het moment waarop preregistratie ertoe doet. Doe die verkenning in een wegwerp-scratchbestand dat je niet commit, niet in dit document.

---

## Sjabloon

```markdown
# <Experiment-naam> — <korte omschrijving van wat getoetst wordt>

## Context

<Waarom dit experiment nodig is. Welke eerdere poging (indien van toepassing)
faalde of was dubbelzinnig, en waarom. Link naar een eerdere prereg/resultaat
als dit een vervolg is.>

## PREREGISTRATIE

### Ontwerp

<Wat wordt vergeleken (systeem X tegen nulmodel Y)? Welke nulmodellen —
noem ze expliciet Null A (label-permutatie) en Null B (domein-plausibele
heuristiek), zie ../SKILL.md bouwsteen 2? Welke dosis-respons tiers en met
hoeveel replicaties per tier (zie bouwsteen 3)? Is de data-generator
open-loop geverifieerd (bouwsteen 1)?>

### Criteria

Wat telt als "geslaagd"? Nummer elk criterium (a), (b), (c)... zodat je er
later ondubbelzinnig naar kunt verwijzen. Minstens één criterium moet de
hoofd-significantietoets zijn; de rest mag secundair/beschrijvend zijn.

- **(a)** <Primair significantie-criterium — bijv. "Fisher-gecombineerde
  p-waarde over de N tiers is <= 0.05". Reken vooraf de resolution floor uit
  (`resolution_floor(k)` in ../scripts/stats.py) en bevestig dat dit
  criterium haalbaar is gegeven je aantal onafhankelijke tie-beslissingen.>
- **(b)** <Secundair criterium, bijv. een effect-grootte-drempel>
- **(c)** <Tertiair criterium, bijv. robuustheid onder perturbatie>
- **(d)** <Dosis-respons: monotone trend verwacht over de tiers>
- **(e)** <Stopregel: wat je NIET doet als het criterium niet gehaald wordt
  — geen hertuning, geen seed-shopping, geen drempel-aanpassing achteraf.
  Schrijf hier expliciet uit dat een eerlijk-negatieve uitkomst een geldig
  en informatief resultaat is.>
- **(f)** <Overig, indien relevant>

### Verwachte uitkomst

<Eerlijke inschatting vooraf, inclusief onzekerheidsmarge. Als je een
concreet getal verwacht (bijv. uit een post-hoc-berekening op eerdere data),
zeg dat expliciet EN benoem dat het post-hoc is en dus methodologisch zwakker
dan een prospectieve bevestiging op verse seeds. "Dun geslaagd, reele kans op
niet-gehaald" is een prima en eerlijke verwachting — het is geen zwaktebod.>

*(Einde preregistratie — commit dit blok voordat er experiment-code bestaat.)*

## RESULTATEN

<Pas invullen NA de code-commit en logs-commit, in een aparte
results-commit. Ruwe cijfers per tier/criterium.>

### VERDICT

<Per criterium (a)-(f): gehaald of niet, met het cijfer. Eindconclusie.
Als iets niet gehaald is: benoem dat expliciet als eerlijk-negatief resultaat,
niet als aanleiding om de criteria alsnog aan te passen (zie criterium e).>
```

---

## Veelgemaakte fouten bij het invullen

- **Criterium (a) pas na de eerste run scherpstellen.** Dan is het geen preregistratie meer, ook al staat het "bovenaan" het document — de git-commit-tijdstempel telt, niet de leesvolgorde.
- **De resolution floor niet vooraf uitrekenen.** Als je battery k=3 onafhankelijke tie-beslissingen heeft en je eist p<=0.05 per tier, is dat criterium wiskundig onhaalbaar (vloer ≈0.125) — dat ontdek je liever voor de preg-commit dan erna. Zie ../SKILL.md "Twee valkuilen".
- **Meerdere p-waarden combineren met een naief product** in plaats van `fisher_combined_p()`. Zie ../scripts/stats.py.
- **Een tweede experiment op dezelfde data draaien** als het eerste net niet significant was, zonder dat expliciet te preregistreren als "prospectieve herbevestiging op verse seeds". Post-hoc-cijfers op reeds-geziene data zijn suggestief, geen bewijs — zie ../references/worked-example.md voor hoe dit in de praktijk werd opgelost (nieuw experiment, verse seeds, apart gepreregistreerd).
