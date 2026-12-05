"""Readers for map data: definition.csv, adjacencies.csv, railways, supply nodes, states and
strategic regions. Every reader returns plain data plus a list of (path, line, code, message)
problems; the checks decide what to report."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from burlib import pdx


@dataclass
class Province:
    id: int
    rgb: tuple
    type: str      # land | sea | lake
    coastal: str
    terrain: str
    continent: str
    line: int


@dataclass
class State:
    id: Optional[int]
    path: str
    line: int
    name: Optional[str]
    provinces: list[tuple[int, int]] = field(default_factory=list)  # (province, line)
    owner: Optional[str] = None
    owner_line: int = 0
    cores: list[tuple[str, int]] = field(default_factory=list)
    victory_points: list[tuple[int, int]] = field(default_factory=list)
    building_provinces: list[tuple[int, int]] = field(default_factory=list)
    source: str = "mod"


@dataclass
class Region:
    id: Optional[int]
    path: str
    line: int
    provinces: list[tuple[int, int]] = field(default_factory=list)
    source: str = "mod"


def _read_lines(path):
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        return fh.read().split("\n")


def read_definition(path, rel) -> tuple[dict[int, Province], list]:
    provs: dict[int, Province] = {}
    problems = []
    for no, raw in enumerate(_read_lines(path), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        cells = line.split(";")
        if len(cells) < 8:
            problems.append((rel, no, "MAP_DEFINITION", "expected 8 ';'-separated fields"))
            continue
        try:
            pid, r, g, b = (int(c) for c in cells[:4])
        except ValueError:
            problems.append((rel, no, "MAP_DEFINITION", "id and colour must be integers"))
            continue
        if pid in provs:
            problems.append((rel, no, "MAP_DEFINITION", f"province id {pid} appears twice"))
            continue
        provs[pid] = Province(pid, (r, g, b), cells[4].strip(), cells[5].strip(), cells[6].strip(),
                              cells[7].strip(), no)
    return provs, problems


@dataclass
class Adjacency:
    a: int
    b: int
    type: str
    through: int
    coords: tuple
    rule: str
    line: int


def read_adjacencies(path, rel) -> tuple[list[Adjacency], list]:
    out, problems = [], []
    for no, raw in enumerate(_read_lines(path), start=1):
        line = raw.strip()
        if not line or no == 1 and line.lower().startswith("from"):
            continue
        cells = line.split(";")
        if len(cells) < 9:
            problems.append((rel, no, "MAP_ADJACENCY", "expected at least 9 ';'-separated fields"))
            continue
        try:
            a, b = int(cells[0]), int(cells[1])
            through = int(cells[3]) if cells[3].strip() else -1
            coords = tuple(int(c) if c.strip() else -1 for c in cells[4:8])
        except ValueError:
            problems.append((rel, no, "MAP_ADJACENCY", "province ids and coordinates must be integers"))
            continue
        if a == -1 and b == -1:
            continue  # end-of-file sentinel line
        out.append(Adjacency(a, b, cells[2].strip(), through, coords, cells[8].strip(), no))
    return out, problems


def read_railways(path, rel) -> tuple[list[tuple[int, list[int]]], list]:
    """Each line: level count p1 p2 ... Returns [(line, provinces)]."""
    out, problems = [], []
    for no, raw in enumerate(_read_lines(path), start=1):
        parts = raw.split()
        if not parts:
            continue
        try:
            nums = [int(p) for p in parts]
        except ValueError:
            problems.append((rel, no, "MAP_RAILWAY", "railway lines contain integers only"))
            continue
        if len(nums) < 2 or nums[1] != len(nums) - 2:
            problems.append((rel, no, "MAP_RAILWAY", "province count does not match the provinces listed"))
            continue
        if nums[1] < 2:
            problems.append((rel, no, "MAP_RAILWAY", "a railway needs at least two provinces"))
        out.append((no, nums[2:]))
    return out, problems


def read_supply_nodes(path, rel) -> tuple[list[tuple[int, int]], list]:
    out, problems = [], []
    for no, raw in enumerate(_read_lines(path), start=1):
        parts = raw.split()
        if not parts:
            continue
        try:
            out.append((no, int(parts[1])))
        except (ValueError, IndexError):
            problems.append((rel, no, "MAP_SUPPLY", "expected '<level> <province>'"))
    return out, problems


def _int(text: str) -> Optional[int]:
    try:
        return int(text)
    except ValueError:
        return None


def read_state(root: pdx.Block, rel: str, source: str) -> list[State]:
    states = []
    for sp in root.get_all("state"):
        if not isinstance(sp.value, pdx.Block):
            continue
        b = sp.value
        st = State(_int(b.value("id") or ""), rel, sp.line, b.value("name"), source=source)
        pp = b.get("provinces")
        if pp is not None and isinstance(pp.value, pdx.Block):
            st.provinces = [(_int(s.text), s.line) for s in pp.value.scalars()]
        hist = b.block("history")
        if hist is not None:
            ow = hist.get("owner")
            if ow is not None and isinstance(ow.value, pdx.Scalar):
                st.owner, st.owner_line = ow.value.text, ow.line
            st.cores = [(p.value.text, p.line) for p in hist.get_all("add_core_of")
                        if isinstance(p.value, pdx.Scalar)]
            for vp in hist.get_all("victory_points"):
                if isinstance(vp.value, pdx.Block):
                    nums = list(vp.value.scalars())
                    if nums:
                        st.victory_points.append((_int(nums[0].text), vp.line))
            bl = hist.block("buildings")
            if bl is not None:
                for p in bl.pairs():
                    if _int(p.key) is not None and isinstance(p.value, pdx.Block):
                        st.building_provinces.append((int(p.key), p.line))
        states.append(st)
    return states


def read_region(root: pdx.Block, rel: str, source: str) -> list[Region]:
    out = []
    for rp in root.get_all("strategic_region"):
        if not isinstance(rp.value, pdx.Block):
            continue
        b = rp.value
        reg = Region(_int(b.value("id") or ""), rel, rp.line, source=source)
        pp = b.get("provinces")
        if pp is not None and isinstance(pp.value, pdx.Block):
            reg.provinces = [(_int(s.text), s.line) for s in pp.value.scalars()]
        out.append(reg)
    return out
