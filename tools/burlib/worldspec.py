"""The 1954 world specification (docs/design/world_1954.md) and the ideology keys it uses
(docs/design/ideologies.md).

Read by the validator (checks/world.py) and, once the game version is verified, by the generator that
writes history/countries/ from the spec. Keys in the spec are short: `liberal` means `BUR_liberal`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

SPEC_PATH = "docs/design/world_1954.md"
IDEOLOGY_PATH = "docs/design/ideologies.md"
MAP_PATH = "docs/design/map.md"

COLUMNS = ("Tag", "Tag status", "Country", "Leader", "Ruling", "Sub-ideology", "Popularity",
           "Elections", "Bloc", "Notes")
TAG_STATUSES = ("vanilla", "verify", "new")
ELECTIONS = ("yes", "no")
BLOCS = ("NATO", "NATO leader", "Soviet bloc", "Soviet bloc leader", "none")

_IDEOLOGY_HEADING = re.compile(r"^##\s+\d+\.\s.*`BUR_([a-z0-9_]+)`\s*$")
_BUR_KEY = re.compile(r"`BUR_([a-z0-9_]+)`")
_POP_ENTRY = re.compile(r"^([a-z_]+)\s+(-?\d+)$")
_BACKTICK_TAG = re.compile(r"`([A-Z][A-Z0-9]{2})`")


@dataclass
class CountryRow:
    line: int        # 1-based line in the spec
    section: str     # the ### heading the table sits under
    tag: str
    status: str
    country: str
    leader: str
    ruling: str
    sub_ideology: str
    popularity_text: str
    elections: str
    bloc: str
    notes: str
    popularity: dict[str, int] = field(default_factory=dict)
    popularity_problems: list[str] = field(default_factory=list)


@dataclass
class Spec:
    rows: list[CountryRow]
    problems: list[tuple[int, str]]  # (line, message) for malformed tables and rows


def _cells(line: str) -> list[str]:
    inner = line.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|"):
        inner = inner[:-1]
    return [c.strip() for c in inner.split("|")]


def _is_separator(cells: list[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", c) for c in cells)


def parse_popularity(text: str) -> tuple[dict[str, int], list[str]]:
    """'agrarian 29, royalist 12' -> ({'agrarian': 29, 'royalist': 12}, problems)."""
    values: dict[str, int] = {}
    problems: list[str] = []
    for part in (p.strip() for p in text.split(",")):
        if not part:
            problems.append("empty entry")
            continue
        m = _POP_ENTRY.match(part)
        if not m:
            problems.append(f"'{part}' is not '<ideology> <number>'")
            continue
        key, value = m.group(1), int(m.group(2))
        if key in values:
            problems.append(f"'{key}' is listed twice")
            continue
        values[key] = value
    return values, problems


def read_spec(mod_root) -> Optional[Spec]:
    """Every country row of every table whose header is COLUMNS; None if the spec does not exist."""
    path = Path(mod_root) / SPEC_PATH
    if not path.is_file():
        return None
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    rows: list[CountryRow] = []
    problems: list[tuple[int, str]] = []
    section = ""
    in_table = False
    for n, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("#"):
            section = stripped.lstrip("#").strip()
            in_table = False
            continue
        if not stripped.startswith("|"):
            in_table = False
            continue
        cells = _cells(stripped)
        if not in_table:
            if len(cells) >= 2 and cells[0] == "Tag" and cells[1] == "Tag status":
                if tuple(cells) != COLUMNS:
                    problems.append((n, "country table header must be: " + " | ".join(COLUMNS)))
                in_table = True
            continue
        if _is_separator(cells):
            continue
        if len(cells) != len(COLUMNS):
            problems.append((n, f"row has {len(cells)} columns, the table has {len(COLUMNS)}"))
            continue
        row = CountryRow(n, section, *cells)
        row.popularity, row.popularity_problems = parse_popularity(row.popularity_text)
        rows.append(row)
    return Spec(rows, problems)


def read_ideologies(mod_root) -> Optional[dict[str, list[str]]]:
    """Short ideology key -> its short sub-ideology keys, from the '## N. Name — `BUR_key`' headings
    and the '**Sub-ideologies:**' paragraph under each. None if the document does not exist."""
    path = Path(mod_root) / IDEOLOGY_PATH
    if not path.is_file():
        return None
    result: dict[str, list[str]] = {}
    current: Optional[str] = None
    collecting = False
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        stripped = line.strip()
        m = _IDEOLOGY_HEADING.match(stripped)
        if m:
            current = m.group(1)
            result.setdefault(current, [])
            collecting = False
            continue
        if stripped.startswith("## "):
            current = None
            collecting = False
            continue
        if current is None:
            continue
        if stripped.startswith("**Sub-ideologies:**"):
            collecting = True
        elif not stripped:
            collecting = False
        if collecting:
            for key in _BUR_KEY.findall(stripped):
                if key not in result[current]:
                    result[current].append(key)
    return result


def read_registered_tags(mod_root) -> Optional[set[str]]:
    """Tags named in the first column of the tag table in docs/design/map.md §2 ('## 2. Tags')."""
    path = Path(mod_root) / MAP_PATH
    if not path.is_file():
        return None
    tags: set[str] = set()
    in_section = False
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            in_section = bool(re.match(r"##\s+2\.\s+Tags\b", stripped))
            continue
        if in_section and stripped.startswith("|"):
            cells = _cells(stripped)
            if cells:
                tags.update(_BACKTICK_TAG.findall(cells[0]))
    return tags
