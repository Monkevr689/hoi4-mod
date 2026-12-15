#!/usr/bin/env python3
"""Check the structure of the 1954 territory data (no game files needed).

    python3 tools/territory_lint.py [--mod PATH]

Reads tools/data/territory_1954/*.json and tools/data/economy_1954.json and reports every problem of
shape, tag or duplicate id (tools/burlib/territory_schema.py; the format is in
tools/data/territory_1954/README.md). Exit status 1 if any problem is found.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

from burlib import territory_schema  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--mod", default=str(TOOLS.parent), help="mod root (default: the repository)")
    args = ap.parse_args(argv)
    data, problems = territory_schema.validate(Path(args.mod))
    _eco, eco_problems = territory_schema.validate_economy(Path(args.mod))
    problems += eco_problems
    for where, message in problems:
        print(f"{where}: {message}")
    rules = sum(len(d.get("rules", [])) for d in data.values())
    splits = sum(len(d.get("splits", [])) for d in data.values())
    defaults = sum(len(d.get("defaults", [])) for d in data.values())
    capitals = sum(len(d.get("capitals", [])) for d in data.values())
    print(f"territory_lint: {len(data)} file(s), {defaults} default(s), {rules} rule(s), {splits} split(s), "
          f"{capitals} capital(s), {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
