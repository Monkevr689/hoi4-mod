#!/usr/bin/env python3
"""Render rough previews of the mod's own GUI windows, without the game.

Reads interface/BUR_ui.gui and the .gfx sprites, the textures under gfx/, the English localisation and
the scripted localisation, and draws every window as a PNG. A window with two modes (elements named
_idle_ and _vote_, shown one set at a time by its scripted GUI) is drawn twice: NAME.png without the
_vote_ elements and NAME_vote.png without the _idle_ ones. Text is wrapped to each text box with a
font of about the same size as the game's, and every text is filled with its longest possible value
(the longest branch of a scripted localisation, three-digit numbers), so the preview shows the worst
case. Problems are printed:

  OVERFLOW  a text needs more lines than its box allows (the game would cut it off)
  WIDE      a button label is wider than its button
  OVERLAP   two texts or buttons of one window cover each other

With --screen WxH (repeatable) every window is also placed on a screen of that size by its position and
orientation, beside the top bar, and saved as screen_<W>x<H>_<window>.png. Two more problems:

  OFFSCREEN a window does not fit on the screen
  TOPBAR    a window covers the game's top bar or ours (the band above TOPBAR_BOTTOM)

This is a layout check, not a screenshot: the game's fonts, colours and scaling differ. Exit status is
1 when there are problems.

Usage: python3 tools/preview_gui.py OUT_DIR [--window NAME] [--screen 1920x1080 --screen 2560x1440]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))

from burlib import pdx  # noqa: E402
from burlib.loc import read_loc  # noqa: E402

GUI_FILE = "interface/BUR_ui.gui"
GFX_FILES = ("interface/BUR_ui.gfx", "interface/BUR_ideas.gfx")
LOC_DIR = "localisation/english"
SCRIPTED_LOC = "common/scripted_localisation"

# Game font → (preview font file, pixel size, line height). Approximate on purpose.
FONTS = {
    "hoi_16mbs": ("LiberationSans-Regular.ttf", 13, 16),
    "hoi_18mbs": ("LiberationSans-Bold.ttf", 14, 18),
    "hoi_24header": ("LiberationSerif-Bold.ttf", 20, 24),
    "hoi_36header": ("LiberationSerif-Bold.ttf", 30, 36),
}
FONT_DIRS = [Path("/usr/share/fonts/truetype/liberation"), Path("/usr/share/fonts/truetype/dejavu")]
TEXT = (226, 214, 190)
# The game's own top bar ends at about y = 64 at UI scale 1 (our strip is placed there, see gen_gui.py);
# ours is 44 px below it. A window must stay below both. The 64 is an assumption until checked in game.
GAME_TOPBAR = 64
TOPBAR_BOTTOM = GAME_TOPBAR + 44
SCREENS = ("1920x1080", "2560x1440")
WARN = (230, 40, 30)


def font(name: str) -> tuple[ImageFont.FreeTypeFont, int]:
    file, size, line = FONTS.get(name, FONTS["hoi_16mbs"])
    for d in FONT_DIRS:
        if (d / file).is_file():
            return ImageFont.truetype(str(d / file), size), line
    return ImageFont.load_default(), line


# --- inputs -------------------------------------------------------------------------------------------
def load_sprites() -> dict[str, tuple[str, int]]:
    sprites = {}
    for rel in GFX_FILES:
        res, _ = pdx.parse_file(ROOT / rel)
        for pair, _parents in pdx.walk(res.root):
            if pair.key == "spriteType" and isinstance(pair.value, pdx.Block):
                b = pair.value
                sprites[b.value("name")] = (b.value("texturefile"), int(b.value("noOfFrames") or 1))
    return sprites


def load_loc() -> dict[str, str]:
    out = {}
    for f in sorted((ROOT / LOC_DIR).glob("*.yml")):
        lf = read_loc(str(f), f.relative_to(ROOT).as_posix(), strict=False)
        for e in lf.entries:
            out[e.key] = e.value.replace('\\"', '"').replace("\\n", "\n")
    return out


def load_scripted_loc() -> dict[str, list[str]]:
    out = {}
    for path in sorted((ROOT / SCRIPTED_LOC).glob("*.txt")):
        _scripted_loc_file(path, out)
    return out


def _scripted_loc_file(path: Path, out: dict[str, list[str]]) -> None:
    res, _ = pdx.parse_file(path)
    for pair in res.root.pairs():
        if pair.key != "defined_text" or not isinstance(pair.value, pdx.Block):
            continue
        b = pair.value
        out[b.value("name")] = [t.value.value("localization_key") for t in b.get_all("text")
                                if isinstance(t.value, pdx.Block) and t.value.value("localization_key")]


class Resolver:
    """Turns a localisation key into the longest text it can show."""

    def __init__(self):
        self.loc = load_loc()
        self.defined = load_scripted_loc()

    def key(self, key: str, depth: int = 0) -> str:
        if key not in self.loc:
            return key  # shown verbatim, as the game would
        return self.text(self.loc[key], depth)

    def text(self, s: str, depth: int = 0) -> str:
        if depth > 6:
            return s

        def bracket(m):
            inner = m.group(1)
            if inner.startswith("?"):
                return "100"
            if inner in self.defined:
                options = [self.key(k, depth + 1) for k in self.defined[inner]]
                return max(options, key=len) if options else inner
            return "Bulgaria"

        s = re.sub(r"\[([^\[\]]+)\]", bracket, s)
        s = re.sub(r"\$([\w.]+)\$", lambda m: self.key(m.group(1), depth + 1), s)
        s = re.sub(r"£\w+", "", s)
        return re.sub(r"§.", "", s)


# --- drawing ------------------------------------------------------------------------------------------
def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, width: int) -> list[str]:
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(" "), ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def pos(block: pdx.Block) -> tuple[int, int]:
    p = block.block("position")
    return (int(p.value("x")), int(p.value("y"))) if p else (0, 0)


MODES = {"idle": "_vote_", "vote": "_idle_"}   # mode -> the elements it hides


def has_modes(block: pdx.Block) -> bool:
    return any(isinstance(p.value, pdx.Block) and "_vote_" in (p.value.value("name") or "") for p in block.pairs())


class Window:
    def __init__(self, block: pdx.Block, sprites, textures, res: Resolver, mode: str = "idle"):
        self.name = block.value("name")
        self.mode = mode
        self.label = self.name if mode == "idle" else f"{self.name}_{mode}"
        size = block.block("size")
        self.w, self.h = int(size.value("width")), int(size.value("height"))
        self.block, self.sprites, self.textures, self.res = block, sprites, textures, res
        self.img = Image.new("RGBA", (self.w, self.h), (40, 40, 40, 255))
        self.draw = ImageDraw.Draw(self.img)
        self.boxes: list[tuple[str, tuple[int, int, int, int]]] = []
        self.problems: list[str] = []
        self.drawn_pics = set()

    def frame(self, sprite: str, frame: int | None) -> Image.Image | None:
        if sprite not in self.sprites:
            self.problems.append(f"MISSING   {self.label}: sprite {sprite} is not defined")
            return None
        tex, frames = self.sprites[sprite]
        if tex not in self.textures:
            path = ROOT / tex
            self.textures[tex] = Image.open(path).convert("RGBA") if path.is_file() else None
        img = self.textures[tex]
        if img is None:
            self.problems.append(f"MISSING   {self.label}: texture {tex}")
            return None
        fw = img.width // frames
        f = (frame or 1) - 1 if frames > 1 else 0
        if frame is None and frames > 1:
            f = frames // 2  # a gauge driven by a variable: show it half full
        return img.crop((f * fw, 0, (f + 1) * fw, img.height))

    def run(self) -> None:
        for pair in self.block.pairs():
            if not isinstance(pair.value, pdx.Block):
                continue
            b = pair.value
            if MODES[self.mode] in (b.value("name") or ""):
                continue
            if pair.key == "iconType":
                self.icon(b)
            elif pair.key == "instantTextBoxType":
                self.textbox(b)
            elif pair.key == "buttonType":
                self.button(b)
        self.overlaps()

    def icon(self, b: pdx.Block) -> None:
        name = b.value("name")
        m = re.match(r"BUR_super_pic_", name)
        if m:  # all superevent pictures share one place; only one is visible at a time
            if self.drawn_pics:
                return
            self.drawn_pics.add(name)
        frame = b.value("frame")
        img = self.frame(b.value("spriteType"), int(frame) if frame else None)
        if img is not None:
            self.img.alpha_composite(img, pos(b))
            if not re.search(r"_bg$|_card(_|$)|^BUR_super_pic_", name):
                x, y = pos(b)
                self.boxes.append((name, (x, y, x + img.width, y + img.height)))

    def textbox(self, b: pdx.Block) -> None:
        name = b.value("name")
        x, y = pos(b)
        w, h = int(b.value("maxWidth")), int(b.value("maxHeight"))
        fnt, line = font(b.value("font"))
        text = self.res.key(b.value("text"))
        lines = wrap(self.draw, text, fnt, w)
        fits = max(1, h // line)
        fmt = b.value("format") or "left"
        for i, ln in enumerate(lines[:fits]):
            tw = self.draw.textlength(ln, font=fnt)
            lx = x + (w - tw) / 2 if fmt == "centre" else x + w - tw if fmt == "right" else x
            self.draw.text((lx, y + i * line), ln, font=fnt, fill=TEXT)
        if len(lines) > fits:
            self.problems.append(f"OVERFLOW  {self.label}/{name}: needs {len(lines)} lines, box holds {fits}")
            self.draw.rectangle((x, y, x + w - 1, y + h - 1), outline=WARN, width=2)
        used = min(len(lines), fits) * line
        widest = max((self.draw.textlength(ln, font=fnt) for ln in lines), default=0)
        if fmt == "left":
            self.boxes.append((name, (x, y, x + int(widest), y + used)))
        else:
            self.boxes.append((name, (x, y, x + w, y + used)))

    def button(self, b: pdx.Block) -> None:
        name = b.value("name")
        x, y = pos(b)
        img = self.frame(b.value("spriteType"), 1)
        if img is None:
            return
        self.img.alpha_composite(img, (x, y))
        self.boxes.append((name, (x, y, x + img.width, y + img.height)))
        key = b.value("buttonText")
        if key:
            fnt, _line = font(b.value("buttonFont"))
            label = self.res.key(key)
            tw = self.draw.textlength(label, font=fnt)
            if tw > img.width - 8:
                self.problems.append(f"WIDE      {self.label}/{name}: label is {int(tw)} px, button {img.width} px")
            self.draw.text((x + (img.width - tw) / 2, y + (img.height - fnt.size) / 2 - 1), label, font=fnt,
                           fill=TEXT)

    def overlaps(self) -> None:
        for i, (a, ra) in enumerate(self.boxes):
            for bname, rb in self.boxes[i + 1:]:
                if ra[0] < rb[2] and rb[0] < ra[2] and ra[1] < rb[3] and rb[1] < ra[3]:
                    self.problems.append(f"OVERLAP   {self.label}: {a} and {bname}")


def windows(only: str | None):
    res, _ = pdx.parse_file(ROOT / GUI_FILE)
    gt = res.root.block("guiTypes")
    for pair in gt.pairs():
        if pair.key == "containerWindowType" and isinstance(pair.value, pdx.Block):
            # A full-width anchor window (the top bar) is previewed through the windows inside it.
            inner = [p.value for p in pair.value.pairs() if p.key == "containerWindowType"]
            for block in inner or [pair.value]:
                if only and only not in block.value("name") and only not in pair.value.value("name"):
                    continue
                yield block


def anchor(orientation: str | None, w: int, h: int) -> tuple[int, int]:
    """The point of a parent of size w x h that a child's position counts from."""
    o = (orientation or "UPPER_LEFT").upper()
    x = w // 2 if o == "CENTER" else w if o.endswith("RIGHT") else 0
    y = h // 2 if o == "CENTER" else h if o.startswith("LOWER") else 0
    return x, y


def size_of(block: pdx.Block, parent_w: int, parent_h: int) -> tuple[int, int]:
    s = block.block("size")
    def dim(v, whole):
        v = str(v)
        return whole * int(v[:-1]) // 100 if v.endswith("%") else int(v)
    return dim(s.value("width"), parent_w), dim(s.value("height"), parent_h)


def placements(screen_w: int, screen_h: int):
    """(top-level name, window block, (x0, y0, x1, y1)) for every window, nested ones included."""
    res, _ = pdx.parse_file(ROOT / GUI_FILE)
    out = []
    def place(block, top, px, py, pw, ph):
        w, h = size_of(block, pw, ph)
        ax, ay = anchor(block.value("orientation"), pw, ph)
        x, y = pos(block)
        x0, y0 = px + ax + x, py + ay + y
        inner = [p.value for p in block.pairs() if p.key == "containerWindowType"]
        if inner:
            for child in inner:
                place(child, top, x0, y0, w, h)
        else:
            out.append((top, block, (x0, y0, x0 + w, y0 + h)))
    for pair in res.root.block("guiTypes").pairs():
        if pair.key == "containerWindowType" and isinstance(pair.value, pdx.Block):
            place(pair.value, pair.value.value("name"), 0, 0, screen_w, screen_h)
    return out


def screen_problems(name: str, rect, screen_w: int, screen_h: int, is_topbar: bool) -> list[str]:
    x0, y0, x1, y1 = rect
    tag = f"{screen_w}x{screen_h}"
    problems = []
    if x0 < 0 or y0 < 0 or x1 > screen_w or y1 > screen_h:
        problems.append(f"OFFSCREEN {tag} {name}: at ({x0}, {y0})-({x1}, {y1})")
    if not is_topbar and y0 < TOPBAR_BOTTOM:
        problems.append(f"TOPBAR    {tag} {name}: starts at y = {y0}, the top bars end at {TOPBAR_BOTTOM}")
    return problems


def render_screens(out: Path, screen: str, images: dict[str, Image.Image]) -> list[str]:
    sw, sh = (int(v) for v in screen.lower().split("x"))
    placed = placements(sw, sh)
    problems = []
    bars = [(n, r) for top, b, r in placed for n in [b.value("name")] if top.startswith("BUR_topbar")]
    for top, block, rect in placed:
        name = block.value("name")
        problems += screen_problems(name, rect, sw, sh, top.startswith("BUR_topbar"))
    for top, block, rect in placed:
        name = block.value("name")
        if top.startswith("BUR_topbar") or name not in images:
            continue
        canvas = Image.new("RGB", (sw, sh), (58, 62, 58))
        d = ImageDraw.Draw(canvas)
        d.rectangle((0, 0, sw, GAME_TOPBAR - 1), fill=(24, 26, 24))
        fnt, _ = font("hoi_16mbs")
        d.text((12, GAME_TOPBAR // 2 - 8), "the game's own top bar (assumed height)", font=fnt, fill=(150, 150, 140))
        for bar, brect in bars:
            if bar in images:
                canvas.paste(images[bar].convert("RGB"), brect[:2])
        canvas.paste(images[name].convert("RGB"), rect[:2])
        canvas.save(out / f"screen_{sw}x{sh}_{name}.png")
    return problems


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("out", help="folder for the preview PNGs")
    ap.add_argument("--window", help="only windows whose name contains this text")
    ap.add_argument("--screen", action="append", default=[],
                    help=f"also lay the windows out on a screen of this size, e.g. {SCREENS[0]} (repeatable)")
    args = ap.parse_args(argv)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    sprites, textures, res = load_sprites(), {}, Resolver()
    problems = []
    images = {}
    for block in windows(args.window):
        for mode in ("idle", "vote") if has_modes(block) else ("idle",):
            w = Window(block, sprites, textures, res, mode)
            w.run()
            w.img.convert("RGB").save(out / f"{w.label}.png")
            if mode == "idle":
                images[w.name] = w.img
            problems += w.problems
            print(f"{w.label}: {w.w}x{w.h}, {len(w.problems)} problem(s)")
    for screen in args.screen:
        found = render_screens(out, screen, images)
        problems += found
        print(f"screen {screen}: {len(found)} problem(s)")
    for p in problems:
        print(p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
