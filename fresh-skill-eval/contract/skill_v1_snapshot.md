---
name: fresh
description: Slaat de huidige Cowork-sessie op (live + archief), reviewt memories en bereidt een schone volgende sessie voor. Gebruik deze skill altijd wanneer Harm zegt "fresh", "/fresh", "start fris", "schone sessie", "sla op en clear", "rond sessie af", "save and clear", of iets soortgelijks waarbij hij de huidige Cowork-sessie wil afsluiten met behoud van context voor de volgende sessie. Ook gebruiken wanneer Harm aangeeft moe te zijn of de sessie te willen beëindigen — dan voorstellen om fresh te draaien. Deze skill is uitsluitend voor Cowork; gebruik de Claude Code variant niet hier.
---

# Fresh — sessie-overdracht (Cowork)

Sla de huidige Cowork-sessie op zodat de volgende sessie scherp begint, zonder de vervuiling van oude tool-output, gefaalde pogingen of achterhaalde context.

## Waarom deze skill bestaat

Lange Cowork-sessies raken vervuild. Een nieuwe sessie starten lost dat op, maar gooit dan ook alles weg wat we vandaag besloten en geleerd hebben. Cowork heeft géén SessionStart-hook die automatisch context terughaalt — dus zonder bewuste overdracht ben je je werk kwijt. Deze skill is die overdracht: alles wat ertoe doet komt op een nette plek terecht voordat we afsluiten, zodat de volgende sessie meteen verder kan met één simpele opdracht.

## Scope — wat deze skill wel en niet doet

**Wel:** sessie-state opslaan in de Cowork workspace, memories reviewen binnen de Cowork memory-structuur, een laatste zelfevaluatie toevoegen, en een afsluitbericht geven.

**Niet:** schrijven naar Claude Code paden (`~/.claude/projects/...`), SessionStart-hooks aanroepen, of bestanden mengen tussen Cowork en Claude Code. Houd Cowork-data strikt binnen de Cowork workspace. Als er iets is dat ook voor Claude Code relevant zou zijn, is dat een aparte skill — niet deze.

## Stappen (allemaal uitvoeren — geen overslaan)

### 1. Session state opslaan

Schrijf **twee** bestanden met identieke inhoud in de Cowork workspace. De dubbele schrijfactie heeft twee voordelen:

- **Backup** — als de live-write corrupt raakt of overschreven wordt, blijft de archive intact.
- **Parallel-veilig** — de archive heeft een unieke timestamp in de bestandsnaam, dus parallelle sessies overschrijven elkaars snapshots nooit.

**Volgorde:** eerst archive schrijven, dan live. Als de live-write halverwege faalt heeft archive in elk geval de volledige snapshot.

**Vaste Cowork memory-locatie** (altijd dezelfde plek, zodat elke sessie de state terugvindt):

1. Archive: `C:\Users\midir\CoworkMemory\session_state_history\session_state_<YYYYMMDDTHHMM>.md`
2. Live: `C:\Users\midir\CoworkMemory\session_state.md`

Maak `C:\Users\midir\CoworkMemory\` en `C:\Users\midir\CoworkMemory\session_state_history\` aan als ze nog niet bestaan. Gebruik nooit een ander pad — een sessie-specifiek pad (zoals een outputs-map met sessie-ID) zou betekenen dat de volgende sessie de state niet terugvindt.

**Beide bestanden krijgen:**

- YAML frontmatter met `session_active: true` (zodat een mens of een toekomstige hook herkent dat er iets op te pakken valt)
- `updated:` op huidige datum/tijd in ISO 8601 met timezone, bv. `2026-05-15T14:32:00+02:00`
- Volledig ingevulde secties:
  - **Taak** — waar werkten we aan?
  - **Beslissingen** — wat hebben we onderweg besloten en waarom?
  - **Todo** — wat staat er nog open?
  - **Gewijzigde bestanden** — welke files zijn aangeraakt?
  - **Context** — losse weetjes die de volgende sessie nodig heeft (de zelfevaluatie uit stap 3 komt hier later bij)

### 2. Memory review

Loop het gesprek door en kijk gericht naar vier dingen:

- **Nieuwe feedback** — heeft Harm iets gecorrigeerd dat nog niet in memory staat? → schrijf naar feedback memory
- **Nieuwe patronen** — iets geleerd dat toekomstige sessies sneller of beter maakt? → schrijf naar memory
- **Verouderde info** — staat er iets in memory dat niet meer klopt? → update of verwijder
- **Project updates** — significante wijzigingen aan lopende projecten? → update project memory

Schrijf memory-updates uitsluitend naar `C:\Users\midir\CoworkMemory\`. Raak Claude Code memory (`~/.claude/projects/...`) niet aan — die wordt door een aparte skill onderhouden.

Liever één goede memory-update dan vijf vage. Als er niks substantieels te updaten valt, sla dit dan over en zeg dat eerlijk in stap 4 ("geen memory-updates"). Verzin geen memories om productief te lijken.

### 3. Zelfevaluatie (kort)

Voeg toe aan zowel `session_state.md` als de archive-kopie, onder `## Context`:

- **Wat ging goed deze sessie?** — één of twee regels, concreet
- **Wat kan beter?** — één of twee regels, concreet

Doe dit pas ná de memory review — dan heb je een beter beeld van wat er werkelijk speelde en wat de volgende sessie aan inzicht meekrijgt. Houd het kort: dit is een notitie aan toekomstige sessies, geen jaarverslag.

### 4. Bevestigen

Geef een korte status, niet meer dan twee regels:

```
Sessie opgeslagen in C:\Users\midir\CoworkMemory\ ([X memories bijgewerkt / geen memory-updates]).
Start een nieuwe sessie en zeg "lees session_state.md en pak op" om verder te gaan.
```

Daarna kan Harm zelf de sessie afsluiten en een nieuwe starten.
