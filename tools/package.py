#!/usr/bin/env python3
"""Build a clean release copy of the mod.

    python3 tools/package.py            # validate, then build dist/iron_rose/ and a zip
    python3 tools/package.py --force    # build even if the validator reports errors

The build contains only what the game loads: descriptor.mod, thumbnail.png and the game folders.
docs/, tools/, backups/, git files and Markdown files stay out. A launcher file
dist/iron_rose.mod is written next to the build for a local install; copy both into the game's
user `mod` folder (Documents/Paradox Interactive/Hearts of Iron IV/mod).
"""

from __future__ import annotations

import argparse
import shutil
import sys
import zipfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

from burlib.project import Project, load_config  # noqa: E402

ROOT_FILES = ("descriptor.mod", "thumbnail.png")
# Folders the game reads; anything else at the top level is reported and left out.
GAME_DIRS = {"common", "events", "history", "interface", "gfx", "localisation", "map", "music",
             "sound", "portraits", "tutorial", "script", "gui", "dlc_metadata"}
SKIP_SUFFIXES = (".md", ".py", ".pyc", ".orig", ".rej", ".bak", ".tmp")
# Copied from docs/release/ next to the mod folder in dist/ and the zip (and on the release branch).
RELEASE_DOCS = ("INSTALL.txt", "RELEASE_NOTES.md", "README.md", "LORE.md", "CREDITS.md")


def collect(mod_root: Path, out=print) -> list[tuple[Path, str]]:
    cfg = load_config()
    project = Project(mod_root, None, cfg)
    files: list[tuple[Path, str]] = []
    for name in ROOT_FILES:
        p = mod_root / name
        if p.exists():
            files.append((p, name))
    skipped_dirs = set()
    for rel, absp in sorted(project.mod_files.items()):
        top = rel.split("/", 1)[0]
        if top not in GAME_DIRS:
            skipped_dirs.add(top)
            continue
        if rel.lower().endswith(SKIP_SUFFIXES) or "/." in "/" + rel:
            continue
        files.append((absp, rel))
    for top in sorted(skipped_dirs):
        out(f"note: top-level folder '{top}/' is not a game folder and was left out")
    return files


def build(mod_root, dist=None, name="iron_rose", force=False, out=print) -> int:
    mod_root = Path(mod_root).resolve()
    dist = Path(dist).resolve() if dist else mod_root / "dist"
    if dist == mod_root or mod_root in dist.parents and dist.relative_to(mod_root).parts[0] not in ("dist", "build"):
        out("dist folder must be outside the mod or in its dist/ or build/ folder")
        return 2

    if not force:
        import validate
        report = validate.run(mod_root, None, load_config())
        if report.count("error"):
            out(f"validator found {report.count('error')} error(s); fix them or use --force")
            return 1

    if not (mod_root / "descriptor.mod").exists():
        out("descriptor.mod is missing; nothing to package")
        return 1

    files = collect(mod_root, out)
    target = dist / name
    if target.exists():
        shutil.rmtree(target)
    for src, rel in files:
        dst = target / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

    # Launcher descriptor: the in-folder descriptor plus a path line (verify path style in 1.1).
    desc = (mod_root / "descriptor.mod").read_text(encoding="utf-8").rstrip("\n")
    desc_lines = [ln for ln in desc.split("\n") if not ln.strip().startswith("path")]
    (dist / f"{name}.mod").write_text("\n".join(desc_lines) + f'\npath="mod/{name}"\n', encoding="utf-8")

    version = "dev"
    for ln in desc_lines:
        if ln.strip().startswith("version"):
            version = ln.split("=", 1)[1].strip().strip('"')
    # Player documents beside the mod folder: INSTALL.txt (Windows line endings, for Notepad) and the
    # release notes. They live in docs/release/ and are not part of the mod itself.
    extras = []
    for doc in RELEASE_DOCS:
        src = mod_root / "docs" / "release" / doc
        if src.is_file():
            text = src.read_text(encoding="utf-8")
            if doc.endswith(".txt"):
                text = text.replace("\r\n", "\n").replace("\n", "\r\n")
            (dist / doc).write_bytes(text.encode("utf-8"))
            extras.append(doc)
    zpath = dist / f"{name}-{version}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for src, rel in files:
            z.write(src, f"{name}/{rel}")
        z.write(dist / f"{name}.mod", f"{name}.mod")
        for doc in extras:
            z.write(dist / doc, doc)
    size = sum(src.stat().st_size for src, _ in files)
    out(f"package: {len(files)} file(s), {size / 1024:.0f} KiB -> {target} and {zpath.name}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mod", default=str(TOOLS.parent))
    ap.add_argument("--dist", default=None, help="output folder (default: <mod>/dist, gitignored)")
    ap.add_argument("--name", default="iron_rose", help="folder name of the installed mod")
    ap.add_argument("--force", action="store_true", help="package even with validator errors")
    args = ap.parse_args(argv)
    return build(args.mod, args.dist, args.name, args.force)


if __name__ == "__main__":
    sys.exit(main())
