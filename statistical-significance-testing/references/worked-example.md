# Worked example: Gate 2 van eerlijk-negatief naar prospectief bevestigd

Dit is de volledige geschiedenis van één statistische claim door drie experimenten heen: EXP-0002 (eerlijk-negatief), een verkeerd-gecombineerd tussenresultaat dat bijna als bewijs de boeken inging, en EXP-0003 (het herontworpen, prospectief bevestigde vervolg). Gebruik dit als referentiemateriaal wanneer je zelf een significance-claim aan het onderbouwen bent — elke valkuil hieronder is een valkuil die hier ook daadwerkelijk gebeurde, niet een hypothetisch scenario.

Terminologie: "Gate 2" hieronder is de naam die het bronproject gaf aan zijn held-out-eval/statistische-significantiegate — de gate die in dit voorbeeld getest wordt. De naamgeving is verder niet belangrijk voor de les die volgt.

## Fase 1 — EXP-0002: het eerlijke negatief

Preregistreerd primair criterium (a) voor Gate 2: "p≤0.05 bij f=1.00" (f = het volledige signaal, geen dosis-verdunning). Gemeten via drie onafhankelijke battery-tie-decision-runs op tiers/shuffle-counts 50/200/800:

| Run | Gemeten p bij f=1.00 |
|---|---|
| tier 50 | 0.126 |
| tier 200 | 0.102 |
| tier 800 | 0.120 |

Geen van de drie haalt de 0.05-drempel. Verdict: **eerlijk prereg-negatief.**

De reden is geen zwak signaal maar een resolutie-plafond: met slechts drie onafhankelijke tie-decisions is de kleinst mogelijke p-waarde die de battery ooit kan opleveren `resolution_floor(3) = 0.5**3 = 0.125` — vlak boven de 0.05-drempel, wiskundig bijna onbereikbaar ongeacht hoe sterk het echte signaal is. Dit is precies de eerste valkuil uit de hoofd-skill (`resolution floor niet vooraf uitgerekend`): het criterium was preregistreerd zonder te checken of de gekozen meetmethode het gevraagde significantieniveau überhaupt kón bereiken.

Secundaire, tertiaire en dosis-respons-criteria werden wel gehaald — het signaal was zichtbaar aanwezig, alleen het primaire criterium was met deze meetopzet ongeschikt.

## Fase 2 — de naïeve-product-anekdote

Tijdens de review citeerde een criticus in het interne verdictdocument informeel een gecombineerd resultaat als "p≈1.5e-3" — op het eerste gezicht een sterk signaal dat de eerlijk-negatieve uitkomst leek tegen te spreken.

Bij natrekken bleek dit het **naïeve product** van de drie p-waarden:

```
0.126 × 0.102 × 0.120 ≈ 0.00154
```

Dit is geen geldige manier om p-waarden te combineren. Het product van p-waarden onder de nulhypothese is niet zelf een p-waarde — het heeft geen bekende referentieverdeling, en het naïeve product raakt systematisch te klein naarmate je meer waarden vermenigvuldigt, ook als er niets aan de hand is. Dit is de tweede valkuil uit de hoofd-skill (`naïef product i.p.v. fisher_combined_p`), en precies de reden dat `scripts/stats.py` een expliciete `fisher_combined_p()`-functie bevat in plaats van de combinatie steeds handmatig uit te rekenen.

De anekdote is later gecorrigeerd met een voetnoot in datzelfde verdictdocument. Het punt hier is niet dat iemand slordig was — het is hoe gemakkelijk een informele combinatie een verkeerd, te optimistisch getal oplevert dat een fout-negatieve preregistratie lijkt te overrulen.

## Fase 3 — de correcte post-hoc Fisher-combinatie (nog steeds onvoldoende)

Met de juiste methode — Fisher's gecombineerde-probabiliteitstoets — op diezelfde drie EXP-0002-waarden:

```
chi2, p_combined = fisher_combined_p([0.126, 0.102, 0.120])
# chi2 ≈ 12.949, df = 2*3 = 6
# p_combined ≈ 0.0439
```

Dat ligt onder 0.05 — en toch is dit **geen bewijs**. De drie p-waarden waren al bekend voordat iemand op het idee kwam ze te combineren; het criterium (a) was preregistreerd als "p≤0.05 op de losse meting", niet als "Fisher-combinatie van drie post-hoc gekozen metingen." Een significantietest die je uitvoert nadat je de data al gezien hebt, op een criterium dat je pas na het zien van de data bedacht, is p-hacking/seed-shopping in de klassieke vorm — ongeacht hoe correct de rekenkundige stap zelf is. De rekenmethode was hier dus wél goed, maar de volgorde (data eerst, criterium daarna) was fout. Zie de vijfde bouwsteen in de hoofd-skill: preregistratie moet vóór de code, niet achteraf op resultaten die al binnen zijn.

Dit resultaat werd daarom expliciet gemarkeerd als post-hoc en methodologisch onvoldoende als eindbewijs — een goede tussenstap, geen eindpunt.

## Fase 4 — EXP-0003: herontwerp en prospectieve bevestiging

Om criterium (a) eerlijk te herstellen was een gate-herontwerp nodig — en een gate-herontwerp is precies het soort beslissing die niet door het zelf-evaluerende systeem genomen mag worden (zie "Grenzen" in de hoofd-skill). Dit werd daarom voorgelegd aan een expliciete mens-in-de-loop autorisatiestap, met als uitkomst: keur het herontwerp goed, menselijke autorisatie vooraf vastgelegd.

EXP-0003 herzag uitsluitend criterium (a):

- **Nieuw criterium (a)**: Fisher-gecombineerde toets over de drie f=1.00 battery-permutatie-p-waarden. χ² = −2·Σln(p_i), df=6. Slagen als p_combined ≤ 0.05.
- **Bevroren en onaangeraakt**: de volledige 12/12-ankersuite en de VERIFY-GEN-firewall — de scope was strikt beperkt tot het ene criterium, niets anders werd meeverbouwd.
- **Verse seeds**: 21/22/23, bewust anders dan EXP-0002's 11/12/13, om hergebruik van al-geziene data te vermijden — dit is wat "prospectief" hier concreet betekent: nieuwe metingen op een criterium dat al vaststond vóórdat de metingen liepen.

Prospectief eindresultaat:

```
chi2 = 12.6599, df = 6
p_combined = 0.0488   →  GEHAALD (marge 0.0012 onder de 0.05-drempel)
```

Alle 18 anker-runs scoorden 12/12; alle secundaire criteria bleven gehaald. Merk op dat dit getal (χ²=12.6599, p=0.0488) een ander getal is dan het post-hoc-resultaat uit Fase 3 (χ²≈12.949, p≈0.0439) — twee verschillende metingen op verschillende seeds die toevallig tot een vergelijkbare conclusie komen. Ze zijn niet uitwisselbaar en moeten niet met elkaar verward worden: de eerste is prospectief bewijs, de tweede was een methodologisch onvoldoende post-hoc indicatie.

## Les

Eén claim, drie pogingen, twee keer de verkeerde afslag genomen vóór het klopte:

1. Een preregistratie die de resolutiegrens van de eigen meetmethode niet vooraf doorrekent, kan een echt signaal onterecht als negatief opleveren (Fase 1).
2. Een informele combinatie van p-waarden (product) oogt overtuigend maar is wiskundig ongeldig — gebruik altijd `fisher_combined_p()`, nooit het product (Fase 2).
3. Zelfs de juiste rekenmethode is geen bewijs als hij post-hoc op al-geziene data wordt toegepast — de volgorde preregistratie-vóór-data is net zo belangrid als de formule zelf (Fase 3).
4. Een gate-herontwerp is een menselijke beslissing, gevolgd door een prospectieve hertest op verse seeds — dát is wat een claim van "eerlijk negatief" naar "prospectief bevestigd" tilt (Fase 4).

Zie de vijf bouwstenen en de "Twee valkuilen"-tabel in `../SKILL.md` voor de ingedikte versie van deze les.
