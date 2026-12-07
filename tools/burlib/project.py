"""The project model: which files the game will load from the mod and from vanilla.

Effective vanilla files = all vanilla files
    minus those in a folder the mod replaces with `replace_path`
    minus those the mod overrides by shipping a file with the same relative path.

The vanilla install is read-only to every tool. Nothing here writes to it.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, Optional

from . import pdx

TOOLS_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = TOOLS_DIR / "validate_config.json"

# Top-level vanilla folders the tools ever need to read.
VANILLA_DIRS = ("common", "events", "history", "interface", "gfx", "localisation", "map")


@dataclass
class Descriptor:
    present: bool = False
    path: str = "descriptor.mod"
    values: dict = field(default_factory=dict)
    replace_paths: list[tuple[str, int]] = field(default_factory=list)  # (path, line)
    parse_errors: list = field(default_factory=list)


def load_config(path: Optional[Path] = None) -> dict:
    cfg = {
        "ignore_dirs": ["docs", "tools", "art_raw", "backups", "build", "dist", ".git", ".github", ".venv",
                        "vanilla", "__pycache__"],
        "id_prefixes": ["BUR_", "bur_"],
        "replace_path_includes_subfolders": False,
        "gfx_derived": {},
        "accepted": [],
        "language": "english",
    }
    p = Path(path) if path else DEFAULT_CONFIG
    if p.exists():
        with open(p, encoding="utf-8") as fh:
            cfg.update(json.load(fh))
    return cfg


class Project:
    def __init__(self, mod_root, vanilla_root=None, config: Optional[dict] = None):
        self.mod_root = Path(mod_root).resolve()
        self.vanilla_root = Path(vanilla_root).resolve() if vanilla_root else None
        self.config = config if config is not None else load_config()
        self.descriptor = self._read_descriptor()
        self.mod_files = self._scan_mod()
        self.vanilla_all: dict[str, Path] = self._scan_vanilla()
        self.replaced_dirs = [p for p, _ in self.descriptor.replace_paths]
        self.vanilla_files = {rel: p for rel, p in self.vanilla_all.items()
                              if rel not in self.mod_files and not self.is_replaced(rel)}
        self._lower_index: Optional[dict[str, list[str]]] = None
        self._parse_cache: dict[tuple[str, str], tuple] = {}

    # -- scanning -----------------------------------------------------------
    def _read_descriptor(self) -> Descriptor:
        d = Descriptor()
        path = self.mod_root / "descriptor.mod"
        if not path.exists():
            return d
        d.present = True
        result, _ = pdx.parse_file(path)
        d.parse_errors = result.errors
        for pair in result.root.pairs():
            if isinstance(pair.value, pdx.Scalar):
                if pair.key == "replace_path":
                    d.replace_paths.append((pair.value.text.strip("/").replace("\\", "/"), pair.line))
                else:
                    d.values[pair.key] = pair.value.text
            else:
                d.values[pair.key] = [s.text for s in pair.value.scalars()]
        return d

    def _scan_mod(self) -> dict[str, Path]:
        ignore = set(self.config["ignore_dirs"])
        out: dict[str, Path] = {}
        for top in sorted(os.listdir(self.mod_root)):
            full = self.mod_root / top
            if not full.is_dir() or top in ignore or top.startswith("."):
                continue
            for dirpath, dirnames, filenames in os.walk(full):
                dirnames[:] = sorted(d for d in dirnames if d not in ignore and not d.startswith("."))
                for name in sorted(filenames):
                    absp = Path(dirpath) / name
                    out[absp.relative_to(self.mod_root).as_posix()] = absp
        return out

    def _scan_vanilla(self) -> dict[str, Path]:
        out: dict[str, Path] = {}
        if self.vanilla_root is None:
            return out
        for top in VANILLA_DIRS:
            full = self.vanilla_root / top
            if not full.is_dir():
                continue
            for dirpath, _dirnames, filenames in os.walk(full):
                for name in filenames:
                    absp = Path(dirpath) / name
                    out[absp.relative_to(self.vanilla_root).as_posix()] = absp
        return out

    def is_replaced(self, rel: str) -> bool:
        folder = rel.rsplit("/", 1)[0] if "/" in rel else ""
        for rp in self.replaced_dirs:
            if folder == rp:
                return True
            if self.config.get("replace_path_includes_subfolders") and folder.startswith(rp + "/"):
                return True
        return False

    @property
    def has_vanilla(self) -> bool:
        return self.vanilla_root is not None

    # -- queries ------------------------------------------------------------
    def files(self, folder: str, exts: tuple, source: str = "mod", recursive: bool = True
              ) -> Iterator[tuple[str, Path, str]]:
        """Yield (rel, abs, source) for files under `folder` with one of `exts`."""
        folder = folder.strip("/")
        pools = []
        if source in ("mod", "both"):
            pools.append(("mod", self.mod_files))
        if source in ("vanilla", "both"):
            pools.append(("vanilla", self.vanilla_files))
        for src, pool in pools:
            prefix = folder + "/" if folder else ""
            for rel in sorted(pool):
                if not rel.startswith(prefix):
                    continue
                if not recursive and "/" in rel[len(prefix):]:
                    continue
                if rel.lower().endswith(exts):
                    yield rel, pool[rel], src

    def parse(self, rel: str, source: str):
        """Parse a file. Returns (ParseResult, encoding problem or None).

        Mod files are cached (several checks walk them). Vanilla files are not: they are read once
        for the names they define, and keeping every vanilla tree would cost gigabytes.
        """
        key = (source, rel)
        if key in self._parse_cache:
            return self._parse_cache[key]
        pool = self.mod_files if source == "mod" else self.vanilla_files
        result = pdx.parse_file(pool[rel])
        if source == "mod":
            self._parse_cache[key] = result
        return result

    def find_file(self, rel: str) -> tuple[Optional[str], Optional[str]]:
        """Look a game path up in the mod, then in effective vanilla.

        Returns (where, actual_rel): where is "mod", "vanilla" or None. Matching is
        case-insensitive like the game on Windows; `actual_rel` shows the real case so callers
        can warn when it differs (the mod must also work on Linux and macOS).
        """
        rel = rel.replace("\\", "/").lstrip("/")
        if rel in self.mod_files:
            return "mod", rel
        if rel in self.vanilla_files:
            return "vanilla", rel
        if self._lower_index is None:
            self._lower_index = {}
            for pool in (self.mod_files, self.vanilla_files):
                for r in pool:
                    self._lower_index.setdefault(r.lower(), []).append(r)
        hits = self._lower_index.get(rel.lower())
        if hits:
            actual = hits[0]
            return ("mod" if actual in self.mod_files else "vanilla"), actual
        return None, None

    def overrides_vanilla(self, rel: str) -> bool:
        return rel in self.vanilla_all

    def is_ours(self, name: str) -> bool:
        return any(name.startswith(p) for p in self.config["id_prefixes"])

    # -- registers in docs/FILE_STRUCTURE.md ----------------------------------
    def doc_registers(self) -> Optional[dict[str, set]]:
        """Backticked paths in the replace_path register (docs/REPLACED_PATHS.md, and the older table in
        FILE_STRUCTURE.md §4) and the override register (FILE_STRUCTURE.md §5)."""
        doc = self.mod_root / "docs" / "FILE_STRUCTURE.md"
        replaced = self.mod_root / "docs" / "REPLACED_PATHS.md"
        if not doc.exists() and not replaced.exists():
            return None
        text = doc.read_text(encoding="utf-8") if doc.exists() else ""
        out = {"replace_path": set(), "override": set()}
        section = None
        for line in text.split("\n"):
            if line.startswith("## "):
                low = line.lower()
                section = ("replace_path" if "replace_path" in low else
                           "override" if "override register" in low else None)
                continue
            if section and line.startswith("|"):
                cells = line.split("|")
                if len(cells) > 1:
                    for m in re.finditer(r"`([^`]+)`", cells[1]):
                        out[section].add(m.group(1).strip("/"))
        # docs/REPLACED_PATHS.md holds the register since the "MAKE IT REAL" brief: only its "In use"
        # table registers a replace_path (planned entries do not).
        if replaced.exists():
            in_use = False
            for line in replaced.read_text(encoding="utf-8").split("\n"):
                if line.startswith("## "):
                    in_use = line.lower().startswith("## in use")
                    continue
                cells = line.split("|")
                if in_use and line.startswith("|") and len(cells) > 1:
                    for m in re.finditer(r"`([^`]+)`", cells[1]):
                        out["replace_path"].add(m.group(1).strip("/"))
        return out
