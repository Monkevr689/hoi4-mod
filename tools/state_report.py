#!/usr/bin/env python3
"""List every state with its owner on a date, and flag what does not fit the 1954 world.

Reads the state history files the game would load (the mod's own, plus the installed game's unless the
mod replaces them with `replace_path` or a file of the same name), applies every dated history block up
to the date (default 1954.1.1), and writes one row per state: owner, controller, cores, claims and
flags. Country capitals come from `history/countries`.

Flags (an `!` marks the ones that must be fixed before Stage 1 is finished):

  ! OWNER_NOT_IN_SPEC     the owner is not a country of docs/design/world_1954.md (a 1936 leftover)
  ! CONTROLLER_DIFFERS    someone else controls the state (an occupation or a war)
  ! EXPECTED_OWNER        docs/design/states_1954.md expects another owner for this state
  ! CAPITAL_NOT_OWNED     a country's capital lies in a state it does not own
  ! SPEC_COUNTRY_LANDLESS a country of the spec owns no state
    CORE_NOT_IN_SPEC      a core of a tag that does not exist in 1954
    CLAIM_NOT_IN_SPEC     a claim by a tag that does not exist in 1954

The game's start-of-game scripts (BUR_setup_world_fixes) are not applied: the report shows the history
files, which is what Stage 1 replaces. Exit status 1 with --strict when a `!` flag is present.

Usage: python3 tools/state_report.py [--vanilla PATH] [--date 1954.1.1] [--out FILE] [--strict]
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

from burlib import pdx, worldspec  # noqa: E402
from burlib.loc import read_loc  # noqa: E402
from burlib.project import Project  # noqa: E402

ROOT = TOOLS.parent
EXPECTED_PATH = "docs/design/states_1954.md"
SERIOUS = ("OWNER_NOT_IN_SPEC", "CONTROLLER_DIFFERS", "EXPECTED_OWNER", "CAPITAL_NOT_OWNED",
           "SPEC_COUNTRY_LANDLESS")
_DATE = re.compile(r"^(\d{1,4})\.(\d{1,2})\.(\d{1,2})$")
_TAG_FILE = re.compile(r"^([A-Z][A-Z0-9]{2})\s*-")


def parse_date(text: str):
    m = _DATE.match(text.strip())
    return tuple(int(g) for g in m.groups()) if m else None


@dataclass
class StateRow:
    id: int
    name: str
    path: str
    source: str
    owner: str | None = None
    controller: str | None = None
    cores: list[str] = field(default_factory=list)
    claims: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)


def _apply(block: pdx.Block, row: StateRow) -> None:
    """Apply one history block (top level or dated) in file order."""
    for p in block.pairs():
        if not isinstance(p.value, pdx.Scalar):
            continue
        v = p.value.text
        if p.key == "owner":
            row.owner = v
        elif p.key == "controller":
            row.controller = v
        elif p.key == "add_core_of" and v not in row.cores:
            row.cores.append(v)
        elif p.key == "remove_core_of" and v in row.cores:
            row.cores.remove(v)
        elif p.key == "add_claim_by" and v not in row.claims:
            row.claims.append(v)
        elif p.key == "remove_claim_by" and v in row.claims:
            row.claims.remove(v)


def resolve_history(hist: pdx.Block, row: StateRow, date) -> None:
    """Top-level entries first, then dated blocks up to `date` in date order (as the game does)."""
    row.controller = None
    _apply(hist, row)
    dated = []
    for p in hist.pairs():
        d = parse_date(p.key)
        if d is not None and isinstance(p.value, pdx.Block) and d <= date:
            dated.append((d, p.value))
    for _d, blk in sorted(dated, key=lambda x: x[0]):
        _apply(blk, row)


def read_states(project: Project, date) -> list[StateRow]:
    rows = []
    for rel, path, src in project.files("history/states", (".txt",), source="both"):
        res, _enc = pdx.parse_file(path)
        for sp in res.root.get_all("state"):
            if not isinstance(sp.value, pdx.Block):
                continue
            b = sp.value
            try:
                sid = int(b.value("id") or "")
            except ValueError:
                continue
            row = StateRow(sid, b.value("name") or f"STATE_{sid}", rel, src)
            hist = b.block("history")
            if hist is not None:
                resolve_history(hist, row, date)
            if row.controller is None:
                row.controller = row.owner
            rows.append(row)
    return sorted(rows, key=lambda r: r.id)


def read_capitals(project: Project, date) -> dict[str, int]:
    caps = {}
    for rel, path, _src in project.files("history/countries", (".txt",), source="both"):
        m = _TAG_FILE.match(rel.rsplit("/", 1)[-1])
        if not m:
            continue
        res, _enc = pdx.parse_file(path)
        cap = res.root.value("capital")
        dated = sorted(((parse_date(p.key), p.value) for p in res.root.pairs()
                        if parse_date(p.key) and isinstance(p.value, pdx.Block) and parse_date(p.key) <= date),
                       key=lambda x: x[0])
        for _d, blk in dated:
            cap = blk.value("capital") or cap
        if cap and cap.isdigit():
            caps[m.group(1)] = int(cap)
    return caps


def read_expected(mod_root: Path) -> dict[int, str]:
    """`| <state id> | ... |` rows of any table with an `Owner 1954` column."""
    path = mod_root / EXPECTED_PATH
    if not path.is_file():
        return {}
    out, col = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")] if line.startswith("|") else None
        if cells is None:
            col = None
            continue
        if "Owner 1954" in cells:
            col = cells.index("Owner 1954")
            continue
        if col is not None and cells and cells[0].isdigit() and len(cells) > col:
            out[int(cells[0])] = cells[col]
    return out


def state_names(project: Project) -> dict[str, str]:
    names = {}
    for rel, path, _src in project.files("localisation", (".yml",), source="both"):
        low = rel.lower()
        if "english" not in low or "state" not in low.rsplit("/", 1)[-1]:
            continue
        for e in read_loc(str(path), rel, strict=False).entries:
            if e.key.startswith("STATE_"):
                names[e.key] = e.value
    return names


def flag(rows, spec_tags: set[str], expected, capitals) -> list[str]:
    """Set row flags; return report-level messages."""
    owned = {}
    for r in rows:
        owned.setdefault(r.owner, []).append(r.id)
        if r.owner and spec_tags and r.owner not in spec_tags:
            r.flags.append("OWNER_NOT_IN_SPEC")
        if r.controller and r.controller != r.owner:
            r.flags.append("CONTROLLER_DIFFERS")
        if r.id in expected and expected[r.id] != r.owner:
            r.flags.append(f"EXPECTED_OWNER {expected[r.id]}")
        if spec_tags:
            for c in r.cores:
                if c not in spec_tags:
                    r.flags.append(f"CORE_NOT_IN_SPEC {c}")
            for c in r.claims:
                if c not in spec_tags:
                    r.flags.append(f"CLAIM_NOT_IN_SPEC {c}")
    by_id = {r.id: r for r in rows}
    notes = []
    for tag, cap in sorted(capitals.items()):
        if tag not in owned:
            continue
        st = by_id.get(cap)
        if st is not None and st.owner != tag:
            st.flags.append(f"CAPITAL_NOT_OWNED {tag}")
    for tag in sorted(spec_tags):
        if tag not in owned:
            notes.append(f"SPEC_COUNTRY_LANDLESS {tag}")
    return notes


def render(rows, notes, names, date, has_vanilla, spec_count) -> str:
    out = [f"# States on {'.'.join(map(str, date))}", ""]
    if not has_vanilla:
        out += ["**The game folder was not given (`--vanilla` or `HOI4_VANILLA`)**: only the mod's own state",
                "files are listed, so this report is incomplete.", ""]
    out += [f"{len(rows)} states; {spec_count} countries in the 1954 spec. Flags marked `!` must be fixed.", ""]
    serious = [r for r in rows if any(f.split()[0] in SERIOUS for f in r.flags)]
    out += [f"- States with a `!` flag: **{len(serious)}**", f"- Report-level notes: **{len(notes)}**", ""]
    for n in notes:
        out.append(f"- ! {n}")
    if notes:
        out.append("")
    out += ["| ID | State | Owner | Controller | Cores | Claims | Flags | File |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        fl = "; ".join(("! " if f.split()[0] in SERIOUS else "") + f for f in r.flags)
        name = names.get(r.name, r.name)
        out.append(f"| {r.id} | {name} | {r.owner or '—'} | {r.controller or '—'} | {' '.join(r.cores)} | "
                   f"{' '.join(r.claims)} | {fl} | {r.source}: {r.path} |")
    owners = {}
    for r in rows:
        owners.setdefault(r.owner or "—", 0)
        owners[r.owner or "—"] += 1
    out += ["", "## States per owner", "", "| Owner | States |", "|---|---|"]
    out += [f"| {t} | {n} |" for t, n in sorted(owners.items(), key=lambda x: (-x[1], x[0]))]
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--vanilla", default=os.environ.get("HOI4_VANILLA"), help="the installed game folder")
    ap.add_argument("--mod", default=str(ROOT), help=argparse.SUPPRESS)
    ap.add_argument("--date", default="1954.1.1")
    ap.add_argument("--out", help="write the report to this file instead of printing it")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any `!` flag is present")
    args = ap.parse_args(argv)
    date = parse_date(args.date)
    if date is None:
        ap.error("--date must look like 1954.1.1")
    mod_root = Path(args.mod)
    project = Project(mod_root, args.vanilla)
    spec = worldspec.read_spec(mod_root)
    spec_tags = {r.tag for r in spec.rows} if spec else set()
    rows = read_states(project, date)
    notes = flag(rows, spec_tags, read_expected(mod_root), read_capitals(project, date))
    text = render(rows, notes, state_names(project), date, project.has_vanilla, len(spec_tags))
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"state_report: {len(rows)} states -> {args.out}")
    else:
        sys.stdout.write(text)
    serious = notes or any(f.split()[0] in SERIOUS for r in rows for f in r.flags)
    return 1 if (args.strict and serious) else 0


if __name__ == "__main__":
    sys.exit(main())
