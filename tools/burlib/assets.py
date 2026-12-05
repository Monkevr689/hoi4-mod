"""The asset register in docs/ASSETS.md: reading rows and updating their status.

Register table columns: | Asset | Kind | Size | Path | Status | Phase | Notes |
Size is written "82 × 52" (or 82x52). Path is in backticks. Status: needed | placeholder | final.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

STATUSES = ("needed", "placeholder", "final")
_SIZE = re.compile(r"(\d+)\s*[×xX]\s*(\d+)")
_PATH = re.compile(r"`([^`]+)`")


@dataclass
class AssetRow:
    line: int          # 1-based line in ASSETS.md
    name: str
    kind: str
    size: Optional[tuple[int, int]]
    path: Optional[str]
    status: str
    raw: str


def register_path(mod_root) -> Path:
    return Path(mod_root) / "docs" / "ASSETS.md"


def read_register(mod_root) -> Optional[list[AssetRow]]:
    """Rows of the '## Register' table, or None if there is no ASSETS.md."""
    path = register_path(mod_root)
    if not path.exists():
        return None
    rows: list[AssetRow] = []
    in_register = False
    header_seen = False
    for no, line in enumerate(path.read_text(encoding="utf-8").split("\n"), start=1):
        if line.startswith("## "):
            in_register = line.strip().lower() == "## register"
            header_seen = False
            continue
        if not in_register or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not header_seen:
            header_seen = True  # the header row
            continue
        if set("".join(cells)) <= set("-: "):
            continue  # the |---| separator
        if len(cells) < 5:
            continue
        name, kind, size, path_cell, status = cells[:5]
        m = _SIZE.search(size)
        p = _PATH.search(path_cell)
        if not p and not m:
            continue  # e.g. "(none yet)"
        rows.append(AssetRow(no, name, kind, (int(m.group(1)), int(m.group(2))) if m else None,
                             p.group(1) if p else None, status.lower(), line))
    return rows


def set_status(mod_root, row: AssetRow, status: str) -> None:
    """Rewrite the status cell of one register row in place."""
    assert status in STATUSES
    path = register_path(mod_root)
    lines = path.read_text(encoding="utf-8").split("\n")
    line = lines[row.line - 1]
    cells = line.split("|")
    # cells[0] is "" before the first pipe; status is the 5th column -> index 5
    cells[5] = f" {status} "
    lines[row.line - 1] = "|".join(cells)
    path.write_text("\n".join(lines), encoding="utf-8")
