#!/usr/bin/env python3
"""Generate marked placeholder art for every asset in docs/ASSETS.md that is still `needed`.

    python3 tools/gen_placeholders.py              # create missing placeholders, mark them `placeholder`
    python3 tools/gen_placeholders.py --dry-run    # show what would be created
    python3 tools/gen_placeholders.py --regenerate # also redraw existing `placeholder` files

Each placeholder has the exact size and format from the register, a magenta border, stripes and,
where it fits, the word PLACEHOLDER plus the asset name. Assets marked `final` are never touched.
Formats: .tga (32-bit), .dds (uncompressed B8G8R8A8), .png.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

from burlib import assets, images  # noqa: E402


def generate(mod_root, regenerate=False, dry_run=False, out=print) -> int:
    """Create placeholders. Returns the number of files written (or that would be)."""
    mod_root = Path(mod_root).resolve()
    rows = assets.read_register(mod_root)
    if rows is None:
        out("no docs/ASSETS.md; nothing to do")
        return 0
    written = 0
    for row in rows:
        if row.status == "final":
            continue
        if row.status not in ("needed", "placeholder"):
            out(f"ASSETS.md:{row.line}: unknown status '{row.status}', skipped")
            continue
        if row.path is None or row.size is None:
            out(f"ASSETS.md:{row.line}: '{row.name}' has no path or size, skipped")
            continue
        target = (mod_root / row.path).resolve()
        if mod_root not in target.parents:
            out(f"ASSETS.md:{row.line}: path '{row.path}' leaves the mod folder, skipped")
            continue
        writer = images.WRITERS.get(target.suffix.lower())
        if writer is None:
            out(f"ASSETS.md:{row.line}: unsupported format '{target.suffix}', skipped")
            continue
        if target.exists() and not (row.status == "placeholder" and regenerate):
            if row.status == "needed":
                out(f"ASSETS.md:{row.line}: '{row.path}' already exists but is marked needed; "
                    "not overwritten (mark it final or placeholder)")
            continue
        w, h = row.size
        out(f"{'would write' if dry_run else 'write'} {row.path} ({w}x{h})")
        written += 1
        if dry_run:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        writer(target, images.draw_placeholder(w, h, row.name))
        if row.status == "needed":
            assets.set_status(mod_root, row, "placeholder")
    return written


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mod", default=str(TOOLS.parent))
    ap.add_argument("--regenerate", action="store_true", help="redraw existing placeholder files")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    n = generate(args.mod, args.regenerate, args.dry_run)
    print(f"gen_placeholders: {n} file(s) {'to write' if args.dry_run else 'written'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
