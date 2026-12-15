"""Structure of the 1954 territory data (tools/data/territory_1954/*.json, tools/data/economy_1954.json).

The format is described in tools/data/territory_1954/README.md. This module only loads the files and
checks their shape and tags; resolving them against the game's states is burlib/territory.py.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import tags as taglib
from . import worldspec

DATA_DIR = "tools/data/territory_1954"
ECONOMY = "tools/data/economy_1954.json"
# balkans.json is read first: its rules win.
ORDER = ("balkans.json", "europe.json", "asia_pacific.json", "africa_mideast_americas.json")

_ID = re.compile(r"^[a-z0-9_]+$")
_TAG = re.compile(r"^[A-Z][A-Z0-9]{2}$")
_KEY = re.compile(r"^BUR_STATE_[A-Z0-9_]+$")
MATCH_KEYS = {"owner_1936", "names", "cities", "ids"}
RULE_KEYS = {"id", "real_world", "match", "owner", "controller", "add_cores", "drop_cores", "add_claims",
             "drop_claims", "demilitarized", "optional", "diverged", "source", "note"}
DEFAULT_KEYS = {"owner_1936", "owner", "add_cores", "drop_cores", "note"}
SPLIT_KEYS = {"id", "real_world", "from", "targets", "source", "diverged", "optional", "note"}
TARGET_KEYS = {"keeps_id", "key", "name", "seeds", "seed_provinces", "owner", "controller", "add_cores",
               "drop_cores", "add_claims", "demilitarized", "category", "buildings", "resources", "note"}
CAPITAL_KEYS = {"tag", "city", "cities", "names", "ids", "note"}
TAG_LISTS = ("add_cores", "drop_cores", "add_claims", "drop_claims")


def region_files(mod_root: Path) -> list[Path]:
    d = Path(mod_root) / DATA_DIR
    found = {p.name: p for p in d.glob("*.json")} if d.is_dir() else {}
    first = [found.pop(n) for n in ORDER if n in found]
    return first + [found[n] for n in sorted(found)]


def owner_tags(mod_root: Path) -> set[str]:
    """Tags that may own land in 1954: the rows of docs/design/world_1954.md."""
    spec = worldspec.read_spec(Path(mod_root))
    return {r.tag for r in spec.rows} if spec else set()


def _strs(v) -> bool:
    return isinstance(v, list) and all(isinstance(x, str) and x.strip() for x in v)


def _check_match(m, where, out, *, need_one=True):
    if not isinstance(m, dict):
        out.append((where, "match must be an object"))
        return
    for k in sorted(set(m) - MATCH_KEYS):
        out.append((where, f"unknown match field '{k}'"))
    for k in ("owner_1936", "names", "cities"):
        if k in m and not _strs(m[k]):
            out.append((where, f"match.{k} must be a list of non-empty strings"))
    for t in m.get("owner_1936", []) if _strs(m.get("owner_1936", [])) else []:
        if not _TAG.match(t):
            out.append((where, f"match.owner_1936: '{t}' is not a tag"))
    if "ids" in m and not (isinstance(m["ids"], list) and all(isinstance(x, int) and x > 0 for x in m["ids"])):
        out.append((where, "match.ids must be a list of positive integers"))
    if need_one and not (m.get("names") or m.get("cities") or m.get("ids")):
        out.append((where, "match needs at least one of names, cities, ids"))


def _check_tags(obj, where, out, owners, known):
    owner = obj.get("owner")
    if not isinstance(owner, str) or owner not in owners:
        out.append((where, f"owner '{owner}' is not a tag of docs/design/world_1954.md"))
    c = obj.get("controller")
    if c is not None and c not in owners:
        out.append((where, f"controller '{c}' is not a tag of docs/design/world_1954.md"))
    for k in TAG_LISTS:
        if k not in obj:
            continue
        if not _strs(obj[k]):
            out.append((where, f"{k} must be a list of tags"))
            continue
        for t in obj[k]:
            if t not in known:
                out.append((where, f"{k}: unknown tag '{t}'"))


def validate(mod_root: Path) -> tuple[dict[str, dict], list[tuple[str, str]]]:
    """Load every region file. Returns ({file name: data}, [(where, message)])."""
    mod_root = Path(mod_root)
    owners = owner_tags(mod_root)
    known = owners | taglib.known_tags(mod_root)
    data: dict[str, dict] = {}
    out: list[tuple[str, str]] = []
    ids: dict[str, str] = {}
    default_of: dict[str, str] = {}
    capital_of: dict[str, str] = {}
    keys: dict[str, str] = {}
    for path in region_files(mod_root):
        name = path.name
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            out.append((name, f"cannot read: {exc}"))
            continue
        if not isinstance(doc, dict):
            out.append((name, "top level must be an object"))
            continue
        data[name] = doc
        for k in sorted(set(doc) - {"region", "notes", "defaults", "rules", "splits", "capitals"}):
            out.append((name, f"unknown top-level field '{k}'"))
        for i, d in enumerate(doc.get("defaults", [])):
            where = f"{name} defaults[{i}]"
            if not isinstance(d, dict):
                out.append((where, "must be an object"))
                continue
            for k in sorted(set(d) - DEFAULT_KEYS):
                out.append((where, f"unknown field '{k}'"))
            src = d.get("owner_1936")
            if not isinstance(src, str) or not _TAG.match(src):
                out.append((where, f"owner_1936 '{src}' is not a tag"))
            elif src in default_of:
                out.append((where, f"1936 owner {src} already has a default in {default_of[src]}"))
            else:
                default_of[src] = name
            _check_tags(d, where, out, owners, known)
        for i, r in enumerate(doc.get("rules", [])):
            rid = r.get("id") if isinstance(r, dict) else None
            where = f"{name} rule {rid or i}"
            if not isinstance(r, dict):
                out.append((where, "must be an object"))
                continue
            for k in sorted(set(r) - RULE_KEYS):
                out.append((where, f"unknown field '{k}'"))
            if not isinstance(rid, str) or not _ID.match(rid):
                out.append((where, "id must match [a-z0-9_]+"))
            elif rid in ids:
                out.append((where, f"id already used in {ids[rid]}"))
            else:
                ids[rid] = name
            for k in ("real_world", "source"):
                if not isinstance(r.get(k), str) or not r[k].strip():
                    out.append((where, f"{k} is required"))
            _check_match(r.get("match"), where, out)
            _check_tags(r, where, out, owners, known)
        for i, s in enumerate(doc.get("splits", [])):
            sid = s.get("id") if isinstance(s, dict) else None
            where = f"{name} split {sid or i}"
            if not isinstance(s, dict):
                out.append((where, "must be an object"))
                continue
            for k in sorted(set(s) - SPLIT_KEYS):
                out.append((where, f"unknown field '{k}'"))
            if not isinstance(sid, str) or not _ID.match(sid):
                out.append((where, "id must match [a-z0-9_]+"))
            elif sid in ids:
                out.append((where, f"id already used in {ids[sid]}"))
            else:
                ids[sid] = name
            for k in ("real_world", "source"):
                if not isinstance(s.get(k), str) or not s[k].strip():
                    out.append((where, f"{k} is required"))
            _check_match(s.get("from"), where + " from", out)
            targets = s.get("targets")
            if not isinstance(targets, list) or len(targets) < 2:
                out.append((where, "needs at least two targets"))
                continue
            if sum(1 for t in targets if isinstance(t, dict) and t.get("keeps_id") is True) != 1:
                out.append((where, "exactly one target must have keeps_id true"))
            for j, t in enumerate(targets):
                tw = f"{where} target {j}"
                if not isinstance(t, dict):
                    out.append((tw, "must be an object"))
                    continue
                for k in sorted(set(t) - TARGET_KEYS):
                    out.append((tw, f"unknown field '{k}'"))
                if not isinstance(t.get("name"), str) or not t["name"].strip():
                    out.append((tw, "name is required"))
                if not t.get("keeps_id"):
                    key = t.get("key")
                    if not isinstance(key, str) or not _KEY.match(key):
                        out.append((tw, "key must match BUR_STATE_[A-Z0-9_]+"))
                    elif key in keys:
                        out.append((tw, f"key {key} already used in {keys[key]}"))
                    else:
                        keys[key] = where
                if not (_strs(t.get("seeds", [])) and (t.get("seeds") or t.get("seed_provinces"))):
                    out.append((tw, "needs seeds (victory point names) or seed_provinces"))
                _check_tags(t, tw, out, owners, known)
        for i, c in enumerate(doc.get("capitals", [])):
            tag = c.get("tag") if isinstance(c, dict) else None
            where = f"{name} capital {tag or i}"
            if not isinstance(c, dict):
                out.append((where, "must be an object"))
                continue
            for k in sorted(set(c) - CAPITAL_KEYS):
                out.append((where, f"unknown field '{k}'"))
            if tag not in owners:
                out.append((where, "tag is not a tag of docs/design/world_1954.md"))
            elif tag in capital_of:
                out.append((where, f"capital already given in {capital_of[tag]}"))
            else:
                capital_of[tag] = name
            if not isinstance(c.get("city"), str) or not c["city"].strip():
                out.append((where, "city is required"))
            _check_match({k: c[k] for k in ("names", "cities", "ids") if k in c}, where, out)
    if data:
        for tag in sorted(owners - set(capital_of)):
            out.append(("capitals", f"no capital entry for {tag}"))
    return data, out


def validate_economy(mod_root: Path) -> tuple[dict, list[tuple[str, str]]]:
    path = Path(mod_root) / ECONOMY
    if not path.is_file():
        return {}, []
    out: list[tuple[str, str]] = []
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        return {}, [(path.name, f"cannot read: {exc}")]
    owners = owner_tags(mod_root)
    f = doc.get("default_manpower_factor")
    if not isinstance(f, (int, float)) or not 0.5 <= f <= 3:
        out.append((path.name, "default_manpower_factor must be a number between 0.5 and 3"))
    for tag, c in sorted(doc.get("countries", {}).items()):
        where = f"{path.name} {tag}"
        if tag not in owners:
            out.append((where, "not a tag of docs/design/world_1954.md"))
        for k in ("civilian", "military", "dockyards"):
            if not isinstance(c.get(k), int) or c[k] < 0:
                out.append((where, f"{k} must be a non-negative integer"))
        mf = c.get("manpower_factor", 1)
        if not isinstance(mf, (int, float)) or not 0.5 <= mf <= 3:
            out.append((where, "manpower_factor must be a number between 0.5 and 3"))
        if not isinstance(c.get("source"), str) or not c["source"].strip():
            out.append((where, "source is required"))
    return doc, out
