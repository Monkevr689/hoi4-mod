"""Map and state validators (CLAUDE.md §7).

State-level checks (Phase 1.6 onward) need only `map/definition.csv`, which comes from the mod or
from vanilla. Bitmap checks read `map/provinces.bmp`; they run when the mod ships its own bitmap or
with `--map full`.

Checks
    MAP_DEFINITION      definition.csv format, ids sequential from 0, unique colours
    MAP_BMP             provinces.bmp colours that have no definition, definitions with no pixels,
                        provinces below the minimum size
    MAP_STATE           state ids unique, provinces exist and are land, each land province in
                        exactly one state, victory points and buildings inside their state,
                        file name matches the id
    MAP_REGION          each province in exactly one strategic region
    MAP_ADJACENCY       endpoints exist, sea crossings go through sea, rules exist
    MAP_RAILWAY / MAP_SUPPLY  railways and supply nodes on existing land provinces
"""

from __future__ import annotations

import re

from burlib import pdx
from checks.common import resolve
from mapcheck import bmp as bmpmod
from mapcheck import data

_STATE_FILE = re.compile(r"^(\d+)\s*-")


def _find(project, rel):
    where, actual = project.find_file(rel)
    if where is None:
        return None, None
    pool = project.mod_files if where == "mod" else project.vanilla_files
    return pool[actual], where


def _emit(report, problems, severity="error"):
    for rel, line, code, msg in problems:
        report.add(severity, code, rel, line, msg)


def run(project, index, report, full: bool = False) -> None:
    mod_map = [r for r in project.mod_files if r.startswith("map/")]
    mod_states = [r for r in project.mod_files if r.startswith("history/states/")]
    if not (mod_map or mod_states or full):
        return

    def_path, def_src = _find(project, "map/definition.csv")
    if def_path is None:
        report.notes.append("map checks skipped: no map/definition.csv in the mod and no vanilla files given")
        return
    def_rel = "map/definition.csv"
    provinces, problems = data.read_definition(def_path, def_rel)
    if def_src == "mod":
        _emit(report, problems)
        ids = sorted(provinces)
        if ids and ids != list(range(ids[0], ids[0] + len(ids))):
            gap = next(i for n, i in enumerate(ids) if i != ids[0] + n)
            report.error("MAP_DEFINITION", def_rel, provinces[gap].line,
                         f"province ids must be sequential; the sequence breaks at {gap}")
        if ids and ids[0] != 0:
            report.error("MAP_DEFINITION", def_rel, 1, "definition.csv must start with province 0")
        seen: dict[tuple, int] = {}
        for p in provinces.values():
            if p.rgb in seen:
                report.error("MAP_DEFINITION", def_rel, p.line,
                             f"province {p.id} has the same colour {p.rgb} as province {seen[p.rgb]}")
            else:
                seen[p.rgb] = p.id
            if p.id and p.type not in ("land", "sea", "lake"):
                report.error("MAP_DEFINITION", def_rel, p.line, f"province {p.id} has unknown type '{p.type}'")

    land = {pid for pid, p in provinces.items() if p.type == "land" and pid}
    water = {pid for pid, p in provinces.items() if p.type in ("sea", "lake")}

    # -- bitmap ---------------------------------------------------------------------
    bmp_rel = "map/provinces.bmp"
    bmp_path, bmp_src = _find(project, bmp_rel)
    width = height = None
    if bmp_path is not None and (full or bmp_src == "mod" or def_src == "mod"):
        try:
            width, height, stats = bmpmod.colour_stats(bmp_path)
        except bmpmod.BmpError as exc:
            report.error("MAP_BMP", bmp_rel, 0, str(exc))
            stats = None
        if stats is not None:
            by_colour = {p.rgb: p for p in provinces.values()}
            undefined = [c for c in stats if c not in by_colour]
            for c in undefined[:20]:
                s = stats[c]
                report.error("MAP_BMP", bmp_rel, 0, f"colour {c} ({s.pixels} px around x={s.min_x}, "
                             f"y={s.min_y}) has no province in definition.csv")
            if len(undefined) > 20:
                report.error("MAP_BMP", bmp_rel, 0, f"... and {len(undefined) - 20} more undefined colours")
            min_px = project.config.get("map", {}).get("min_province_pixels", 8)
            for p in provinces.values():
                if p.id == 0:
                    continue
                s = stats.get(p.rgb)
                if s is None:
                    report.error("MAP_BMP", def_rel, p.line, f"province {p.id} {p.rgb} has no pixels in provinces.bmp")
                elif s.pixels < min_px:
                    report.error("MAP_BMP", def_rel, p.line,
                                 f"province {p.id} has only {s.pixels} pixel(s) (minimum {min_px})")

    # -- states -----------------------------------------------------------------------
    states: list[data.State] = []
    for rel, _abs, src in project.files("history/states", (".txt",), "both"):
        result, _ = project.parse(rel, src)
        states.extend(data.read_state(result.root, rel, src))
    if states:
        _check_states(project, index, report, states, provinces, land)

    # -- strategic regions ------------------------------------------------------------------
    regions: list[data.Region] = []
    for rel, _abs, src in project.files("map/strategicregions", (".txt",), "both"):
        result, _ = project.parse(rel, src)
        regions.extend(data.read_region(result.root, rel, src))
    if regions:
        _check_regions(report, regions, provinces, land, water, any(r.source == "mod" for r in regions))

    # -- adjacencies, railways, supply nodes -----------------------------------------------
    adj_path, adj_src = _find(project, "map/adjacencies.csv")
    if adj_path is not None and adj_src == "mod":
        rules = set()
        rules_path, rules_src = _find(project, "map/adjacency_rules.txt")
        if rules_path is not None:
            result, _ = project.parse("map/adjacency_rules.txt", rules_src)
            for p in result.root.get_all("adjacency_rule"):
                if isinstance(p.value, pdx.Block) and p.value.value("name"):
                    rules.add(p.value.value("name"))
        adjs, problems = data.read_adjacencies(adj_path, "map/adjacencies.csv")
        _emit(report, problems)
        for a in adjs:
            for end in (a.a, a.b):
                if end not in provinces:
                    report.error("MAP_ADJACENCY", "map/adjacencies.csv", a.line, f"province {end} does not exist")
            if a.type == "sea":
                if a.through not in water:
                    report.error("MAP_ADJACENCY", "map/adjacencies.csv", a.line,
                                 f"sea crossing {a.a}-{a.b} must go through a sea province (has {a.through})")
            if a.rule and a.rule not in rules:
                report.error("MAP_ADJACENCY", "map/adjacencies.csv", a.line,
                             f"adjacency rule '{a.rule}' is not defined in adjacency_rules.txt")
            if width is not None:
                xs = [c for c in (a.coords[0], a.coords[2]) if c != -1]
                ys = [c for c in (a.coords[1], a.coords[3]) if c != -1]
                if any(not 0 <= x < width for x in xs) or any(not 0 <= y < height for y in ys):
                    report.error("MAP_ADJACENCY", "map/adjacencies.csv", a.line, "coordinates outside the map")

    rail_path, rail_src = _find(project, "map/railways.txt")
    if rail_path is not None and rail_src == "mod":
        rails, problems = data.read_railways(rail_path, "map/railways.txt")
        _emit(report, problems)
        for line, provs in rails:
            for pid in provs:
                if pid not in land:
                    report.error("MAP_RAILWAY", "map/railways.txt", line, f"province {pid} is not a land province")
    sup_path, sup_src = _find(project, "map/supply_nodes.txt")
    if sup_path is not None and sup_src == "mod":
        nodes, problems = data.read_supply_nodes(sup_path, "map/supply_nodes.txt")
        _emit(report, problems)
        for line, pid in nodes:
            if pid not in land:
                report.error("MAP_SUPPLY", "map/supply_nodes.txt", line, f"province {pid} is not a land province")


def _check_states(project, index, report, states, provinces, land) -> None:
    by_id: dict[int, list] = {}
    owner_of: dict[int, list] = {}
    for st in states:
        if st.id is None:
            if st.source == "mod":
                report.error("MAP_STATE", st.path, st.line, "state has no valid id")
            continue
        by_id.setdefault(st.id, []).append(st)
        for pid, line in st.provinces:
            if pid is None:
                continue
            owner_of.setdefault(pid, []).append((st, line))
    for sid, sts in by_id.items():
        mod = [s for s in sts if s.source == "mod"]
        if len(sts) > 1 and mod:
            report.error("MAP_STATE", mod[0].path, mod[0].line,
                         f"state id {sid} is defined {len(sts)} times: " + ", ".join(s.path for s in sts))
    for st in states:
        if st.source != "mod":
            continue
        fname = st.path.rsplit("/", 1)[-1]
        m = _STATE_FILE.match(fname)
        if m and st.id is not None and int(m.group(1)) != st.id:
            report.warning("MAP_STATE", st.path, st.line, f"file name says state {m.group(1)}, the id is {st.id}")
        if not st.provinces:
            report.error("MAP_STATE", st.path, st.line, f"state {st.id} has no provinces")
        for pid, line in st.provinces:
            if pid is None:
                report.error("MAP_STATE", st.path, line, "province ids must be integers")
            elif pid not in provinces:
                report.error("MAP_STATE", st.path, line, f"province {pid} does not exist in definition.csv")
            elif pid not in land:
                report.error("MAP_STATE", st.path, line, f"province {pid} is {provinces[pid].type}, not land")
        own = {pid for pid, _ in st.provinces}
        for pid, line in st.victory_points:
            if pid not in own:
                report.error("MAP_STATE", st.path, line, f"victory point province {pid} is not in state {st.id}")
        for pid, line in st.building_provinces:
            if pid not in own:
                report.error("MAP_STATE", st.path, line, f"building province {pid} is not in state {st.id}")
        if st.owner is None:
            report.error("MAP_STATE", st.path, st.line, f"state {st.id} has no owner")
        else:
            resolve(project, index, report, ("country_tag",), st.owner, st.path, st.owner_line,
                    "REF_UNDEFINED", "country tag")
        for tag, line in st.cores:
            resolve(project, index, report, ("country_tag",), tag, st.path, line, "REF_UNDEFINED", "country tag")
        if st.name:
            if not index.has_loc(st.name):
                if project.has_vanilla or project.is_ours(st.name):
                    report.error("LOC_MISSING", st.path, st.line, f"no localisation for state name '{st.name}'")
                else:
                    report.unresolved("localisation key", st.name)
    for pid, owners in owner_of.items():
        if len(owners) > 1 and any(s.source == "mod" for s, _ in owners):
            st, line = next((s, ln) for s, ln in owners if s.source == "mod")
            report.error("MAP_STATE", st.path, line, f"province {pid} is in {len(owners)} states: "
                         + ", ".join(str(s.id) for s, _ in owners))
    if any(st.source == "mod" for st in states):
        orphans = sorted(pid for pid in land if pid not in owner_of)
        if orphans:
            report.error("MAP_STATE", "history/states", 0,
                         f"{len(orphans)} land province(s) belong to no state, e.g. {orphans[:10]}")


def _check_regions(report, regions, provinces, land, water, mod_touched) -> None:
    owner_of: dict[int, list] = {}
    for reg in regions:
        for pid, line in reg.provinces:
            if pid is None:
                continue
            owner_of.setdefault(pid, []).append((reg, line))
            if reg.source == "mod" and pid not in provinces:
                report.error("MAP_REGION", reg.path, line, f"province {pid} does not exist in definition.csv")
    for pid, owners in owner_of.items():
        if len(owners) > 1 and any(r.source == "mod" for r, _ in owners):
            reg, line = next((r, ln) for r, ln in owners if r.source == "mod")
            report.error("MAP_REGION", reg.path, line, f"province {pid} is in {len(owners)} strategic regions")
    if mod_touched:
        orphans = sorted(pid for pid in land | {w for w in water if provinces[w].type == "sea"}
                         if pid not in owner_of)
        if orphans:
            report.error("MAP_REGION", "map/strategicregions", 0,
                         f"{len(orphans)} province(s) belong to no strategic region, e.g. {orphans[:10]}")
