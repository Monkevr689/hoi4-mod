"""Focus trees: prerequisites, mutually exclusive links, relative positions, shared focuses,
cycles, overlapping positions and empty focuses."""

from __future__ import annotations

from burlib import pdx


def _refs(node: pdx.Block, key: str) -> list[tuple[str, int, int]]:
    """(focus id, line, block number) for every `focus = X` inside every `key = { }` block."""
    out = []
    for n, p in enumerate(node.get_all(key)):
        if isinstance(p.value, pdx.Block):
            for f in p.value.get_all("focus"):
                if isinstance(f.value, pdx.Scalar):
                    out.append((f.value.text, f.line, n))
    return out


def _shared_closure(index, includes: list[str]) -> set[str]:
    shared = {d.name: d for d in index.all_defs("focus") if d.extra.get("shared")}
    members = {i for i in includes if i in shared}
    changed = True
    while changed:
        changed = False
        for name, d in shared.items():
            if name in members:
                continue
            if any(fid in members for fid, _l, _n in _refs(d.node, "prerequisite")):
                members.add(name)
                changed = True
    return members


def _positions(index, members: dict) -> dict[str, tuple]:
    """Absolute (x, y) of each member focus, following relative_position_id."""
    cache: dict[str, tuple] = {}

    def pos(fid: str, seen: tuple = ()) -> tuple:
        if fid in cache:
            return cache[fid]
        d = members.get(fid)
        if d is None or fid in seen:
            return (0, 0)
        try:
            x = int(float(d.node.value("x") or 0))
            y = int(float(d.node.value("y") or 0))
        except ValueError:
            x, y = 0, 0
        rel = d.node.value("relative_position_id")
        if rel:
            rx, ry = pos(rel, seen + (fid,))
            x, y = x + rx, y + ry
        cache[fid] = (x, y)
        return cache[fid]

    return {fid: pos(fid) for fid in members}


def _find_cycle(graph: dict[str, list[str]]):
    WHITE, GREY, BLACK = 0, 1, 2
    color = {n: WHITE for n in graph}
    stack_path: list[str] = []

    def visit(n):
        color[n] = GREY
        stack_path.append(n)
        for m in graph.get(n, []):
            if m not in color:
                continue
            if color[m] == GREY:
                return stack_path[stack_path.index(m):] + [m]
            if color[m] == WHITE:
                c = visit(m)
                if c:
                    return c
        stack_path.pop()
        color[n] = BLACK
        return None

    for n in graph:
        if color[n] == WHITE:
            c = visit(n)
            if c:
                return c
    return None


def check(project, index, report) -> None:
    all_focus = {}
    for d in index.all_defs("focus"):
        all_focus.setdefault(d.name, d)

    def missing(fid, rel, line, what):
        if project.is_ours(fid) or project.has_vanilla:
            report.error("FOCUS_MISSING_REF", rel, line, f"{what} '{fid}' does not exist")
        else:
            report.unresolved("focus", fid)

    # Shared focuses we define: their prerequisites must exist somewhere.
    for d in index.mod_defs("focus"):
        if d.extra.get("shared"):
            for fid, line, _n in _refs(d.node, "prerequisite") + _refs(d.node, "mutually_exclusive"):
                if fid not in all_focus:
                    missing(fid, d.path, line, "focus")

    for tree_id, tdef in index.mod_trees.items():
        tree = tdef.node
        if tree.value("id") is None:
            report.error("TREE_NO_ID", tdef.path, tdef.line, "focus_tree has no id")
        if tree.block("country") is None:
            report.warning("TREE_NO_COUNTRY", tdef.path, tdef.line,
                           f"focus tree '{tree_id}' has no country block (no country will get it)")
        for fp in tree.get_all("focus"):
            if isinstance(fp.value, pdx.Block) and fp.value.value("id") is None:
                report.error("FOCUS_NO_ID", tdef.path, fp.line, "focus has no id")

        includes = tdef.extra.get("shared_includes", [])
        for inc in includes:
            if inc not in all_focus or not all_focus[inc].extra.get("shared"):
                report.error("FOCUS_MISSING_REF", tdef.path, tdef.line,
                             f"tree '{tree_id}' includes shared focus '{inc}', which does not exist")
        own = {d.name: d for d in index.all_defs("focus")
               if d.extra.get("tree") == tree_id and d.path == tdef.path}
        members = dict(own)
        for name in _shared_closure(index, includes):
            members.setdefault(name, all_focus[name])

        prereq_graph: dict[str, list[str]] = {}
        relpos_graph: dict[str, list[str]] = {}
        for fid, d in own.items():
            if d.source != "mod":
                continue
            node = d.node
            for key, what in (("prerequisite", "prerequisite"), ("mutually_exclusive", "mutually exclusive focus")):
                blocks = node.get_all(key)
                for p in blocks:
                    if isinstance(p.value, pdx.Block) and not p.value.get_all("focus"):
                        report.warning("FOCUS_EMPTY_BLOCK", d.path, p.line, f"empty {key} block in '{fid}'")
                for ref, line, _n in _refs(node, key):
                    if ref in members:
                        continue
                    if ref in all_focus:
                        other = all_focus[ref].extra.get("tree") or "shared focuses not included here"
                        report.error("FOCUS_OUT_OF_TREE", d.path, line,
                                     f"{what} '{ref}' of '{fid}' belongs to '{other}', not to tree '{tree_id}'")
                    else:
                        missing(ref, d.path, line, what)
            prereq_graph[fid] = [r for r, _l, _n in _refs(node, "prerequisite")]

            for ref, line, _n in _refs(node, "mutually_exclusive"):
                other = members.get(ref)
                if other is not None and fid not in [r for r, _l, _n in _refs(other.node, "mutually_exclusive")]:
                    report.warning("FOCUS_MUTEX_ASYMMETRIC", d.path, line,
                                   f"'{fid}' excludes '{ref}', but '{ref}' does not exclude '{fid}'")

            rp = node.get("relative_position_id")
            if rp is not None and isinstance(rp.value, pdx.Scalar):
                ref = rp.value.text
                relpos_graph[fid] = [ref]
                if ref not in members:
                    if ref in all_focus:
                        report.error("FOCUS_OUT_OF_TREE", d.path, rp.line,
                                     f"relative_position_id '{ref}' of '{fid}' is not in tree '{tree_id}'")
                    else:
                        missing(ref, d.path, rp.line, "relative_position_id")

            reward = node.get("completion_reward")
            if reward is None or (isinstance(reward.value, pdx.Block) and reward.value.is_empty()):
                report.warning("FOCUS_EMPTY", d.path, d.line,
                               f"focus '{fid}' has no completion_reward (depth rule: no empty focuses)")
            if node.get("icon") is None:
                report.warning("FOCUS_NO_ICON", d.path, d.line, f"focus '{fid}' has no icon")

        for graph, what in ((prereq_graph, "prerequisites"), (relpos_graph, "relative_position_id")):
            cycle = _find_cycle(graph)
            if cycle:
                d = own[cycle[0]]
                report.error("FOCUS_CYCLE", d.path, d.line, f"{what} form a loop: {' -> '.join(cycle)}")

        if not relpos_graph or not _find_cycle(relpos_graph):
            seen: dict[tuple, str] = {}
            for fid, xy in sorted(_positions(index, members).items()):
                if fid in seen.values():
                    continue
                if xy in seen and fid in own:
                    d = own[fid]
                    report.warning("FOCUS_SAME_POSITION", d.path, d.line,
                                   f"'{fid}' sits on the same spot {xy} as '{seen[xy]}' in tree '{tree_id}'")
                else:
                    seen.setdefault(xy, fid)
