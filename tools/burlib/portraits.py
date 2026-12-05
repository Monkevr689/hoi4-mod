"""Shared placeholder portraits for characters outside Bulgaria.

No licensed portraits exist yet, so every world character uses one of a few marked placeholder
busts (drawn by tools/gen_art.py, registered in docs/ASSETS.md). The choice is a stable hash of the
character id, so regenerating never reshuffles faces.
"""

from __future__ import annotations

import zlib

CIVILIAN = [f"BUR_world_civilian_{i}" for i in range(1, 7)]
MILITARY = [f"BUR_world_military_{i}" for i in range(1, 5)]
LARGE_DIR = "gfx/leaders/BUR_world"
SMALL_DIR = "gfx/interface/ideas/BUR"


def large_path(name: str) -> str:
    return f"{LARGE_DIR}/{name}.dds"


def small_path(name: str) -> str:
    return f"{SMALL_DIR}/{name}_small.dds"


def pick(character_id: str, military: bool) -> str:
    pool = MILITARY if military else CIVILIAN
    return pool[zlib.crc32(character_id.encode("utf-8")) % len(pool)]


def block(character_id: str, kind: str, military: bool | None = None, indent: str = "\t\t") -> list[str]:
    """The `portraits = { ... }` lines for a character. kind: civilian, army or navy (the role the
    portrait is for). military: draw a uniformed bust; by default, for army and navy portraits."""
    name = pick(character_id, military=kind != "civilian" if military is None else military)
    return [f"{indent}portraits = {{\n",
            f"{indent}\t{kind} = {{\n",
            f"{indent}\t\tlarge = \"{large_path(name)}\"\n",
            f"{indent}\t\tsmall = \"{small_path(name)}\"\n",
            f"{indent}\t}}\n",
            f"{indent}}}\n"]
