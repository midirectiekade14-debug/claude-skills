---
name: fresh
description: Slaat de huidige Cowork-sessie op (live + archief), reviewt memories en bereidt een schone volgende sessie voor. Gebruik deze skill altijd wanneer Harm zegt "fresh", "/fresh", "start fris", "schone sessie", "sla op en clear", "rond sessie af", "save and clear", of iets soortgelijks waarbij hij de huidige Cowork-sessie wil afsluiten met behoud van context voor de volgende sessie. Ook gebruiken wanneer Harm aangeeft moe te zijn of de sessie te willen beëindigen — dan voorstellen om fresh te draaien. Deze skill is uitsluitend voor Cowork; gebruik de Claude Code variant niet hier.
---

# Fresh — sessie-overdracht (Cowork)

Sla de huidige Cowork-sessie op zodat de volgende sessie scherp begint, zonder de vervuiling van oude tool-output, gefaalde pogingen of achterhaalde context.

## Waarom deze skill bestaat

Lange Cowork-sessies raken vervuild. Een nieuwe sessie starten lost dat op, maar gooit dan ook alles weg wat we vandaag besloten en geleerd hebben. Cowork heeft géén SessionStart-hook die automatisch context terughaalt — dus zonder bewuste overdracht ben je je werk kwijt. Deze skill is die overdracht: alles wat ertoe doet komt op een nette plek terecht voordat we afsluiten, zodat de volgende sessie meteen verder kan met één simpele opdracht.

**Het bestand dat je schrijft is zelf ook context.** Als het uitdijt tot een logboek van alle voorgaande sessies, betaalt de volgende sessie meer aan het lezen ervan dan de overdracht haar oplevert. Dan is deze skill de vervuiling geworden die ze moest voorkomen. Vandaar de twee harde regels hieronder: **de live-file wordt elke run volledig overschreven**, en **het archief is de geschiedenis** — niet de live-file.

## Stap 0 — Draai je in Cowork?

Zo niet: stop hier en zeg dat. Er bestaat een gelijknamige Claude Code variant; die schrijft naar heel andere paden. Verkeerde variant betekent dat de hele output op de verkeerde plek belandt, dus dit is de eerste controle, niet een voetnoot.

Schrijf in deze skill nooit naar `~/.claude/projects/...`, naar `C:\Users\midir\Documents\Claude\Projects\...`, of naar een sessie-specifieke outputs-map. Alles gaat naar `C:\Users\midir\CoworkMemory\`.

## Stap 1 — Memory review (vóór je schrijft)

Loop het gesprek door en kijk gericht naar vier dingen:

- **Nieuwe feedback** — heeft Harm iets gecorrigeerd dat nog niet in memory staat? → schrijf naar feedback memory
- **Nieuwe patronen** — iets geleerd dat toekomstige sessies sneller of beter maakt? → schrijf naar memory
- **Verouderde info** — staat er iets in memory dat niet meer klopt? → update of verwijder
- **Project updates** — significante wijzigingen aan lopende projecten? → update project memory

Alleen naar `C:\Users\midir\CoworkMemory\`. Claude Code memory blijft ongemoeid.

Liever één goede memory-update dan vijf vage. Valt er niks substantieels te updaten, doe dan niets en meld dat straks eerlijk als "geen memory-updates". Verzin geen memories om productief te lijken.

Dit staat vóór het schrijven omdat de review vaak nog een besluit of inzicht bovenhaalt dat in de snapshot hoort. Onthoud hoeveel memories je hebt bijgewerkt; dat getal heb je in stap 5 nodig.

## Stap 2 — Stel de snapshot samen (nog niet schrijven)

Schrijf de volledige tekst eerst uit, inclusief de zelfevaluatie. Pas als hij compleet is ga je naar stap 3. Zo hoef je niets over te doen.

**De koppen liggen vast.** Precies deze vijf, in deze volgorde, exact zo gespeld. De volgende sessie krijgt de opdracht "lees session_state.md en pak op" en moet blind kunnen vinden waar wat staat — dat werkt alleen bij een vaste vorm. Extra secties mogen, maar houd het beperkt: bij meer dan een handvol is de vaste vorm niet meer terug te vinden.

```markdown
---
session_active: true
updated: <ISO 8601 met timezone, bv. 2026-08-29T16:40:00+02:00>
---

## Taak

Waar werkten we aan? Eén alinea, genoeg om koud in te stappen.

## Beslissingen

Wat hebben we onderweg besloten en waarom? De reden is het belangrijkste deel —
zonder reden wordt een besluit volgende sessie opnieuw gevoerd.

## Todo

Wat staat er nog open? Concreet genoeg om zonder navraag op te pakken.

## Gewijzigde bestanden

Welke files zijn aangeraakt, en waarvoor.

## Context

Losse weetjes die de volgende sessie nodig heeft.

- **Wat ging goed deze sessie?** Eén of twee regels, concreet — noem het ding
  bij naam, niet "het ging goed".
- **Wat kan beter?** Eén of twee regels, concreet — iets waar de volgende
  sessie een andere keuze door maakt.
```

**`updated:` is één tijdstempel.** Niet de oude waarde met de nieuwe erachter, geen toelichting tussen haakjes, geen ketting met `|`. De vorige waarde verdwijnt; daar is het archief voor.

**Budget: houd de hele snapshot onder ~20 000 tekens.** Zit je erboven, dan gooi je weg — geen nieuwe sectie erbij. Weg mag: afgeronde todo's, achterhaalde context, besluiten die inmiddels door een later besluit zijn ingehaald, en detail dat in een dossierbestand staat waar je naar kunt verwijzen. Dat is geen verlies: elke archiefkopie bewaart de stand van dat moment.

## Stap 3 — Schrijf beide bestanden

Twee bestanden, identieke inhoud, altijd op deze vaste plek:

1. **Eerst** archief: `C:\Users\midir\CoworkMemory\session_state_history\session_state_<YYYYMMDDTHHMM>.md`
2. **Daarna** live: `C:\Users\midir\CoworkMemory\session_state.md`

Maak `CoworkMemory\` en `session_state_history\` aan als ze nog niet bestaan.

Waarom in deze volgorde en op deze plek:

- **Archief eerst** — als de live-write halverwege faalt, staat de volledige snapshot in elk geval in het archief.
- **Unieke timestamp per archiefkopie** — parallelle sessies overschrijven elkaars snapshots nooit.
- **Vaste live-locatie** — een sessie-specifiek pad zou betekenen dat de volgende sessie de state niet terugvindt.

**De live-file wordt volledig overschreven**, ook als er al een staat. Je vervangt hem, je vult hem niet aan. Bestaat er al een `session_state.md`, lees hem dan gerust om te zien wat nog geldt, maar wat niet meer geldt gaat eruit.

## Stap 4 — Controleer wat je geschreven hebt

Kijk naar de tekst die er nu staat en stel vast dat elk van deze vijf klopt. Niet "ik was het van plan" — kijken.

1. Beide bestanden bestaan, met identieke inhoud, archief vóór live geschreven.
2. `updated:` is één ISO 8601-tijdstempel met timezone, verder niets.
3. De vijf vaste koppen staan er, alle vijf met inhoud eronder.
4. "Wat ging goed" en "Wat kan beter" staan onder `## Context`, in **beide** bestanden, en noemen iets uit deze sessie bij naam.
5. Er is niets buiten `C:\Users\midir\CoworkMemory\` geschreven.

Klopt er iets niet: herstel het en schrijf opnieuw, vóór stap 5.

## Stap 5 — Bevestigen

Twee regels, niet meer:

```
Sessie opgeslagen in C:\Users\midir\CoworkMemory\ ([X memories bijgewerkt / geen memory-updates]).
Start een nieuwe sessie en zeg "lees session_state.md en pak op" om verder te gaan.
```

Daarna kan Harm zelf de sessie afsluiten en een nieuwe starten.
