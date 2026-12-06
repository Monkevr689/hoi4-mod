#!/usr/bin/env python3
"""Save a copy of the game's error.log and sort its lines by who caused them.

    python tools/errorlog.py                      # save a copy, write a report, print a summary
    python tools/errorlog.py --log path/to/error.log --no-save

The log is read from <user data>/logs/error.log (user data: --user-data, $HOI4_USER_DATA, or
Documents/Paradox Interactive/Hearts of Iron IV). The copy and the report go to backups/logs/, which
git ignores: game logs are never committed.

Each line is put in one of three groups:
- ours: it names a file of this mod, or an ID or path with BUR_ / iron_rose;
- vanilla: it names a game file that is not ours. Some of these are still our doing (a vanilla
  file that refers to something the mod removed or replaced), so the report lists them by pattern;
- other: it names no file (engine messages, audio, graphics).
Repeated lines are counted once, with the number of times they appear.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

GAME_DIRS = ("common", "events", "history", "interface", "gfx", "localisation", "localization", "map",
             "music", "sound", "portraits", "gui", "tutorial", "script", "dlc")
# "[19:03:38][1954.1.1.12][persistent.cpp:48]: message" -> the brackets, then the message.
LINE = re.compile(r"^((?:\[[^\]]*\])+):?\s?(.*)$")
EXTENSIONS = ("txt", "gui", "gfx", "yml", "csv", "dds", "png", "tga", "bmp", "asset", "lua", "mod", "shader",
              "fx", "map", "anim", "xac", "ogg", "wav")
# A path to a game file: optional folders (spaces allowed, as in "Hearts of Iron IV"), a game folder,
# then anything up to a known extension ("history/countries/GER - Germany.txt").
PATH = re.compile(r"((?:[A-Za-z]:)?[\w .()'~-]*[\\/])*(?:%s)[\\/][^\"',;:\n]*?\.(?:%s)\b"
                  % ("|".join(GAME_DIRS), "|".join(EXTENSIONS)), re.I)
OUR_NAMES = re.compile(r"\bBUR_\w+|\bbur_\w+|iron_rose", re.I)


def default_user_data() -> Path:
    import install
    return install.default_user_data()


def relative_game_path(path: str) -> str:
    """'C:/.../mod/iron_rose/common/x.txt' or 'common\\x.txt' -> 'common/x.txt'."""
    p = path.replace("\\", "/")
    # Drop the install or user data root, then a mod folder inside user data.
    p = re.sub(r"(?i)^.*/hearts of iron iv/", "", p)
    p = re.sub(r"(?i)^mod/[^/]+/", "", p)
    if re.match(r"(?i)(?:%s)/" % "|".join(GAME_DIRS), p):
        return p
    m = re.search(r"(?:^|/)((?:%s)/.*)$" % "|".join(GAME_DIRS), p, re.I)
    return m.group(1) if m else p


def our_files(mod_root: Path) -> set[str]:
    files = set()
    for top in GAME_DIRS:
        d = mod_root / top
        if d.is_dir():
            files.update(str(f.relative_to(mod_root)).replace("\\", "/").lower() for f in d.rglob("*") if f.is_file())
    return files


def split_line(line: str) -> tuple[str, str]:
    """(source, message) without the time and date, so repeats compare equal."""
    m = LINE.match(line)
    if not m:
        return "", line.strip()
    brackets = re.findall(r"\[([^\]]*)\]", m.group(1))
    source = brackets[-1] if brackets else ""
    return source, m.group(2).strip()


def classify(lines, ours: set[str]):
    """Group the log's lines: {'ours': {file: Counter(message)}, 'vanilla': Counter, 'other': Counter}."""
    groups = {"ours": defaultdict(Counter), "vanilla": Counter(), "vanilla_files": defaultdict(set),
              "other": Counter()}
    for raw in lines:
        if not raw.strip():
            continue
        source, message = split_line(raw)
        paths = [relative_game_path(m.group(0)) for m in PATH.finditer(message)]
        mine = [p for p in paths if p.lower() in ours or OUR_NAMES.search(p)]
        if mine or OUR_NAMES.search(message):
            key = mine[0] if mine else "(no file; names one of our IDs)"
            groups["ours"][key][f"[{source}] {message}"] += 1
        elif paths:
            pattern = re.sub(r"\d+", "#", re.sub(r'"[^"]*"', '"…"', message))
            groups["vanilla"][f"[{source}] {pattern}"] += 1
            groups["vanilla_files"][f"[{source}] {pattern}"].add(paths[0])
        else:
            groups["other"][f"[{source}] {message}"] += 1
    return groups


def report(groups, log_name: str, top: int = 40) -> str:
    ours, vanilla, other = groups["ours"], groups["vanilla"], groups["other"]
    n_ours = sum(sum(c.values()) for c in ours.values())
    out = [f"# error.log triage: {log_name}", "",
           f"- ours: {n_ours} line(s) in {len(ours)} file(s)",
           f"- vanilla files: {sum(vanilla.values())} line(s), {len(vanilla)} pattern(s)",
           f"- no file named: {sum(other.values())} line(s), {len(other)} distinct", ""]
    out += ["## Ours, by file", ""]
    for path in sorted(ours):
        out.append(f"### {path}")
        for msg, n in ours[path].most_common():
            out.append(f"- ({n}×) {msg}")
        out.append("")
    out += ["## Vanilla files, by pattern (check whether our changes cause them)", ""]
    for msg, n in vanilla.most_common(top):
        files = sorted(groups["vanilla_files"][msg])
        example = f" — e.g. {files[0]}" + (f" (+{len(files) - 1} more)" if len(files) > 1 else "")
        out.append(f"- ({n}×) {msg}{example}")
    if len(vanilla) > top:
        out.append(f"- … {len(vanilla) - top} more pattern(s)")
    out += ["", "## No file named", ""]
    for msg, n in other.most_common(top):
        out.append(f"- ({n}×) {msg}")
    if len(other) > top:
        out.append(f"- … {len(other) - top} more")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--user-data", default=None, help="Hearts of Iron IV user data folder")
    ap.add_argument("--log", default=None, help="the error.log to read (default: <user data>/logs/error.log)")
    ap.add_argument("--mod", default=str(TOOLS.parent), help="the mod repository (default: this one)")
    ap.add_argument("--no-save", action="store_true", help="do not keep a copy of the log")
    args = ap.parse_args(argv)

    mod_root = Path(args.mod).resolve()
    log = Path(args.log) if args.log else (Path(args.user_data) if args.user_data else default_user_data()) / "logs" / "error.log"
    if not log.is_file():
        print(f"errorlog: no log at {log}")
        return 2
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    groups = classify(lines, our_files(mod_root))
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    keep = mod_root / "backups" / "logs"
    keep.mkdir(parents=True, exist_ok=True)
    if not args.no_save:
        shutil.copy2(log, keep / f"error_{stamp}.log")
    rpath = keep / f"error_{stamp}_report.md"
    text = report(groups, log.name)
    rpath.write_text(text, encoding="utf-8")
    print("\n".join(text.splitlines()[:5]))
    print(f"errorlog: report {rpath}" + ("" if args.no_save else f"; copy error_{stamp}.log beside it"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
