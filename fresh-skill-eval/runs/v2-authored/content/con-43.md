---
session_active: true
updated: 2026-09-18T15:40:00+02:00
---

## Taak

Materiaalstaat opgezet in een xlsx, met formules voor zaagverlies per plaatmaat.

## Beslissingen

- Zaagverlies per plaatmaat berekend in plaats van als vast percentage: bij afwijkende plaatmaten loopt een vast percentage tientallen procenten mis.
- De plaatmaat als invoerveld opgenomen, zodat een leverancierswissel geen herbouw van de formules vraagt.

## Todo

- De formules controleren op een plaatmaat die niet in de huidige set zit.

## Gewijzigde bestanden

- `offertes/materiaalstaat_formules.xlsx` — zaagverlies per plaatmaat

## Context

Zaagverlies wordt per plaatmaat gerekend, niet als vast percentage. De plaatmaat is een invoerveld.

- **Wat ging goed deze sessie?** Het zaagverlies staat nu per plaatmaat in formules, dus een leverancierswissel raakt alleen het invoerveld.
- **Wat kan beter?** De formules zijn alleen op de huidige plaatmaten getest, niet op een afwijkende.
