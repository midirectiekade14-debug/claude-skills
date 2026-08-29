---
session_active: true
updated: 2026-08-27T13:20:00+02:00
---

## Taak

MCP-server opgezet voor het uitlezen van een leveranciersprijslijst. De eerste toolindeling is teruggebracht.

## Beslissingen

- De eerste indeling verworpen: te fijnmazig, met een tool per veld. Dat dwingt de aanroeper om de structuur van de prijslijst al te kennen voordat hij iets kan opvragen.
- Teruggebracht naar drie tools — zoeken, ophalen en vergelijken — die elk op zichzelf bruikbaar zijn zonder voorkennis.

## Todo

- De vergelijk-tool testen op twee leveranciers tegelijk; nu alleen tegen één prijslijst gedraaid.

## Gewijzigde bestanden

- `mcp/prijslijst_server.py` — teruggebracht naar drie tools
- `mcp/README.md` — toolindeling en reden vastgelegd

## Context

Een tool per veld leest als een database-schema en niet als iets bruikbaars. Drie tools met een duidelijke taak werken beter.

- **Wat ging goed deze sessie?** De te fijnmazige toolindeling viel op bij de eerste eigen aanroep, niet pas in gebruik.
- **Wat kan beter?** De eerste indeling volgde de structuur van de leveranciersprijslijst in plaats van de vraag van de gebruiker.
