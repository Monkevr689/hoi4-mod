#!/usr/bin/env python3
"""Stage 1 check: is the world the game loads from its history files the world of 1 January 1954?

Reads what the game would load (the mod's files, plus the installed game's unless replaced or overridden
by name; tools/burlib/project.py), applies every dated history block up to the date, and checks:

  VANILLA_HISTORY_LOADS  a game file still loads in history/countries, states, units, general or
                         diplomacy (with the game files); or NOT_PROVEN without them, unless the folder
                         is replaced with `replace_path`
  NO_OWNER               a state has no owner
  TWO_DEFINITIONS        a state ID is defined in more than one loaded file (two owners are possible)
  PROVINCE_TWO_STATES    a province is listed in more than one state
  COUNTRY_NOT_1954       a state's owner is not a country of docs/design/world_1954.md (a 1936 leftover)
  NO_HISTORY             a country that owns land has no history file
  NO_CAPITAL / CAPITAL_NOT_OWNED
  NO_LEADER              a country that owns land has no leader for its ruling party: no recruited
                         character, and no create_country_leader, with a country_leader role in an
                         ideology of that party
  NO_RULING_PARTY        a country that owns land sets no ruling party
  WAR_AT_START           a declare_war_on in history (the spec has no engine wars in 1954)
  FACTION                a faction that is not the spec's NATO, or NATO with the wrong members
  FOCUS_IN_HISTORY       a complete_national_focus in history (the "unknown focus" errors)

It prints a summary and the problems; --out writes the full report with every state's owner. With
--previews DIR it renders world.png, europe.png and balkans.png by owner from map/provinces.bmp and
map/definition.csv (needs Pillow and numpy, and the map files from the mod or the game).

    python3 tools/world_check.py [--vanilla PATH] [--date 1954.1.1] [--out FILE] [--previews DIR]

Exit status 1 if any problem is found. The installed game is only read.
"""

from __future__ import annotations

import argparse
import colorsys
import hashlib
import os
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

from burlib import pdx, worldspec  # noqa: E402
from burlib.project import Project  # noqa: E402
from mapcheck.data import read_definition, read_state  # noqa: E402
from state_report import parse_date, read_states  # noqa: E402

HISTORY_DIRS = ("history/countries", "history/states", "history/units", "history/general", "history/diplomacy")
TAG_FILE = re.compile(r"^([A-Z][A-Z0-9]{2})\s*-")
# Crops of the previews: tags whose capitals frame Europe, tags whose land frames the Balkans.
EUROPE_CAPITALS = ("POR", "IRE", "ENG", "NOR", "FIN", "SOV", "TUR", "GRE", "SPR", "ITA")
BALKAN_LAND = ("BUL", "YUG", "GRE", "ALB")


@dataclass
class Country:
    tag: str
    files: list[str] = field(default_factory=list)
    capital: int | None = None
    ruling: str | None = None
    recruited: list[str] = field(default_factory=list)
    leader_ideologies: list[str] = field(default_factory=list)   # from create_country_leader
    wars: list[str] = field(default_factory=list)
    factions: list[str] = field(default_factory=list)            # create_faction names
    joins: list[str] = field(default_factory=list)               # add_to_faction targets
    focuses: list[str] = field(default_factory=list)


@dataclass
class Problem:
    code: str
    where: str
    message: str


def _blocks_to_date(root: pdx.Block, date):
    """The top level, then dated blocks up to `date` in date order (as the game applies them)."""
    yield root
    dated = [(parse_date(p.key), p.value) for p in root.pairs()
             if parse_date(p.key) and isinstance(p.value, pdx.Block) and parse_date(p.key) <= date]
    for _d, blk in sorted(dated, key=lambda x: x[0]):
        yield blk


def _scalar(v) -> str | None:
    return v.text if isinstance(v, pdx.Scalar) else None


def read_countries(project: Project, date) -> dict[str, Country]:
    out: dict[str, Country] = {}
    for rel, path, _src in project.files("history/countries", (".txt",), source="both", recursive=False):
        m = TAG_FILE.match(rel.rsplit("/", 1)[-1])
        if not m:
            continue
        c = out.setdefault(m.group(1), Country(m.group(1)))
        c.files.append(rel)
        res, _enc = pdx.parse_file(path)
        for blk in _blocks_to_date(res.root, date):
            for p in blk.pairs():
                v = _scalar(p.value)
                if p.key == "capital" and v and v.isdigit():
                    c.capital = int(v)
                elif p.key == "set_politics" and isinstance(p.value, pdx.Block):
                    c.ruling = p.value.value("ruling_party") or c.ruling
                elif p.key == "recruit_character" and v:
                    c.recruited.append(v)
                elif p.key == "create_country_leader" and isinstance(p.value, pdx.Block):
                    ideo = p.value.value("ideology")
                    if ideo:
                        c.leader_ideologies.append(ideo)
                elif p.key == "declare_war_on":
                    target = v or (p.value.value("target") if isinstance(p.value, pdx.Block) else None)
                    c.wars.append(target or "?")
                elif p.key == "create_faction" and v:
                    c.factions.append(v)
                elif p.key == "add_to_faction" and v:
                    c.joins.append(v)
                elif p.key == "complete_national_focus" and v:
                    c.focuses.append(v)
    return out


def read_leader_roles(project: Project) -> dict[str, list[str]]:
    """Character ID -> the ideologies of its country_leader roles (common/characters)."""
    roles: dict[str, list[str]] = {}
    for _rel, path, _src in project.files("common/characters", (".txt",), source="both"):
        res, _enc = pdx.parse_file(path)
        for top in res.root.get_all("characters"):
            if not isinstance(top.value, pdx.Block):
                continue
            for ch in top.value.pairs():
                if isinstance(ch.value, pdx.Block):
                    roles[ch.key] = [cl.value.value("ideology") for cl in ch.value.get_all("country_leader")
                                     if isinstance(cl.value, pdx.Block) and cl.value.value("ideology")]
    return roles


def read_ideology_groups(project: Project) -> dict[str, str]:
    """Sub-ideology -> ideology (common/ideologies)."""
    groups: dict[str, str] = {}
    for _rel, path, _src in project.files("common/ideologies", (".txt",), source="both"):
        res, _enc = pdx.parse_file(path)
        for top in res.root.get_all("ideologies"):
            if not isinstance(top.value, pdx.Block):
                continue
            for ideo in top.value.pairs():
                if isinstance(ideo.value, pdx.Block):
                    groups[ideo.key] = ideo.key
                    types = ideo.value.block("types")
                    for sub in (types.pairs() if types is not None else []):
                        groups[sub.key] = ideo.key
    return groups


def read_state_provinces(project: Project) -> dict[int, list[int]]:
    out: dict[int, list[int]] = defaultdict(list)
    for rel, path, src in project.files("history/states", (".txt",), source="both"):
        res, _enc = pdx.parse_file(path)
        for st in read_state(res.root, rel, src):
            if st.id is not None:
                out[st.id] += [p for p, _line in st.provinces if p is not None]
    return out


def check(project: Project, date) -> tuple[list[Problem], list, dict[str, Country]]:
    problems: list[Problem] = []

    for folder in HISTORY_DIRS:
        if project.has_vanilla:
            loading = [r for r in project.vanilla_files if r.startswith(folder + "/")]
            if loading:
                problems.append(Problem("VANILLA_HISTORY_LOADS", folder,
                                        f"{len(loading)} game file(s) still load, e.g. {loading[0]}"))
        elif folder not in project.replaced_dirs:
            problems.append(Problem("NOT_PROVEN", folder, "the game's files were not readable and the folder "
                                    "is not replaced, so game files may load here"))

    rows = read_states(project, date)
    by_id = defaultdict(list)
    for r in rows:
        by_id[r.id].append(r)
    for sid, rs in sorted(by_id.items()):
        if len(rs) > 1:
            problems.append(Problem("TWO_DEFINITIONS", f"state {sid}",
                                    "defined in " + ", ".join(f"{r.path} (owner {r.owner})" for r in rs)))
    seen: dict[int, int] = {}
    for sid, provs in sorted(read_state_provinces(project).items()):
        for p in provs:
            if p in seen and seen[p] != sid:
                problems.append(Problem("PROVINCE_TWO_STATES", f"province {p}", f"in states {seen[p]} and {sid}"))
            seen.setdefault(p, sid)

    spec = worldspec.read_spec(project.mod_root)
    spec_rows = {r.tag: r for r in spec.rows} if spec else {}
    countries = read_countries(project, date)
    roles = read_leader_roles(project)
    groups = read_ideology_groups(project)

    owners = defaultdict(list)
    for r in rows:
        if r.owner is None:
            problems.append(Problem("NO_OWNER", f"state {r.id}", f"{r.path} sets no owner"))
            continue
        owners[r.owner].append(r.id)
    for tag, states in sorted(owners.items()):
        if spec_rows and tag not in spec_rows:
            problems.append(Problem("COUNTRY_NOT_1954", tag, f"owns {len(states)} state(s) "
                                    f"({', '.join(map(str, states[:6]))}) but is not a country of 1954"))
        c = countries.get(tag)
        if c is None:
            problems.append(Problem("NO_HISTORY", tag, "owns land but has no history file"))
            continue
        if c.capital is None:
            problems.append(Problem("NO_CAPITAL", tag, "no capital in its history"))
        elif c.capital not in states:
            problems.append(Problem("CAPITAL_NOT_OWNED", tag, f"capital {c.capital} is not one of its states"))
        if c.ruling is None:
            problems.append(Problem("NO_RULING_PARTY", tag, "no set_politics ruling_party"))
        else:
            ideologies = [i for ch in c.recruited for i in roles.get(ch, [])] + c.leader_ideologies
            if not any(groups.get(i, i) == c.ruling for i in ideologies):
                problems.append(Problem("NO_LEADER", tag, f"no leader for its ruling party {c.ruling}"))

    for tag, c in sorted(countries.items()):
        for w in c.wars:
            problems.append(Problem("WAR_AT_START", tag, f"declares war on {w} (no engine wars in 1954)"))
        for f in c.focuses:
            problems.append(Problem("FOCUS_IN_HISTORY", tag, f"completes the focus {f}"))
    problems += check_factions(countries, spec_rows)
    return problems, rows, countries


def check_factions(countries: dict[str, Country], spec_rows) -> list[Problem]:
    """docs/design/world_1954.md §2: NATO is the only engine faction at the start."""
    out = []
    leaders = [(tag, name) for tag, c in countries.items() for name in c.factions]
    nato_leader = [t for t, r in spec_rows.items() if r.bloc.lower() == "nato leader"]
    nato = {t for t, r in spec_rows.items() if r.bloc.lower().startswith("nato")}
    for tag, name in leaders:
        if tag not in nato_leader:
            out.append(Problem("FACTION", tag, f"creates the faction {name}; only NATO exists at the start"))
    if spec_rows and nato_leader and not any(t in nato_leader for t, _n in leaders):
        out.append(Problem("FACTION", nato_leader[0], "NATO is not created in history"))
    members = {tag for tag, c in countries.items() for target in c.joins if target in nato_leader}
    members |= {t for t, _n in leaders if t in nato_leader}
    if nato and members:
        for t in sorted(nato - members):
            out.append(Problem("FACTION", t, "should be in NATO at the start"))
        for t in sorted(members - nato):
            out.append(Problem("FACTION", t, "is in NATO but the spec does not put it there"))
    for tag, c in countries.items():
        for target in c.joins:
            if target not in nato_leader:
                out.append(Problem("FACTION", tag, f"joins the faction of {target}; only NATO exists at the start"))
    return out


# --- previews ----------------------------------------------------------------------------------------------
def country_colours(project: Project) -> dict[str, tuple[int, int, int]]:
    """Map colours: common/countries/colors.txt, else the country file named in common/country_tags."""

    def colour(block) -> tuple | None:
        p = block.get("color")
        if p is None or not isinstance(p.value, pdx.Block):
            return None
        nums = [float(s.text) for s in p.value.scalars() if re.fullmatch(r"-?\d+(\.\d+)?", s.text)]
        if len(nums) < 3:
            return None
        kind = (p.value.tag or "rgb").lower()     # `color = rgb { }`, `hsv { }`, `hsv360 { }` or `{ }`
        if kind in ("hsv", "hsv360"):
            h, s, v = nums[:3] if kind == "hsv" else (nums[0] / 360, nums[1] / 100, nums[2] / 100)
            r, g, b = colorsys.hsv_to_rgb(h, s, v)
            return (round(r * 255), round(g * 255), round(b * 255))
        return tuple(int(n) for n in nums[:3])

    out = {}
    files = {}
    for _rel, path, _src in project.files("common/country_tags", (".txt",), source="both"):
        res, _enc = pdx.parse_file(path)
        for p in res.root.pairs():
            if re.fullmatch(r"[A-Z][A-Z0-9]{2}", p.key) and isinstance(p.value, pdx.Scalar):
                files[p.key] = "common/" + p.value.text.strip('"')
    for tag, rel in files.items():
        where, actual = project.find_file(rel)
        if where:
            pool = project.mod_files if where == "mod" else project.vanilla_files
            res, _enc = pdx.parse_file(pool[actual])
            c = colour(res.root)
            if c:
                out[tag] = c
    where, actual = project.find_file("common/countries/colors.txt")
    if where:
        pool = project.mod_files if where == "mod" else project.vanilla_files
        res, _enc = pdx.parse_file(pool[actual])
        for p in res.root.pairs():
            if isinstance(p.value, pdx.Block):
                c = colour(p.value)
                if c:
                    out[p.key] = c
    return out


def _fallback_colour(tag: str) -> tuple[int, int, int]:
    h = hashlib.sha1(tag.encode()).digest()
    return (60 + h[0] % 150, 60 + h[1] % 150, 60 + h[2] % 150)


def render_previews(project: Project, rows, countries, out_dir: Path) -> list[str]:
    """world.png, europe.png and balkans.png coloured by owner. Returns the files written."""
    import numpy as np
    from PIL import Image

    bmp_where, bmp_rel = project.find_file("map/provinces.bmp")
    def_where, def_rel = project.find_file("map/definition.csv")
    if not bmp_where or not def_where:
        raise FileNotFoundError("map/provinces.bmp and map/definition.csv are in neither the mod nor the game")
    pool = lambda w: project.mod_files if w == "mod" else project.vanilla_files  # noqa: E731
    provinces, _probs = read_definition(pool(def_where)[def_rel], def_rel)
    img = np.asarray(Image.open(pool(bmp_where)[bmp_rel]).convert("RGB"), dtype=np.uint32)
    keys = (img[..., 0] << 16) | (img[..., 1] << 8) | img[..., 2]

    owner_of_state = {r.id: r.owner for r in rows}
    owner_of_prov = {}
    for sid, provs in read_state_provinces(project).items():
        for p in provs:
            owner_of_prov[p] = owner_of_state.get(sid)
    colours = country_colours(project)
    lut_keys, lut_vals = [], []
    for pid, prov in provinces.items():
        key = (prov.rgb[0] << 16) | (prov.rgb[1] << 8) | prov.rgb[2]
        owner = owner_of_prov.get(pid)
        if prov.type in ("sea", "lake"):
            val = (22, 30, 38)
        elif owner:
            val = colours.get(owner) or _fallback_colour(owner)
        else:
            val = (70, 70, 70)
        lut_keys.append(key)
        lut_vals.append(val)
    order = np.argsort(lut_keys)
    sk = np.asarray(lut_keys, dtype=np.uint32)[order]
    sv = np.asarray(lut_vals, dtype=np.uint8)[order]
    idx = np.clip(np.searchsorted(sk, keys), 0, len(sk) - 1)
    found = sk[idx] == keys
    out = np.where(found[..., None], sv[idx], np.uint8(255)).astype(np.uint8)
    # Borders between owners (and coasts) in near black.
    owner_keys = out.astype(np.uint32)
    owner_keys = (owner_keys[..., 0] << 16) | (owner_keys[..., 1] << 8) | owner_keys[..., 2]
    edge = np.zeros(keys.shape, bool)
    edge[:, 1:] |= owner_keys[:, 1:] != owner_keys[:, :-1]
    edge[1:, :] |= owner_keys[1:, :] != owner_keys[:-1, :]
    out[edge] = (12, 12, 12)

    def province_pixels(pids):
        wanted = np.asarray(sorted((provinces[p].rgb[0] << 16) | (provinces[p].rgb[1] << 8) | provinces[p].rgb[2]
                                   for p in pids if p in provinces), dtype=np.uint32)
        if not len(wanted):
            return None
        ys, xs = np.nonzero(np.isin(keys, wanted))
        return (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None

    def framed(box, margin):
        x0, y0, x1, y1 = box
        mx, my = int((x1 - x0) * margin) + 10, int((y1 - y0) * margin) + 10
        h, w = keys.shape
        return (max(0, x0 - mx), max(0, y0 - my), min(w, x1 + mx), min(h, y1 + my))

    state_provs = read_state_provinces(project)
    capitals = [countries[t].capital for t in EUROPE_CAPITALS if t in countries and countries[t].capital]
    europe = province_pixels([p for s in capitals for p in state_provs.get(s, [])])
    balkans = province_pixels([p for r in rows if r.owner in BALKAN_LAND for p in state_provs.get(r.id, [])])
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    image = Image.fromarray(out)
    for name, box, margin in (("world", None, 0), ("europe", europe, 0.08), ("balkans", balkans, 0.15)):
        if name != "world" and box is None:
            continue
        crop = image if box is None else image.crop(framed(box, margin))
        if crop.width > 2400:
            crop = crop.resize((2400, round(crop.height * 2400 / crop.width)), Image.NEAREST)
        path = out_dir / f"{name}.png"
        crop.save(path)
        written.append(str(path))
    return written


# --- report -------------------------------------------------------------------------------------------------
def render(problems, rows, project, date) -> str:
    counts = defaultdict(int)
    for p in problems:
        counts[p.code] += 1
    src = f"the game at `{project.vanilla_root}`" if project.has_vanilla else "the mod only (game files not readable)"
    out = ["# World check", "", f"Date {'.'.join(map(str, date))}; source: {src}.", "",
           f"{len(rows)} state(s), {len(problems)} problem(s).", ""]
    if counts:
        out += ["| Problem | Count |", "|---|---|"] + [f"| {c} | {n} |" for c, n in sorted(counts.items())] + [""]
    out += ["## Problems", ""] + [f"- **{p.code}** {p.where}: {p.message}" for p in problems] + [""]
    out += ["## States", "", "| State | Name | Owner | Controller | Cores | File |", "|---|---|---|---|---|---|"]
    out += [f"| {r.id} | {r.name} | {r.owner or '—'} | {r.controller or '—'} | {' '.join(r.cores)} | "
            f"{r.source}: {r.path} |" for r in rows]
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--vanilla", default=os.environ.get("HOI4_VANILLA"), help="the installed game (read only)")
    ap.add_argument("--mod", default=str(ROOT))
    ap.add_argument("--date", default="1954.1.1")
    ap.add_argument("--out", help="write the full report (every state's owner) to this file")
    ap.add_argument("--previews", help="render world.png, europe.png and balkans.png into this folder")
    args = ap.parse_args(argv)
    if args.vanilla and not Path(args.vanilla).is_dir():
        print(f"world_check: the game folder {args.vanilla} is not readable", file=sys.stderr)
        return 2
    project = Project(args.mod, args.vanilla)
    date = parse_date(args.date)
    problems, rows, countries = check(project, date)
    text = render(problems, rows, project, date)
    summary = text.split("## States", 1)[0]
    print(summary, end="")
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8", newline="\n")
    if args.previews:
        try:
            for path in render_previews(project, rows, countries, Path(args.previews)):
                print(f"preview: {path}")
        except (FileNotFoundError, ImportError) as exc:
            print(f"world_check: no previews: {exc}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
