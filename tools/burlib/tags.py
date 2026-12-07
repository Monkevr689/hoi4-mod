"""Country tags the game defines: the mod's common/country_tags, plus the game's list.

Without the game folder the game's tags come from tools/data/vanilla_tags.txt, a list taken from two
public tag lists (see the file's header). Generators use this to skip spec rows whose tag the game does
not define yet (new tags such as PIR are created in Stage 2), so no script names an unknown tag.
"""

from __future__ import annotations

import re
from pathlib import Path

TAGS_FILE = Path(__file__).resolve().parent.parent / "data" / "vanilla_tags.txt"
_DEF = re.compile(r"^\s*([A-Z][A-Z0-9]{2})\s*=", re.M)


def vanilla_tags() -> set[str]:
    return {ln.split()[0] for ln in TAGS_FILE.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.startswith("#")}


def mod_tags(mod_root: Path) -> set[str]:
    tags = set()
    for f in sorted((Path(mod_root) / "common" / "country_tags").glob("*.txt")):
        tags.update(_DEF.findall(f.read_text(encoding="utf-8-sig")))
    return tags


def known_tags(mod_root: Path) -> set[str]:
    return vanilla_tags() | mod_tags(mod_root)
