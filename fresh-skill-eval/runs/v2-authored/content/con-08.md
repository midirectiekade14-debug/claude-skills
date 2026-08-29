---
session_active: true
updated: 2026-08-19T18:35:00+02:00
---

## Taak

Facturen matchen in een xlsx. Het matchen is afgerond, de controle op dubbelingen niet.

## Beslissingen

- Gematcht op factuurnummer en niet op bedrag, omdat meerdere facturen hetzelfde bedrag dragen en bedrag-matching daar stil misgaat.
- De controle op dubbelingen bewust doorgeschoven in plaats van er moe doorheen te gaan; een gemiste dubbeling in de administratie kost later meer dan een halve sessie nu.

## Todo

- Controle op dubbelingen uitvoeren over de gematchte set.
- Steekproef van tien regels handmatig nalopen voordat de set als definitief geldt.

## Gewijzigde bestanden

- `administratie/facturen_matching.xlsx` — matching op factuurnummer toegevoegd

## Context

Bedragen zijn geen unieke sleutel in deze set; matchen gaat op factuurnummer.

- **Wat ging goed deze sessie?** Het matchen op factuurnummer ving direct de gevallen af waar het bedrag dubbel voorkomt.
- **Wat kan beter?** De controle op dubbelingen had eerder in de sessie gemoeten, toen er nog aandacht voor was.
