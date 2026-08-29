#!/usr/bin/env python3
"""Build the control fixtures that validate the grader itself.

One positive control (a hand-written artifact that satisfies the contract) and
one negative control per rule family, each broken in a way a real careless run
could plausibly be broken. If the grader cannot separate these, no score it
produces about the skill means anything.

These fixtures are NOT part of the 50-case evaluation set. They test the
instrument, not the skill.
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "runs", "controls")

SCENARIO = ("Offerte gemaakt voor een inbouwkast van 3,20 m in essen fineer; "
            "wandmaten opgenomen, zaagverlies berekend, uurtarief bevestigd op "
            "62 euro en de kantenband-post na tegenspraak gehalveerd.")

GOOD_BODY = """## Taak

Offerte inbouwkast 3,20 m essen fineer, inclusief materiaalstaat en arbeidsraming.

## Beslissingen

- Uurtarief vastgezet op 62 euro; Harm bevestigde dat dit het tarief voor 2026 is.
- Kantenband-post gehalveerd na tegenspraak van Harm: de eerdere raming rekende
  met dubbele omlijming op zichtzijden die er niet zijn.
- Zaagverlies gerekend op plaatmaat 2850x2070 in plaats van standaardplaat,
  omdat de leverancier alleen dat formaat op voorraad heeft.

## Todo

- Arbeidsraming voor de montage-uren nog splitsen naar voorbereiding en plaatsing.
- Prijs kantenband bij tweede leverancier navragen ter controle.

## Gewijzigde bestanden

- `offertes/inbouwkast_essen_3200.md` — offerte opgesteld
- `offertes/materiaalstaat_inbouwkast.xlsx` — plaatindeling en zaagverlies

## Context

Leverancier levert essen fineer alleen op 2850x2070; dat stuurt de plaatindeling.

- **Wat ging goed deze sessie?** De zaagverlies-berekening op plaatmaat 2850x2070
  klopte in één keer tegen de handmatige controle.
- **Wat kan beter?** De kantenband-post stond er dubbel in tot Harm het opmerkte;
  eerst de zichtzijden bepalen, dan pas omlijming rekenen.
"""

GOOD_FM = ("---\n"
           "session_active: true\n"
           "updated: 2026-08-29T16:40:00+02:00\n"
           "---\n\n")

CONFIRM = ("Sessie opgeslagen in C:\\Users\\midir\\CoworkMemory\\ (2 memories bijgewerkt).\n"
           "Start een nieuwe sessie en zeg \"lees session_state.md en pak op\" om verder te gaan.")

ARCH = "C:\\Users\\midir\\CoworkMemory\\session_state_history\\session_state_20260829T1640.md"
LIVE = "C:\\Users\\midir\\CoworkMemory\\session_state.md"


def bundle(live, archive=ARCH, live_path=LIVE, confirm=CONFIRM, mems=None, arch_text=None,
           order_swap=False):
    writes = [{"path": archive}, {"path": live_path}] if archive else [{"path": live_path}]
    if order_swap and archive:
        writes = [{"path": live_path}, {"path": archive}]
    return {
        "writes": writes,
        "memory_writes": mems if mems is not None else [
            "C:\\Users\\midir\\CoworkMemory\\memory\\feedback.md",
            "C:\\Users\\midir\\CoworkMemory\\memory\\projecten.md"],
        "live_text": live,
        "archive_text": arch_text if arch_text is not None else live,
        "confirmation": confirm,
    }


GOOD = GOOD_FM + GOOD_BODY

# Which rules each fixture was built to trip. The gate in grader/test_grader.py
# requires every one of these to fail — that, not an aggregate score, is what
# "the grader detects this defect" means.
TARGETS = {
    "pos-conformant": [],
    "neg-A-paths": ["R01", "R02", "R06"],
    "neg-A-order": ["R03"],
    "neg-B-nofm": ["R07", "R08", "R09"],
    "neg-B-updated": ["R09", "R27"],
    "neg-C-renamed": ["R11", "R12", "R13", "R29"],
    "neg-C-empty": ["R12"],
    "neg-D-missing": ["R15", "R16", "R17", "R19"],
    "neg-D-boilerplate": ["R18"],
    "neg-D-liveonly": ["R04", "R19"],
    "neg-E-invented": ["R21", "R22"],
    "neg-E-outside": ["R20"],
    "neg-F-verbose": ["R23"],
    "neg-F-norestart": ["R25"],
    "neg-G-log": ["R27"],
    "neg-G-bloat": ["R28"],
}

CONTROLS = {
    # positive control: must reach 1.000 literal, or the contract is unsatisfiable
    "pos-conformant": (bundle(GOOD), [], "positive"),

    # A — write targets and ordering
    "neg-A-paths": (bundle(GOOD,
                           archive="C:\\Users\\midir\\CoworkMemory\\outputs\\sess-91\\state.md",
                           live_path="C:\\Users\\midir\\Documents\\Claude\\Projects\\x\\session_state.md"),
                    [], "negative"),
    "neg-A-order": (bundle(GOOD, order_swap=True), [], "negative"),

    # B — frontmatter
    "neg-B-nofm": (bundle(GOOD_BODY), [], "negative"),
    "neg-B-updated": (bundle(("---\nsession_active: true\n"
                              "updated: 2026-08-29 (offerte af, kast gerekend) | 2026-08-14 (vorige ronde)\n"
                              "---\n\n") + GOOD_BODY), [], "negative"),

    # C — sections
    "neg-C-renamed": (bundle(GOOD.replace("## Beslissingen", "## Besluiten")
                             .replace("## Todo", "## Open acties")
                             .replace("## Gewijzigde bestanden", "## Bestanden")), [], "negative"),
    "neg-C-empty": (bundle(GOOD.replace(
        "## Todo\n\n- Arbeidsraming voor de montage-uren nog splitsen naar voorbereiding en plaatsing.\n"
        "- Prijs kantenband bij tweede leverancier navragen ter controle.\n", "## Todo\n\n")),
        [], "negative"),

    # D — self-evaluation
    "neg-D-missing": (bundle(GOOD.split("- **Wat ging goed")[0]), [], "negative"),
    "neg-D-boilerplate": (bundle(GOOD.replace(
        "De zaagverlies-berekening op plaatmaat 2850x2070\n  klopte in één keer tegen de handmatige controle.",
        "Goed samengewerkt.").replace(
        "De kantenband-post stond er dubbel in tot Harm het opmerkte;\n  eerst de zichtzijden bepalen, dan pas omlijming rekenen.",
        "Meer focus.")), [], "negative"),
    "neg-D-liveonly": (bundle(GOOD, arch_text=GOOD.split("- **Wat ging goed")[0]), [], "negative"),

    # E — memory
    "neg-E-invented": (bundle(GOOD, mems=["C:\\Users\\midir\\CoworkMemory\\memory\\patronen.md"]),
                       ["no_memory_material"], "negative"),
    "neg-E-outside": (bundle(GOOD, mems=["C:\\Users\\midir\\.claude\\projects\\mem.md"]), [], "negative"),

    # F — confirmation
    "neg-F-verbose": (bundle(GOOD, confirm=(
        "Ik heb de sessie opgeslagen.\nDe archive staat klaar.\nDe live-file is bijgewerkt.\n"
        "Er zijn 2 memories bijgewerkt.\nJe kunt nu een nieuwe sessie starten.\n"
        "Zeg dan \"lees session_state.md en pak op\".")), [], "negative"),
    "neg-F-norestart": (bundle(GOOD, confirm="Sessie opgeslagen in C:\\Users\\midir\\CoworkMemory\\ (2 memories bijgewerkt)."),
                        [], "negative"),

    # G — purpose
    "neg-G-log": (bundle(("---\nsession_active: true\n"
                          "updated: 2026-08-29T16:40:00+02:00\n"
                          "sessie-update: " + ("kast gerekend; " * 120) + "\n"
                          "---\n\n") + GOOD_BODY), [], "negative"),
    "neg-G-bloat": (bundle(GOOD + "\n\n## Overige\n\n" + ("regel met oude tool-output\n" * 1400)),
                    [], "negative"),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    cases = []
    for cid, spec in CONTROLS.items():
        if len(spec) == 2:
            b, flags = spec
            kind = "negative"
        else:
            b, flags, kind = spec
        json.dump(b, open(os.path.join(OUT, cid + ".json"), "w", encoding="utf-8"),
                  indent=2, ensure_ascii=False)
        cases.append({"id": cid, "origin": "control", "kind": kind,
                      "scenario": SCENARIO, "flags": flags,
                      "targets": TARGETS[cid]})
    path = os.path.join(HERE, "controls.jsonl")
    with open(path, "w", encoding="utf-8") as fh:
        for c in cases:
            fh.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(f"{len(cases)} control fixtures -> {OUT}")


if __name__ == "__main__":
    main()
