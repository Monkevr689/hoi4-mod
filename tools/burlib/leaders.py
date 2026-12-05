"""Read docs/LEADERS_1954_1976.md: successions, start cabinets and commanders per country.

The file's format is described in its §2. Each country is a `### TAG · Name` heading followed by
`#### Successions`, `#### Start cabinet` and `#### Commanders` tables (any of them may be missing).
"""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass, field
from pathlib import Path

LEADERS_PATH = "docs/LEADERS_1954_1976.md"
START = dt.date(1954, 1, 1)
END = dt.date(1976, 12, 31)

ADVISOR_ROLES = ("political_advisor", "high_command", "army_chief", "navy_chief", "air_chief", "theorist")
COMMANDER_ROLES = ("field_marshal", "corps_commander", "navy_leader")
TRAITS = ("statesman", "treasury", "planner", "party_manager", "security_chief", "intelligence_chief",
          "defence_minister", "chief_of_staff", "army_chief", "navy_chief", "air_chief", "designer")

_COUNTRY = re.compile(r"^### ([A-Z][A-Z0-9]{2}) · (.+?)\s*$")
_TABLE = re.compile(r"^#### (Successions|Start cabinet|Commanders)\s*$")
_IDEOLOGY = re.compile(r"^`([a-z_]+)` / `([a-z_]+)`$")
_FICTIONAL = re.compile(r"\s*\*\(fictional\)\*\s*")
_TRAIT_ROW = re.compile(r"^\| `([a-z_]+)` \| ([^|]+?) \|")


@dataclass
class Succession:
    date: dt.date
    name: str
    born: int
    office: str
    party: str
    ruling: str
    sub_ideology: str
    shift: int
    cause: str
    line: int


@dataclass
class Advisor:
    name: str
    post: str
    role: str
    trait: str
    fictional: bool
    line: int


@dataclass
class Commander:
    name: str
    command: str
    role: str
    skill: int
    start: dt.date | None      # None: available from the start of the game
    fictional: bool
    line: int


@dataclass
class Country:
    tag: str
    name: str
    line: int
    successions: list[Succession] = field(default_factory=list)
    cabinet: list[Advisor] = field(default_factory=list)
    commanders: list[Commander] = field(default_factory=list)


class LeadersError(ValueError):
    pass


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _name(cell: str) -> tuple[str, bool]:
    fictional = bool(_FICTIONAL.search(cell))
    return _FICTIONAL.sub(" ", cell).strip(), fictional


def read_leaders(mod_root) -> dict[str, Country] | None:
    path = Path(mod_root) / LEADERS_PATH
    if not path.is_file():
        return None
    countries: dict[str, Country] = {}
    current, table, header = None, None, None
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        m = _COUNTRY.match(line)
        if m:
            if m.group(1) in countries:
                raise LeadersError(f"line {n}: {m.group(1)} appears twice")
            current = countries[m.group(1)] = Country(m.group(1), m.group(2), n)
            table = header = None
            continue
        if line.startswith("#"):
            m = _TABLE.match(line)
            table = m.group(1) if (m and current) else None
            header = None
            if line.startswith(("## ", "# ")):
                current = None
            continue
        if not table or not line.startswith("|"):
            continue
        cells = _cells(line)
        if header is None:
            header = cells
            continue
        if all(set(c) <= set("-: ") for c in cells):
            continue
        if len(cells) != len(header):
            raise LeadersError(f"line {n}: {len(cells)} cells, the header has {len(header)}")
        row = dict(zip(header, cells))
        try:
            if table == "Successions":
                ideo = _IDEOLOGY.match(row["Ideology"])
                if not ideo:
                    raise LeadersError(f"line {n}: ideology must be `group` / `sub-ideology`")
                current.successions.append(Succession(
                    dt.date.fromisoformat(row["Date"]), row["Leader"], int(row["Born"]), row["Office"],
                    row["Party"], ideo.group(1), ideo.group(2), int(row["Shift"]), row["Cause"], n))
            elif table == "Start cabinet":
                name, fictional = _name(row["Person"])
                current.cabinet.append(Advisor(name, row["Post on 1 January 1954"], row["Role"],
                                               row["Trait"], fictional, n))
            else:
                name, fictional = _name(row["Person"])
                start = None if row["From"] == "start" else dt.date.fromisoformat(row["From"])
                current.commanders.append(Commander(name, row["Command"], row["Role"], int(row["Skill"]),
                                                    start, fictional, n))
        except (KeyError, ValueError) as e:
            raise LeadersError(f"line {n}: {e}") from None
    return countries


def read_trait_names(mod_root) -> dict[str, str]:
    """Trait key -> display name, from the table in §3 (`| `key` | Name | Effect | Who |`)."""
    path = Path(mod_root) / LEADERS_PATH
    if not path.is_file():
        return {}
    names = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = _TRAIT_ROW.match(line.strip())
        if m and m.group(1) in TRAITS:
            names[m.group(1)] = m.group(2)
    return names


def problems(countries: dict[str, Country]) -> list[str]:
    """Format and consistency problems that do not need the rest of the mod."""
    out = []
    for c in countries.values():
        last = START
        for s in c.successions:
            if not START < s.date <= END:
                out.append(f"line {s.line}: {s.date} is outside 1954-01-02 .. 1976-12-31")
            if s.date < last:
                out.append(f"line {s.line}: successions of {c.tag} are not in date order")
            last = s.date
            if not 1850 < s.born < s.date.year - 20:
                out.append(f"line {s.line}: implausible year of birth {s.born}")
            if not 0 <= s.shift <= 60:
                out.append(f"line {s.line}: shift {s.shift} is outside 0..60")
        for a in c.cabinet:
            if a.role not in ADVISOR_ROLES:
                out.append(f"line {a.line}: unknown advisor role {a.role}")
            if a.trait not in TRAITS:
                out.append(f"line {a.line}: unknown trait {a.trait}")
        for k in c.commanders:
            if k.role not in COMMANDER_ROLES:
                out.append(f"line {k.line}: unknown commander role {k.role}")
            if not 1 <= k.skill <= 5:
                out.append(f"line {k.line}: skill {k.skill} is outside 1..5")
        leaders = {s.name for s in c.successions}
        for a in c.cabinet:
            if a.name in leaders and c.tag != "BUL":
                out.append(f"line {a.line}: {a.name} later leads {c.tag}; one role per person outside Bulgaria")
    return out
