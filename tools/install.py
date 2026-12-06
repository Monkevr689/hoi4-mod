#!/usr/bin/env python3
"""Install the packaged mod into the game's user data folder, for testing on the owner's computer.

    python tools/install.py                       # validate, package, install
    python tools/install.py --user-data "D:/Docs/Paradox Interactive/Hearts of Iron IV"
    python tools/install.py --dry-run             # say what would change, change nothing

The user data folder defaults to $HOI4_USER_DATA, then to Documents/Paradox Interactive/Hearts of
Iron IV under the home folder. Only two things in it are ever written:

    mod/iron_rose/       the build from dist/ (replaced on every install)
    mod/iron_rose.mod    the launcher descriptor, with the absolute path of that folder

Safety rules (the owner's): the game folder is never written, and no other mod is touched. The tool
refuses a user data folder that looks like the game install, refuses to replace a mod/iron_rose
folder it did not install (it leaves a marker file in every install), and refuses to overwrite an
iron_rose.mod that names another mod.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

MARKER = ".iron_rose_install"
MOD_NAME = "Iron Rose"
# Files that only the game install has; finding one means the path is the game folder.
GAME_FILES = ("hoi4.exe", "hoi4", "launcher-settings.json", "steam_appid.txt")


class InstallError(Exception):
    pass


def default_user_data() -> Path:
    env = os.environ.get("HOI4_USER_DATA")
    if env:
        return Path(env)
    return Path.home() / "Documents" / "Paradox Interactive" / "Hearts of Iron IV"


def check_user_data(user_data: Path) -> None:
    if not user_data.is_dir():
        raise InstallError(f"user data folder not found: {user_data}")
    lowered = [p.lower() for p in user_data.resolve().parts]
    if "steamapps" in lowered or any((user_data / f).exists() for f in GAME_FILES):
        raise InstallError(f"{user_data} looks like the game install, which is read-only to us; "
                           "give the user data folder (Documents/Paradox Interactive/Hearts of Iron IV)")


def descriptor_name(text: str) -> str | None:
    for line in text.splitlines():
        key, _, value = line.partition("=")
        if key.strip() == "name":
            return value.strip().strip('"')
    return None


def plan(user_data: Path, build: Path, name: str = "iron_rose") -> dict:
    """Check everything and return what install() would do; raises InstallError on any refusal."""
    check_user_data(user_data)
    if not (build / "descriptor.mod").is_file():
        raise InstallError(f"no build at {build}; run tools/package.py first")
    built_name = descriptor_name((build / "descriptor.mod").read_text(encoding="utf-8"))
    if built_name != MOD_NAME:
        raise InstallError(f"{build} is not an Iron Rose build (name={built_name!r})")
    mod_dir = user_data / "mod"
    target = mod_dir / name
    launcher = mod_dir / f"{name}.mod"
    if target.exists() and not (target / MARKER).is_file():
        raise InstallError(f"{target} exists and was not installed by this tool; it may be another mod "
                           "or a copy you made. Move it away or choose another --name")
    if launcher.exists():
        other = descriptor_name(launcher.read_text(encoding="utf-8", errors="replace"))
        if other != MOD_NAME:
            raise InstallError(f"{launcher} belongs to another mod ({other!r}); choose another --name")
    return {"mod_dir": mod_dir, "target": target, "launcher": launcher, "replace": target.exists()}


def launcher_text(build: Path, target: Path) -> str:
    desc = (build / "descriptor.mod").read_text(encoding="utf-8").rstrip("\n")
    lines = [ln for ln in desc.split("\n") if not ln.strip().startswith("path")]
    # The launcher reads an absolute path with forward slashes on every platform.
    return "\n".join(lines) + f'\npath="{target.resolve().as_posix()}"\n'


def git_commit(mod_root: Path) -> str:
    try:
        out = subprocess.run(["git", "-C", str(mod_root), "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, timeout=10)
        return out.stdout.strip() or "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def install(user_data: Path, build: Path, name: str = "iron_rose", dry_run: bool = False,
            commit: str = "unknown", out=print) -> int:
    try:
        p = plan(user_data, build, name)
    except InstallError as e:
        out(f"install: refused: {e}")
        return 2
    action = "replace" if p["replace"] else "create"
    out(f"install: {action} {p['target']}")
    out(f"install: write {p['launcher']}")
    if dry_run:
        out("install: dry run, nothing changed")
        return 0
    p["mod_dir"].mkdir(parents=True, exist_ok=True)
    if p["replace"]:
        shutil.rmtree(p["target"])
    shutil.copytree(build, p["target"])
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    (p["target"] / MARKER).write_text(f"Installed by tools/install.py\ncommit={commit}\ntime={stamp}\n",
                                      encoding="utf-8")
    p["launcher"].write_text(launcher_text(build, p["target"]), encoding="utf-8")
    files = sum(1 for _ in p["target"].rglob("*") if _.is_file())
    out(f"install: {files} file(s) installed (commit {commit}). Enable \"{MOD_NAME}\" in the launcher's "
        "playset, then start the game.")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--user-data", default=None, help="Hearts of Iron IV user data folder")
    ap.add_argument("--mod", default=str(TOOLS.parent), help="the mod repository (default: this one)")
    ap.add_argument("--name", default="iron_rose", help="folder name of the installed mod")
    ap.add_argument("--no-package", action="store_true", help="install the existing dist/ build as it is")
    ap.add_argument("--dry-run", action="store_true", help="check and report, change nothing")
    args = ap.parse_args(argv)

    mod_root = Path(args.mod).resolve()
    user_data = Path(args.user_data) if args.user_data else default_user_data()
    dist = mod_root / "dist"
    if not args.no_package and not args.dry_run:
        import package
        rc = package.build(mod_root, dist, args.name)
        if rc:
            print("install: packaging failed; nothing installed")
            return rc
    return install(user_data, dist / args.name, args.name, args.dry_run, git_commit(mod_root))


if __name__ == "__main__":
    sys.exit(main())
