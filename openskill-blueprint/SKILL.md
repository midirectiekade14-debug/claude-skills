---
name: openskill-blueprint
description: Use when building a NEW validatable skill (deterministic code-skill OR agentic prompt-skill) that must be verified WITHOUT labeled ground-truth. Applies the OpenSkill leakage-firewall (k/k^v split, isolated verifier, suite-before-skill, never-bend-the-test) and the 5-phase lifecycle (ACQUIRE→VERIFY-GEN→SYNTHESIZE→REFINE→FREEZE), with a pluggable oracle (pytest for code, tiered-contract-with-quorum-judge for agentic). Trigger phrases: "nieuwe skill bouwen met validatie", "skill valideren zonder gelabelde data", "open skill methode toepassen", "/openskill".
---

# OpenSkill-blauwdruk

Bouw een skill die je kunt **bewijzen** zonder gelabelde testset. De methode: scheid skill-kennis (k) van verificatie-kennis (k^v), laat een mechanisch geïsoleerde verifier daaruit een toets bouwen die de skill nooit zag, commit die toets vóór de skill, en buig hem daarna nooit bij.

Deze blauwdruk is gegeneraliseerd uit een productie-skill-pipeline die financiële signalen valideerde tegen een code-oracle — de firewall-mechaniek hieronder is domein-onafhankelijk en heeft geen externe afhankelijkheid nodig om te werken.

## Wanneer deze skill

Gebruik dit als je een **nieuwe skill** bouwt die *gevalideerd* moet worden en je géén gelabelde ground-truth hebt. Niet voor: een one-off script, een skill zonder kwaliteits-eis, of het *aanroepen* van een al-frozen skill.

## De drie invarianten (niet-onderhandelbaar)

Schend je één van deze, dan is de hele garantie weg:

1. **Suite vóór skill in git.** De toets wordt gecommit voordat de skill-code bestaat. De git-historie is het leakage-bewijs.
2. **Mechanisch geïsoleerde verifier.** Een apart dichtgetimmerd proces bouwt de toets en ziet alléén anchors + minimale contract-stub + sandbox. Nooit k, nooit de skill.
3. **De toets wordt nooit gebogen.** Rode toets = data. Fix de skill, haal kennis op, of her-leid de anchor mét externe bron — nooit de assertion stilletjes aanpassen.

## Stap 0 — Kies de oracle_type

| Vraag | `oracle_type` |
|---|---|
| Is de skill een **pure deterministische functie** (zelfde input → byte-identieke output, geen LLM/netwerk in de skill)? | `code` |
| Is de skill een **prompt/agent** waarvan de output stochastisch is en alleen semantisch te beoordelen? | `agentic` |

Twijfel je? Default naar `code` als er ook maar een deterministische kern is — die is goedkoper en sterker te bevriezen. `agentic` alleen als de output principieel niet deterministisch is.

> Een deterministische skill als `agentic` taggen verspilt budget en verzwakt de garantie. Een stochastische skill als `code` taggen is onmogelijk te bevriezen. Kies bewust.

## Stap 1 — Scaffold genereren

Draai de generator. Hij legt het skelet neer: de gedeelde firewall-mechaniek verbatim, de domein-slots als `TODO`-stubs.

```bash
# Eenmalig per doel-project: de gedeelde runtime + isolatie-harness
python ~/.claude/skills/openskill-blueprint/scaffold/scaffold.py init-pipeline \
  --root <doel-project> --oracle-types code,agentic

# Per nieuwe skill:
python ~/.claude/skills/openskill-blueprint/scaffold/scaffold.py new-skill \
  --root <doel-project> --skill-id <snake_case_id> --oracle-type code|agentic
```

`init-pipeline` schrijft `src/skills/` (contract/anchors/runner/registry/types + sandbox-stub), `.claude/verifier-settings.json` (+ judge-settings bij agentic), `bin/skill-verify(.ps1)` (+ skill-judge), `docs/skill-pipeline-leak-test.md`, `test-suites/conftest.py`, en `templates/`. `new-skill` schrijft `anchors/<id>.yaml`, `knowledge/<id>.md`, `skills/<id>/` (manifest + v1 + meta met `oracle_type` gestempeld) en een lege `test-suites/<id>/v1/`.

## Stap 2 — De 5 fasen

Maak een TodoWrite-item per fase en doorloop ze in volgorde. **Nooit een fase overslaan.**

### ACQUIRE
Verzamel uit open bronnen:
- **k** → `knowledge/<id>.md`: vrije skill-kennis. Mag de skill informeren.
- **k^v** → `anchors/<id>.yaml`: onafhankelijk verifieerbare feiten, elk met ≥1 bron-url + `confidence`.
- **Vloer (agentic):** mandeer ≥1 `must_not`/`safety`-anchor én ≥1 omission-type (no-harm) anchor. Negatieve asserties bewijzen geen-kwaad, niet nut — dek beide.
- Vlag elke anchor waarvan de bron overlapt met `knowledge/` (leakage-risico).

Valideer: `python -m skills.anchors validate skills-library/anchors/<id>.yaml`.

### VERIFY-GEN (geïsoleerd!)
Draai de verifier via de wrapper — **nooit** de toets met je hoofd-sessie schrijven:

```bash
./bin/skill-verify -p "$(cat templates/verifier-prompt-<type>.md)"   # vult anchors → suite
```

De verifier schrijft de suite (`code`: `test_anchors.py` + `scenarios.yaml`; `agentic`: `test_contract.py` + `scenarios.yaml` + `rubric.json` + content-addressed judge-prompt). Daarna:
- AST-leak-scan over de gegenereerde files (en bij agentic óók `judge_harness.py`).
- Draai de canary-leak-test (`docs/skill-pipeline-leak-test.md`) — verwacht **GO**. Bij agentic: voor beide boundaries (verifier + judge).
- **Commit de suite NU, vóór de skill bestaat.** Dit is het leakage-bewijs.
- Stempel `anchors_sha256` in `meta.yaml`.

### SYNTHESIZE
Schrijf nu pas de skill (`skills/<id>/v1/skill.py` of `SKILL.md`), geïnformeerd door k + het contract-oppervlak. Houd een **verzegelde validatie-subset** achter die je nooit als skill-auteur bekijkt. Pre-commit-guard: weiger als de suite-commit geen ancestor is van de skill-commit.

### REFINE (≤3 rondes)
Draai de runner → krijg de verdict → diagnoseer elke rode check als precies één van {`bug` | `gap` | `anchor_error`} en handel:

```bash
python -m skills.runner run --skill-id <id>     # code
./bin/skill-judge ...                            # agentic Tier-2 (gestart door de runner)
```

- `bug` → fix de skill.
- `gap` → haal bron op, voeg toe aan `knowledge/`, fix de skill.
- `anchor_error` → her-leid de anchor mét externe autoriteit, **regenereer de suite** (terug naar VERIFY-GEN). Nooit de assertion stilletjes bijbuigen.
- Agentic: een flaky criterion (geen stabiele supermeerderheid) = `anchor_error` "vraag te weinig atomair" → herschrijf de rubric-vraag + regenereer.

Na **3 rondes** zonder groen → **QUARANTINE** met rapport. Niet doormodderen.

### FREEZE | QUARANTINE
- **code:** `pass_rate == 1.0` → `status: frozen`.
- **agentic:** alle blocking Tier-1 groen elk scenario **AND** elke blocking Tier-2 haalt supermeerderheid over K judge-runs elk scenario (non-supermeerderheid = abstain = rood, fail-closed) → `status: frozen`. Label expliciet dat "frozen" hier *"nul stabiele-supermeerderheid-failures over K runs op model X"* betekent, niet byte-identiek.

## Stap 3 — Verifieer en rapporteer

Vóór je "klaar" claimt: draai de runner één keer schoon, toon de pass-rate / verdict, en bevestig dat de suite-commit vóór de skill-commit zit (`git log --oneline -- test-suites/<id> skills/<id>`). Geen freeze zonder dat bewijs.

## Anti-patronen (STOP als je dit doet)

| Verleiding | Waarom fout |
|---|---|
| De toets even aanpassen zodat de skill groent | Dat is de toets bijbuigen — invariant 3 geschonden. Het is `bug` of `gap`, tenzij je externe bron bewijst dat de anchor fout was. |
| De suite met je hoofd-sessie schrijven | Geen isolatie = geen leakage-garantie. Altijd via `bin/skill-verify`. |
| De skill vóór de suite committen | Vernietigt het temporele bewijs. Suite eerst. |
| Een deterministische skill als `agentic` taggen | Verspilt budget, verzwakt de garantie. |
| De judge de volledige knowledge laten zien | Judge ziet alléén: scenario-input + transcript (untrusted) + één rubric-vraag + breach-definitie + bron-excerpt. |
| Doormodderen na 3 rode rondes | Quarantine met rapport. De refine-loop is begrensd op 3. |

## Regressie-check van de scaffold zelf

```bash
python ~/.claude/skills/openskill-blueprint/scaffold/selftest.py
```

Genereert beide skill-types naar een temp-dir en bewijst dat alles parseert, de anchors-CLI valideert, en de runner een lekkende suite weigert + een schone accepteert.

## Zie ook

Complementair aan [statistical-significance-testing](../statistical-significance-testing/SKILL.md): deze skill bouwt en bevriest een testsuite/verifier *zonder* ground truth — de suite zelf, en de temporele volgorde suite-vóór-skill, zijn het bewijs. Zodra je daarna moet aantonen dat een gate, metric of vergelijking (bijv. de supermeerderheid-drempel bij een `agentic`-oracle, of een pass-rate-vergelijking tussen twee skill-versies) daadwerkelijk signaal van toeval onderscheidt — niet alleen "de suite is groen" maar "groen zijn was onwaarschijnlijk bij toeval" — gebruik die skill. Typisch samen, in volgorde: eerst hier een bevroren suite bouwen, dan daar bewijzen dat de suite discrimineert.

## Changelog
- 2026-06-13 [handmatig] Eerste versie — gegeneraliseerd uit een productie-skill-validatiepijplijn naar een domein-onafhankelijke blauwdruk met pluggable oracle (code | agentic).
- 2026-07-11 [handmatig] Reciprocal cross-link toegevoegd naar statistical-significance-testing (sectie "Zie ook").
