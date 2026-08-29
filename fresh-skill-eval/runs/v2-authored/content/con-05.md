---
session_active: true
updated: 2026-08-15T16:50:00+02:00
---

## Taak

Een PDF-formulier programmatisch vullen. Na drie mislukte pogingen alsnog via een handmatige route opgelost.

## Beslissingen

- De programmatische route losgelaten. Het formulier bevat een encrypted form-XObject; drie pogingen liepen daar allemaal op vast en een vierde variant zou dezelfde muur raken.
- Handmatig invullen en opnieuw platslaan gekozen als route, met de ingevulde versie als nieuw sjabloon zodat dit eenmalig blijft.

## Todo

- Nagaan of de afzender het formulier ook onversleuteld kan aanleveren; dan kan de programmatische route alsnog.

## Gewijzigde bestanden

- `formulieren/aanvraag_ingevuld.pdf` — handmatig ingevuld en platgeslagen
- `formulieren/README.md` — route en reden vastgelegd

## Context

Dit formulier is encrypted op form-XObject-niveau. Elke bibliotheek die de velden wil aanspreken struikelt daarover, niet alleen de gebruikte.

- **Wat ging goed deze sessie?** Na de derde poging is de encrypted form-XObject als oorzaak vastgesteld in plaats van nog een bibliotheek te proberen.
- **Wat kan beter?** Drie pogingen was er één te veel; de tweede foutmelding wees de oorzaak al aan.
