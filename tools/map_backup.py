#!/usr/bin/env python3
"""Timestamped backups of the mod's map files, taken before every map edit (CLAUDE.md rule 10).

    python3 tools/map_backup.py --note "before Pirin split"   # back up map/ and history/states/
    python3 tools/map_backup.py --list
    python3 tools/map_backup.py --verify 20270110-142501       # what changed since that backup
    python3 tools/map_backup.py --restore 20270110-142501 --yes

Backups go to backups/map/<timestamp>[_note]/ (gitignored) with a MANIFEST.json of SHA-256
hashes. A restore first backs up the current state, then makes the backed-up folders exactly as
they were. Only folders inside the mod are touched; the vanilla install never is.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
BACKUP_PATHS = ("map", "history/states")


def _hash(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _files(mod_root: Path) -> dict[str, Path]:
    out = {}
    for top in BACKUP_PATHS:
        base = mod_root / top
        if base.is_dir():
            for p in sorted(base.rglob("*")):
                if p.is_file():
                    out[p.relative_to(mod_root).as_posix()] = p
    return out


def _check_root(mod_root: Path) -> None:
    if not ((mod_root / "descriptor.mod").exists() or (mod_root / "CLAUDE.md").exists()):
        raise SystemExit(f"{mod_root} does not look like the Iron Rose mod folder; refusing")


def backup(mod_root, note: str = "", out=print) -> Path | None:
    mod_root = Path(mod_root).resolve()
    _check_root(mod_root)
    files = _files(mod_root)
    if not files:
        out("nothing to back up (no map/ or history/states/ files yet)")
        return None
    stamp = time.strftime("%Y%m%d-%H%M%S")
    slug = re.sub(r"[^A-Za-z0-9]+", "-", note).strip("-")[:40]
    dest = mod_root / "backups" / "map" / (stamp + (f"_{slug}" if slug else ""))
    n = 1
    while dest.exists():
        n += 1
        dest = dest.with_name(f"{dest.name}-{n}")
    manifest = {"created": time.strftime("%Y-%m-%d %H:%M:%S"), "note": note, "files": {}}
    try:
        manifest["git_commit"] = subprocess.run(["git", "-C", str(mod_root), "rev-parse", "HEAD"],
                                                capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        manifest["git_commit"] = None
    for rel, src in files.items():
        d = dest / rel
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, d)
        manifest["files"][rel] = _hash(src)
    (dest / "MANIFEST.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    out(f"backed up {len(files)} file(s) to {dest.relative_to(mod_root)}")
    return dest


def _find(mod_root: Path, name: str) -> Path:
    base = mod_root / "backups" / "map"
    hits = sorted(p for p in base.glob(name + "*") if (p / "MANIFEST.json").exists()) if base.exists() else []
    if not hits:
        raise SystemExit(f"no backup matching '{name}'")
    if len(hits) > 1 and hits[0].name != name:
        raise SystemExit(f"'{name}' matches several backups: {', '.join(h.name for h in hits)}")
    return hits[0]


def list_backups(mod_root, out=print) -> list[str]:
    base = Path(mod_root).resolve() / "backups" / "map"
    names = []
    for p in sorted(base.iterdir()) if base.exists() else []:
        m = p / "MANIFEST.json"
        if m.exists():
            data = json.loads(m.read_text(encoding="utf-8"))
            out(f"{p.name}  {len(data['files'])} file(s)  {data.get('note', '')}")
            names.append(p.name)
    if not names:
        out("no map backups")
    return names


def verify(mod_root, name: str, out=print) -> dict:
    mod_root = Path(mod_root).resolve()
    data = json.loads((_find(mod_root, name) / "MANIFEST.json").read_text(encoding="utf-8"))
    now = {rel: _hash(p) for rel, p in _files(mod_root).items()}
    then = data["files"]
    diff = {"changed": sorted(r for r in now if r in then and now[r] != then[r]),
            "added": sorted(r for r in now if r not in then),
            "removed": sorted(r for r in then if r not in now)}
    for kind, rels in diff.items():
        for r in rels:
            out(f"{kind}: {r}")
    if not any(diff.values()):
        out("no changes since the backup")
    return diff


def restore(mod_root, name: str, yes: bool = False, out=print) -> int:
    mod_root = Path(mod_root).resolve()
    _check_root(mod_root)
    src = _find(mod_root, name)
    if not yes:
        out(f"this replaces {', '.join(BACKUP_PATHS)} with backup {src.name}; run again with --yes")
        return 1
    backup(mod_root, f"auto before restoring {src.name}", out)
    for top in BACKUP_PATHS:
        live = mod_root / top
        if live.exists():
            shutil.rmtree(live)
        saved = src / top
        if saved.exists():
            shutil.copytree(saved, live)
    out(f"restored {src.name}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mod", default=str(TOOLS.parent))
    ap.add_argument("--note", default="")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--verify", metavar="BACKUP")
    ap.add_argument("--restore", metavar="BACKUP")
    ap.add_argument("--yes", action="store_true")
    args = ap.parse_args(argv)
    if args.list:
        list_backups(args.mod)
        return 0
    if args.verify:
        verify(args.mod, args.verify)
        return 0
    if args.restore:
        return restore(args.mod, args.restore, args.yes)
    backup(args.mod, args.note)
    return 0


if __name__ == "__main__":
    sys.exit(main())
