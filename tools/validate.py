#!/usr/bin/env python3
"""Iron Rose master validator.

    python3 tools/validate.py                      # check the mod (this repository)
    python3 tools/validate.py --vanilla "C:/.../Hearts of Iron IV"
    python3 tools/validate.py --strict --verbose

The vanilla path can also come from the HOI4_VANILLA environment variable. Without it, names that
are not ours (no BUR_ prefix) cannot be looked up; they are counted and listed with --verbose.
The vanilla folder is only ever read.

Exit code: 0 clean, 1 errors (or warnings with --strict), 2 bad usage.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

from burlib.index import Index  # noqa: E402
from burlib.project import Project, load_config  # noqa: E402
from burlib.report import Report  # noqa: E402
import checks  # noqa: E402
from mapcheck import checks as map_checks  # noqa: E402


def run(mod_root, vanilla_root=None, config=None, only=None, map_mode="auto") -> Report:
    """Run every check and return the report. Used by the CLI and by the tests."""
    cfg = config if config is not None else load_config()
    report = Report()
    project = Project(mod_root, vanilla_root, cfg)
    index = Index(project, report).build()
    for name, fn in checks.ALL:
        if only and name not in only:
            continue
        fn(project, index, report)
    if (not only or "map" in only) and map_mode != "off":
        map_checks.run(project, index, report, full=(map_mode == "full"))
    report.apply_accepted(cfg.get("accepted", []))
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mod", default=str(TOOLS.parent), help="mod folder (default: this repository)")
    ap.add_argument("--vanilla", default=os.environ.get("HOI4_VANILLA"),
                    help="Hearts of Iron IV install folder (read-only); default $HOI4_VANILLA")
    ap.add_argument("--config", default=None, help="config file (default tools/validate_config.json)")
    ap.add_argument("--only", action="append",
                    help="run only these checks: " + ", ".join(n for n, _ in checks.ALL) + ", map")
    ap.add_argument("--map", choices=("auto", "full", "off"), default="auto",
                    help="map checks: auto (state and region data; bitmap checks if map files changed), "
                         "full (always read provinces.bmp), off")
    ap.add_argument("--strict", action="store_true", help="warnings also fail")
    ap.add_argument("--verbose", "-v", action="store_true",
                    help="also show info, accepted issues and names that could not be looked up")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args(argv)

    if args.vanilla and not Path(args.vanilla).is_dir():
        print(f"vanilla folder not found: {args.vanilla}", file=sys.stderr)
        return 2
    if args.vanilla and Path(args.vanilla).resolve() == Path(args.mod).resolve():
        print("the vanilla folder and the mod folder are the same", file=sys.stderr)
        return 2

    started = time.time()
    cfg = load_config(args.config)
    report = run(args.mod, args.vanilla, cfg, only=args.only, map_mode=args.map)
    elapsed = time.time() - started

    if args.json:
        json.dump({"issues": [i.__dict__ for i in report.sorted()],
                   "unresolved": {k: sorted(v) for k, v in report.external.items()},
                   "notes": report.notes}, sys.stdout, indent=1)
        print()
    else:
        for issue in report.sorted():
            if issue.severity == "info" or issue.accepted:
                if args.verbose:
                    print(issue.format())
                continue
            print(issue.format())
        for note in report.notes:
            print(f"note: {note}")
        unresolved = sum(len(v) for v in report.external.values())
        if unresolved:
            if args.verbose:
                for kind, names in sorted(report.external.items()):
                    print(f"unresolved {kind} ({len(names)}): {', '.join(sorted(names))}")
            else:
                print(f"note: {unresolved} name(s) without the BUR_ prefix could not be checked "
                      "without vanilla files (--vanilla); --verbose lists them")
        if not args.vanilla:
            print("note: vanilla files not given; only our own (BUR_) names were checked")
        errors, warnings = report.count("error"), report.count("warning")
        accepted = sum(1 for i in report.issues if i.accepted)
        print(f"validate: {errors} error(s), {warnings} warning(s)"
              + (f", {accepted} accepted" if accepted else "") + f" in {elapsed:.1f}s")

    failed = report.count("error") > 0 or (args.strict and report.count("warning") > 0)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
