#!/usr/bin/env python3
"""Publish the packaged mod to the `release` branch, which players download as a zip.

    python3 tools/publish_release.py --phase 1 [--trailer "Key: value" ...] [--push]

Steps: refuse a dirty working tree; build dist/ with tools/package.py (which runs the validator);
check out origin/release in a temporary worktree; replace iron_rose/, iron_rose.mod and the player
documents (INSTALL.txt, RELEASE_NOTES.md, README.md, LORE.md) with the new build; commit
"[P<phase>] release: Iron Rose alpha <version> (built from main <sha>)"; push with --push.

The branch holds only the game build and the player documents: never logs, game files or tools.
Download link: https://github.com/Monkevr689/hoi4-mod/archive/refs/heads/release.zip
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

import package  # noqa: E402

BRANCH = "release"
FORBIDDEN = (".log", ".py", ".pyc")


def git(*args, cwd: Path, capture: bool = False) -> str:
    res = subprocess.run(["git", *args], cwd=cwd, check=True, text=True,
                         capture_output=capture)
    return res.stdout.strip() if capture else ""


def version_of(descriptor: Path) -> str:
    for line in descriptor.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("version"):
            return line.split("=", 1)[1].strip().strip('"')
    return "dev"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--mod", default=str(TOOLS.parent))
    ap.add_argument("--phase", default="1")
    ap.add_argument("--trailer", action="append", default=[], help="commit trailer line, repeatable")
    ap.add_argument("--push", action="store_true", help="push the new commit to origin/release")
    args = ap.parse_args(argv)
    root = Path(args.mod).resolve()

    if git("status", "--porcelain", cwd=root, capture=True):
        print("publish: the working tree has uncommitted changes; commit them first")
        return 1
    if package.build(root):
        print("publish: packaging failed; nothing published")
        return 1
    dist = root / "dist"
    bad = [p for p in (dist / "iron_rose").rglob("*") if p.suffix.lower() in FORBIDDEN]
    if bad:
        print(f"publish: the build holds files that must not ship: {bad[:5]}")
        return 1
    sha = git("rev-parse", "--short", "HEAD", cwd=root, capture=True)
    version = version_of(root / "descriptor.mod")

    git("fetch", "-q", "origin", BRANCH, cwd=root)
    tmp = Path(tempfile.mkdtemp(prefix="iron_rose_release_"))
    work = tmp / "release"
    try:
        git("worktree", "add", "-q", "--detach", str(work), f"origin/{BRANCH}", cwd=root)
        for name in ["iron_rose", "iron_rose.mod", *package.RELEASE_DOCS]:
            target = work / name
            if target.is_dir():
                shutil.rmtree(target)
            elif target.exists():
                target.unlink()
            src = dist / name
            if src.is_dir():
                shutil.copytree(src, target)
            elif src.is_file():
                shutil.copy2(src, target)
        git("add", "-A", cwd=work)
        if not git("status", "--porcelain", cwd=work, capture=True):
            print("publish: the release branch already holds this build")
            return 0
        message = f"[P{args.phase}] release: Iron Rose alpha {version} (built from main {sha})"
        if args.trailer:
            message += "\n\n" + "\n".join(args.trailer)
        git("commit", "-q", "-m", message, cwd=work)
        new = git("rev-parse", "--short", "HEAD", cwd=work, capture=True)
        print(f"publish: {new} {message.splitlines()[0]}")
        if args.push:
            for attempt in range(4):
                try:
                    git("push", "-q", "origin", f"HEAD:{BRANCH}", cwd=work)
                    break
                except subprocess.CalledProcessError:
                    if attempt == 3:
                        raise
                    import time
                    time.sleep(2 ** (attempt + 1))
            print(f"publish: pushed to origin/{BRANCH}")
    finally:
        subprocess.run(["git", "worktree", "remove", "--force", str(work)], cwd=root, capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
