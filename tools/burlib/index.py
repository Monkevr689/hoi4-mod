"""Index of every definition the game will see, from the mod and from effective vanilla files.

Mod files are parsed fully and their parse problems are reported. Vanilla files are only read for
the names they define (vanilla is a reference, not something we validate).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterator, Optional

from . import loc as locmod
from . import pdx
from .project import Project
from .report import Report

EVENT_TYPES = ("country_event", "news_event", "state_event", "unit_leader_event",
               "operative_leader_event", "character_event")
CHARACTER_ROLES = ("country_leader", "advisor", "corps_commander", "field_marshal", "navy_leader",
                   "operative", "scientist")

MAP_SCRIPT_DIRS = ("map/strategicregions/", "map/supplyareas/")
MAP_SCRIPT_FILES = ("map/adjacency_rules.txt",)

_VANILLA_NAME = re.compile(r'\bname\s*=\s*(?:"([^"]+)"|([^\s{}"#]+))')
_VANILLA_WINDOW = re.compile(
    r'\b(?:containerWindowType|windowType)\s*=\s*\{\s*(?:#[^\n]*\s*)*name\s*=\s*(?:"([^"]+)"|([^\s{}"#]+))')


@dataclass
class Def:
    kind: str
    name: str
    path: str
    line: int
    source: str  # "mod" | "vanilla"
    node: Optional[pdx.Block] = None
    extra: dict = field(default_factory=dict)


class Index:
    def __init__(self, project: Project, report: Report):
        self.project = project
        self.report = report
        self.defs: dict[str, dict[str, list[Def]]] = {}
        self.loc: dict[str, list[locmod.LocEntry]] = {}      # mod keys, main language
        self.loc_other: dict[str, dict[str, list]] = {}      # language -> key -> entries (mod)
        self.loc_files: list[locmod.LocFile] = []             # mod files (all languages)
        self.vanilla_loc: set[str] = set()
        self.mod_trees: dict[str, Def] = {}
        self.parsed_mod: dict[str, pdx.ParseResult] = {}      # rel -> parse result, mod script files

    # -- registry ---------------------------------------------------------------
    def add(self, kind: str, name: str, path: str, line: int, source: str,
            node: Optional[pdx.Block] = None, **extra) -> Def:
        if source == "vanilla" and kind != "focus":
            node = None  # vanilla trees are not kept (memory); shared focuses need theirs
        d = Def(kind, name, path, line, source, node, extra)
        self.defs.setdefault(kind, {}).setdefault(name, []).append(d)
        return d

    def has(self, kind: str, name: str) -> bool:
        return name in self.defs.get(kind, {})

    def get(self, kind: str, name: str) -> list[Def]:
        return self.defs.get(kind, {}).get(name, [])

    def mod_defs(self, kind: str) -> Iterator[Def]:
        for defs in self.defs.get(kind, {}).values():
            for d in defs:
                if d.source == "mod":
                    yield d

    def all_defs(self, kind: str) -> Iterator[Def]:
        for defs in self.defs.get(kind, {}).values():
            yield from defs

    def has_loc(self, key: str) -> bool:
        return key in self.loc or key in self.vanilla_loc

    # -- building -----------------------------------------------------------------
    def build(self) -> "Index":
        self._parse_all_mod_scripts()
        for source in ("mod", "vanilla") if self.project.has_vanilla else ("mod",):
            self._focus(source)
            self._events(source)
            self._ideas(source)
            self._decisions(source)
            self._characters(source)
            self._ideologies(source)
            self._top_level_keys("common/scripted_effects", "scripted_effect", source)
            self._top_level_keys("common/scripted_triggers", "scripted_trigger", source)
            self._top_level_keys("common/dynamic_modifiers", "dynamic_modifier", source)
            self._wrapped_keys("common/scripted_guis", "scripted_gui", "scripted_gui", source)
            self._wrapped_keys("common/opinion_modifiers", "opinion_modifiers", "opinion_modifier", source)
            self._scripted_loc(source)
            self._country_tags(source)
        self._gfx_mod()
        self._gui_mod()
        if self.project.has_vanilla:
            self._gfx_gui_vanilla()
        self._localisation()
        return self

    def _parse_all_mod_scripts(self) -> None:
        """Parse every script file of the mod once and report syntax and encoding problems."""
        for rel, _abs, _src in self.project.files("", (".txt", ".gfx", ".gui"), "mod"):
            # map/ holds data tables (buildings, railways, unit stacks) that are not script;
            # only its script files are parsed here. The map validators read the rest.
            if rel.startswith("map/") and not (rel.startswith(MAP_SCRIPT_DIRS) or rel in MAP_SCRIPT_FILES):
                continue
            result, enc = self.project.parse(rel, "mod")
            self.parsed_mod[rel] = result
            if enc:
                self.report.error("ENCODING", rel, 1, enc)
            for err in result.errors:
                code = "UNBALANCED_BRACE" if err.code == "UNBALANCED_BRACE" else "PARSE_ERROR"
                self.report.error(code, rel, err.line, err.message if code == "UNBALANCED_BRACE"
                                  else f"{err.code}: {err.message}")

    def _roots(self, folder: str, source: str, recursive: bool = True,
               exts: tuple = (".txt",)) -> Iterator[tuple[str, pdx.Block]]:
        for rel, _abs, src in self.project.files(folder, exts, source, recursive):
            result, _ = self.project.parse(rel, src)
            yield rel, result.root

    # -- extractors ---------------------------------------------------------------
    def _focus(self, source: str) -> None:
        for rel, root in self._roots("common/national_focus", source):
            for pair in root.pairs():
                if not isinstance(pair.value, pdx.Block):
                    continue
                blk = pair.value
                if pair.key == "focus_tree":
                    tree_id = blk.value("id") or f"<unnamed tree in {rel}>"
                    includes = [p.value.text for p in blk.get_all("shared_focus")
                                if isinstance(p.value, pdx.Scalar)]
                    tdef = self.add("focus_tree", tree_id, rel, pair.line, source, blk,
                                    shared_includes=includes, id_line=_line_of(blk, "id", pair.line))
                    if source == "mod":
                        self.mod_trees[tree_id] = tdef
                    for fp in blk.get_all("focus"):
                        if isinstance(fp.value, pdx.Block):
                            fid = fp.value.value("id")
                            if fid:
                                self.add("focus", fid, rel, _line_of(fp.value, "id", fp.line), source,
                                         fp.value, tree=tree_id, shared=False)
                elif pair.key in ("shared_focus", "joint_focus"):
                    fid = blk.value("id")
                    if fid:
                        self.add("focus", fid, rel, _line_of(blk, "id", pair.line), source, blk,
                                 tree=None, shared=True)

    def _events(self, source: str) -> None:
        for rel, root in self._roots("events", source):
            namespaces = []
            for pair in root.pairs():
                if pair.key == "add_namespace" and isinstance(pair.value, pdx.Scalar):
                    namespaces.append(pair.value.text)
                    self.add("event_namespace", pair.value.text, rel, pair.line, source)
                elif pair.key in EVENT_TYPES and isinstance(pair.value, pdx.Block):
                    eid = pair.value.value("id")
                    if eid:
                        self.add("event", eid, rel, _line_of(pair.value, "id", pair.line), source,
                                 pair.value, event_type=pair.key, file_namespaces=namespaces)

    def _ideas(self, source: str) -> None:
        for rel, root in self._roots("common/ideas", source):
            for top in root.get_all("ideas"):
                if not isinstance(top.value, pdx.Block):
                    continue
                for cat in top.value.pairs():
                    if not isinstance(cat.value, pdx.Block):
                        continue
                    for idea in cat.value.pairs():
                        if isinstance(idea.value, pdx.Block):
                            self.add("idea", idea.key, rel, idea.line, source, idea.value,
                                     category=cat.key)

    def _decisions(self, source: str) -> None:
        for rel, root in self._roots("common/decisions", source):
            is_category_file = rel.startswith("common/decisions/categories/")
            for cat in root.pairs():
                if not isinstance(cat.value, pdx.Block):
                    continue
                if is_category_file:
                    self.add("decision_category", cat.key, rel, cat.line, source, cat.value)
                    continue
                for dec in cat.value.pairs():
                    if isinstance(dec.value, pdx.Block):
                        self.add("decision", dec.key, rel, dec.line, source, dec.value,
                                 category=cat.key, category_line=cat.line)

    def _characters(self, source: str) -> None:
        for rel, root in self._roots("common/characters", source):
            for top in root.get_all("characters"):
                if not isinstance(top.value, pdx.Block):
                    continue
                for ch in top.value.pairs():
                    if not isinstance(ch.value, pdx.Block):
                        continue
                    self.add("character", ch.key, rel, ch.line, source, ch.value)
                    for adv in ch.value.get_all("advisor"):
                        if isinstance(adv.value, pdx.Block):
                            token = adv.value.value("idea_token")
                            if token:
                                self.add("idea_token", token, rel, _line_of(adv.value, "idea_token", adv.line),
                                         source, adv.value, character=ch.key)

    def _ideologies(self, source: str) -> None:
        for rel, root in self._roots("common/ideologies", source):
            for top in root.get_all("ideologies"):
                if not isinstance(top.value, pdx.Block):
                    continue
                for grp in top.value.pairs():
                    if not isinstance(grp.value, pdx.Block):
                        continue
                    self.add("ideology_group", grp.key, rel, grp.line, source, grp.value)
                    types = grp.value.block("types")
                    if types is not None:
                        for t in types.pairs():
                            if isinstance(t.value, pdx.Block):
                                self.add("ideology_type", t.key, rel, t.line, source, t.value,
                                         group=grp.key)

    def _top_level_keys(self, folder: str, kind: str, source: str) -> None:
        for rel, root in self._roots(folder, source):
            for pair in root.pairs():
                if isinstance(pair.value, pdx.Block) and pair.key:
                    self.add(kind, pair.key, rel, pair.line, source, pair.value)

    def _wrapped_keys(self, folder: str, wrapper: str, kind: str, source: str) -> None:
        for rel, root in self._roots(folder, source):
            for top in root.get_all(wrapper):
                if isinstance(top.value, pdx.Block):
                    for pair in top.value.pairs():
                        if isinstance(pair.value, pdx.Block):
                            self.add(kind, pair.key, rel, pair.line, source, pair.value)

    def _scripted_loc(self, source: str) -> None:
        for rel, root in self._roots("common/scripted_localisation", source):
            for top in root.get_all("defined_text"):
                if isinstance(top.value, pdx.Block):
                    name = top.value.value("name")
                    if name:
                        self.add("scripted_loc", name, rel, _line_of(top.value, "name", top.line),
                                 source, top.value)

    def _country_tags(self, source: str) -> None:
        for rel, root in self._roots("common/country_tags", source):
            for pair in root.pairs():
                if isinstance(pair.value, pdx.Scalar) and pair.key != "dynamic_tags":
                    self.add("country_tag", pair.key, rel, pair.line, source, None,
                             country_file=pair.value.text)

    def _gfx_mod(self) -> None:
        for rel, _abs, _src in self.project.files("interface", (".gfx",), "mod"):
            root = self.parsed_mod[rel].root
            for top in root.pairs():
                if not isinstance(top.value, pdx.Block):
                    continue
                for sprite in top.value.pairs():
                    if isinstance(sprite.value, pdx.Block):
                        name = sprite.value.value("name")
                        if name:
                            textures = [(p.value.text, p.line) for p in sprite.value.pairs()
                                        if p.key.lower().startswith("texturefile")
                                        and isinstance(p.value, pdx.Scalar)]
                            self.add("gfx", name, rel, _line_of(sprite.value, "name", sprite.line),
                                     "mod", sprite.value, sprite_type=sprite.key, textures=textures)

    def _gui_mod(self) -> None:
        for rel, _abs, _src in self.project.files("interface", (".gui",), "mod"):
            root = self.parsed_mod[rel].root
            for top in root.get_all("guiTypes"):
                if not isinstance(top.value, pdx.Block):
                    continue
                for win in top.value.pairs():
                    if win.key in ("containerWindowType", "windowType") and isinstance(win.value, pdx.Block):
                        name = win.value.value("name")
                        if name:
                            self.add("gui_window", name, rel, _line_of(win.value, "name", win.line),
                                     "mod", win.value)

    def _gfx_gui_vanilla(self) -> None:
        for rel, absp, _src in self.project.files("interface", (".gfx",), "vanilla"):
            text, _ = pdx.read_text(absp)
            for m in _VANILLA_NAME.finditer(text):
                self.add("gfx", m.group(1) or m.group(2), rel, 0, "vanilla")
        for rel, absp, _src in self.project.files("interface", (".gui",), "vanilla"):
            text, _ = pdx.read_text(absp)
            for m in _VANILLA_WINDOW.finditer(text):
                self.add("gui_window", m.group(1) or m.group(2), rel, 0, "vanilla")

    def _localisation(self) -> None:
        main = self.project.config.get("language", "english")
        for rel, absp, _src in self.project.files("localisation", (".yml",), "mod"):
            lf = locmod.read_loc(str(absp), rel, strict=True)
            self.loc_files.append(lf)
            lang = lf.language or locmod.language_from_filename(rel) or "?"
            for e in lf.entries:
                if lang == main:
                    self.loc.setdefault(e.key, []).append(e)
                else:
                    self.loc_other.setdefault(lang, {}).setdefault(e.key, []).append(e)
        if self.project.has_vanilla:
            for rel, absp, _src in self.project.files("localisation", (".yml",), "vanilla"):
                if locmod.language_from_filename(rel) != main:
                    continue
                lf = locmod.read_loc(str(absp), rel, strict=False)
                self.vanilla_loc.update(e.key for e in lf.entries)


def _line_of(block: pdx.Block, key: str, default: int) -> int:
    p = block.get(key)
    return p.line if p is not None else default
