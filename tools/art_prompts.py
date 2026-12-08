#!/usr/bin/env python3
"""Write docs/ART_PROMPTS.md: one image-generator prompt for every placeholder in docs/ASSETS.md.

    python3 tools/art_prompts.py            # write docs/ART_PROMPTS.md
    python3 tools/art_prompts.py --check    # exit 1 if it is out of date or a placeholder has no prompt

Every placeholder row of the register gets an entry: the file name to save it under in art_raw/, the
size to generate and the size the game uses, whether it shows a REAL PLACE or is FICTIONAL, and the
prompt. Real people are never generated: their entry asks for a licensed photograph instead
(CLAUDE.md §4). Advisor-size portraits ("<name> small") are cut from the large portrait, so they have
no entry of their own.

A file saved in art_raw/ under the name given here replaces the placeholder the next time
tools/gen_art.py runs (import_art.drop_in).
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
OUT = "docs/ART_PROMPTS.md"
REGISTER = "docs/ASSETS.md"
BATCH = 10

HEAD = "Image for a Hearts of Iron IV mod (a strategy game set in Bulgaria, 1954)."
STYLE = ("Style: like a 1950s press photograph or a dark oil painting; charcoal, sepia and bone tones with "
         "one accent of rust red; grainy and worn; serious, not heroic. No text, no letters, no logos, no "
         "watermark, no frame, nothing modern.")
NO_LIKENESS = "The person is invented and must not resemble any real person."

# What to ask the generator for, by register kind: (generate size, how the game file is cut from it).
GENERATE = {
    "Leader portrait": ("1024 × 1536 (portrait)", "the head and shoulders are kept; keep the face in the "
                        "upper middle"),
    "Leader portrait (shared)": ("1024 × 1536 (portrait)", "the head and shoulders are kept; keep the face "
                                 "in the upper middle"),
    "Event picture": ("1024 × 1024 (square)", "cut to a slightly wide frame; keep the subject in the middle"),
    "Superevent image": ("1536 × 1024 (landscape)", "the top and bottom are cut off; keep everything "
                         "important in the middle band"),
    "Ideology icon": ("1024 × 1024 (square)", "the black background becomes transparent; one bold shape "
                      "that reads at the size of a fingernail"),
    "Launcher thumbnail": ("1024 × 1024 (square)", "shrunk to the launcher tile"),
}

# Asset name -> (label, subject). Label: REAL PLACE, FICTIONAL or REAL PERSON.
PROMPTS = {
    # Event pictures
    "BUR_evt_vrana_night": ("REAL PLACE", "Vrana Palace on the eastern edge of Sofia on a winter night in 1954: "
                            "a two-storey royal residence among bare trees, snow on the ground, one lit window "
                            "upstairs, a grey 1950s saloon car at the iron gate."),
    "BUR_evt_chancery_papers": ("FICTIONAL", "A desk in a palace chancery at night: a green-shaded lamp, stacks "
                                "of typed papers, carbon copies, a fountain pen, and a long envelope sealed "
                                "with red wax."),
    "BUR_evt_raised_voices": ("FICTIONAL", "A dark palace corridor; at its end a half-open door with warm light "
                              "and two men's silhouettes facing each other inside; a servant in a white jacket "
                              "waits in the shadow outside."),
    "BUR_evt_audience_hall": ("FICTIONAL", "A small royal audience room of the 1930s: panelled walls, a carpet "
                              "leading to an empty armchair, tall curtained windows with winter light, a "
                              "visitor's hat and gloves left on a side table."),
    "BUR_evt_soviet_colonel": ("FICTIONAL", "A Soviet colonel in a greatcoat and peaked cap standing beside a "
                               "black 1950s Soviet saloon car in a snowy Sofia street, his face in shadow."),
    "BUR_evt_general_staff": ("FICTIONAL", "Officers of a small Balkan army, 1950s uniforms, leaning over a "
                              "relief map of mountains on a long table under hanging lamps; cigarette smoke."),
    "BUR_evt_liturgy": ("FICTIONAL", "An Orthodox palace chapel at Christmas: candles, gilded icons, a priest in "
                        "vestments seen from behind, a few people in winter coats standing, no faces visible."),
    "BUR_evt_doctor_visit": ("FICTIONAL", "A palace corridor in the evening; a doctor in an overcoat carrying a "
                             "leather medical bag walks away from the viewer; a wall clock shows twenty to "
                             "seven."),
    "BUR_evt_assembly_hall": ("REAL PLACE", "The chamber of the National Assembly building in Sofia in the 1950s: "
                              "curved rows of wooden benches full of deputies in dark suits, the rostrum and "
                              "the chairman's seat under a high ceiling."),
    "BUR_evt_funeral": ("REAL PLACE", "A royal funeral procession in Sofia in deep snow, January 1954: a gun "
                        "carriage with a flag-draped coffin, soldiers in greatcoats, crowds in black, the "
                        "domes of the Alexander Nevsky Cathedral behind."),
    "BUR_evt_mountain_pass": ("REAL PLACE", "The Shipka Pass in the Balkan Mountains in winter: a winding road "
                              "over a snowy ridge, the stone memorial tower on the summit, a column of soldiers "
                              "in 1940s greatcoats climbing."),
    "BUR_evt_press": ("FICTIONAL", "A 1950s newspaper office at night: a rotary press, freshly printed sheets "
                      "hanging to dry, an editor's desk with a typewriter; headlines too blurred to read."),
    "BUR_evt_prison_gate": ("FICTIONAL", "The gate of a provincial Balkan prison in winter: high stone walls, a "
                            "wooden watchtower, a closed iron gate, a woman waiting outside with a parcel."),
    "BUR_evt_mine_strike": ("REAL PLACE", "The Pernik coal mines west of Sofia, early 1950s: a steel pit "
                            "headframe, slag heaps, a crowd of miners in caps holding a plain cloth banner."),
    "BUR_evt_gate_log": ("FICTIONAL", "A palace guard booth at night: a paraffin lamp, an open logbook with "
                         "handwritten columns, one line underlined in red pencil, snow outside the window."),
    "BUR_evt_spring": ("REAL PLACE", "Vitosha mountain above Sofia in April: the last snow on the summit, "
                       "green meadows and pine woods below, the city's roofs in the distance."),
    "BUR_evt_mine_tunnel": ("FICTIONAL", "An old mine gallery: timber props, narrow rails, water on the floor, "
                            "a single lantern hanging from a beam, darkness beyond."),
    "BUR_evt_inspectors": ("FICTIONAL", "Three inspectors on a mountain road beside a jeep with a small white "
                           "pennant: a Soviet officer in a peaked cap, a British officer, an American civilian in "
                           "a fedora; none of them looks at the others."),
    "BUR_evt_arms_test": ("FICTIONAL", "A weapons test range in a Bulgarian valley, 1950s: two soldiers firing a "
                          "recoilless rifle on a tripod, a cloud of back-blast smoke, engineers with notebooks "
                          "behind a sandbag wall."),
    # Superevents: from tools/gen_superevents.py (added below the dict)
    # Ideology icons
    "BUR_royalist icon": ("FICTIONAL", "Emblem: a simple royal crown, gold on black."),
    "BUR_constitutionalist icon": ("FICTIONAL", "Emblem: balanced scales over an open book, gold on black."),
    "BUR_liberal icon": ("FICTIONAL", "Emblem: a burning torch, gold flame, on black."),
    "BUR_socdem icon": ("FICTIONAL", "Emblem: a single red rose, on black."),
    "BUR_agrarian icon": ("FICTIONAL", "Emblem: a sheaf of wheat, orange and gold, on black."),
    "BUR_marxist icon": ("FICTIONAL", "Emblem: a plain five-pointed red star, on black."),
    "BUR_natcom icon": ("FICTIONAL", "Emblem: a five-pointed red star inside a wreath of oak leaves, on black."),
    "BUR_libsoc icon": ("FICTIONAL", "Emblem: a broken chain, black and red, on black."),
    "BUR_chrdem icon": ("FICTIONAL", "Emblem: a plain Orthodox cross, blue and white, on black."),
    "BUR_junta icon": ("FICTIONAL", "Emblem: a plain steel army helmet, olive green, on black."),
    "BUR_natcon icon": ("FICTIONAL", "Emblem: a heater shield, dark blue with a gold rim, on black."),
    "BUR_fascist icon": ("FICTIONAL", "Emblem: a plain dagger pointing down, grey steel, on black. Not the symbol "
                         "of any real movement."),
    "BUR_technocrat icon": ("FICTIONAL", "Emblem: a cog wheel, steel blue, on black."),
    "BUR_federalist icon": ("FICTIONAL", "Emblem: three interlocking rings, green and gold, on black."),
    # Thumbnail
    "Mod thumbnail": ("FICTIONAL", "A single iron rose with sharp thorns, dark metal with a rust-red bloom, "
                      "lying on an old map of the Balkan mountains."),
    # Shared stand-ins for characters outside Bulgaria
    "BUR_world_civilian_1": ("FICTIONAL", "Head-and-shoulders portrait of a statesman of about 50 in a dark 1950s "
                             "suit and tie, dark hair swept back."),
    "BUR_world_civilian_2": ("FICTIONAL", "Head-and-shoulders portrait of a grey-haired official of about 65 with "
                             "a receding hairline and round glasses, dark suit."),
    "BUR_world_civilian_3": ("FICTIONAL", "Head-and-shoulders portrait of a bald, grey statesman of about 70 in a "
                             "three-piece suit."),
    "BUR_world_civilian_4": ("FICTIONAL", "Head-and-shoulders portrait of a minister of about 55 with short dark "
                             "hair and a moustache, dark suit."),
    "BUR_world_civilian_5": ("FICTIONAL", "Head-and-shoulders portrait of an economist of about 45 with short hair "
                             "and horn-rimmed glasses, tweed jacket."),
    "BUR_world_civilian_6": ("FICTIONAL", "Head-and-shoulders portrait of a party official of about 60 with a "
                             "receding hairline and a moustache, plain dark suit."),
    "BUR_world_military_1": ("FICTIONAL", "Head-and-shoulders portrait of an army officer of about 45 in a 1950s "
                             "service uniform and peaked cap, no national insignia."),
    "BUR_world_military_2": ("FICTIONAL", "Head-and-shoulders portrait of a grey-haired general of about 60 in a "
                             "1950s uniform with ribbons, bareheaded, no national insignia."),
    "BUR_world_military_3": ("FICTIONAL", "Head-and-shoulders portrait of an officer of about 50 with a moustache "
                             "in a 1950s uniform, no national insignia."),
    "BUR_world_military_4": ("FICTIONAL", "Head-and-shoulders portrait of a grey-haired admiral of about 60 in a "
                             "dark naval uniform and peaked cap, no national insignia."),
    # Bulgaria: fictional cast (characters.md)
    "BUR_BUL_mihail_gendov": ("FICTIONAL", "Head-and-shoulders portrait of a Bulgarian law professor of 57: "
                              "receding grey hair, glasses, a dark academic suit, a precise and unsmiling face."),
    "BUR_BUL_emil_grancharov": ("FICTIONAL", "Head-and-shoulders portrait of a Bulgarian liberal party leader of "
                                "52: dark hair swept back, a well-cut suit, a politician's half smile."),
    "BUR_BUL_pancho_grozdanov": ("FICTIONAL", "Head-and-shoulders portrait of a Bulgarian labour leader of 44: "
                                 "short hair, an open-necked shirt under a worn jacket, a tired face."),
    "BUR_BUL_stanka_doseva": ("FICTIONAL", "Head-and-shoulders portrait of a Bulgarian tobacco workers' organiser, "
                              "a woman of 38: hair in a bun, a plain dark dress and cardigan, a direct gaze."),
    "BUR_BUL_teodor_zahariev": ("FICTIONAL", "Head-and-shoulders portrait of a Bulgarian Christian Democrat of 50: "
                                "short hair, a trimmed beard, a dark suit, calm."),
    "BUR_BUL_hristo_vazharov": ("FICTIONAL", "Head-and-shoulders portrait of a Bulgarian nationalist lawyer of 52: "
                                "short hair, a moustache, a dark suit with a lapel pin, a speaker's confidence."),
    "BUR_BUL_ognyan_vulchev": ("FICTIONAL", "Head-and-shoulders portrait of the commander of a nationalist militia, "
                               "a man of 40: short hair, a plain paramilitary tunic without insignia, a hard face. "
                               "Not heroic."),
    "BUR_BUL_kalin_nedev": ("FICTIONAL", "Head-and-shoulders portrait of a Bulgarian mining geologist of 46: "
                            "hair swept back, wire glasses, a tweed jacket, a careful, worried expression."),
    "BUR_BUL_kosta_pandev": ("FICTIONAL", "Head-and-shoulders portrait of a Macedonian-born Balkan federalist of 48: "
                             "short hair, a moustache and short beard, a modest suit, a gentle face."),
    "BUR_BUL_boyan_danailov": ("FICTIONAL", "Head-and-shoulders portrait of a Bulgarian general of 56, Chief of "
                               "the General Staff: short grey hair, a grey moustache, a 1950s Bulgarian army "
                               "uniform with ribbons."),
    "BUR_BUL_asparuh_teofilov": ("FICTIONAL", "Head-and-shoulders portrait of a Bulgarian weapons engineer of 49: "
                                 "receding hair, glasses, an old pre-war suit, ink on his fingers."),
    "BUR_BUL_rusi_chakalov": ("FICTIONAL", "Head-and-shoulders portrait of a Bulgarian lieutenant general of 54, "
                              "inspector of mountain troops: grey hair, a peaked cap with a mountain badge, a "
                              "weathered face."),
    "BUR_BUL_nikifor_dryanovski": ("FICTIONAL", "Head-and-shoulders portrait of a Bulgarian major general of 51, "
                                   "commander of an armoured brigade: short hair, a moustache, a tank officer's "
                                   "uniform."),
    "BUR_BUL_lyubomir_pandurski": ("FICTIONAL", "Head-and-shoulders portrait of a Bulgarian air force colonel of "
                                   "45: hair swept back, a flying officer's uniform with pilot's wings."),
    "BUR_BUL_yordan_mavrov": ("FICTIONAL", "Head-and-shoulders portrait of a Bulgarian naval captain of 47: a "
                              "short beard, a naval officer's cap and dark uniform."),
    # Bulgaria: real people. Never generated (CLAUDE.md §4).
    "BUR_BUL_boris_iii": ("REAL PERSON", "Tsar Boris III of Bulgaria (1894–1943 in our history)."),
    "BUR_BUL_prince_kiril": ("REAL PERSON", "Prince Kiril of Bulgaria, Prince of Preslav (1895–1945 in our "
                             "history)."),
    "BUR_BUL_kosta_lulchev": ("REAL PERSON", "Kosta Lulchev, Bulgarian social democrat (1882–1965)."),
    "BUR_BUL_nikola_petkov": ("REAL PERSON", "Nikola Petkov, Bulgarian agrarian leader (1893–1947 in our "
                              "history)."),
    "BUR_BUL_traicho_kostov": ("REAL PERSON", "Traicho Kostov, Bulgarian communist (1897–1949 in our history)."),
    "BUR_BUL_dimitar_gichev": ("REAL PERSON", "Dimitar Gichev, Bulgarian agrarian leader (1893–1964)."),
}

sys.path.insert(0, str(TOOLS))
import gen_superevents  # noqa: E402
import import_art  # noqa: E402

for _s in gen_superevents.SUPEREVENTS:
    PROMPTS.setdefault(f"BUR_super_{_s.key}", _s.art)


@dataclass(frozen=True)
class Row:
    name: str
    kind: str
    size: str
    path: str


def placeholders(root: Path = ROOT) -> list[Row]:
    """Placeholder rows of the register, without the advisor-size copies cut from a large portrait."""
    rows = []
    for line in (root / REGISTER).read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 7 or cells[4] != "placeholder":
            continue
        if cells[0].endswith(" small"):
            continue
        rows.append(Row(cells[0], cells[1], cells[2], cells[3].strip("`")))
    return rows


def register_rows(root: Path = ROOT) -> list[Row]:
    """Every row of the register, whatever its status."""
    rows = []
    for line in (root / REGISTER).read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 7 and cells[4] in ("needed", "placeholder", "final"):
            rows.append(Row(cells[0], cells[1], cells[2], cells[3].strip("`")))
    return rows


def file_name(row: Row) -> str:
    """The name to save the generated image under in art_raw/. Must match import_art.drop_stem (tested)."""
    return re.sub(r"[^A-Za-z0-9_]+", "_", row.name).strip("_") + ".png"


def entry(row: Row) -> list[str]:
    label, subject = PROMPTS[row.name]
    gen, cut = GENERATE.get(row.kind, ("1024 × 1024 (square)", "resized to fit"))
    lines = [f"### {row.name}", "",
             f"- **{label}** · {row.kind} · in game {row.size} · `{row.path}`",
             f"- **Save as:** `art_raw/{file_name(row)}`"]
    if label == "REAL PERSON":
        lines += ["- **Do not generate.** Find a photograph of " + subject[0].lower() + subject[1:] +
                  " that is in the public domain or under a free licence (Wikimedia Commons lists the "
                  "licence on each file's page). Save it under the name above and add its source and licence "
                  "to `art_raw/README.md`.", ""]
        return lines
    lines.append(f"- **Generate at:** {gen}; {cut}.")
    prompt = f"{HEAD} {label.capitalize() if label == 'FICTIONAL' else 'Real place'}: {subject} {STYLE}"
    if "portrait" in row.kind.lower() and label == "FICTIONAL":
        prompt += f" {NO_LIKENESS}"
    if row.kind == "Ideology icon":
        prompt = (f"{HEAD} Fictional political emblem. {subject} A flat, bold symbol centred on a plain pure "
                  "black background, no text, no border, readable when very small.")
    lines += ["", "```text", prompt, "```", ""]
    return lines


def sheet_entry(stem: str, rows: list[Row]) -> list[str]:
    """One prompt for a 3 × 3 sheet of icons (import_art.DROP_SHEETS); `rows` are its placeholders."""
    names = import_art.DROP_SHEETS[stem]
    by_name = {r.name: r for r in rows}
    first = rows[0]
    lines = [f"### Sheet: {stem}", "",
             f"- **FICTIONAL** · 3 × 3 sheet of {first.kind.lower()}s · in game {first.size} each",
             f"- **Save as:** `art_raw/{stem}.png`",
             "- **Generate at:** 1024 × 1024 (square); cut into nine cells, the black background removed from "
             "each (dark detail inside an icon is kept) and each fitted to the game's size.",
             "- **Cells**, left to right, top to bottom:"]
    for i in range(9):
        if i < len(names):
            name = names[i]
            label, subject = PROMPTS[name]
            done = "" if name in by_name else " (already final; draw it anyway to keep the grid)"
            row = by_name.get(name)
            where = f"in game {row.size}, `{row.path}`" if row else "already final"
            lines.append(f"  {i + 1}. **{name}** · **{label}** · {where}{done}: {subject}")
        else:
            lines.append(f"  {i + 1}. empty: leave this cell plain black")
    cells = "; ".join(f"{i + 1}. {PROMPTS[n][1].removeprefix('Emblem: ').rstrip('.')}"
                      for i, n in enumerate(names))
    empty = (f" Cells {len(names) + 1} to 9 are left empty, plain black." if len(names) < 9 else "")
    prompt = (f"{HEAD} Fictional political emblems: a 3 × 3 grid of nine separate icons on one plain pure black "
              f"background, read left to right, top to bottom: {cells}.{empty} Each icon is a flat, bold symbol "
              "centred in its cell, with wide black space between the cells; no grid lines, no borders, no text, "
              "readable when very small.")
    return lines + ["", "```text", prompt, "```", ""]


def build(root: Path = ROOT) -> str:
    rows = placeholders(root)
    counts = {}
    for r in rows:
        counts[PROMPTS.get(r.name, ("?",))[0]] = counts.get(PROMPTS.get(r.name, ("?",))[0], 0) + 1
    out = ["# Art prompts", "",
           "Generated by `tools/art_prompts.py` from the placeholders in `docs/ASSETS.md`. Do not edit by hand.", "",
           "## How to use this", "",
           "1. Paste a prompt into ChatGPT (or any image generator) and choose the size it names.",
           "2. Save the image under the **Save as** name. PNG, JPG and WEBP all work.",
           "3. Upload it to the `art_raw` folder of the repository on GitHub (open the folder, **Add file** → "
           "**Upload files**, commit to `main`). The next build replaces the placeholder with it, cut to the "
           "game's size; the advisor-size portrait is cut from the large one.", "",
           "Labels: **REAL PLACE** shows a place that exists; **FICTIONAL** is invented; **REAL PERSON** is never "
           "generated (the mod's rule on real people): use a licensed photograph instead.", "",
           f"{len(rows)} images: " + ", ".join(f"{n} {k}" for k, n in sorted(counts.items())) + ". "
           f"They are grouped in batches of {BATCH}.", ""]
    singles = [r for r in rows if import_art.sheet_of(r.name) is None]
    for i in range(0, len(singles), BATCH):
        out += [f"## Batch {i // BATCH + 1}", ""]
        for row in singles[i:i + BATCH]:
            out += entry(row)
    sheets = {}
    for r in rows:
        found = import_art.sheet_of(r.name)
        if found:
            sheets.setdefault(found[0], []).append(r)
    if sheets:
        out += ["## Icon sheets (one prompt, nine icons)", "",
                "Each prompt makes a 3 × 3 sheet of icons. A single picture saved under one icon's own name "
                f"(for example `art_raw/{import_art.drop_stem(next(iter(sheets.values()))[0].name)}.png`) still "
                "replaces that icon alone, and wins over the sheet.", ""]
        for stem in import_art.DROP_SHEETS:
            if stem in sheets:
                out += sheet_entry(stem, sheets[stem])
    return "\n".join(out).rstrip("\n") + "\n"


def missing(root: Path = ROOT) -> list[str]:
    return [r.name for r in placeholders(root) if r.name not in PROMPTS]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="only report whether docs/ART_PROMPTS.md is up to date")
    args = ap.parse_args(argv)
    gaps = missing()
    if gaps:
        print("art_prompts: no prompt for " + ", ".join(gaps))
        return 1
    text = build()
    path = ROOT / OUT
    if args.check:
        current = path.read_text(encoding="utf-8") if path.is_file() else ""
        if current != text:
            print(f"out of date: {OUT}")
            return 1
        return 0
    path.write_text(text, encoding="utf-8")
    print(f"art_prompts: {len(placeholders())} entries in {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
