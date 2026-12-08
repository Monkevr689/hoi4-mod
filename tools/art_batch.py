#!/usr/bin/env python3
"""Import a batch of art from art_raw/ into the game: the one command to run after each upload.

    python3 tools/art_batch.py [--sheet docs/art/CONTACT_SHEET.jpg]

Steps, in order:
  1. Say what each file in art_raw/ is: one of the owner's icon or collage sheets, a 3 × 3 icon sheet
     from docs/ART_PROMPTS.md, a single picture named after a placeholder, a licensed photo, or a file
     that matches nothing (it is listed, and left alone).
  2. tools/gen_art.py: slice sheets, remove black backgrounds from icons with an edge flood fill (dark
     detail inside an icon is kept), cut pictures to the game's size, and write DDS textures; the
     register docs/ASSETS.md marks every imported picture final.
  3. tools/gen_gui.py: register the sprites in interface/*.gfx and update the windows.
  4. tools/art_prompts.py and tools/asset_register.py: drop the prompts of what is now final, and rewrite
     docs/ASSET_REGISTER.md and the player's CREDITS.md.
  5. A contact sheet of every image in the register, the newly imported ones first, each labelled with
     its name and status; icons are shown over light grey so a removed background shows.

It prints what changed (newly final, and any file that matches nothing) and exits 1 when a file matched
nothing, so a wrong file name is never silently ignored. Photos are imported only when listed in
tools/import_art.py PHOTOS with their licence in art_raw/README.md.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import art_prompts  # noqa: E402
import asset_register  # noqa: E402
import gen_art  # noqa: E402
import gen_gui  # noqa: E402
import import_art  # noqa: E402
from burlib.assets import read_register  # noqa: E402

SHEET = "docs/art/CONTACT_SHEET.jpg"
GROUPS = [  # register kind prefix -> thumbnail box (w, h)
    ("Superevent image", (270, 126)), ("Event picture", (150, 126)), ("Leader portrait", (94, 126)),
    ("Focus icon", (95, 85)), ("National spirit icon", (64, 64)), ("Technology icon", (64, 64)),
    ("Ideology icon", (64, 64)), ("Launcher thumbnail", (126, 126)), ("Interface", (200, 100)),
]
BG, PANEL, INK, OK, TEMP, NEW = (28, 27, 25), (200, 200, 196), (222, 214, 196), (90, 160, 90), (178, 70, 40), (230, 190, 60)


def statuses() -> dict[str, str]:
    return {r.name: r.status for r in read_register(ROOT) or []}


def _font(size: int):
    for d in ("/usr/share/fonts/truetype/liberation", "/usr/share/fonts/truetype/dejavu"):
        for name in ("LiberationSans-Regular.ttf", "DejaVuSans.ttf"):
            p = Path(d) / name
            if p.is_file():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def contact_sheet(out: Path, new: set[str]) -> int:
    """Every register row with a file, grouped by kind; the newly final ones first. Returns the count."""
    rows = [r for r in read_register(ROOT) or [] if r.path and (ROOT / r.path).is_file()
            and not r.name.endswith(" small")]
    width, pad, label_h = 1800, 10, 30
    f_head, f_lab = _font(22), _font(11)
    sections = []
    if new:
        sections.append(("Imported in this batch", [r for r in rows if r.name in new]))
    for prefix, _box in GROUPS:
        sections.append((prefix, [r for r in rows if r.kind.startswith(prefix) and r.name not in new]))
    boxes = dict(GROUPS)
    layout, y = [], pad
    for title, items in sections:
        if not items:
            continue
        layout.append(("title", title, y))
        y += 34
        x, row_h = pad, 0
        for r in items:
            bw, bh = boxes.get(next((p for p, _ in GROUPS if r.kind.startswith(p)), ""), (120, 100))
            if x + bw + pad > width:
                x, y = pad, y + row_h + label_h + pad
                row_h = 0
            layout.append(("item", r, (x, y, bw, bh)))
            x += max(bw, 120) + pad
            row_h = max(row_h, bh)
        y += row_h + label_h + 2 * pad
    sheet = Image.new("RGB", (width, y + pad), BG)
    d = ImageDraw.Draw(sheet)
    n = 0
    for kind, what, where in layout:
        if kind == "title":
            d.text((pad, where), f"{what}", font=f_head, fill=INK)
            continue
        r, (x, y0, bw, bh) = what, where
        img = Image.open(ROOT / r.path).convert("RGBA")
        img.thumbnail((bw, bh), Image.LANCZOS)
        icon = r.kind.endswith("icon") or "Interface" in r.kind
        if icon:  # light grey behind icons: what the background removal took away shows as grey
            d.rectangle((x, y0, x + bw - 1, y0 + bh - 1), fill=PANEL)
        sheet.paste(img, (x + (bw - img.width) // 2, y0 + (bh - img.height) // 2), img)
        colour = NEW if r.name in new else OK if r.status == "final" else TEMP
        d.rectangle((x, y0 + bh + 2, x + 8, y0 + bh + 10), fill=colour)
        label = r.name.replace("BUR_", "")[:26]
        d.text((x + 12, y0 + bh + 1), label, font=f_lab, fill=INK)
        d.text((x + 12, y0 + bh + 14), r.status, font=f_lab, fill=colour)
        n += 1
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=82) if out.suffix.lower() in (".jpg", ".jpeg") else sheet.save(out)
    return n


def _quiet(fn, argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        status = fn(argv)
    return status, buf.getvalue()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--sheet", default=SHEET, help=f"contact sheet path (default {SHEET})")
    args = ap.parse_args(argv)

    print("art_raw/:")
    raw = import_art.classify_raw(art_prompts.register_rows())
    unmatched = [f for f, what in raw.items() if what.startswith("MATCHES NOTHING")]
    for f, what in raw.items():
        print(f"  {f}: {what}")

    before = statuses()
    for name, fn in (("gen_art", gen_art.main), ("gen_gui", gen_gui.main), ("art_prompts", art_prompts.main)):
        status, out = _quiet(fn, [])
        print(out.strip().splitlines()[-1] if out.strip() else f"{name}: done")
        if status:
            print(out)
            return status
    status, out = _quiet(asset_register.main, [])
    print(out.strip())
    after = statuses()
    new = {n for n, s in after.items() if s == "final" and before.get(n) != "final"}
    if new:
        print(f"newly final ({len(new)}):")
        for n in sorted(new):
            print(f"  {n}")
    else:
        print("newly final: none")
    count = contact_sheet(ROOT / args.sheet, new)
    print(f"contact sheet: {args.sheet} ({count} images)")
    if unmatched:
        print(f"art_batch: {len(unmatched)} file(s) in art_raw/ match nothing: " + ", ".join(unmatched))
    return 1 if unmatched or status else 0


if __name__ == "__main__":
    sys.exit(main())
