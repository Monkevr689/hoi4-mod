"""Helpers shared by the checks."""

from __future__ import annotations

import re
from typing import Iterator

from burlib import pdx
from burlib.index import Index
from burlib.project import Project
from burlib.report import Report

# Scope keywords and similar tokens that are never names of definitions.
SCOPE_WORDS = {"ROOT", "THIS", "PREV", "FROM", "OWNER", "CONTROLLER", "CAPITAL", "OVERLORD",
               "FACTION_LEADER", "yes", "no", "all", "any", "none", "random"}

_NUMBER = re.compile(r"^-?\d+(\.\d+)*$")


def is_symbolic(text: str) -> bool:
    """True for values that are scopes, variables, constants or expressions, not names."""
    if not text or text in SCOPE_WORDS or _NUMBER.match(text):
        return True
    if any(c in text for c in ".:@[]$^ "):
        return True
    return text.isupper() and text.startswith(("PREV", "FROM", "ROOT"))


def script_files(project: Project, index: Index, include_gui: bool = False
                 ) -> Iterator[tuple[str, pdx.Block]]:
    """Mod script files to scan for references (.txt, and .gui if asked). Never .gfx."""
    for rel, result in index.parsed_mod.items():
        if rel.endswith(".gfx"):
            continue
        if rel.endswith(".gui") and not include_gui:
            continue
        if rel.startswith("map/"):
            continue
        yield rel, result.root


def resolve(project: Project, index: Index, report: Report, kinds: tuple, name: str,
            path: str, line: int, code: str, label: str) -> bool:
    """Check that `name` is defined as one of `kinds`.

    Our own names (BUR_ prefix) must always resolve. Other names can only be checked when vanilla
    files were given; without them they are recorded as unresolved and listed with --verbose.
    Returns True if resolved.
    """
    if any(index.has(k, name) for k in kinds):
        return True
    if project.is_ours(name) or project.has_vanilla:
        report.error(code, path, line, f"{label} '{name}' is not defined anywhere")
    else:
        report.unresolved(label, name)
    return False


def check_loc_key(project: Project, index: Index, report: Report, key: str, path: str, line: int,
                  what: str, severity: str = "error", code: str = "LOC_MISSING") -> None:
    """Check that a localisation key exists (our keys always; others only with vanilla)."""
    if index.has_loc(key):
        return
    # Several checks can meet the same key (e.g. a focus's `text` override); report it once per file.
    seen = report.__dict__.setdefault("_loc_seen", set())
    if (code, key, path) in seen:
        return
    seen.add((code, key, path))
    if project.is_ours(key) or project.has_vanilla:
        report.add(severity, code, path, line, f"no localisation for {what} '{key}'")
    else:
        report.unresolved("localisation key", key)


def location_list(defs) -> str:
    return ", ".join(f"{d.path}:{d.line}" if d.line else d.path for d in defs)
