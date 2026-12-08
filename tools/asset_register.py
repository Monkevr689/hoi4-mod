#!/usr/bin/env python3
"""Write docs/ASSET_REGISTER.md: every image the player sees from this mod, with its file, size, format,
status and licence. Stage 5 of the "MAKE IT REAL" brief.

    python3 tools/asset_register.py            # write docs/ASSET_REGISTER.md
    python3 tools/asset_register.py --check    # exit 1 if it is out of date or a problem is found
    python3 tools/asset_register.py --vanilla PATH   # also measure the game's images the mod uses

Four groups:
  temporary  placeholders in the mod (stamped or notched), from docs/ASSETS.md
  final      the owner's art and the original procedural art, from docs/ASSETS.md
  vanilla    images of the game itself that the mod's own content shows (sprites our scripts and
             windows name but do not define), and the areas where the game's art is still on screen
  missing    images the design needs that do not exist yet (PLANNED below)

Problems (exit 1 with --check): an image under gfx/ (or thumbnail.png) with no row in docs/ASSETS.md, a
row whose file is missing, a file whose real size differs from its row, or a register licence that is
unknown. Sizes and formats are read from the files themselves (the DDS header, or Pillow).
"""

from __future__ import annotations

import argparse
import os
import struct
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

from burlib import pdx  # noqa: E402
from burlib.assets import read_register  # noqa: E402
from burlib.index import Index  # noqa: E402
from burlib.project import Project, load_config  # noqa: E402
from burlib.report import Report  # noqa: E402

OUT = "docs/ASSET_REGISTER.md"
CREDITS = "docs/release/CREDITS.md"   # shipped beside INSTALL.txt (tools/package.py)
IMAGE_EXTS = (".dds", ".tga", ".png")

LICENCE_GENERATED = "Original: drawn by `tools/gen_art.py` for Iron Rose"
LICENCE_OWNER = "The owner's art, supplied for Iron Rose (`art_raw/README.md`)"
LICENCE_VANILLA = "Paradox Interactive: the game's own file, loaded from the player's install, never copied"

# Images the design needs that the mod does not have yet: (name, kind, size, path, needed for, blocker,
# glob of the files that would supply it). Sizes and paths marked (verify) are to be checked against the
# game's own files.
PLANNED = [
    ("Bulgarian ideology flags", "Flag (15 designs × 3 sizes)", "82 × 52, 41 × 26, 10 × 7 (verify)",
     "gfx/flags/BUL_<ideology>.tga (verify)",
     "Bulgaria's flag changing with the government (14 ideologies and the Regency)",
     "Design needed: the lore has no flag designs yet. Then the size and name pattern from the game files",
     "gfx/flags/BUL_*.tga"),
    ("Free Territory of Pirin flag", "Flag (3 sizes)", "82 × 52, 41 × 26, 10 × 7 (verify)",
     "gfx/flags/<tag>.tga (verify)", "The Free Territory of Pirin as a country",
     "The tag is not created yet (Stage 1, the 1954 map)", None),
    ("Bookmark picture, 1954", "Bookmark picture", "the game's bookmark size (verify)",
     "to be chosen with the game files", "The start screen: the 1954 bookmark still shows the game's "
     "1936 picture (`GFX_select_date_1936`)", "Size and sprite format from the game files",
     "gfx/interface/bookmarks/BUR_*"),
    ("Loading screens", "Loading screen", "1920 × 1080 (verify)", "gfx/loadingscreens/BUR_<name>.dds",
     "Loading the game: the game's own 1936 loading screens still show", "Size and file list from the game files",
     "gfx/loadingscreens/BUR_*"),
]

# Where the game's own art is still on screen. Each links to the stage that replaces it.
VANILLA_AREAS = [
    ("Country flags", "`gfx/flags`", "Every country, Bulgaria included", "Stage 1 (new tags), then the flag designs"),
    ("The game's interface", "`gfx/interface`, `interface/*.gui`",
     "Every screen except our five windows (top bar strip, Assembly, Caches, Bureau, superevent)",
     "Stage 3 (blocked on the game files)"),
    ("Leader portraits of the game's own characters", "`gfx/leaders`",
     "Countries whose 1936 characters still load beside ours", "Stage 1 (`common/characters`, history)"),
    ("Event pictures of the game's own events", "`gfx/event_pictures`", "The game's 1936 events, which still load",
     "`events` replaced later (`docs/REPLACED_PATHS.md`)"),
    ("Map textures, units and equipment", "`map`, `gfx/entities`, `gfx/interface/equipment`",
     "The map, units, equipment and production screens", "Stages 1 and 2"),
    ("Main menu and loading screens", "`gfx/loadingscreens`, `gfx/interface`", "Starting the game",
     "Missing images below"),
]


@dataclass
class Image_:
    path: str
    size: tuple[int, int] | None
    fmt: str


def image_info(path: Path) -> Image_:
    """Size and format from the file itself."""
    rel = path.as_posix()
    data = path.read_bytes()[:128]
    if data[:4] == b"DDS ":
        h, w = struct.unpack("<2I", data[12:20])
        fourcc = data[84:88]
        bits = struct.unpack("<I", data[88:92])[0]
        if fourcc.strip(b"\x00"):
            fmt = f"DDS {fourcc.decode('ascii', 'replace')}"
        else:
            r, g, b, a = struct.unpack("<4I", data[92:108])
            order = "".join(c for _, c in sorted(((r, "R"), (g, "G"), (b, "B"), (a, "A")), reverse=True) if _)
            fmt = f"DDS {bits}-bit uncompressed ({order}8)" if bits == 32 else f"DDS {bits}-bit"
        return Image_(rel, (w, h), fmt)
    from PIL import Image
    with Image.open(path) as im:
        return Image_(rel, im.size, f"{im.format} {im.mode}")


def mod_images(root: Path) -> list[str]:
    out = []
    gfx = root / "gfx"
    if gfx.is_dir():
        for dirpath, _dirs, files in os.walk(gfx):
            for f in files:
                if f.lower().endswith(IMAGE_EXTS):
                    out.append((Path(dirpath) / f).relative_to(root).as_posix())
    if (root / "thumbnail.png").is_file():
        out.append("thumbnail.png")
    return sorted(out)


def licence_of(notes: str) -> str | None:
    if "Owner's art" in notes:
        return LICENCE_OWNER
    if "gen_art.py" in notes:
        return LICENCE_GENERATED
    return None


def vanilla_sprites(root: Path, vanilla: str | None):
    """Sprites the mod's scripts and windows name that no .gfx of the mod defines: {name: files}, and the
    project (to measure them when the game files are given)."""
    project = Project(root, vanilla, load_config())
    index = Index(project, Report()).build()
    from checks.common import script_files

    def ours(name):
        return any(d.source == "mod" for d in index.get("gfx", name))

    uses: dict[str, set] = defaultdict(set)
    for rel, node in script_files(project, index, include_gui=True):
        for pair, _parents in pdx.walk(node):
            for s in pdx.scalar_values(pair.value):
                if s.text.startswith("GFX_") and not ours(s.text):
                    uses[s.text].add(rel)
    for kind, spec in project.config.get("gfx_derived", {}).items():
        for d in index.mod_defs(kind):
            p = d.node.get(spec["field"]) if d.node is not None else None
            if p is None or not isinstance(p.value, pdx.Scalar) or p.value.text.startswith("GFX_"):
                continue
            name = spec["prefix"] + p.value.text
            if not ours(name):
                uses[name].add(d.path)
    return uses, project, index


def vanilla_texture(project, index, name) -> tuple[str, str, str]:
    """(file, size, format) of a game sprite, or '?' when the game files are not readable."""
    if not project.has_vanilla:
        return "?", "?", "?"
    for d in index.get("gfx", name):
        for tex, _line in d.extra.get("textures", []):
            where, actual = project.find_file(tex)
            if where is not None:
                info = image_info(Path(where) / actual if not Path(actual).is_absolute() else Path(actual))
                return actual, f"{info.size[0]} × {info.size[1]}", info.fmt
            return tex, "file not found", "?"
    return "not defined by the game either", "?", "?"


def collect(root: Path = ROOT, vanilla: str | None = None):
    rows = read_register(root) or []
    by_path = {r.path: r for r in rows if r.path}
    problems = []
    temporary, final = [], []
    for rel in mod_images(root):
        info = image_info(root / rel)
        row = by_path.get(rel)
        if row is None:
            problems.append(f"UNREGISTERED  {rel}: no row in docs/ASSETS.md")
            continue
        notes = row.raw.strip().strip("|").split("|")[-1].strip()
        lic = licence_of(notes)
        if lic is None:
            problems.append(f"LICENCE       {rel}: the register's notes name no source ('{notes}')")
            lic = "UNKNOWN"
        if row.size and tuple(row.size) != info.size:
            problems.append(f"SIZE          {rel}: register says {row.size[0]} × {row.size[1]}, file is "
                            f"{info.size[0]} × {info.size[1]}")
        entry = (row.name, row.kind, rel, info, row.status, lic, notes)
        (temporary if row.status == "placeholder" else final).append(entry)
    shipped = set(mod_images(root))
    for r in rows:
        if r.path and r.status in ("placeholder", "final") and r.path not in shipped:
            problems.append(f"NO_FILE       {r.path}: registered as {r.status}, file not in the mod")
    needed = [r for r in rows if r.status == "needed"]
    uses, project, index = vanilla_sprites(root, vanilla)
    vanilla_rows = []
    for name in sorted(uses):
        f, size, fmt = vanilla_texture(project, index, name)
        vanilla_rows.append((name, f, size, fmt, sorted(uses[name])))
    missing = []
    for name, kind, size, path, why, blocker, pattern in PLANNED:
        exists = bool(pattern) and any(root.glob(pattern))
        missing.append((name, kind, size, path, why, blocker, exists))
    return temporary, final, vanilla_rows, needed, missing, problems, project.has_vanilla


def _size(info) -> str:
    return f"{info.size[0]} × {info.size[1]}" if info.size else "?"


def render(root: Path = ROOT, vanilla: str | None = None) -> tuple[str, list[str]]:
    temporary, final, vanilla_rows, needed, missing, problems, has_vanilla = collect(root, vanilla)
    owner = [e for e in final if e[5] == LICENCE_OWNER]
    generated = [e for e in final if e[5] == LICENCE_GENERATED]
    o = ["# Asset register", "",
         "Generated by `tools/asset_register.py` from the mod's image files and `docs/ASSETS.md`. Do not edit "
         "by hand; re-run after every batch of art (`tools/art_batch.py` does).", "",
         "Every image the player sees from this mod: what is **temporary** (a placeholder, visibly marked), "
         "**final**, still the **game's own** (vanilla), or **missing**. Sizes and formats are read from the "
         "files themselves. Credits: `CREDITS.md`.", "",
         "| Group | Images |", "|---|---|",
         f"| Temporary (placeholders, marked) | {len(temporary)} |",
         f"| Final: the owner's art | {len(owner)} |",
         f"| Final: original procedural art | {len(generated)} |",
         f"| Vanilla images named by our own content | {len(vanilla_rows)} |",
         f"| Missing (needed by the design, not made) | {len(missing) + len(needed)} |", ""]
    if problems:
        o += ["**Problems:**", ""] + [f"- `{p}`" for p in problems] + [""]

    def table(entries, title, note):
        o.extend([f"## {title}", "", note, "",
                  "| File | Size | Format | Status | Licence | What it is |", "|---|---|---|---|---|---|"])
        for name, kind, rel, info, status, lic, _notes in entries:
            o.append(f"| `{rel}` | {_size(info)} | {info.fmt} | {status} | {lic} | {kind}: {name} |")
        o.append("")

    table(temporary, "Temporary",
          "Placeholders: stamped \"PROVISIONAL\" (pictures and portraits) or marked with a rust corner notch "
          "(icons). Each has a prompt in `docs/ART_PROMPTS.md`; a picture saved in `art_raw/` under its name "
          "replaces it (`tools/art_batch.py`).")
    table(owner, "Final: the owner's art", "Made from the owner's sheets and pictures in `art_raw/` by "
          "`tools/import_art.py` (cutting, black background removed by an edge flood fill) and `tools/gen_art.py`.")
    table(generated, "Final: original procedural art", "Interface textures drawn by `tools/gen_art.py`.")
    o += ["## Vanilla", "",
          "Images of the game itself that the mod's own scripts and windows name. They are loaded from the "
          "player's install and never copied into the mod. " +
          ("Measured from the game files." if has_vanilla else
           "File, size and format need the game files (`--vanilla`); not readable here."), "",
          "| Sprite | File | Size | Format | Status | Licence | Used in |", "|---|---|---|---|---|---|---|"]
    for name, f, size, fmt, files in vanilla_rows:
        o.append(f"| `{name}` | {f} | {size} | {fmt} | vanilla | {LICENCE_VANILLA} | "
                 + ", ".join(f"`{x}`" for x in files) + " |")
    o += ["", "Where the game's own art is still on screen (measured per folder in `docs/LEAKAGE.md`):", "",
          "| What | Game folder | Where the player sees it | Replaced by |", "|---|---|---|---|"]
    o += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in VANILLA_AREAS]
    o += ["", "## Missing", "",
          "Images the design needs that do not exist yet. None has a placeholder: the game shows its own "
          "image (or none) until they are made.", "",
          "| Image | Kind | Size | Format | Path | Status | Licence | Needed for | Blocked by |",
          "|---|---|---|---|---|---|---|---|---|"]
    for name, kind, size, path, why, blocker, exists in missing:
        status = "present" if exists else "missing"
        fmt = "TGA 32-bit (verify)" if "Flag" in kind else "DDS (verify)"
        o.append(f"| {name} | {kind} | {size} | {fmt} | `{path}` | {status} | to be made | {why} | {blocker} |")
    for r in needed:
        o.append(f"| {r.name} | {r.kind} | {r.size[0]} × {r.size[1]} | ? | `{r.path}` | missing | to be made | "
                 "docs/ASSETS.md | |" if r.size else f"| {r.name} | {r.kind} | ? | ? | `{r.path}` | missing | | | |")
    o.append("")
    return "\n".join(o).rstrip("\n") + "\n", problems


def render_credits(root: Path = ROOT) -> str:
    """CREDITS.md for players: who made what is in the build, and under what terms."""
    temporary, final, _v, _n, _m, _p, _h = collect(root, None)
    owner = [e for e in final if e[5] == LICENCE_OWNER]
    generated = [e for e in final if e[5] == LICENCE_GENERATED]
    sources = sorted({e[6].split("art_raw/")[1].split(",")[0].split(" ")[0] for e in owner if "art_raw/" in e[6]})
    sys.path.insert(0, str(TOOLS))
    import import_art
    photos = [f"`{f}`" for f, _box in import_art.PHOTOS.values()]
    lines = [
        "# Iron Rose: credits", "",
        "Iron Rose is an original, unofficial modification for Hearts of Iron IV. It contains no files from "
        "the game and none from any other mod: the game's own pictures, sounds and fonts are loaded from your "
        "installation and are not part of this download.", "",
        "## Pictures", "",
        f"- **The owner's art** ({len(owner)} images): the focus, national spirit and technology icons and the "
        "picture of the opening superevent, cut from source sheets made for this mod "
        f"({', '.join(f'`{s}`' for s in sources)}).",
        f"- **Original art made by the mod's own tools** ({len(generated)} interface textures): window "
        "panels, buttons, gauges and small icons.",
        f"- **Temporary pictures** ({len(temporary)}): portraits, event and superevent pictures and ideology "
        "icons drawn by the mod's own tools and marked \"PROVISIONAL\" or with a rust corner. They will be "
        "replaced. The portraits are anonymous figures and do not show any real person.",
        "- **Photographs:** none in this build. A photograph is used only when its licence allows it, and "
        "it is credited here with its author and licence. The source folder holds "
        f"{', '.join(photos) or 'none'} (Pexels licence), which is not in the game.", "",
        "## Sound", "",
        "- **Superevent sting:** original, synthesised by the mod's own script (`tools/gen_sound.py`); no "
        "samples or recordings. Not played by the game yet.", "",
        "## Game", "",
        "Hearts of Iron IV is a game by Paradox Interactive. Iron Rose is not made or endorsed by Paradox "
        "Interactive.", "",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if out of date or a problem is found")
    ap.add_argument("--vanilla", default=os.environ.get("HOI4_VANILLA"), help="the game folder (read only)")
    args = ap.parse_args(argv)
    text, problems = render(ROOT, args.vanilla)
    path = ROOT / OUT
    for p in problems:
        print(f"asset_register: {p}")
    if args.check:
        current = path.read_text(encoding="utf-8") if path.is_file() else ""
        if current != text:
            print(f"asset_register: out of date: {OUT}")
            return 1
        credits = ROOT / CREDITS
        if not credits.is_file() or credits.read_text(encoding="utf-8") != render_credits(ROOT):
            print(f"asset_register: out of date: {CREDITS}")
            return 1
        return 1 if problems else 0
    path.write_text(text, encoding="utf-8", newline="\n")
    (ROOT / CREDITS).write_text(render_credits(ROOT), encoding="utf-8", newline="\n")
    print(f"asset_register: {OUT} and {CREDITS} written ({text.count(chr(10))} lines, {len(problems)} problem(s))")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
