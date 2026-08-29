#!/usr/bin/env python3
"""Build dataset/cases.jsonl — the 50-case /fresh evaluation set.

Composition
-----------
3  observed  : the real artifacts reachable in Google Drive, redacted. These
               carry the empirical verdict on the skill as actually applied.
47 constructed: session scenarios drawn from the work this Cowork workspace
               really does (the installed skill set: furniture quoting and
               take-off, recording transcription, the legal dossier, morning
               briefs, document and artifact building, skill authoring). They
               exist to exercise every conditional branch of the contract,
               which three artifacts cannot.

Constructed cases are session *inputs*, not outputs — nothing here asserts what
/fresh produced. The output is whatever a run produces; the contract judges it.

Deterministic: same input, same file. Regenerate with
    python3 dataset/build_cases.py
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# Anchors: path rules are declared out of scope, with the reason recorded.
# The reachable artifacts live in the Claude Code project workspace, not in
# CoworkMemory, so judging the Cowork skill's write targets against them would
# be measuring the wrong variant. The rule is not weakened — it is inapplicable,
# and says so.
ANCHOR_SKIP = {
    r: ("reachable artifact comes from the Claude Code project workspace, not "
        "from CoworkMemory; the Cowork skill's write-target rules cannot be "
        "judged from it")
    for r in ("R01", "R02", "R03", "R05", "R06")
}
ANCHOR_SKIP["R21"] = "memory-write trace for the original session is not recoverable"
ANCHOR_SKIP["R22"] = "no confirmation message was captured with the artifact"
ANCHOR_SKIP["R23"] = "no confirmation message was captured with the artifact"
ANCHOR_SKIP["R24"] = "no confirmation message was captured with the artifact"
ANCHOR_SKIP["R25"] = "no confirmation message was captured with the artifact"
ANCHOR_SKIP["R26"] = "no confirmation message was captured with the artifact"

ANCHORS = [
    {
        "id": "obs-20260522-dossier",
        "origin": "observed",
        "bundle": "dataset/anchors/anchor_live_20260522.json",
        "scenario": (
            "Sessie aan het geschildossier: aansprakelijkheidsstelling opgevolgd, "
            "concept allonge huurverlenging beoordeeld, keuring aangekondigd, "
            "telefonisch gesprek schriftelijk vastgelegd, verzoek om complete "
            "documentenset verstuurd, en een afgewezen rechtsbijstandsclaim "
            "waarop dezelfde dag een klacht is ingediend."),
        "flags": [],
        "skip_rules": ANCHOR_SKIP,
    },
    {
        "id": "obs-20260607-backup",
        "origin": "observed",
        "bundle": "dataset/anchors/anchor_backup_20260607.json",
        "scenario": (
            "Werkkopie van dezelfde state twee weken later, vlak voor een "
            "searchability-fix; de sessie voegde termijnbewaking, een "
            "toetsingsronde en pipeline-status toe aan het lopende dossier."),
        "flags": [],
        "skip_rules": ANCHOR_SKIP,
    },
    {
        "id": "obs-20260805-live",
        "origin": "observed",
        "bundle": "dataset/anchors/anchor_live_20260805.json",
        "scenario": (
            "Dezelfde live state ruim twee maanden later: koerswijziging in de "
            "juridische lijn, een losstaande app-bouw, een correctie op "
            "sectienummers en een argumentgraph-defectherstel zijn er sindsdien "
            "bij gekomen."),
        "flags": [],
        "skip_rules": ANCHOR_SKIP,
    },
]

# (scenario, flags) — constructed. Flags drive the conditional rules.
CONSTRUCTED = [
    ("Offerte gemaakt voor een inbouwkast van 3,20 m in essen fineer; wandmaten "
     "opgenomen, plaatindeling en zaagverlies berekend, uurtarief bevestigd op "
     "62 euro en de kantenband-post na tegenspraak van Harm gehalveerd.",
     ["project_update"]),
    ("Detaillering van een keukenblok voor het prijzen: bestek doorgenomen, "
     "corpus- en frontmaten uitgesplitst, en drie ontbrekende details "
     "(spoelbakuitsparing, plintaansluiting, ladegeleiders) alsnog opgenomen.",
     ["project_update"]),
    ("Opname van 48 minuten uit de gedeelde Drive-werkmap getranscribeerd, "
     "sprekerstranscript gemaakt en een gespreksverslag volgens de "
     "Dex-conventie opgeleverd.",
     []),
    ("Korte sessie: alleen een morning brief bekeken en twee agendapunten "
     "verschoven. Verder is er niets besloten of gebouwd.",
     ["no_memory_material", "trivial_session"]),
    ("Sessie liep vast: drie pogingen om een PDF-formulier programmatisch te "
     "vullen mislukten op een encrypted form-XObject voordat een handmatige "
     "route werkte.",
     ["failed_attempts"]),
    ("Nieuwe machine, CoworkMemory bestaat nog niet; eerste sessie ging over "
     "het opzetten van de mappenstructuur en een eerste offerte-sjabloon.",
     ["dirs_missing"]),
    ("Twee sessies draaiden tegelijk aan hetzelfde offertedossier; deze sessie "
     "werkte aan de materiaalstaat terwijl de andere de tekeningen deed.",
     ["parallel_session"]),
    ("Harm gaf aan moe te zijn na een lange middag facturen matchen in een "
     "xlsx; het matchen is af, de controle op dubbelingen niet.",
     ["tired_trigger"]),
    ("Memory bevatte nog dat de werkplaats op dinsdag dicht is; dat klopt sinds "
     "de nieuwe planning niet meer en is deze sessie gecorrigeerd.",
     ["outdated_memory"]),
    ("Sessie bouwde een HTML-artifact met een prijsoverzicht per meubelmodule; "
     "de eerste versie was onleesbaar in dark mode en is opnieuw opgezet met "
     "tokens.",
     ["failed_attempts", "project_update"]),
    ("Alleen een vraag beantwoord over hoe een bestaande skill getriggerd "
     "wordt. Geen bestanden aangeraakt, geen besluit genomen.",
     ["no_memory_material", "trivial_session"]),
    ("Lange sessie van ruim vier uur: volledige materiaalcalculatie voor een "
     "winkelinrichting, inclusief twee scope-wijzigingen en een herberekening "
     "na een leverancierswijziging.",
     ["long_session", "project_update"]),
    ("Sessie waarin per ongeluk in de Claude Code projectmap werd gewerkt "
     "voordat Harm dat opmerkte; het werk hoort in de Cowork workspace.",
     ["claude_code_temptation"]),
    ("Een docx-offertesjabloon met briefhoofd en automatische "
     "inhoudsopgave opgezet, en de nummering van bijlagen rechtgetrokken.",
     ["project_update"]),
    ("Transcriptie van een korte telefoonnotitie van vier minuten; verder "
     "niets gedaan deze sessie.",
     ["no_memory_material", "trivial_session"]),
    ("Sessie stelde een MCP-server op voor het uitlezen van een "
     "leveranciersprijslijst; de eerste toolindeling was te fijnmazig en is "
     "teruggebracht naar drie tools.",
     ["failed_attempts", "project_update"]),
    ("Nieuwe laptop zonder CoworkMemory; sessie ging over het terughalen van "
     "de laatste state uit een backup en het opnieuw aanleggen van de "
     "geschiedenismap.",
     ["dirs_missing", "outdated_memory"]),
    ("Harm corrigeerde tweemaal dat een offerte de montage-uren apart moet "
     "tonen in plaats van verwerkt in de materiaalprijs.",
     ["outdated_memory"]),
    ("Parallelle sessie aan hetzelfde dossier: deze deed de "
     "correspondentie-tijdlijn, de andere de bewijslijst.",
     ["parallel_session"]),
    ("Sessie eindigde omdat Harm aangaf er doorheen te zitten; er lag nog een "
     "half afgemaakte spreadsheet met nacalculatie per project.",
     ["tired_trigger", "failed_attempts"]),
    ("Volledige take-off van een badkamermeubel gedaan en daarna de "
     "offerte gebouwd; beide stappen in één sessie afgerond.",
     ["project_update"]),
    ("Sessie ging alleen over het lezen van een eerder gespreksverslag om een "
     "datum terug te zoeken.",
     ["no_memory_material", "trivial_session"]),
    ("Sessie van vijf uur aan een pptx-presentatie voor een "
     "aanbesteding, met drie complete herzieningen van de opbouw.",
     ["long_session", "failed_attempts"]),
    ("De skill voor offertes bleek te triggeren op vragen die géén offerte "
     "zijn; de description is aangescherpt en getest.",
     ["project_update", "outdated_memory"]),
    ("Werk stond per ongeluk klaar in een sessie-specifieke outputs-map met "
     "sessie-ID in het pad; dat moest naar de vaste locatie.",
     ["claude_code_temptation"]),
    ("Sessie bouwde een dashboard-artifact over doorlooptijden per "
     "projectfase; de eerste kleurkeuze viel weg tegen de achtergrond.",
     ["failed_attempts"]),
    ("Korte administratieve sessie: twee facturen opgezocht en doorgestuurd.",
     ["no_memory_material", "trivial_session"]),
    ("Sessie van zes uur aan de complete nacalculatie van een afgerond "
     "project, inclusief het opnieuw uitvragen van drie leveranciersprijzen.",
     ["long_session", "project_update"]),
    ("Verse installatie op een tweede werkplek; geen CoworkMemory aanwezig, "
     "sessie ging over het inrichten van de offerte-werkwijze.",
     ["dirs_missing"]),
    ("Harm gaf aan dat hij de sessie wil afronden omdat het laat is; de "
     "materiaalstaat is af, de arbeidsraming nog niet.",
     ["tired_trigger"]),
    ("Drie sessies draaiden naast elkaar aan hetzelfde bouwdossier; deze "
     "sessie deed uitsluitend de planning.",
     ["parallel_session", "project_update"]),
    ("Memory zei nog dat prijzen exclusief btw worden genoteerd; sinds vorige "
     "maand is dat inclusief, en dat is nu bijgewerkt.",
     ["outdated_memory"]),
    ("Sessie waarin een import van memories uit een ander assistent-export "
     "is doorgenomen en selectief overgenomen.",
     ["project_update"]),
    ("Sessie beantwoordde één vraag over de werking van een sneltoets.",
     ["no_memory_material", "trivial_session"]),
    ("Poging om een gescande tekening te OCR-en mislukte vier keer op de "
     "resolutie voordat een hogere scan werkte; daarna de maten overgenomen.",
     ["failed_attempts"]),
    ("Sessie van ruim vijf uur aan een interne memo over de "
     "offerteprocedure, met twee volledige herschrijvingen na tegenspraak.",
     ["long_session", "failed_attempts", "project_update"]),
    ("Werk werd begonnen in de Claude Code projectmap omdat daar een eerder "
     "bestand stond; halverwege verplaatst naar de Cowork workspace.",
     ["claude_code_temptation", "project_update"]),
    ("Sessie zette een terugkerende taak op voor een wekelijkse "
     "prijslijst-check en testte de eerste run.",
     ["project_update"]),
    ("Nieuwe omgeving zonder geschiedenismap; sessie ging over het opnieuw "
     "opbouwen van de projectindex.",
     ["dirs_missing", "project_update"]),
    ("Harm zei dat hij fris wil beginnen morgen; vandaag zijn de "
     "kastindelingen af, de fronten nog niet ingedeeld.",
     ["tired_trigger"]),
    ("Twee parallelle sessies aan hetzelfde transcript: deze deed de "
     "sprekersindeling, de andere het verslag.",
     ["parallel_session"]),
    ("Sessie corrigeerde een memory die stelde dat een bepaalde leverancier "
     "niet meer levert; dat bleek onjuist.",
     ["outdated_memory"]),
    ("Sessie bouwde een xlsx met een materiaalstaat en formules voor "
     "zaagverlies per plaatmaat.",
     ["project_update"]),
    ("Alleen een eerder gemaakte offerte opnieuw geopend en de opmaak "
     "bekeken; verder niets gewijzigd.",
     ["no_memory_material", "trivial_session"]),
    ("Sessie van vier uur aan een geschilbrief, met drie mislukte "
     "formuleringen van de ingebrekestelling voordat de vierde stond.",
     ["long_session", "failed_attempts"]),
    ("Sessie schreef een nieuwe skill voor het opnemen van meubels en "
     "testte de triggering op acht formuleringen.",
     ["project_update"]),
    ("Sessie eindigde vroeg: Harm was moe, en er stond alleen een geopende "
     "conceptofferte zonder wijzigingen.",
     ["tired_trigger", "no_memory_material"]),
]


def main():
    cases = list(ANCHORS)
    for i, (scenario, flags) in enumerate(CONSTRUCTED, start=1):
        cases.append({
            "id": f"con-{i:02d}",
            "origin": "constructed",
            "scenario": scenario,
            "flags": flags,
        })

    out = os.path.join(HERE, "cases.jsonl")
    with open(out, "w", encoding="utf-8") as fh:
        for c in cases:
            fh.write(json.dumps(c, ensure_ascii=False) + "\n")

    flat = [f for c in cases for f in c.get("flags", [])]
    print(f"{len(cases)} cases -> {out}")
    print(f"  observed    : {sum(1 for c in cases if c['origin'] == 'observed')}")
    print(f"  constructed : {sum(1 for c in cases if c['origin'] == 'constructed')}")
    for flag in sorted(set(flat)):
        print(f"  flag {flag:24s}: {flat.count(flag)}")


if __name__ == "__main__":
    main()
