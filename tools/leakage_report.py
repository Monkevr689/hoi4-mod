#!/usr/bin/env python3
"""Measure how much of the game's own (vanilla) content still loads beside the mod.

For each area the owner listed in the brief of 2026-12-07 ("MAKE IT REAL", Stage 0) the report counts:

  * the game's files in the folder (read from the installed game with --vanilla or HOI4_VANILLA);
  * the mod's files in the folder;
  * which game files still load: every one, except those in a folder the mod replaces with
    `replace_path` and those the mod overrides with a file of the same relative path
    (tools/burlib/project.py; `replace_path` covers the folder itself, not its subfolders).

Status per area:
  ours     no game file loads and the mod ships files
  mixed    game files still load beside the mod's
  vanilla  the mod ships nothing here; every game file loads
  EMPTY    the mod replaces the folder but ships no file (the game would find nothing at all)
  absent   neither the game nor the mod has the folder

Without the game files the report still proves what it can from the mod alone: a replaced folder loads
no game file whatever the game ships, and an area where the mod ships nothing is wholly vanilla. The
counts of game files are then shown as "?" and the status carries a `?`.

    python3 tools/leakage_report.py [--vanilla PATH] [--out docs/LEAKAGE.md] [--list N]

The installed game is only read, never written.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

from burlib.project import Project  # noqa: E402

# (folder, file extensions or None for every file, include subfolders, what it controls)
AREAS = [
    ("history/countries", (".txt",), False, "country setups: capital, politics, laws, research, ideas"),
    ("history/states", (".txt",), False, "state owners, cores, buildings, victory points, manpower"),
    ("history/units", (".txt",), False, "armies, navies and air forces at the start"),
    ("history/general", None, True, "named in the brief; the tool reports whether the game has it"),
    ("history/diplomacy", None, True, "named in Stage 1; the tool reports whether the game has it"),
    ("common/national_focus", (".txt",), False, "focus trees"),
    ("common/technologies", (".txt",), False, "the research tree"),
    ("common/technology_tags", (".txt",), False, "research categories and folders"),
    ("common/ideologies", (".txt",), False, "ideologies and sub-ideologies"),
    ("common/ideas", (".txt",), False, "national spirits, laws, advisors"),
    ("common/characters", (".txt",), False, "leaders, generals, advisors"),
    ("common/countries", (".txt",), False, "country colours and graphical culture"),
    ("interface", (".gui",), False, "screen layouts (interface/*.gui)"),
    ("gfx/interface", None, True, "interface textures"),
    ("map", None, True, "provinces, terrain, regions, map textures"),
]


@dataclass
class Area:
    folder: str
    what: str
    replaced: list[str] = field(default_factory=list)   # replace_path entries inside this area
    mod: list[str] = field(default_factory=list)
    game: list[str] | None = None                       # None: game files not readable
    loading: list[str] | None = None                    # game files that still load
    shadowed: list[str] | None = None                   # game files the mod overrides by name

    @property
    def status(self) -> str:
        if self.game is None:
            if self.folder in self.replaced:
                return "ours" if self.mod else "EMPTY"
            return "vanilla?" if not self.mod else "mixed?"
        if not self.game and not self.mod:
            return "absent"
        if self.folder in self.replaced and not self.mod:
            return "EMPTY"
        if not self.loading:
            return "ours" if self.mod else "absent"
        return "mixed" if self.mod else "vanilla"


def _in_area(rel: str, folder: str, exts, recursive: bool) -> bool:
    prefix = folder + "/"
    if not rel.startswith(prefix):
        return False
    rest = rel[len(prefix):]
    if not recursive and "/" in rest:
        return False
    return exts is None or rel.lower().endswith(exts)


def measure(project: Project) -> list[Area]:
    areas = []
    for folder, exts, recursive, what in AREAS:
        a = Area(folder, what)
        a.replaced = sorted(rp for rp in project.replaced_dirs
                            if rp == folder or (recursive and rp.startswith(folder + "/")))
        a.mod = sorted(r for r in project.mod_files if _in_area(r, folder, exts, recursive))
        if project.has_vanilla:
            a.game = sorted(r for r in project.vanilla_all if _in_area(r, folder, exts, recursive))
            a.loading = sorted(r for r in project.vanilla_files if _in_area(r, folder, exts, recursive))
            a.shadowed = sorted(r for r in a.game if r in project.mod_files)
        areas.append(a)
    return areas


def _n(x) -> str:
    return "?" if x is None else str(len(x))


def render(areas: list[Area], project: Project, list_n: int) -> str:
    today = _dt.date.today().isoformat()
    src = (f"the game at `{project.vanilla_root}`" if project.has_vanilla else
           "**the mod only: the game's files were not readable**, so game-file counts are `?`")
    out = ["# Vanilla leakage", "",
           f"Generated by `tools/leakage_report.py` on {today}.", "",
           f"Source: {src}.", "",
           "Re-run after every stage of the \"MAKE IT REAL\" brief; this file is the checklist for it.", "",
           "A game file *loads* unless the mod replaces its folder with `replace_path` (that folder only, not",
           "its subfolders) or ships a file with the same relative path.", "",
           "| Area | Status | Game files | Still loading | Overridden by name | Mod files | replace_path | Controls |",
           "|---|---|---|---|---|---|---|---|"]
    for a in areas:
        rp = ", ".join(f"`{r}`" for r in a.replaced) or "no"
        out.append(f"| `{a.folder}` | {a.status} | {_n(a.game)} | {_n(a.loading)} | {_n(a.shadowed)} | "
                   f"{len(a.mod)} | {rp} | {a.what} |")
    out += ["", "Status: **ours** no game file loads; **mixed** game files load beside ours; **vanilla** we ship",
            "nothing here; **EMPTY** replaced but we ship nothing; **absent** neither has the folder. A `?` means",
            "the game's files were not readable, so only the mod's side is proven.", ""]
    if not project.has_vanilla:
        out += ["## What is proven without the game files", ""]
        for a in areas:
            if a.folder in a.replaced:
                out.append(f"- `{a.folder}`: **no game file loads** (replaced), and the mod ships {len(a.mod)}.")
            elif not a.mod:
                out.append(f"- `{a.folder}`: **every game file loads**; the mod ships nothing here.")
            else:
                out.append(f"- `{a.folder}`: every game file loads except any with the same name as one of "
                           f"the mod's {len(a.mod)}; which ones needs the game files.")
        out.append("")
    if project.has_vanilla and list_n:
        out += ["## Game files still loading", ""]
        for a in areas:
            if not a.loading:
                continue
            shown = a.loading[:list_n]
            more = len(a.loading) - len(shown)
            out.append(f"### `{a.folder}` ({len(a.loading)})")
            out += [f"- `{r}`" for r in shown]
            if more:
                out.append(f"- … and {more} more (`--list 0` lists none, `--list 100000` all)")
            out.append("")
    return "\n".join(out).rstrip() + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--vanilla", default=os.environ.get("HOI4_VANILLA"),
                    help="the installed game's folder (read only); default: HOI4_VANILLA")
    ap.add_argument("--mod", default=str(ROOT), help="the mod folder (default: this repository)")
    ap.add_argument("--out", help="also write the report to this file (e.g. docs/LEAKAGE.md)")
    ap.add_argument("--list", type=int, default=25, help="game files listed per area (default 25)")
    args = ap.parse_args(argv)
    vanilla = args.vanilla
    if vanilla and not Path(vanilla).is_dir():
        print(f"leakage_report: the game folder {vanilla} is not readable", file=sys.stderr)
        return 2
    project = Project(args.mod, vanilla)
    text = render(measure(project), project, args.list)
    print(text, end="")
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
