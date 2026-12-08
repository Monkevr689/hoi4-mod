#!/usr/bin/env python3
"""Turn the owner's art sheets in art_raw/ into game icons, and say which icon goes where.

The sheets are grids of icons on black. This tool finds the panels (separated by grey lines) and the
3 × 3 icons inside each panel, removes the black background with a flood fill from the edges of each
icon (so dark parts *inside* an icon are kept), un-mixes the black from soft edges, trims and resizes.
It never writes game files itself: `tools/gen_art.py` calls `render()` and writes the textures, and
`tools/gen_gui.py` writes the sprites, so the art pipeline keeps one writer.

The tables at the bottom are the only place to change which picture a focus, spirit, technology,
superevent or event uses.

Single pictures ("drop-ins"): a file in art_raw/ named after a placeholder of docs/ASSETS.md, as
docs/ART_PROMPTS.md gives it (`BUR_evt_press.png`), replaces that placeholder. `drop_in()` finds it and
`from_drop()` cuts it to the game's size; `tools/gen_art.py` writes it and marks the row final.

Usage:
  python3 tools/import_art.py --sheet OUT.png     contact sheet of every icon and where it is used
  python3 tools/import_art.py --missing           focuses, spirits and technologies without an icon
  python3 tools/import_art.py --drops             the drop-in files found and what they replace
"""

from __future__ import annotations

import argparse
import functools
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
RAW = ROOT / "art_raw"

# Background removal: pixels darker than BG_HIGH that are connected to the edge of the icon are
# background; their alpha rises from 0 at BG_LOW to 1 at BG_HIGH (soft edges, glows, smoke).
# Measured on the sheets: the background is 0–4 (max of R, G, B) almost everywhere.
BG_LOW, BG_HIGH = 5, 20
EDGE_FADE = 6       # px: content cut off by the edge of its cell fades out instead of stopping hard


@dataclass(frozen=True)
class Sheet:
    file: str
    panel_cols: int
    panel_rows: int
    names: tuple          # reading order: panel by panel (left to right, top to bottom), then row by row


TECH = (
    # infantry
    "semi_auto_rifle", "assault_rifle", "machine_gun", "rocket_launcher", "body_armour", "field_radio",
    "skis", "pack_mule", "mortar",
    # armour and artillery
    "tank_early", "tank_heavy", "tank_light", "wheeled_apc", "tracked_apc", "towed_howitzer",
    "self_propelled_gun", "rocket_truck", "recoilless_rifle",
    # air
    "piston_fighter", "jet_fighter", "delta_jet", "jet_bomber", "transport_plane", "transport_helicopter",
    "attack_helicopter", "sam_launcher", "ballistic_missile",
    # navy and air defence
    "patrol_boat", "torpedo_boat", "submarine", "destroyer", "sea_mine", "coastal_battery",
    "aa_gun", "sam_vehicle", "radar",
    # electronics and industry
    "vacuum_tube", "transistor", "mainframe", "circuit_board", "satellite", "machine_tools",
    "car_factory", "refinery", "chemistry",
    # nuclear and intelligence
    "uranium_ore", "nuclear_plant", "centrifuges", "atom", "gas_mask", "spy_camera",
    "cipher_machine", "film_reel", "tape_recorder",
)
SPIRIT = (
    "ruins", "broken_bowl", "cracked_crown", "torn_flag", "chained_anchor", "cracked_assembly",
    "dagger", "helmet_crutch", "burning_field",
    "mountain_fortress", "raised_rifles", "trowel_bricks", "wheat_sheaf", "saluting_officer", "gears",
    "open_book", "shield", "sunrise_mountains",
    "red_star", "globe_briefcase", "eye_in_shadow", "hidden_crates", "protest_sign", "lion_helmet",
    "bell", "medals", "olive_branch",
)
FOCUS = (
    # the crown
    "crown_veiled", "throne", "palace", "ballot_box", "officer_cap", "sealed_letter",
    "torch_crowd", "monastery", "broken_seal",
    # law and parliament
    "crown_cross", "scales", "scripture", "handshake", "printing_press", "raised_hands",
    "cathedral", "factory_rose", "chamber",
    # the left
    "red_star", "raised_fist", "hammer_wheat", "tractor", "red_flag", "barn",
    "broken_chains", "hidden_rifle", "village",
    # order and force
    "tank_columns", "marching_boots", "watchtower", "eagle", "gagged_speaker", "iron_gate",
    "dossier", "armoured_fist", "castle",
    # the economy
    "dam", "foundry", "viaduct", "port_cranes", "oil_derrick", "power_lines",
    "fairground", "coins", "apartment_block",
    # war and the world
    "shipka", "crossed_rifles", "map_arrows", "river_valley", "wheat_fields", "warship",
    "jet_fighter", "treaty", "balkan_rings",
)
SHEETS = {
    "tech": Sheet("icons_tech.webp", 3, 2, TECH),
    "spirit": Sheet("icons_spirits.webp", 3, 1, SPIRIT),
    "focus": Sheet("icons_focus.webp", 3, 2, FOCUS),
}
# Six collages, two columns by three rows, reading order.
BANNER_FILE = "banners.webp"
BANNERS = ("crown", "parliament", "left", "authority", "industry", "war")
# Photos with a known licence only (art_raw/README.md). Not used in the game yet: no event fits them;
# they are on the contact sheet so a later event can be written for them. The crop keeps out anything
# anachronistic.
PHOTOS = {
    "soviet_cruiser": ("photo_pexels_11478664.avif", (520, 20, 1010, 432)),
}

# --- sizes (docs/ASSETS.md; the ones marked verify there are still to be checked in game) -------------
FOCUS_SIZE = (95, 85)
SPIRIT_SIZE = (64, 64)
TECH_SIZE = (64, 64)
BANNER_SIZE = (900, 420)    # our superevent window's picture


# --- slicing ------------------------------------------------------------------------------------------
def _runs(mask) -> list[list[int]]:
    out: list[list[int]] = []
    for i, v in enumerate(mask):
        if v and out and out[-1][1] == i - 1:
            out[-1][1] = i
        elif v:
            out.append([i, i])
    return out


def _panel_bounds(lum: np.ndarray, axis: int) -> list[tuple[int, int]]:
    """Spans between grey separator lines along one axis (0 = columns, 1 = rows)."""
    med = np.median(lum, axis=axis)
    std = lum.std(axis=axis)
    n = len(med)
    sep = (med > 25) & (med < 120) & (std < 25)
    inner = [r for r in _runs(sep) if 5 < r[0] < n - 5]
    edges = [0] + [v for r in inner for v in (r[0], r[1] + 1)] + [n]
    spans = [(edges[2 * k], edges[2 * k + 1]) for k in range(len(edges) // 2)]
    return [s for s in spans if s[1] - s[0] > 60]      # drop slivers at the sheet's edge


def _split(profile: np.ndarray, n: int) -> list[tuple[int, int]]:
    """Cut a panel into n parts at the emptiest place near each n-th."""
    length = len(profile)
    cuts = [0]
    for k in range(1, n):
        c = length * k // n
        lo, hi = c - length // 8, c + length // 8
        seg = profile[lo:hi]
        low = seg <= seg.min() + 1
        best = max(_runs(low), key=lambda r: r[1] - r[0])
        cuts.append(lo + (best[0] + best[1]) // 2)
    cuts.append(length)
    return [(cuts[i], cuts[i + 1]) for i in range(n)]


@functools.lru_cache(maxsize=None)
def _load(file: str) -> np.ndarray:
    return np.asarray(Image.open(RAW / file).convert("RGB"))


@functools.lru_cache(maxsize=None)
def cells(kind: str) -> dict[str, tuple[int, int, int, int]]:
    """name -> (x0, y0, x1, y1) on the sheet."""
    sheet = SHEETS[kind]
    rgb = _load(sheet.file)
    lum = rgb.max(axis=2).astype(np.int16)
    cols = _panel_bounds(lum, 0)
    rows = _panel_bounds(lum, 1)
    if len(cols) != sheet.panel_cols or len(rows) != sheet.panel_rows:
        raise SystemExit(f"{sheet.file}: found {len(cols)}×{len(rows)} panels, expected "
                         f"{sheet.panel_cols}×{sheet.panel_rows}")
    boxes = []
    for r0, r1 in rows:
        for c0, c1 in cols:
            x0, y0, x1, y1 = c0 + 3, r0 + 3, c1 - 3, r1 - 3   # stay clear of the separator lines
            content = lum[y0:y1, x0:x1] > 30
            for a, b in _split(content.sum(axis=1), 3):
                for c, d in _split(content.sum(axis=0), 3):
                    boxes.append((x0 + c, y0 + a, x0 + d, y0 + b))
    if len(boxes) != len(sheet.names):
        raise SystemExit(f"{sheet.file}: {len(boxes)} icons found, {len(sheet.names)} names listed")
    return dict(zip(sheet.names, boxes))


def _flood(candidate: np.ndarray, seed: np.ndarray) -> np.ndarray:
    """Pixels of `candidate` connected (4-neighbour) to `seed`."""
    m = seed & candidate
    while True:
        g = m.copy()
        g[1:] |= m[:-1]
        g[:-1] |= m[1:]
        g[:, 1:] |= m[:, :-1]
        g[:, :-1] |= m[:, 1:]
        g &= candidate
        if np.array_equal(g, m):
            return m
        m = g


def cut_out(rgb: np.ndarray) -> Image.Image:
    """RGBA with the black background removed; dark areas not connected to the edge are kept."""
    lum = rgb.max(axis=2).astype(np.float32)
    candidate = lum < BG_HIGH
    border = np.zeros_like(candidate)
    border[0, :] = border[-1, :] = border[:, 0] = border[:, -1] = True
    bg = _flood(candidate, border)
    alpha = np.ones(lum.shape, np.float32)
    alpha[bg] = np.clip((lum[bg] - BG_LOW) / (BG_HIGH - BG_LOW), 0.0, 1.0)
    h, w = lum.shape
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.minimum(np.minimum(yy, h - 1 - yy), np.minimum(xx, w - 1 - xx)).astype(np.float32)
    alpha *= np.clip(dist / EDGE_FADE, 0.0, 1.0)
    # The sheet is the icon composited over black: colour = alpha * true colour. Undo that.
    safe = np.maximum(alpha, 0.04)[..., None]
    colour = np.clip(rgb.astype(np.float32) / safe, 0, 255)
    out = np.dstack([colour, alpha * 255]).astype(np.uint8)
    img = Image.fromarray(out, "RGBA")
    box = Image.fromarray((alpha > 0.05).astype(np.uint8) * 255).getbbox()
    return img.crop(box) if box else img


def _parse_key(key: str) -> tuple[str, str]:
    kind, _, name = key.partition(":")
    if kind not in SHEETS or name not in SHEETS[kind].names:
        raise KeyError(f"unknown icon '{key}'")
    return kind, name


@functools.lru_cache(maxsize=None)
def icon(key: str) -> Image.Image:
    """The cut-out master of an icon, e.g. icon('focus:throne')."""
    kind, name = _parse_key(key)
    x0, y0, x1, y1 = cells(kind)[name]
    return cut_out(_load(SHEETS[kind].file)[y0:y1, x0:x1])


def fit(img: Image.Image, size: tuple[int, int], margin: int = 1) -> Image.Image:
    """Scale to fit inside `size` less a margin, centred on a transparent canvas."""
    w, h = size
    scale = min((w - 2 * margin) / img.width, (h - 2 * margin) / img.height)
    nw, nh = max(1, round(img.width * scale)), max(1, round(img.height * scale))
    small = img.resize((nw, nh), Image.LANCZOS)   # Pillow resamples RGBA with premultiplied alpha
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.alpha_composite(small, ((w - nw) // 2, (h - nh) // 2))
    return canvas


def render(key: str, size: tuple[int, int]) -> Image.Image:
    return fit(icon(key), size)


@functools.lru_cache(maxsize=None)
def banner_boxes() -> dict[str, tuple[int, int, int, int]]:
    rgb = _load(BANNER_FILE)
    lum = rgb.max(axis=2).astype(np.int16)
    h, w = lum.shape
    cols = _split(lum.mean(axis=0), 2)
    rows = _split(lum.mean(axis=1), 3)
    boxes = []
    for a, b in rows:
        for c, d in cols:
            sub = lum[a:b, c:d]
            # trim the dark gutters around each collage
            keep_r = np.where(sub.mean(axis=1) > 18)[0]
            keep_c = np.where(sub.mean(axis=0) > 18)[0]
            boxes.append((c + keep_c[0] + 2, a + keep_r[0] + 2, c + keep_c[-1] - 1, a + keep_r[-1] - 1))
    return dict(zip(BANNERS, boxes))


def banner(name: str, size: tuple[int, int] = BANNER_SIZE) -> Image.Image:
    """A collage cropped to the aspect of `size` (centred) and resized; opaque RGB."""
    x0, y0, x1, y1 = banner_boxes()[name]
    img = Image.fromarray(_load(BANNER_FILE)[y0:y1, x0:x1])
    return _cover(img, size)


def photo(name: str, size: tuple[int, int]) -> Image.Image:
    file, box = PHOTOS[name]
    img = Image.open(RAW / file).convert("RGB").crop(box)
    return _cover(img, size)


def _cover(img: Image.Image, size: tuple[int, int], top: float = 0.5) -> Image.Image:
    """Crop to the aspect of `size` and resize. `top` places a vertical crop: 0 keeps the top, 0.5 the
    middle (portraits use 0.2 so the face stays in)."""
    w, h = size
    target = w / h
    if img.width / img.height > target:
        nw = round(img.height * target)
        x = (img.width - nw) // 2
        img = img.crop((x, 0, x + nw, img.height))
    else:
        nh = round(img.width / target)
        y = round((img.height - nh) * top)
        img = img.crop((0, y, img.width, y + nh))
    return img.resize(size, Image.LANCZOS)


# --- drop-ins: single pictures named after a placeholder ------------------------------------------------
DROP_EXTS = (".png", ".jpg", ".jpeg", ".webp")
PORTRAIT_KINDS = ("Leader portrait", "Leader portrait (shared)")


def drop_stem(asset: str) -> str:
    """The file name (without extension) for an asset of docs/ASSETS.md: 'BUR_royalist icon' ->
    'BUR_royalist_icon'. tools/art_prompts.py gives the same names."""
    return re.sub(r"[^A-Za-z0-9_]+", "_", asset).strip("_")


def drop_in(asset: str, raw: Path = RAW) -> Path | None:
    for ext in DROP_EXTS:
        for p in (raw / (drop_stem(asset) + ext), raw / (drop_stem(asset) + ext.upper())):
            if p.is_file():
                return p
    return None


def from_drop(path: Path, size: tuple[int, int], kind: str) -> Image.Image:
    """A drop-in picture cut to the game's size. Icons lose their black background; portraits keep the
    upper part of the picture."""
    img = Image.open(path)
    if kind == "Ideology icon":
        return fit(cut_out(np.asarray(img.convert("RGB"))), size)
    if kind in PORTRAIT_KINDS:
        return _cover(img.convert("RGB"), size, top=0.2)
    return _cover(img.convert("RGB"), size)


# --- drop-in icon sheets: nine icons from one prompt ----------------------------------------------------
# A 3 × 3 grid of icons on black (docs/ART_PROMPTS.md has one prompt per sheet). Cells are read left to
# right, top to bottom. Each cell is found at the emptiest line between icons, its black background is
# removed by the same edge flood fill as the owner's sheets (dark detail inside an icon stays), and it is
# fitted to the game's size. A single drop-in named after one icon wins over its sheet.
IDEOLOGY_ORDER = ("royalist", "constitutionalist", "liberal", "socdem", "agrarian", "marxist", "natcom",
                  "libsoc", "chrdem", "junta", "natcon", "fascist", "technocrat", "federalist")
DROP_SHEETS = {
    "BUR_sheet_ideology_icons_1": tuple(f"BUR_{k} icon" for k in IDEOLOGY_ORDER[:9]),
    "BUR_sheet_ideology_icons_2": tuple(f"BUR_{k} icon" for k in IDEOLOGY_ORDER[9:]),
}


def sheet_of(asset: str) -> tuple[str, int] | None:
    """(sheet stem, cell index) of an icon that has a sheet prompt, else None."""
    for stem, names in DROP_SHEETS.items():
        if asset in names:
            return stem, names.index(asset)
    return None


def sheet_source(asset: str, raw: Path = RAW) -> tuple[Path, int] | None:
    """The sheet file in art_raw/ that holds this icon, and its cell, if the owner has uploaded it."""
    found = sheet_of(asset)
    if found is None:
        return None
    path = drop_in(found[0], raw)
    return (path, found[1]) if path else None


def sheet_cells(rgb: np.ndarray) -> list[tuple[int, int, int, int]]:
    """The nine cells (x0, y0, x1, y1) of a 3 × 3 icon sheet, in reading order."""
    content = rgb.max(axis=2) > 30
    rows = _split(content.sum(axis=1), 3)
    cols = _split(content.sum(axis=0), 3)
    return [(c0, r0, c1, r1) for r0, r1 in rows for c0, c1 in cols]


def from_sheet(path: Path, index: int, size: tuple[int, int]) -> Image.Image:
    rgb = np.asarray(Image.open(path).convert("RGB"))
    x0, y0, x1, y1 = sheet_cells(rgb)[index]
    return fit(cut_out(rgb[y0:y1, x0:x1]), size)


def small_from_large(big: Image.Image, size: tuple[int, int]) -> Image.Image:
    """The advisor portrait: the head and shoulders of the large portrait (gen_art.make_small_portrait)."""
    h = round(big.width * size[1] / size[0])
    return big.crop((0, 0, big.width, h)).resize(size, Image.LANCZOS)


# --- where each picture is used -----------------------------------------------------------------------
# Focus id -> icon. Focus files use the sprite GFX_BUR_focus_<id without BUR_> (gen_gui.py).
FOCUSES = {
    # The Crown
    "BUR_reg_regency_council_sits": "focus:crown_veiled",
    "BUR_reg_tutors_for_the_tsar": "focus:scripture",
    "BUR_reg_lessons_in_law": "focus:scales",
    "BUR_reg_a_term_at_the_academy": "focus:officer_cap",
    "BUR_reg_the_queens_signature": "focus:sealed_letter",
    "BUR_reg_the_oath_question": "focus:throne",
    # The Assembly
    "BUR_reg_count_the_votes": "focus:raised_hands",
    "BUR_reg_hold_the_concord": "focus:handshake",
    "BUR_reg_bring_pladne_in": "focus:village",
    "BUR_reg_the_budget_of_1954": "focus:coins",
    "BUR_reg_the_electoral_law": "focus:ballot_box",
    # The Army
    "BUR_reg_within_the_ceiling": "focus:crossed_rifles",
    "BUR_reg_mountain_doctrine": "focus:shipka",
    "BUR_reg_the_mountain_caches": "focus:hidden_rifle",
    "BUR_reg_watch_the_league": "focus:marching_boots",
    # Public Order
    "BUR_reg_the_directorate": "focus:watchtower",
    "BUR_reg_a_measure_of_amnesty": "focus:broken_chains",
    "BUR_reg_defence_of_the_realm": "focus:gagged_speaker",
    "BUR_reg_the_second_bureau": "focus:dossier",
    # Reconstruction
    "BUR_reg_the_treasury_ledger": "focus:treaty",
    "BUR_reg_rebuild_pernik": "focus:foundry",
    "BUR_reg_the_kazanlak_arsenal": "focus:factory_rose",
    "BUR_reg_the_four_roads": "focus:map_arrows",
    "BUR_reg_harvest_policy": "focus:wheat_fields",
    # The Great Powers
    "BUR_reg_the_commissions_good_graces": "focus:balkan_rings",
    "BUR_reg_an_answer_for_moscow": "focus:red_star",
    "BUR_reg_an_answer_for_london": "focus:crown_cross",
    "BUR_reg_a_window_to_belgrade": "focus:river_valley",
    "BUR_reg_the_consul_in_plovdiv": "focus:fairground",
    # The Truth
    "BUR_reg_questions_at_vrana": "focus:palace",
    "BUR_reg_the_gate_log": "focus:iron_gate",
    "BUR_reg_keep_the_file_open": "focus:broken_seal",
    # The generic 1954 tree
    "BUR_gen_postwar_reconstruction": "focus:apartment_block",
    "BUR_gen_industrial_investment": "focus:port_cranes",
    "BUR_gen_consumer_economy": "focus:tractor",
    "BUR_gen_infrastructure_programme": "focus:viaduct",
    "BUR_gen_research_institutes": "focus:power_lines",
    "BUR_gen_the_modern_army": "focus:tank_columns",
    "BUR_gen_the_jet_age": "focus:jet_fighter",
    "BUR_gen_the_postwar_navy": "focus:warship",
    "BUR_gen_political_consolidation": "focus:chamber",
    "BUR_gen_civil_service_reform": "focus:printing_press",
}
# Idea (without BUR_) -> icon. The idea keeps `picture = BUR_<idea>`; its sprite points at the icon.
SPIRITS = {
    "rila_armistice": "spirit:olive_branch",
    "iron_rose": "spirit:mountain_fortress",
    "two_fronts_scars": "spirit:helmet_crutch",
    "varna_lease": "spirit:chained_anchor",
    "the_tsars_last_week": "spirit:cracked_crown",
    "regency_council": "spirit:shield",
    "young_tsar": "spirit:sunrise_mountains",
    "national_mourning": "spirit:bell",
    "testament_regency": "spirit:open_book",
    "assembly_regency": "spirit:cracked_assembly",
    "interim_regency": "spirit:lion_helmet",
    "press_law": "tech:film_reel",
    "defence_of_the_realm": "spirit:dagger",
    "spirit_unrest": "spirit:protest_sign",
    "spirit_army_restless": "spirit:raised_rifles",
    "spirit_coalition_fragile": "spirit:torn_flag",
    "spirit_crown_respected": "spirit:medals",
    "spirit_moscows_shadow": "spirit:eye_in_shadow",
    "spirit_western_lifeline": "spirit:globe_briefcase",
    "bureau_funding_2": "spirit:gears",
    "bureau_funding_3": "tech:machine_tools",
    "haemus_doctrine": "tech:pack_mule",
    "mountain_signals": "tech:field_radio",
    "commission_scrutiny": "tech:spy_camera",
    "soviet_satellite": "spirit:red_star",
    # the Soviet crisis (events/BUR_crisis.txt)
    "soviet_security_mission": "spirit:red_star",
    "soviet_occupation": "spirit:ruins",
    # bills of the Assembly (tools/gen_assembly.py)
    "provisional_twelfths": "spirit:broken_bowl",
    "army_estimates": "spirit:saluting_officer",
    "cooperative_act": "spirit:wheat_sheaf",
}
# Technology id -> icon (sprite GFX_<tech>_medium; the name pattern is to verify in game).
TECHNOLOGIES = {
    "BUR_tech_small_arms_1": "tech:semi_auto_rifle",
    "BUR_tech_small_arms_2": "tech:assault_rifle",
    "BUR_tech_small_arms_3": "tech:machine_gun",
    "BUR_tech_antitank_1": "tech:recoilless_rifle",
    "BUR_tech_antitank_2": "tech:rocket_launcher",
    "BUR_tech_antiair_1": "tech:aa_gun",
    "BUR_tech_antiair_2": "tech:sam_vehicle",
    "BUR_tech_artillery_1": "tech:towed_howitzer",
    "BUR_tech_rocket_artillery_1": "tech:rocket_truck",
}
# Superevent key (tools/gen_superevents.py) -> collage. The others keep their procedural picture.
SUPEREVENT_ART = {
    "iron_rose": "crown",
}


def spirit_icon_keys() -> list[str]:
    """Every icon that gets a spirit-sized texture: the whole spirit sheet, plus any other icon a
    spirit uses."""
    keys = [f"spirit:{n}" for n in SPIRIT]
    keys += [k for k in SPIRITS.values() if k not in keys]
    return keys


def slug(key: str) -> str:
    return key.replace(":", "_")


def classify_raw(rows, raw: Path = RAW) -> dict[str, str]:
    """What each file in art_raw/ is: a known sheet, a 3 × 3 drop-in sheet, a drop-in for a register row,
    a licensed photo, or a file that matches nothing (to be renamed). `rows` are the register rows
    (art_prompts.register_rows)."""
    by_stem = {drop_stem(r.name): r for r in rows}
    known = {s.file: f"icon sheet ({len(s.names)} icons)" for s in SHEETS.values()}
    known[BANNER_FILE] = f"collage sheet ({len(BANNERS)} collages)"
    for name, (f, _box) in PHOTOS.items():
        known[f] = f"licensed photo ({name}; art_raw/README.md)"
    out = {}
    for f in sorted(raw.iterdir()) if raw.is_dir() else []:
        if f.name in known:
            out[f.name] = known[f.name]
        elif f.suffix.lower() not in DROP_EXTS:
            if f.name != "README.md":
                out[f.name] = "not an image this pipeline reads (PNG, JPG or WEBP)"
        elif f.stem in DROP_SHEETS:
            names = DROP_SHEETS[f.stem]
            out[f.name] = f"3 × 3 sheet: {len(names)} icons ({', '.join(names)})"
        elif f.stem in by_stem:
            r = by_stem[f.stem]
            out[f.name] = f"drop-in for {r.name} ({r.kind}, {r.size})"
        else:
            out[f.name] = "MATCHES NOTHING: rename it to a 'Save as' name of docs/ART_PROMPTS.md"
    return out


# --- checks and the contact sheet ---------------------------------------------------------------------
def missing() -> dict[str, list[str]]:
    """Focuses, spirits and BUR technologies in the mod without imported art."""
    out: dict[str, list[str]] = {"focus": [], "spirit": [], "technology": []}
    for f in sorted((ROOT / "common/national_focus").glob("*.txt")):
        for fid in re.findall(r"\bfocus\s*=\s*\{\s*id\s*=\s*(\w+)", f.read_text(encoding="utf-8-sig")):
            if fid not in FOCUSES:
                out["focus"].append(fid)
    for f in sorted((ROOT / "common/ideas").glob("*.txt")):
        for pic in re.findall(r"\bpicture\s*=\s*BUR_(\w+)", f.read_text(encoding="utf-8-sig")):
            if pic not in SPIRITS and pic not in out["spirit"]:
                out["spirit"].append(pic)
    for f in sorted((ROOT / "common/technologies").glob("*.txt")):
        for tid in re.findall(r"^\t(BUR_\w+)\s*=\s*\{", f.read_text(encoding="utf-8-sig"), re.M):
            if tid not in TECHNOLOGIES:
                out["technology"].append(tid)
    return out


def usage() -> dict[str, list[str]]:
    used: dict[str, list[str]] = {}
    for fid, k in FOCUSES.items():
        used.setdefault(k, []).append(fid)
    for idea, k in SPIRITS.items():
        used.setdefault(k, []).append(f"BUR_{idea}")
    for tid, k in TECHNOLOGIES.items():
        used.setdefault(k, []).append(tid)
    return used


def contact_sheet(out: Path) -> None:
    """Every icon at game size on a dark panel and on a light one (holes show up on light), with its
    name and where it is used; then the collages and photos."""
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10)
        head = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    except OSError:
        font = head = ImageFont.load_default()
    used = usage()
    sections = [("Focus icons, 95 × 85 (art_raw/icons_focus.webp)", "focus", FOCUS_SIZE),
                ("Spirit icons, 64 × 64 (art_raw/icons_spirits.webp)", "spirit", SPIRIT_SIZE),
                ("Technology icons, 64 × 64 (art_raw/icons_tech.webp)", "tech", TECH_SIZE)]
    cw, ch, per_row = 196, 150, 9
    blocks = []
    for title, kind, size in sections:
        names = SHEETS[kind].names
        rows = -(-len(names) // per_row)
        blk = Image.new("RGB", (cw * per_row, 30 + rows * ch), (24, 25, 27))
        d = ImageDraw.Draw(blk)
        d.text((8, 6), title, font=head, fill=(210, 214, 210))
        for i, n in enumerate(names):
            key = f"{kind}:{n}"
            x, y = (i % per_row) * cw, 30 + (i // per_row) * ch
            img = render(key, size).resize((size[0] * 1, size[1] * 1))
            dark = Image.new("RGBA", (94, 94), (34, 36, 38, 255))
            light = Image.new("RGBA", (94, 94), (176, 176, 170, 255))
            for bg, ox in ((dark, 0), (light, 96)):
                bg.alpha_composite(img, ((94 - img.width) // 2, (94 - img.height) // 2))
                blk.paste(bg.convert("RGB"), (x + 2 + ox, y + 4))
            d.text((x + 4, y + 102), n, font=font, fill=(220, 220, 214))
            uses = used.get(key, [])
            label = ", ".join(u.replace("BUR_reg_", "").replace("BUR_gen_", "gen:").replace("BUR_tech_", "tech:")
                              .replace("BUR_", "") for u in uses) or "(not used yet)"
            colour = (110, 196, 190) if uses else (120, 120, 116)
            for j, line in enumerate(_wrap(label, 34)[:2]):
                d.text((x + 4, y + 116 + j * 12), line, font=font, fill=colour)
        blocks.append(blk)
    # collages and photos
    bw = cw * per_row
    thumbs = [(f"banner: {n}" + (" (superevent: The Iron Rose)" if n in SUPEREVENT_ART.values() else ""),
               banner(n, (450, 210))) for n in BANNERS]
    thumbs += [(f"photo: {n} (event picture, before grading)", photo(n, (210, 176))) for n in PHOTOS]
    rows = -(-len(thumbs) // 3)
    blk = Image.new("RGB", (bw, 30 + rows * 240), (24, 25, 27))
    d = ImageDraw.Draw(blk)
    d.text((8, 6), "Collages (900 × 420 superevent pictures) and photos", font=head, fill=(210, 214, 210))
    for i, (label, im) in enumerate(thumbs):
        x, y = (i % 3) * (bw // 3) + 8, 30 + (i // 3) * 240
        blk.paste(im, (x, y))
        d.text((x, y + im.height + 4), label, font=font, fill=(220, 220, 214))
    blocks.append(blk)
    sheet = Image.new("RGB", (bw, sum(b.height for b in blocks)), (24, 25, 27))
    y = 0
    for b in blocks:
        sheet.paste(b, (0, y))
        y += b.height
    sheet.save(out)


def _wrap(text: str, width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split(" "):
        if len(cur) + len(word) + 1 > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    return lines + [cur]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--sheet", help="write a contact sheet PNG here")
    ap.add_argument("--missing", action="store_true", help="list focuses, spirits and techs without an icon")
    ap.add_argument("--drops", action="store_true", help="list drop-in pictures in art_raw/ and what they replace")
    args = ap.parse_args(argv)
    for kind in SHEETS:
        print(f"{SHEETS[kind].file}: {len(cells(kind))} icons")
    print(f"{BANNER_FILE}: {len(banner_boxes())} collages")
    if args.sheet:
        contact_sheet(Path(args.sheet))
        print(f"contact sheet: {args.sheet}")
    if args.missing:
        for kind, items in missing().items():
            print(f"{kind} without an icon: {len(items)}")
            for item in items:
                print(f"  {item}")
    if args.drops:
        import art_prompts
        for f, what in classify_raw(art_prompts.register_rows()).items():
            print(f"  {f}: {what}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
