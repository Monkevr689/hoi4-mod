#!/usr/bin/env python3
"""Art for Iron Rose. Drawn here: interface chrome, portraits, event pictures, superevent images and
ideology icons. Everything is drawn from code here (original work; no copied art) in one look: dark
duotone, film grain, vignette, scratches, rust-red accents.

Stand-in art (portraits, event pictures, superevent images, icons) is visibly marked as the asset rules
require: a red "PROVISIONAL" stamp where the size allows, a rust corner notch on small icons. Interface
chrome (frames, buttons, gauges) is the mod's own finished interface art.

The owner's art (focus, spirit and technology icons, superevent collages) comes from the sheets in
art_raw/ through tools/import_art.py, which cuts it out; this file writes it at game size with the rest,
so there is one writer for every texture.

Writes the files and keeps their rows in docs/ASSETS.md in step (one row per file; rows of files this
tool no longer makes are removed).

Usage:  python3 tools/gen_art.py [--only KIND] [--sheet PATH]
        --sheet writes a contact sheet PNG of everything generated (for review; never into the mod).
Needs Pillow and numpy (dev-only; nothing here is loaded by the game).
"""

from __future__ import annotations

import argparse
import math
import random
import re
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_superevents  # noqa: E402
import import_art  # noqa: E402
from burlib import portraits  # noqa: E402

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent

# --- palette ------------------------------------------------------------------------------------
INK = (13, 12, 11)
CHARCOAL = (27, 25, 23)
ASH = (58, 54, 49)
BONE = (218, 207, 184)
PAPER = (199, 186, 158)
RUST = (150, 44, 30)
BLOOD = (112, 20, 16)
BRASS = (176, 144, 78)

FONT_DIRS = [Path("/usr/share/fonts/truetype/dejavu"), Path("/usr/share/fonts/truetype/liberation")]


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    for d in FONT_DIRS:
        p = d / name
        if p.is_file():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default(size)


MONO = "DejaVuSansMono.ttf"
MONO_B = "DejaVuSansMono-Bold.ttf"
SERIF_B = "DejaVuSerif-Bold.ttf"


# --- writers --------------------------------------------------------------------------------------
def save_dds(img: Image.Image, path: Path) -> None:
    """Uncompressed 32-bit DDS (B8G8R8A8), no mipmaps; the same layout as burlib.images.write_dds."""
    img = img.convert("RGBA")
    w, h = img.size
    a = np.asarray(img, dtype=np.uint8)
    bgra = a[:, :, [2, 1, 0, 3]].tobytes()
    flags = 0x1 | 0x2 | 0x4 | 0x8 | 0x1000
    pixel_format = struct.pack("<II4sIIIII", 32, 0x41, b"\0\0\0\0", 32,
                               0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    header = struct.pack("<4sIIIIIII", b"DDS ", 124, flags, h, w, w * 4, 0, 0)
    header += b"\0" * 44 + pixel_format + struct.pack("<IIIII", 0x1000, 0, 0, 0, 0)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(header + bgra)


def save(img: Image.Image, rel: str) -> None:
    path = ROOT / rel
    if rel.endswith(".dds"):
        save_dds(img, path)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        img.convert("RGBA").save(path)


# --- finishing ------------------------------------------------------------------------------------
def duotone(lum: Image.Image, dark=INK, mid=(96, 84, 70), light=BONE) -> Image.Image:
    """Map a greyscale image onto a three-stop sepia ramp."""
    a = np.asarray(lum.convert("L"), dtype=np.float32) / 255.0
    d, m, l = (np.array(c, dtype=np.float32) for c in (dark, mid, light))
    lo = np.clip(a * 2, 0, 1)[..., None]
    hi = np.clip(a * 2 - 1, 0, 1)[..., None]
    rgb = np.where(a[..., None] < 0.5, d + (m - d) * lo, m + (l - m) * hi)
    return Image.fromarray(rgb.clip(0, 255).astype(np.uint8), "RGB")


def accent(img: Image.Image, mask: Image.Image, color=RUST, strength=0.85) -> Image.Image:
    m = np.asarray(mask.convert("L"), dtype=np.float32)[..., None] / 255.0 * strength
    base = np.asarray(img.convert("RGB"), dtype=np.float32)
    col = np.array(color, dtype=np.float32)
    # screen-like blend so lit areas glow rather than flatten
    out = base * (1 - m) + (255 - (255 - base) * (255 - col) / 255) * m
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGB")


def grain(img: Image.Image, amount: float, seed: int) -> Image.Image:
    rng = np.random.default_rng(seed)
    a = np.asarray(img.convert("RGB"), dtype=np.float32)
    n = rng.normal(0, amount, a.shape[:2])[..., None]
    return Image.fromarray((a + n).clip(0, 255).astype(np.uint8), "RGB")


def vignette(img: Image.Image, strength: float = 0.55) -> Image.Image:
    w, h = img.size
    y, x = np.ogrid[:h, :w]
    d = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2) / math.sqrt(2)
    f = (1 - strength * np.clip(d, 0, 1) ** 1.6)[..., None]
    a = np.asarray(img.convert("RGB"), dtype=np.float32) * f
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGB")


def scratches(img: Image.Image, seed: int, n: int = 6, dust: int = 60, strength: float = 0.35) -> Image.Image:
    """Faint film scratches and dust, blended so they read as wear rather than rain."""
    rng = random.Random(seed)
    img = img.convert("RGB")
    layer = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(layer)
    w, h = img.size
    for _ in range(n):
        x = rng.randrange(w)
        y0 = rng.randrange(h)
        d.line([(x, y0), (x + rng.randint(-2, 2), min(h, y0 + rng.randint(h // 10, h // 3)))], fill=255, width=1)
    for _ in range(dust):
        x, y = rng.randrange(w), rng.randrange(h)
        d.point((x, y), fill=rng.choice((120, 255)))
    light = Image.new("RGB", img.size, PAPER)
    return Image.composite(light, img, layer.point(lambda v: int(v * strength)))


def stamp(img: Image.Image, text: str = "PROVISIONAL", size: int = 0, pos=None, angle: float = 14) -> Image.Image:
    """A red rubber stamp, slightly rotated and worn."""
    img = img.convert("RGB")
    w, h = img.size
    size = size or max(9, w // 16)
    f = font(MONO_B, size)
    tw = int(f.getlength(text)) + size
    th = size + size // 2 + 4
    layer = Image.new("L", (tw, th), 0)
    d = ImageDraw.Draw(layer)
    d.rectangle([1, 1, tw - 2, th - 2], outline=255, width=max(1, size // 8))
    d.text((size // 2, (th - size) // 2 - 1), text, font=f, fill=255)
    rng = np.random.default_rng(len(text) + w)
    wear = (rng.random((th, tw)) > 0.22).astype(np.uint8) * 255
    layer = Image.fromarray((np.asarray(layer) * (wear / 255)).astype(np.uint8))
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    if pos is None:
        pos = (w - layer.width - max(2, w // 40), h - layer.height - max(2, h // 30))
    red = Image.new("RGB", layer.size, (178, 32, 26))
    img.paste(red, pos, layer.point(lambda v: int(v * 0.85)))
    return img


def notch(img: Image.Image, size: int = 7) -> Image.Image:
    """Rust corner notch: the mark of provisional art too small for a stamp."""
    img = img.convert("RGBA")
    d = ImageDraw.Draw(img)
    w = img.width
    d.polygon([(w - size, 0), (w, 0), (w, size)], fill=RUST + (255,))
    return img


def finish(lum: Image.Image, acc: Image.Image | None, seed: int, size: tuple[int, int],
           grain_amt: float = 9, accent_color=RUST, mid=(96, 84, 70)) -> Image.Image:
    lum = lum.resize(size, Image.LANCZOS)
    img = duotone(lum, mid=mid)
    if acc is not None:
        img = accent(img, acc.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(1)), accent_color)
    img = vignette(img)
    img = scratches(img, seed, n=max(2, size[0] // 90), dust=size[0] * size[1] // 700)
    return grain(img, grain_amt, seed)


# --- scene kit (draws on 'L' canvases; coordinates are pixels of the working canvas) --------------
class Scene:
    def __init__(self, w: int, h: int, seed: int, scale: int = 2):
        self.s = scale
        self.w, self.h = w * scale, h * scale
        self.out = (w, h)
        self.rng = random.Random(seed)
        self.seed = seed
        self.lum = Image.new("L", (self.w, self.h), 0)
        self.acc = Image.new("L", (self.w, self.h), 0)
        self.d = ImageDraw.Draw(self.lum)
        self.a = ImageDraw.Draw(self.acc)

    # geometry helpers take fractions of width/height
    def X(self, f): return int(f * self.w)
    def Y(self, f): return int(f * self.h)

    def sky(self, top: int, bottom: int, horizon: float = 1.0):
        hh = self.Y(horizon)
        for y in range(self.h):
            t = min(1.0, y / max(1, hh))
            self.d.line([(0, y), (self.w, y)], fill=int(top + (bottom - top) * t))

    def ridge(self, base: float, amp: float, fill: int, rough: float = 0.55, snowcap: int | None = None):
        n = 129
        pts = [0.0] * n
        pts[0], pts[-1] = self.rng.uniform(-1, 1), self.rng.uniform(-1, 1)
        step, scale = n - 1, 1.0
        while step > 1:
            half = step // 2
            for i in range(half, n - 1, step):
                pts[i] = (pts[i - half] + pts[i + half]) / 2 + self.rng.uniform(-scale, scale)
            scale *= rough
            step = half
        poly = [(0, self.h)]
        for i, v in enumerate(pts):
            poly.append((self.w * i / (n - 1), self.Y(base) - v * self.Y(amp)))
        poly.append((self.w, self.h))
        self.d.polygon(poly, fill=fill)
        if snowcap is not None:
            for (x0, y0), (x1, y1) in zip(poly[1:-2], poly[2:-1]):
                if min(y0, y1) < self.Y(base - amp * 0.35):
                    self.d.line([(x0, y0 + 1), (x1, y1 + 1)], fill=snowcap, width=2 * self.s)
        return poly

    def snow(self, n: int, level: int = 200, big: bool = False):
        for _ in range(n):
            x, y = self.rng.randrange(self.w), self.rng.randrange(self.h)
            r = self.rng.choice((1, 1, 2, 3 if big else 2)) * self.s // 2 + 1
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=level)

    def glow(self, x: float, y: float, r: float, power: int = 255, lum: int = 0):
        """Accent glow at (x, y) with radius r (fractions of width)."""
        cx, cy, rr = self.X(x), self.Y(y), self.X(r)
        g = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(g).ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=power)
        g = g.filter(ImageFilter.GaussianBlur(rr / 2))
        self.acc.paste(255, (0, 0), g)
        if lum:
            self.lum.paste(lum, (0, 0), g.point(lambda v: v // 2))

    def rect(self, x0, y0, x1, y1, fill):
        self.d.rectangle([self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)], fill=fill)

    def building(self, x0, y0, x1, y1, fill=18, lit=(), rows=3, cols=6, roof: str | None = None):
        self.rect(x0, y0, x1, y1, fill)
        if roof == "pitched":
            self.d.polygon([(self.X(x0) - 4, self.Y(y0)), (self.X((x0 + x1) / 2), self.Y(y0) - self.Y(0.08)),
                            (self.X(x1) + 4, self.Y(y0))], fill=fill)
        ww = (x1 - x0) / (cols * 2 + 1)
        wh = (y1 - y0) / (rows * 2 + 1)
        for r in range(rows):
            for c in range(cols):
                wx0 = x0 + ww * (2 * c + 1)
                wy0 = y0 + wh * (2 * r + 1)
                on = (r, c) in lit
                self.rect(wx0, wy0, wx0 + ww, wy0 + wh, 150 if on else 34)
                if on:
                    self.glow(wx0 + ww / 2, wy0 + wh / 2, ww * 1.6)

    def dome(self, x, y, r, fill=16, cross=True):
        cx, cy, rr = self.X(x), self.Y(y), self.X(r)
        self.d.pieslice([cx - rr, cy - rr, cx + rr, cy + rr], 180, 360, fill=fill)
        self.d.rectangle([cx - rr, cy, cx + rr, cy + rr // 2], fill=fill)
        if cross:
            self.d.line([(cx, cy - rr), (cx, cy - rr - rr // 2)], fill=fill, width=max(2, rr // 6))
            self.d.line([(cx - rr // 5, cy - rr - rr // 3), (cx + rr // 5, cy - rr - rr // 3)], fill=fill,
                        width=max(2, rr // 8))

    def figure(self, x, base, h, fill=10, hat: str = "none", coat: str = "long", lean: float = 0.0):
        """A standing silhouette: x is the centre, base the feet (fractions), h the height (fraction of H)."""
        H = self.Y(h)
        cx, by = self.X(x), self.Y(base)
        head = H // 8
        sh = int(H * 0.14)  # shoulder half-width
        top = by - H
        hx = cx + int(lean * H)
        self.d.ellipse([hx - head // 2, top, hx + head // 2, top + head], fill=fill)
        neck = top + head
        hem = by - (H // 10 if coat == "long" else H // 3)
        self.d.polygon([(hx - sh, neck + head // 3), (hx + sh, neck + head // 3),
                        (cx + int(sh * 1.05), hem), (cx - int(sh * 1.05), hem)], fill=fill)
        leg = max(2, sh // 2)
        self.d.rectangle([cx - sh // 2 - leg // 2, hem - 2, cx - sh // 2 + leg // 2, by], fill=fill)
        self.d.rectangle([cx + sh // 2 - leg // 2, hem - 2, cx + sh // 2 + leg // 2, by], fill=fill)
        if hat == "cap":
            self.d.ellipse([hx - head * 0.75, top - head * 0.15, hx + head * 0.75, top + head * 0.35], fill=fill)
            self.d.rectangle([hx - head * 0.75, top + head * 0.2, hx + head * 0.95, top + head * 0.32], fill=fill)
        elif hat == "fedora":
            self.d.rectangle([hx - head * 0.45, top - head * 0.35, hx + head * 0.45, top + head * 0.2], fill=fill)
            self.d.rectangle([hx - head * 0.85, top + head * 0.12, hx + head * 0.85, top + head * 0.24], fill=fill)
        elif hat == "kamilavka":  # Orthodox clergy
            self.d.rectangle([hx - head * 0.5, top - head * 0.55, hx + head * 0.5, top + head * 0.25], fill=fill)
        elif hat == "helmet":
            self.d.pieslice([hx - head * 0.8, top - head * 0.25, hx + head * 0.8, top + head * 0.9], 180, 360,
                            fill=fill)

    def crowd(self, x0, x1, base, h, n, fill=12, hats=("fedora", "none", "cap", "none")):
        for i in range(n):
            x = x0 + (x1 - x0) * (i + self.rng.random() * 0.6) / n
            hh = h * self.rng.uniform(0.88, 1.08)
            self.figure(x, base + self.rng.uniform(-0.01, 0.01), hh, fill=fill + self.rng.randint(-4, 4),
                        hat=self.rng.choice(hats))

    def smoke(self, x, y, r, level=90, n=7):
        g = Image.new("L", (self.w, self.h), 0)
        gd = ImageDraw.Draw(g)
        for i in range(n):
            cx = self.X(x + self.rng.uniform(-r, r) * 0.6)
            cy = self.Y(y) - i * self.X(r) // 3
            rr = self.X(r) * (0.4 + i * 0.12)
            gd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=level)
        g = g.filter(ImageFilter.GaussianBlur(self.X(r) / 3))
        self.lum.paste(level, (0, 0), g)

    def wire(self, y, level=8):
        pts = []
        x = 0
        while x < self.w:
            pts.append((x, self.Y(y) + (self.s * 3 if len(pts) % 2 else 0)))
            x += self.s * 6
        self.d.line(pts, fill=level, width=self.s)

    def crate(self, x0, y0, x1, y1, fill=30, edge=12):
        self.rect(x0, y0, x1, y1, fill)
        self.d.rectangle([self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)], outline=edge, width=self.s * 2)
        self.d.line([self.X(x0), self.Y(y0), self.X(x1), self.Y(y1)], fill=edge, width=self.s * 2)

    def papers(self, x0, y0, x1, y1, lines=8, fill=170, ink=70, skew=0):
        self.d.polygon([(self.X(x0) + skew, self.Y(y0)), (self.X(x1) + skew, self.Y(y0)),
                        (self.X(x1), self.Y(y1)), (self.X(x0), self.Y(y1))], fill=fill)
        for i in range(lines):
            yy = y0 + (y1 - y0) * (i + 1) / (lines + 1)
            self.d.line([(self.X(x0) + 6 * self.s, self.Y(yy)),
                         (self.X(x1) - self.rng.randint(6, 30) * self.s, self.Y(yy))], fill=ink, width=self.s)

    def render(self, grain_amt=9, accent_color=RUST, mid=(96, 84, 70)) -> Image.Image:
        return finish(self.lum, self.acc, self.seed, self.out, grain_amt, accent_color, mid)


# --- event and superevent scenes --------------------------------------------------------------------
def sc_vrana_night(s: Scene):
    s.sky(10, 46)
    s.ridge(0.62, 0.10, 22)
    s.building(0.18, 0.40, 0.82, 0.80, fill=14, lit={(1, 4)}, rows=3, cols=7, roof="pitched")
    s.rect(0.0, 0.80, 1.0, 1.0, 60)
    s.snow(260, 170)
    for x in (0.08, 0.92):
        s.d.polygon([(s.X(x), s.Y(0.25)), (s.X(x - 0.06), s.Y(0.82)), (s.X(x + 0.06), s.Y(0.82))], fill=8)


def sc_chancery_papers(s: Scene):
    s.sky(30, 18)
    s.rect(0.0, 0.58, 1.0, 1.0, 36)
    s.papers(0.12, 0.62, 0.46, 0.92, lines=9, skew=-8)
    s.papers(0.40, 0.60, 0.74, 0.86, lines=7, fill=150, skew=10)
    s.rect(0.62, 0.30, 0.66, 0.60, 20)  # lamp stem
    s.d.polygon([(s.X(0.54), s.Y(0.30)), (s.X(0.74), s.Y(0.30)), (s.X(0.70), s.Y(0.18)), (s.X(0.58), s.Y(0.18))],
                fill=24)
    s.glow(0.64, 0.42, 0.22, lum=120)
    s.rect(0.76, 0.66, 0.95, 0.86, 26)  # envelope
    s.d.polygon([(s.X(0.76), s.Y(0.66)), (s.X(0.855), s.Y(0.77)), (s.X(0.95), s.Y(0.66))], fill=40)
    s.a.ellipse([s.X(0.84), s.Y(0.74), s.X(0.87), s.Y(0.79)], fill=255)  # wax seal


def sc_raised_voices(s: Scene):
    s.sky(12, 20)
    s.rect(0.36, 0.12, 0.64, 0.95, 120)  # lit doorway
    s.glow(0.5, 0.5, 0.25, power=140)
    s.figure(0.45, 0.95, 0.62, fill=8, lean=-0.02)
    s.figure(0.57, 0.95, 0.66, fill=6, lean=0.03)
    s.rect(0.0, 0.95, 1.0, 1.0, 30)


def sc_audience_hall(s: Scene):
    s.sky(22, 40)
    for i in range(6):
        x = 0.08 + i * 0.17
        s.rect(x, 0.15, x + 0.05, 0.85, 70 + (i % 2) * 10)
        s.rect(x - 0.012, 0.13, x + 0.062, 0.17, 80)
    s.rect(0.0, 0.85, 1.0, 1.0, 50)
    s.d.rectangle([s.X(0.42), s.Y(0.70), s.X(0.58), s.Y(1.0)], fill=int(0.45 * 255) // 3)  # carpet
    s.a.rectangle([s.X(0.44), s.Y(0.72), s.X(0.56), s.Y(1.0)], fill=170)
    s.figure(0.5, 0.82, 0.36, fill=10)
    s.figure(0.30, 0.95, 0.52, fill=8, hat="none")


def sc_soviet_colonel(s: Scene):
    s.sky(70, 30)
    s.building(0.0, 0.18, 0.40, 0.95, fill=26, rows=4, cols=4)
    s.rect(0.0, 0.88, 1.0, 1.0, 56)
    s.d.rounded_rectangle([s.X(0.48), s.Y(0.66), s.X(0.92), s.Y(0.86)], radius=s.X(0.04), fill=12)  # car
    s.d.rounded_rectangle([s.X(0.56), s.Y(0.56), s.X(0.82), s.Y(0.70)], radius=s.X(0.03), fill=12)
    for wx in (0.56, 0.84):
        s.d.ellipse([s.X(wx - 0.035), s.Y(0.81), s.X(wx + 0.035), s.Y(0.93)], fill=4)
    s.figure(0.42, 0.95, 0.70, fill=4, hat="cap", coat="long")
    s.a.rectangle([s.X(0.405), s.Y(0.288), s.X(0.435), s.Y(0.30)], fill=255)  # cap band
    s.snow(140, 150)


def sc_general_staff(s: Scene):
    s.sky(24, 14)
    s.glow(0.5, 0.05, 0.30, power=120, lum=60)
    s.d.polygon([(s.X(0.12), s.Y(0.62)), (s.X(0.88), s.Y(0.62)), (s.X(0.98), s.Y(0.92)), (s.X(0.02), s.Y(0.92))],
                fill=96)  # map table
    rng = s.rng
    for _ in range(14):  # contour lines
        y = rng.uniform(0.65, 0.88)
        s.d.arc([s.X(rng.uniform(0.1, 0.5)), s.Y(y - 0.05), s.X(rng.uniform(0.55, 0.9)), s.Y(y + 0.05)],
                rng.randint(180, 220), rng.randint(300, 350), fill=60, width=s.s)
    s.a.line([s.X(0.30), s.Y(0.80), s.X(0.48), s.Y(0.72), s.X(0.62), s.Y(0.78)], fill=255, width=3 * s.s)
    s.figure(0.18, 0.70, 0.50, fill=8, hat="cap")
    s.figure(0.82, 0.70, 0.52, fill=8, hat="cap")
    s.figure(0.50, 0.66, 0.40, fill=10)


def sc_liturgy(s: Scene):
    s.sky(8, 20)
    s.d.pieslice([s.X(0.25), s.Y(0.05), s.X(0.75), s.Y(0.65)], 180, 360, fill=30)
    s.rect(0.25, 0.35, 0.75, 0.90, 30)
    for i in range(9):
        x = 0.18 + i * 0.08
        h = 0.10 + (i % 3) * 0.03
        s.rect(x, 0.86 - h, x + 0.008, 0.86, 200)
        s.glow(x + 0.004, 0.84 - h, 0.03, power=230, lum=160)
    s.crowd(0.05, 0.95, 1.02, 0.40, 11, fill=6, hats=("none", "none", "kamilavka"))


def sc_doctor_visit(s: Scene):
    s.sky(18, 34)
    s.d.polygon([(0, 0), (s.X(0.36), s.Y(0.22)), (s.X(0.36), s.Y(0.78)), (0, s.h)], fill=24)  # corridor walls
    s.d.polygon([(s.w, 0), (s.X(0.64), s.Y(0.22)), (s.X(0.64), s.Y(0.78)), (s.w, s.h)], fill=22)
    s.rect(0.36, 0.22, 0.64, 0.78, 80)
    s.glow(0.5, 0.5, 0.15, power=110)
    s.figure(0.5, 0.80, 0.42, fill=6, hat="fedora")
    s.d.rectangle([s.X(0.52), s.Y(0.66), s.X(0.58), s.Y(0.72)], fill=4)  # doctor's bag
    cx, cy, r = s.X(0.82), s.Y(0.22), s.X(0.06)  # clock
    s.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=110)
    s.d.line([cx, cy, cx, cy - r * 0.8], fill=10, width=2 * s.s)
    s.d.line([cx, cy, cx - r * 0.55, cy + r * 0.2], fill=10, width=3 * s.s)  # 18:40


def sc_assembly_hall(s: Scene):
    s.sky(20, 36)
    cx, cy = s.X(0.5), s.Y(1.15)
    for i in range(7):
        r = s.X(0.22 + i * 0.06)
        s.d.arc([cx - r, cy - r, cx + r, cy + r], 200, 340, fill=60 + i * 6, width=s.Y(0.04))
    s.rect(0.44, 0.30, 0.56, 0.42, 80)  # rostrum
    s.figure(0.5, 0.32, 0.12, fill=10)
    s.a.rectangle([s.X(0.0), s.Y(0.0), s.X(1.0), s.Y(0.03)], fill=120)
    s.crowd(0.08, 0.92, 0.98, 0.20, 16, fill=12)


def sc_funeral(s: Scene):
    s.sky(120, 70)
    s.dome(0.50, 0.38, 0.10, fill=40)
    s.dome(0.34, 0.46, 0.06, fill=44)
    s.dome(0.66, 0.46, 0.06, fill=44)
    s.rect(0.26, 0.46, 0.74, 0.72, 46)
    s.rect(0.0, 0.72, 1.0, 1.0, 150)  # snow
    s.d.rectangle([s.X(0.40), s.Y(0.74), s.X(0.62), s.Y(0.82)], fill=10)  # gun carriage and coffin
    s.a.rectangle([s.X(0.40), s.Y(0.74), s.X(0.62), s.Y(0.765)], fill=160)
    for wx in (0.43, 0.59):
        s.d.ellipse([s.X(wx - 0.03), s.Y(0.79), s.X(wx + 0.03), s.Y(0.87)], fill=8)
    s.crowd(0.02, 0.36, 0.96, 0.24, 6, fill=10, hats=("cap", "fedora", "none"))
    s.crowd(0.66, 0.98, 0.96, 0.24, 6, fill=10, hats=("kamilavka", "fedora", "none"))
    s.snow(320, 210)


def sc_mountain_pass(s: Scene):
    s.sky(110, 40, 0.7)
    s.ridge(0.40, 0.22, 70, snowcap=200)
    s.ridge(0.58, 0.16, 40, snowcap=160)
    s.ridge(0.80, 0.12, 16)
    s.figure(0.70, 0.86, 0.22, fill=4, hat="helmet")
    s.snow(400, 210, big=True)


def sc_press(s: Scene):
    s.sky(16, 26)
    s.d.ellipse([s.X(0.10), s.Y(0.20), s.X(0.42), s.Y(0.62)], fill=40)
    s.d.ellipse([s.X(0.18), s.Y(0.30), s.X(0.34), s.Y(0.52)], fill=20)
    s.papers(0.36, 0.30, 0.94, 0.92, lines=0, fill=180, skew=12)
    f = font(SERIF_B, s.Y(0.09))
    s.d.text((s.X(0.40), s.Y(0.34)), "ИЗВЪНРЕДНО", font=f, fill=30)  # "EXTRAORDINARY" (Bulgarian)
    for i in range(6):
        y = 0.50 + i * 0.065
        s.d.line([(s.X(0.40), s.Y(y)), (s.X(0.90), s.Y(y))], fill=90, width=2 * s.s)
    s.a.rectangle([s.X(0.40), s.Y(0.47), s.X(0.90), s.Y(0.475)], fill=255)


def sc_prison_gate(s: Scene):
    s.sky(80, 44)
    s.rect(0.0, 0.40, 1.0, 0.92, 34)
    for i in range(12):
        x = i / 12
        s.d.line([(s.X(x), s.Y(0.40)), (s.X(x), s.Y(0.92))], fill=28, width=s.s)
    s.wire(0.36)
    s.wire(0.38)
    s.rect(0.78, 0.10, 0.86, 0.40, 20)  # watchtower
    s.d.polygon([(s.X(0.75), s.Y(0.12)), (s.X(0.89), s.Y(0.12)), (s.X(0.82), s.Y(0.04))], fill=20)
    s.glow(0.82, 0.16, 0.05, power=200)
    s.rect(0.40, 0.55, 0.60, 0.92, 12)  # gate
    s.rect(0.0, 0.92, 1.0, 1.0, 60)


def sc_mine_strike(s: Scene):
    s.sky(70, 40)
    s.smoke(0.20, 0.32, 0.10, level=100)
    x0, x1, y0, y1 = s.X(0.56), s.X(0.80), s.Y(0.10), s.Y(0.70)  # headframe
    for a, b in (((x0, y1), ((x0 + x1) // 2, y0)), ((x1, y1), ((x0 + x1) // 2, y0))):
        s.d.line([a, b], fill=12, width=3 * s.s)
    for k in range(1, 6):
        yy = y0 + (y1 - y0) * k / 6
        s.d.line([(x0 + (yy - y0) * 0.2, yy), (x1 - (yy - y0) * 0.2, yy)], fill=12, width=2 * s.s)
    r = s.X(0.05)
    s.d.ellipse([(x0 + x1) // 2 - r, y0 - r // 2, (x0 + x1) // 2 + r, y0 + r * 3 // 2], outline=12, width=2 * s.s)
    s.rect(0.0, 0.70, 1.0, 1.0, 40)
    s.crowd(0.02, 0.98, 1.0, 0.34, 18, fill=8, hats=("cap", "cap", "none", "fedora"))
    s.a.rectangle([s.X(0.30), s.Y(0.52), s.X(0.48), s.Y(0.60)], fill=255)  # banner


def sc_gate_log(s: Scene):
    s.sky(8, 18)
    s.rect(0.08, 0.30, 0.42, 0.90, 22)  # guard booth
    s.rect(0.14, 0.38, 0.36, 0.58, 120)
    s.glow(0.25, 0.48, 0.10, power=200)
    s.papers(0.48, 0.62, 0.92, 0.94, lines=10, fill=176, ink=60, skew=6)
    s.a.line([s.X(0.52), s.Y(0.80), s.X(0.88), s.Y(0.80)], fill=255, width=2 * s.s)  # one line marked
    s.snow(120, 120)


def sc_spring(s: Scene):
    s.sky(150, 110)
    s.ridge(0.55, 0.12, 120, snowcap=220)  # Vitosha
    s.dome(0.50, 0.66, 0.07, fill=60)
    s.rect(0.38, 0.66, 0.62, 0.86, 64)
    for x in (0.10, 0.22, 0.80, 0.90):  # trees
        s.rect(x, 0.60, x + 0.012, 0.90, 30)
        s.d.ellipse([s.X(x - 0.06), s.Y(0.46), s.X(x + 0.07), s.Y(0.68)], fill=50)
    s.rect(0.0, 0.86, 1.0, 1.0, 90)
    s.crowd(0.25, 0.75, 0.97, 0.16, 9, fill=20)


def sc_mine_tunnel(s: Scene):
    s.sky(4, 10)
    s.d.ellipse([s.X(0.15), s.Y(0.05), s.X(0.85), s.Y(1.40)], fill=34)
    s.d.ellipse([s.X(0.24), s.Y(0.16), s.X(0.76), s.Y(1.30)], fill=14)
    for k in range(5):  # timber props
        t = k / 4
        x = 0.30 + t * 0.40
        s.rect(x, 0.25 + abs(t - 0.5) * 0.2, x + 0.02, 1.0, 46)
    s.crate(0.30, 0.66, 0.48, 0.86)
    s.crate(0.52, 0.70, 0.70, 0.88)
    s.crate(0.40, 0.52, 0.58, 0.68)
    s.d.line([(s.X(0.38), s.Y(1.0)), (s.X(0.47), s.Y(0.55))], fill=50, width=2 * s.s)  # rails
    s.d.line([(s.X(0.62), s.Y(1.0)), (s.X(0.53), s.Y(0.55))], fill=50, width=2 * s.s)
    s.glow(0.74, 0.58, 0.10, power=230, lum=190)  # lantern


def sc_inspectors(s: Scene):
    s.sky(140, 80)
    s.ridge(0.50, 0.18, 60, snowcap=190)
    s.rect(0.0, 0.78, 1.0, 1.0, 170)
    s.d.rounded_rectangle([s.X(0.58), s.Y(0.62), s.X(0.92), s.Y(0.84)], radius=s.X(0.02), fill=30)  # jeep
    s.rect(0.62, 0.54, 0.80, 0.63, 30)
    for wx in (0.64, 0.86):
        s.d.ellipse([s.X(wx - 0.04), s.Y(0.78), s.X(wx + 0.04), s.Y(0.92)], fill=10)
    s.figure(0.16, 0.92, 0.48, fill=8, hat="cap")      # Soviet
    s.figure(0.32, 0.92, 0.50, fill=12, hat="none")    # British, beret-less
    s.figure(0.47, 0.92, 0.49, fill=10, hat="fedora")  # American, civilian hat
    s.a.rectangle([s.X(0.10), s.Y(0.20), s.X(0.18), s.Y(0.26)], fill=180)  # Commission pennant
    s.d.line([(s.X(0.10), s.Y(0.20)), (s.X(0.10), s.Y(0.92))], fill=20, width=s.s)
    s.snow(200, 230)


def sc_arms_test(s: Scene):
    s.sky(120, 90)
    s.ridge(0.45, 0.14, 70)
    s.rect(0.0, 0.66, 1.0, 1.0, 96)
    s.smoke(0.72, 0.62, 0.12, level=170, n=9)
    s.glow(0.70, 0.64, 0.05, power=255, lum=230)
    s.figure(0.18, 0.92, 0.42, fill=8, hat="helmet")
    s.figure(0.30, 0.92, 0.40, fill=10, hat="fedora")
    s.d.line([(s.X(0.22), s.Y(0.70)), (s.X(0.36), s.Y(0.66))], fill=8, width=3 * s.s)  # weapon on tripod


def sc_iron_rose(s: Scene):
    """Superevent: The Iron Rose."""
    s.sky(30, 110, 0.75)
    s.glow(0.5, 0.78, 0.45, power=160, lum=60)
    s.ridge(0.62, 0.20, 26, snowcap=90)
    s.ridge(0.80, 0.10, 10)
    cx, cy, R = s.X(0.5), s.Y(0.42), s.Y(0.26)
    s.d.line([(cx, cy + R // 2), (cx + R // 6, s.h)], fill=6, width=s.s * 8)  # stem
    for k in range(5):  # thorns
        y = cy + R // 2 + k * R // 2
        sgn = 1 if k % 2 else -1
        s.d.polygon([(cx + sgn * s.s * 4, y), (cx + sgn * R // 4, y - R // 12), (cx + sgn * s.s * 4, y - R // 8)],
                    fill=6)
    for ring in range(5):
        rr = R * (1 - ring * 0.18)
        n = 5 + ring
        for i in range(n):
            a0 = 2 * math.pi * i / n + ring * 0.6
            px = cx + math.cos(a0) * rr * 0.55
            py = cy + math.sin(a0) * rr * 0.45
            s.d.ellipse([px - rr * 0.45, py - rr * 0.35, px + rr * 0.45, py + rr * 0.35],
                        fill=8 + ring * 7, outline=40 + ring * 18, width=s.s * 2)
    s.a.ellipse([cx - R, cy - R, cx + R, cy + R], fill=150)


def sc_tsar_is_dead(s: Scene):
    """Superevent: The Tsar Is Dead."""
    s.sky(6, 30)
    s.building(0.12, 0.34, 0.88, 0.86, fill=12, lit={(1, 5)}, rows=3, cols=9, roof="pitched")
    s.rect(0.0, 0.86, 1.0, 1.0, 50)
    s.snow(500, 160)
    s.d.polygon([(s.X(0.0), s.Y(0.0)), (s.X(0.10), s.Y(0.0)), (s.X(0.30), s.Y(1.0)), (s.X(0.20), s.Y(1.0))],
                fill=2)  # mourning crepe
    s.a.polygon([(s.X(0.0), s.Y(0.0)), (s.X(0.035), s.Y(0.0)), (s.X(0.235), s.Y(1.0)), (s.X(0.2), s.Y(1.0))],
                fill=90)


def sc_first_cache(s: Scene):
    """Superevent: a cache found by the Commission."""
    sc_mine_tunnel(s)
    s.figure(0.50, 1.00, 0.70, fill=4, hat="cap")
    s.glow(0.50, 0.30, 0.18, power=200, lum=90)  # torch beam from outside


def sc_varna_ships(s: Scene):
    """Superevent: Soviet warships at Varna (the early ending of D-016)."""
    s.sky(60, 14, 0.62)
    s.glow(0.78, 0.55, 0.30, power=150, lum=70)  # low sun behind the haze
    s.ridge(0.56, 0.05, 30)  # the far shore of the bay
    s.rect(0.0, 0.62, 1.0, 1.0, 22)  # the water
    for i in range(14):  # light on the water
        y = 0.66 + i * 0.024
        s.d.line([(s.X(0.62 + i * 0.006), s.Y(y)), (s.X(0.92 - i * 0.004), s.Y(y))], fill=60 - i * 2, width=s.s)
    for x0, w, h in ((0.06, 0.30, 0.10), (0.40, 0.24, 0.08)):  # two warships in silhouette
        base = 0.64
        s.d.polygon([(s.X(x0), s.Y(base - h * 0.35)), (s.X(x0 + w), s.Y(base - h * 0.35)),
                     (s.X(x0 + w * 0.94), s.Y(base)), (s.X(x0 + w * 0.05), s.Y(base))], fill=6)
        s.rect(x0 + w * 0.30, base - h * 0.75, x0 + w * 0.62, base - h * 0.35, 6)  # superstructure
        s.rect(x0 + w * 0.42, base - h * 1.35, x0 + w * 0.46, base - h * 0.75, 6)  # mast
        s.rect(x0 + w * 0.52, base - h * 1.00, x0 + w * 0.58, base - h * 0.75, 6)  # funnel
        s.smoke(x0 + w * 0.55, base - h * 1.05, 0.03, level=50, n=5)
    s.rect(0.0, 0.88, 1.0, 1.0, 10)  # the quay
    s.crowd(0.55, 0.98, 0.98, 0.16, 9, fill=4, hats=("cap", "none", "fedora"))


SCENES = {
    "vrana_night": sc_vrana_night, "chancery_papers": sc_chancery_papers, "raised_voices": sc_raised_voices,
    "audience_hall": sc_audience_hall, "soviet_colonel": sc_soviet_colonel, "general_staff": sc_general_staff,
    "liturgy": sc_liturgy, "doctor_visit": sc_doctor_visit, "assembly_hall": sc_assembly_hall,
    "funeral": sc_funeral, "mountain_pass": sc_mountain_pass, "press": sc_press, "prison_gate": sc_prison_gate,
    "mine_strike": sc_mine_strike, "gate_log": sc_gate_log, "spring": sc_spring, "mine_tunnel": sc_mine_tunnel,
    "inspectors": sc_inspectors, "arms_test": sc_arms_test,
}
# Scenes drawn for a superevent; the others reuse an event scene, stretched to the wide frame.
SUPEREVENT_SCENES = {"iron_rose": sc_iron_rose, "tsar_is_dead": sc_tsar_is_dead, "funeral": sc_funeral,
                     "first_cache": sc_first_cache, "varna_ships": sc_varna_ships}
# Every superevent of tools/gen_superevents.py -> (scene, seed). The seed follows the id, so adding a
# superevent never changes another one's picture.
SUPEREVENTS = {s.key: (SUPEREVENT_SCENES.get(s.scene) or SCENES[s.scene], 299 + s.sid)
               for s in sorted(gen_superevents.SUPEREVENTS, key=lambda x: x.sid)}

EVENT_SIZE = (210, 176)
SUPER_SIZE = (900, 420)


def make_event_picture(key: str, seed: int) -> Image.Image:
    s = Scene(*EVENT_SIZE, seed=seed, scale=3)
    SCENES[key](s)
    img = s.render(grain_amt=10)
    return stamp(img, size=9, angle=10)


def make_superevent(key: str, seed: int | None = None) -> Image.Image:
    scene, default_seed = SUPEREVENTS[key]
    sid = default_seed - 299
    s = Scene(*SUPER_SIZE, seed=default_seed if seed is None else seed, scale=2)
    scene(s)
    img = stamp(s.render(grain_amt=8), size=16, angle=8)
    # Superevents that share a scene would look alike: the id and key say which one is showing.
    d = ImageDraw.Draw(img)
    d.text((14, img.height - 26), f"{key.upper().replace('_', ' ')}  ·  no. {sid}", font=font(MONO_B, 13),
           fill=(206, 194, 168))
    return img


# --- portraits ----------------------------------------------------------------------------------------
PORTRAIT_SIZE = (156, 210)


def make_portrait(spec: dict, seed: int) -> Image.Image:
    """Dossier portrait: an anonymous bust (never a likeness of a real person), a file tag and a stamp."""
    W, H = PORTRAIT_SIZE
    k = 3
    w, h = W * k, H * k
    lum = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(lum)
    for y in range(h):  # studio backdrop
        d.line([(0, y), (w, y)], fill=int(118 - 58 * y / h))
    rng = random.Random(seed)
    cx = w // 2 + rng.randint(-6, 6)
    head_w, head_h = int(w * 0.30), int(w * 0.38)
    top = int(h * 0.20)
    body = spec.get("body", "suit")
    fill = 16
    # shoulders
    sh_y = top + head_h + int(h * 0.06)
    d.polygon([(cx - int(w * 0.46), h), (cx - int(w * 0.40), sh_y + 30), (cx - int(w * 0.10), sh_y),
               (cx + int(w * 0.10), sh_y), (cx + int(w * 0.40), sh_y + 30), (cx + int(w * 0.46), h)], fill=fill)
    # neck and head
    d.rectangle([cx - head_w // 4, top + head_h - 20, cx + head_w // 4, sh_y + 10], fill=fill)
    d.ellipse([cx - head_w // 2, top, cx + head_w // 2, top + head_h], fill=fill)
    ear_y = top + head_h // 2
    d.ellipse([cx - head_w // 2 - 10, ear_y - 18, cx - head_w // 2 + 10, ear_y + 18], fill=fill)
    d.ellipse([cx + head_w // 2 - 10, ear_y - 18, cx + head_w // 2 + 10, ear_y + 18], fill=fill)
    # clothing details (lighter than the silhouette, still dark)
    detail = 46
    if body in ("suit", "academic"):
        d.polygon([(cx - 40, sh_y + 6), (cx, sh_y + 110), (cx + 40, sh_y + 6)], fill=detail + 40)  # shirt
        d.polygon([(cx - 9, sh_y + 20), (cx + 9, sh_y + 20), (cx + 13, sh_y + 100), (cx, sh_y + 115),
                   (cx - 13, sh_y + 100)], fill=8)  # tie
        d.line([(cx - 40, sh_y + 6), (cx - 70, h)], fill=detail, width=4)
        d.line([(cx + 40, sh_y + 6), (cx + 70, h)], fill=detail, width=4)
    elif body == "uniform":
        d.rectangle([cx - 36, sh_y - 4, cx + 36, sh_y + 30], fill=detail)  # high collar
        for sx in (-1, 1):
            d.rectangle([cx + sx * int(w * 0.30) - 30, sh_y + 22, cx + sx * int(w * 0.30) + 30, sh_y + 40],
                        fill=detail + 50)  # epaulettes
        for i in range(4):
            d.ellipse([cx - 5, sh_y + 50 + i * 40, cx + 5, sh_y + 60 + i * 40], fill=detail + 70)
    elif body == "dress":
        d.polygon([(cx - 50, sh_y + 4), (cx, sh_y + 70), (cx + 50, sh_y + 4)], fill=detail + 30)
    elif body == "worker":
        d.polygon([(cx - 50, sh_y + 4), (cx - 10, sh_y + 80), (cx - 18, sh_y + 4)], fill=detail)
        d.polygon([(cx + 50, sh_y + 4), (cx + 10, sh_y + 80), (cx + 18, sh_y + 4)], fill=detail)
    # hair
    hair = spec.get("hair", "short")
    hl = 34 if spec.get("grey") else 9
    if hair == "short":
        d.chord([cx - head_w // 2 - 2, top - 6, cx + head_w // 2 + 2, top + head_h // 2], 180, 360, fill=hl)
    elif hair == "swept":
        d.chord([cx - head_w // 2 - 4, top - 14, cx + head_w // 2 + 6, top + head_h // 2], 175, 360, fill=hl)
        d.ellipse([cx - head_w // 2, top - 22, cx + 10, top + 30], fill=hl)
    elif hair == "receding":
        d.arc([cx - head_w // 2, top + 10, cx + head_w // 2, top + head_h // 2 + 20], 180, 230, fill=hl, width=22)
        d.arc([cx - head_w // 2, top + 10, cx + head_w // 2, top + head_h // 2 + 20], 310, 360, fill=hl, width=22)
    elif hair == "bun":
        d.chord([cx - head_w // 2 - 4, top - 6, cx + head_w // 2 + 4, top + head_h // 2 + 10], 180, 360, fill=hl)
        d.ellipse([cx - 34, top - 44, cx + 34, top + 16], fill=hl)
    elif hair == "bald":
        pass
    # facial hair
    face = spec.get("face", "")
    if "moustache" in face:
        d.rectangle([cx - 38, top + int(head_h * 0.68), cx + 38, top + int(head_h * 0.74)], fill=6)
    if "beard" in face:
        d.chord([cx - head_w // 2 + 10, top + int(head_h * 0.45), cx + head_w // 2 - 10,
                 top + head_h + 30], 0, 180, fill=hl)
    if "glasses" in face:
        gy = top + int(head_h * 0.42)
        for sx in (-1, 1):
            d.ellipse([cx + sx * 32 - 24, gy - 18, cx + sx * 32 + 24, gy + 18], outline=110, width=4)
        d.line([(cx - 8, gy), (cx + 8, gy)], fill=110, width=4)
    hat = spec.get("hat")
    if hat == "cap":
        d.ellipse([cx - head_w // 2 - 20, top - 40, cx + head_w // 2 + 20, top + 36], fill=8)
        d.rectangle([cx - head_w // 2 - 10, top + 16, cx + head_w // 2 + 30, top + 32], fill=8)
    elif hat == "kamilavka":
        d.rectangle([cx - head_w // 2 + 2, top - 70, cx + head_w // 2 - 2, top + 24], fill=6)
    # rim light: a pale edge on the silhouette's left side
    edge = lum.point(lambda v: 255 if v < 50 else 0).filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(2))
    edge = Image.fromarray((np.roll(np.asarray(edge), -5, axis=1) * 0.8).astype(np.uint8))
    lum = Image.fromarray(np.maximum(np.asarray(lum), np.asarray(edge)).astype(np.uint8))
    img = finish(lum, None, seed, (W, H), grain_amt=9, mid=(92, 84, 74))
    # dossier frame and tag
    d2 = ImageDraw.Draw(img)
    d2.rectangle([0, 0, W - 1, H - 1], outline=PAPER, width=3)
    d2.rectangle([3, 3, W - 4, H - 4], outline=INK, width=1)
    d2.rectangle([0, H - 30, W, H], fill=(186, 172, 142))
    f = font(MONO_B, 11)
    name = spec["tag"].upper()
    while f.getlength(name) > W - 12 and f.size > 7:
        f = font(MONO_B, f.size - 1)
    d2.text((6, H - 27), name, font=f, fill=INK)
    d2.text((6, H - 14), f"FILE {spec['file']}", font=font(MONO, 9), fill=(70, 60, 50))
    # paper clip
    d2.rounded_rectangle([W - 26, -10, W - 14, 30], radius=6, outline=(150, 150, 150), width=2)
    img = stamp(img, size=10, pos=(8, 8), angle=-12)
    return img


# --- icons --------------------------------------------------------------------------------------------
def glyph(d: ImageDraw.ImageDraw, name: str, c: int, w: int, col) -> None:
    """Simple emblem glyphs, drawn centred on (c, c) within a box of size w."""
    r = w * 0.36
    if name == "crown":
        pts = [(c - r, c + r * 0.5), (c - r, c - r * 0.3), (c - r * 0.5, c + r * 0.05), (c, c - r * 0.6),
               (c + r * 0.5, c + r * 0.05), (c + r, c - r * 0.3), (c + r, c + r * 0.5)]
        d.polygon(pts, fill=col)
        d.rectangle([c - r, c + r * 0.55, c + r, c + r * 0.75], fill=col)
    elif name == "rose":
        for i in range(6):
            a = i * math.pi / 3
            d.ellipse([c + math.cos(a) * r * 0.45 - r * 0.42, c - r * 0.2 + math.sin(a) * r * 0.35 - r * 0.32,
                       c + math.cos(a) * r * 0.45 + r * 0.42, c - r * 0.2 + math.sin(a) * r * 0.35 + r * 0.32],
                      outline=col, width=max(1, int(w / 24)))
        d.line([(c, c + r * 0.2), (c, c + r)], fill=col, width=max(1, int(w / 20)))
        d.polygon([(c, c + r * 0.6), (c + r * 0.4, c + r * 0.45), (c, c + r * 0.75)], fill=col)
    elif name == "mountain":
        d.polygon([(c - r, c + r * 0.6), (c - r * 0.2, c - r * 0.6), (c + r * 0.15, c), (c + r * 0.45, c - r * 0.3),
                   (c + r, c + r * 0.6)], fill=col)
    elif name == "anchor":
        lw = max(2, int(w / 14))
        d.line([(c, c - r * 0.7), (c, c + r * 0.8)], fill=col, width=lw)
        d.ellipse([c - r * 0.2, c - r, c + r * 0.2, c - r * 0.6], outline=col, width=lw)
        d.line([(c - r * 0.5, c - r * 0.35), (c + r * 0.5, c - r * 0.35)], fill=col, width=lw)
        d.arc([c - r * 0.8, c - r * 0.2, c + r * 0.8, c + r * 0.85], 20, 160, fill=col, width=lw)
    elif name == "hourglass":
        d.polygon([(c - r * 0.6, c - r), (c + r * 0.6, c - r), (c, c), (c + r * 0.6, c + r), (c - r * 0.6, c + r),
                   (c, c)], fill=col)
    elif name == "shield_cracked":
        d.polygon([(c - r * 0.75, c - r * 0.8), (c + r * 0.75, c - r * 0.8), (c + r * 0.7, c + r * 0.1),
                   (c, c + r), (c - r * 0.7, c + r * 0.1)], fill=col)
        d.line([(c - r * 0.1, c - r * 0.8), (c + r * 0.15, c - r * 0.2), (c - r * 0.1, c + r * 0.2),
                (c + r * 0.05, c + r * 0.9)], fill=CHARCOAL, width=max(2, int(w / 16)))
    elif name == "shield":
        d.polygon([(c - r * 0.75, c - r * 0.8), (c + r * 0.75, c - r * 0.8), (c + r * 0.7, c + r * 0.1),
                   (c, c + r), (c - r * 0.7, c + r * 0.1)], fill=col)
    elif name == "laurel":
        for sgn in (-1, 1):
            d.arc([c - r, c - r, c + r, c + r], 100 if sgn < 0 else -10, 190 if sgn < 0 else 80, fill=col,
                  width=max(2, int(w / 16)))
            for k in range(4):
                a = math.radians(120 + k * 22) if sgn < 0 else math.radians(60 - k * 22)
                px, py = c + math.cos(a) * r, c + math.sin(a) * r
                d.ellipse([px - r * 0.18, py - r * 0.1, px + r * 0.18, py + r * 0.1], fill=col)
    elif name == "candle":
        d.rectangle([c - r * 0.18, c - r * 0.2, c + r * 0.18, c + r], fill=col)
        d.ellipse([c - r * 0.14, c - r * 0.75, c + r * 0.14, c - r * 0.3], fill=(214, 120, 60))
    elif name == "seal":
        d.rectangle([c - r * 0.8, c - r * 0.6, c + r * 0.8, c + r * 0.6], outline=col, width=max(2, int(w / 18)))
        d.ellipse([c - r * 0.3, c + r * 0.05, c + r * 0.3, c + r * 0.65], fill=RUST)
    elif name == "columns":
        for k in range(-1, 2):
            d.rectangle([c + k * r * 0.6 - r * 0.15, c - r * 0.5, c + k * r * 0.6 + r * 0.15, c + r * 0.8], fill=col)
        d.polygon([(c - r, c - r * 0.5), (c, c - r), (c + r, c - r * 0.5)], fill=col)
    elif name == "scales":
        lw = max(2, int(w / 18))
        d.line([(c, c - r), (c, c + r * 0.8)], fill=col, width=lw)
        d.line([(c - r, c - r * 0.55), (c + r, c - r * 0.55)], fill=col, width=lw)
        for sx in (-1, 1):
            d.chord([c + sx * r * 0.75 - r * 0.3, c - r * 0.2, c + sx * r * 0.75 + r * 0.3, c + r * 0.3], 0, 180,
                    fill=col)
    elif name == "newspaper":
        d.rectangle([c - r * 0.8, c - r * 0.8, c + r * 0.8, c + r * 0.8], fill=col)
        for k in range(5):
            y = c - r * 0.45 + k * r * 0.28
            d.line([(c - r * 0.6, y), (c + r * 0.6, y)], fill=CHARCOAL, width=max(1, int(w / 30)))
    elif name == "lock":
        d.arc([c - r * 0.45, c - r, c + r * 0.45, c], 180, 360, fill=col, width=max(2, int(w / 14)))
        d.rectangle([c - r * 0.65, c - r * 0.45, c + r * 0.65, c + r * 0.75], fill=col)
    elif name == "flame":
        d.polygon([(c, c - r), (c + r * 0.55, c + r * 0.1), (c + r * 0.35, c + r * 0.8), (c - r * 0.35, c + r * 0.8),
                   (c - r * 0.55, c + r * 0.1), (c - r * 0.1, c - r * 0.3)], fill=col)
    elif name == "helmet":
        d.chord([c - r * 0.85, c - r * 0.7, c + r * 0.85, c + r * 0.9], 180, 360, fill=col)
        d.rectangle([c - r, c + r * 0.05, c + r, c + r * 0.22], fill=col)
    elif name == "broken_chain":
        lw = max(2, int(w / 16))
        d.ellipse([c - r, c - r * 0.35, c - r * 0.1, c + r * 0.35], outline=col, width=lw)
        d.ellipse([c + r * 0.1, c - r * 0.35, c + r, c + r * 0.35], outline=col, width=lw)
        d.line([(c - r * 0.05, c - r * 0.5), (c + r * 0.05, c + r * 0.5)], fill=CHARCOAL, width=lw + 2)
    elif name == "star":
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.42
            pts.append((c + math.cos(a) * rr, c + math.sin(a) * rr))
        d.polygon(pts, fill=col)
    elif name == "lifebuoy":
        lw = max(3, int(w / 9))
        d.ellipse([c - r * 0.8, c - r * 0.8, c + r * 0.8, c + r * 0.8], outline=col, width=lw)
    elif name == "gear":
        for i in range(8):
            a = i * math.pi / 4
            d.rectangle([c + math.cos(a) * r * 0.75 - r * 0.15, c + math.sin(a) * r * 0.75 - r * 0.15,
                         c + math.cos(a) * r * 0.75 + r * 0.15, c + math.sin(a) * r * 0.75 + r * 0.15], fill=col)
        d.ellipse([c - r * 0.7, c - r * 0.7, c + r * 0.7, c + r * 0.7], fill=col)
        d.ellipse([c - r * 0.25, c - r * 0.25, c + r * 0.25, c + r * 0.25], fill=CHARCOAL)
    elif name == "wheat":
        lw = max(1, int(w / 22))
        d.line([(c, c - r), (c, c + r)], fill=col, width=lw)
        for k in range(4):
            y = c - r * 0.8 + k * r * 0.35
            for sx in (-1, 1):
                d.ellipse([c + sx * r * 0.22 - r * 0.15, y - r * 0.1, c + sx * r * 0.22 + r * 0.15, y + r * 0.15],
                          fill=col)
    elif name == "cross":
        lw = max(2, int(w / 10))
        d.line([(c, c - r), (c, c + r)], fill=col, width=lw)
        d.line([(c - r * 0.55, c - r * 0.35), (c + r * 0.55, c - r * 0.35)], fill=col, width=lw)
        d.line([(c - r * 0.3, c + r * 0.4), (c + r * 0.3, c + r * 0.25)], fill=col, width=max(1, lw // 2))
    elif name == "rings":
        lw = max(2, int(w / 16))
        for dx in (-0.35, 0.35):
            d.ellipse([c + dx * r - r * 0.5, c - r * 0.5, c + dx * r + r * 0.5, c + r * 0.5], outline=col, width=lw)
    elif name == "torch":
        d.polygon([(c - r * 0.2, c), (c + r * 0.2, c), (c + r * 0.1, c + r), (c - r * 0.1, c + r)], fill=col)
        d.polygon([(c, c - r), (c + r * 0.35, c - r * 0.2), (c, c), (c - r * 0.35, c - r * 0.2)], fill=col)
    elif name == "blade":
        d.polygon([(c, c - r), (c + r * 0.15, c + r * 0.3), (c - r * 0.15, c + r * 0.3)], fill=col)
        d.rectangle([c - r * 0.45, c + r * 0.3, c + r * 0.45, c + r * 0.42], fill=col)
        d.rectangle([c - r * 0.08, c + r * 0.42, c + r * 0.08, c + r * 0.85], fill=col)
    elif name == "eye":
        d.chord([c - r, c - r * 0.6, c + r, c + r * 0.6], 0, 360, outline=col, width=max(2, int(w / 16)))
        d.ellipse([c - r * 0.3, c - r * 0.3, c + r * 0.3, c + r * 0.3], fill=col)
    elif name == "crates":
        for dx, dy in ((-0.5, 0.2), (0.15, 0.2), (-0.18, -0.45)):
            d.rectangle([c + dx * r, c + dy * r, c + (dx + 0.6) * r, c + (dy + 0.6) * r], outline=col,
                        width=max(2, int(w / 18)))
    elif name == "rifle":
        lw = max(2, int(w / 14))
        d.line([(c - r, c + r * 0.4), (c + r, c - r * 0.5)], fill=col, width=lw)
        d.polygon([(c - r, c + r * 0.4), (c - r * 0.6, c + r * 0.2), (c - r * 0.5, c + r * 0.6),
                   (c - r * 0.9, c + r * 0.75)], fill=col)
    else:
        d.ellipse([c - r * 0.5, c - r * 0.5, c + r * 0.5, c + r * 0.5], fill=col)


def make_ideology_icon(glyph_name: str, color, seed: int) -> Image.Image:
    W, k = 32, 6
    img = Image.new("RGBA", (W * k, W * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([k, k, W * k - k, W * k - k], fill=tuple(color) + (255,), outline=INK + (255,), width=k * 2)
    glyph(d, glyph_name, W * k // 2, W * k, BONE + (255,))
    img = img.resize((W, W), Image.LANCZOS)
    return notch(img, size=5)


# --- interface chrome ------------------------------------------------------------------------------------
def make_panel(w: int, h: int, seed: int, header: int = 46) -> Image.Image:
    rng = np.random.default_rng(seed)
    base = np.full((h, w, 3), CHARCOAL, dtype=np.float32)
    noise = rng.normal(0, 6, (h // 4 + 1, w // 4 + 1))
    noise = np.kron(noise, np.ones((4, 4)))[:h, :w]
    base += noise[..., None]
    img = Image.fromarray(base.clip(0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img)
    if header:
        d.rectangle([6, 6, w - 7, header], fill=(36, 22, 19))
        d.line([(6, header), (w - 7, header)], fill=RUST, width=2)
    d.rectangle([0, 0, w - 1, h - 1], outline=INK, width=3)
    d.rectangle([3, 3, w - 4, h - 4], outline=RUST, width=1)
    d.rectangle([6, 6, w - 7, h - 7], outline=(48, 44, 40), width=1)
    for x, y in ((10, 10), (w - 11, 10), (10, h - 11), (w - 11, h - 11)):  # rivets
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=ASH, outline=INK)
    img = scratches(img, seed, n=0, dust=w * h // 1400, strength=0.25)
    return grain(vignette(img, 0.25), 4, seed)


def make_card(w: int, h: int, seed: int) -> Image.Image:
    img = Image.new("RGB", (w, h), (34, 31, 28))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], outline=(70, 60, 52), width=1)
    d.line([(0, 0), (w - 1, 0)], fill=RUST, width=2)
    return grain(img, 4, seed)


def make_button(w: int, h: int, seed: int, tone=(70, 30, 24)) -> Image.Image:
    img = Image.new("RGB", (w, h), tone)
    d = ImageDraw.Draw(img)
    for y in range(h):
        f = 1.15 - 0.4 * y / h
        d.line([(0, y), (w, y)], fill=tuple(int(min(255, c * f)) for c in tone))
    d.rectangle([0, 0, w - 1, h - 1], outline=INK, width=2)
    d.line([(2, 2), (w - 3, 2)], fill=tuple(min(255, c + 40) for c in tone))
    return grain(img, 3, seed)


def make_close(size: int = 26) -> Image.Image:
    img = make_button(size, size, 7, tone=(60, 26, 20))
    d = ImageDraw.Draw(img)
    m = size // 4
    d.line([(m, m), (size - m, size - m)], fill=BONE, width=3)
    d.line([(m, size - m), (size - m, m)], fill=BONE, width=3)
    return img


def make_gauge(w: int, h: int, frames: int, color=RUST, back=(22, 20, 18)) -> Image.Image:
    """A horizontal bar with `frames` frames side by side: frame i is filled to i/(frames-1)."""
    img = Image.new("RGB", (w * frames, h), back)
    d = ImageDraw.Draw(img)
    for i in range(frames):
        x0 = i * w
        fill = int((w - 4) * i / (frames - 1))
        d.rectangle([x0, 0, x0 + w - 1, h - 1], outline=INK, width=1)
        if fill:
            d.rectangle([x0 + 2, 2, x0 + 1 + fill, h - 3], fill=color)
            d.line([(x0 + 2, 2), (x0 + 1 + fill, 2)], fill=tuple(min(255, c + 50) for c in color))
        for t in range(1, 4):  # quarter ticks
            tx = x0 + 2 + (w - 4) * t // 4
            d.line([(tx, h - 4), (tx, h - 2)], fill=(90, 84, 76))
    return img


def make_frames_strip(size: int, colors) -> Image.Image:
    img = Image.new("RGBA", (size * len(colors), size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, col in enumerate(colors):
        d.rectangle([i * size + 1, 1, i * size + size - 2, size - 2], fill=tuple(col) + (255,), outline=INK + (255,))
    return img


def make_glyph_strip(size: int, names, color=BONE, back=None) -> Image.Image:
    k = 4
    img = Image.new("RGBA", (size * len(names) * k, size * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, name in enumerate(names):
        sub = Image.new("RGBA", (size * k, size * k), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sub)
        if back:
            sd.ellipse([k, k, size * k - k, size * k - k], fill=back + (255,))
        glyph(sd, name, size * k // 2, size * k, color + (255,))
        img.paste(sub, (i * size * k, 0), sub)
    return img.resize((size * len(names), size), Image.LANCZOS)


def make_thumbnail(seed: int) -> Image.Image:
    s = Scene(512, 512, seed=seed, scale=2)
    sc_iron_rose(s)
    img = s.render(grain_amt=8)
    d = ImageDraw.Draw(img)
    f = font(SERIF_B, 64)
    text = "IRON ROSE"
    tw = f.getlength(text)
    d.text(((512 - tw) / 2 + 2, 392 + 2), text, font=f, fill=INK)
    d.text(((512 - tw) / 2, 392), text, font=f, fill=BONE)
    f2 = font(MONO_B, 18)
    sub = "BULGARIA  1954 - 1976"
    d.text(((512 - f2.getlength(sub)) / 2, 466), sub, font=f2, fill=(200, 80, 60))
    return stamp(img, size=14, pos=(16, 16), angle=-10)


# --- the manifest: what is drawn, where it goes, how it is registered ------------------------------------
PARTY_COLORS = [  # order of the Assembly window rows (docs/design/parliament.md §3.3)
    (240, 140, 25), (184, 118, 44), (110, 40, 130), (75, 145, 225), (205, 165, 45), (225, 70, 100),
    (40, 60, 140), (195, 10, 10), (0, 135, 135), (155, 155, 165), (40, 150, 75), (120, 170, 200),
]

CAST = {  # character id -> portrait spec (anonymous busts; real people are never drawn as likenesses)
    "boris_iii": {"tag": "Boris III", "body": "uniform", "hair": "receding", "face": "moustache", "file": "0001"},
    "prince_kiril": {"tag": "Kiril", "body": "uniform", "hair": "swept", "file": "0002"},
    "mihail_gendov": {"tag": "Gendov", "body": "academic", "hair": "receding", "grey": True,
                      "face": "glasses", "file": "0117"},
    "emil_grancharov": {"tag": "Grancharov", "body": "suit", "hair": "swept", "file": "0131"},
    "kosta_lulchev": {"tag": "Lulchev", "body": "suit", "hair": "bald", "grey": True, "face": "moustache",
                      "file": "0088"},
    "nikola_petkov": {"tag": "Petkov", "body": "suit", "hair": "swept", "face": "moustache", "file": "0043"},
    "pancho_grozdanov": {"tag": "Grozdanov", "body": "worker", "hair": "short", "file": "0412"},
    "traicho_kostov": {"tag": "Kostov", "body": "worker", "hair": "receding", "file": "0397"},
    "stanka_doseva": {"tag": "Doseva", "body": "dress", "hair": "bun", "file": "0655"},
    "teodor_zahariev": {"tag": "Zahariev", "body": "suit", "hair": "short", "face": "beard", "file": "0209"},
    "hristo_vazharov": {"tag": "Vazharov", "body": "suit", "hair": "short", "face": "moustache", "file": "0233"},
    "ognyan_vulchev": {"tag": "Vulchev", "body": "uniform", "hair": "short", "file": "0701"},
    "kalin_nedev": {"tag": "Nedev", "body": "academic", "hair": "swept", "face": "glasses", "file": "0019"},
    "kosta_pandev": {"tag": "Pandev", "body": "suit", "hair": "short", "face": "moustache beard", "file": "0288"},
    "boyan_danailov": {"tag": "Danailov", "body": "uniform", "hair": "short", "grey": True, "face": "moustache",
                       "file": "0005"},
    "dimitar_gichev": {"tag": "Gichev", "body": "suit", "hair": "receding", "face": "moustache", "file": "0061"},
    "asparuh_teofilov": {"tag": "Teofilov", "body": "academic", "hair": "receding", "face": "glasses",
                         "file": "0144"},
    "rusi_chakalov": {"tag": "Chakalov", "body": "uniform", "hair": "short", "grey": True, "hat": "cap",
                      "file": "0006"},
    "nikifor_dryanovski": {"tag": "Dryanovski", "body": "uniform", "hair": "short", "face": "moustache",
                           "file": "0014"},
    "lyubomir_pandurski": {"tag": "Pandurski", "body": "uniform", "hair": "swept", "file": "0023"},
    "yordan_mavrov": {"tag": "Mavrov", "body": "uniform", "hair": "short", "face": "beard", "hat": "cap",
                      "file": "0031"},
}
# Bulgarian advisors also need the small advisor portrait.
CAST_SMALL = ("dimitar_gichev", "kalin_nedev", "asparuh_teofilov", "boyan_danailov", "lyubomir_pandurski",
              "yordan_mavrov")
SMALL_PORTRAIT_SIZE = (65, 67)

# Shared stand-ins for every character outside Bulgaria (tools/burlib/portraits.py picks one per
# character). Each is tagged PLACEHOLDER and stamped; none is a likeness of anyone.
WORLD_PORTRAITS = {
    "BUR_world_civilian_1": {"tag": "PLACEHOLDER", "body": "suit", "hair": "swept", "file": "W-01"},
    "BUR_world_civilian_2": {"tag": "PLACEHOLDER", "body": "suit", "hair": "receding", "grey": True,
                             "face": "glasses", "file": "W-02"},
    "BUR_world_civilian_3": {"tag": "PLACEHOLDER", "body": "suit", "hair": "bald", "grey": True, "file": "W-03"},
    "BUR_world_civilian_4": {"tag": "PLACEHOLDER", "body": "suit", "hair": "short", "face": "moustache",
                             "file": "W-04"},
    "BUR_world_civilian_5": {"tag": "PLACEHOLDER", "body": "academic", "hair": "short", "face": "glasses",
                             "file": "W-05"},
    "BUR_world_civilian_6": {"tag": "PLACEHOLDER", "body": "suit", "hair": "receding", "face": "moustache",
                             "file": "W-06"},
    "BUR_world_military_1": {"tag": "PLACEHOLDER", "body": "uniform", "hair": "short", "hat": "cap", "file": "W-11"},
    "BUR_world_military_2": {"tag": "PLACEHOLDER", "body": "uniform", "hair": "receding", "grey": True,
                             "file": "W-12"},
    "BUR_world_military_3": {"tag": "PLACEHOLDER", "body": "uniform", "hair": "short", "face": "moustache",
                             "file": "W-13"},
    "BUR_world_military_4": {"tag": "PLACEHOLDER", "body": "uniform", "hair": "swept", "grey": True, "hat": "cap",
                             "file": "W-14"},
}


def make_small_portrait(spec: dict, seed: int) -> Image.Image:
    """Advisor-size portrait: the head and shoulders of the dossier portrait, with the corner notch."""
    big = make_portrait(spec, seed)
    w = big.width
    h = round(w * SMALL_PORTRAIT_SIZE[1] / SMALL_PORTRAIT_SIZE[0])
    return notch(big.crop((0, 0, w, h)).resize(SMALL_PORTRAIT_SIZE, Image.LANCZOS), size=9)

IDEOLOGY_GLYPHS = {
    "royalist": "crown", "constitutionalist": "scales", "liberal": "torch", "socdem": "rose", "agrarian": "wheat",
    "marxist": "star", "natcom": "star", "libsoc": "broken_chain", "chrdem": "cross", "junta": "helmet",
    "natcon": "shield", "fascist": "blade", "technocrat": "gear", "federalist": "rings",
}

EVENT_PICTURES = list(SCENES)
METER_GLYPHS = ["rings", "helmet", "crown", "star", "lifebuoy", "flame", "eye"]  # coalition..unrest, exposure
CACHE_GLYPHS = ["mountain", "shield", "cross", "gear", "crates", "eye"]  # rila shipka troyan kazanlak pernik rhodope

UI = {  # name -> (builder, size, kind, notes)
    "BUR_topbar_bg": (lambda: make_panel(1020, 44, 11, header=0), (1020, 44), "Interface panel"),
    "BUR_window_assembly": (lambda: make_panel(780, 620, 12), (780, 620), "Interface panel"),
    "BUR_window_caches": (lambda: make_panel(940, 640, 13), (940, 640), "Interface panel"),
    "BUR_window_bureau": (lambda: make_panel(940, 660, 14), (940, 660), "Interface panel"),
    "BUR_window_superevent": (lambda: make_panel(1000, 760, 15, header=0), (1000, 760), "Interface panel"),
    "BUR_card_cache": (lambda: make_card(290, 236, 16), (290, 236), "Interface panel"),
    "BUR_card_project": (lambda: make_card(520, 44, 21), (520, 44), "Interface panel"),
    "BUR_card_row": (lambda: make_card(500, 34, 17), (500, 34), "Interface panel"),
    "BUR_button": (lambda: make_button(150, 30, 18), (150, 30), "Interface button"),
    "BUR_button_small": (lambda: make_button(92, 24, 19), (92, 24), "Interface button"),
    "BUR_button_topbar": (lambda: make_button(92, 30, 20, tone=(52, 40, 34)), (92, 30), "Interface button"),
    "BUR_close": (lambda: make_close(26), (26, 26), "Interface button"),
    "BUR_gauge": (lambda: make_gauge(100, 10, 21), (2100, 10), "Interface gauge (21 frames)"),
    "BUR_gauge_small": (lambda: make_gauge(64, 8, 21), (1344, 8), "Interface gauge (21 frames)"),
    "BUR_gauge_cold": (lambda: make_gauge(100, 10, 21, color=(60, 96, 120)), (2100, 10),
                       "Interface gauge (21 frames)"),
    "BUR_seatbar": (lambda: make_gauge(180, 12, 26, color=BRASS), (4680, 12), "Interface gauge (26 frames)"),
    "BUR_majoritybar": (lambda: make_gauge(400, 16, 25, color=(120, 40, 30)), (10000, 16),
                        "Interface gauge (25 frames)"),
    "BUR_progressbar": (lambda: make_gauge(360, 16, 21, color=BRASS), (7560, 16), "Interface gauge (21 frames)"),
    "BUR_party_swatch": (lambda: make_frames_strip(16, PARTY_COLORS), (192, 16), "Interface icon (12 frames)"),
    "BUR_meter_icons": (lambda: make_glyph_strip(24, METER_GLYPHS), (168, 24), "Interface icon (7 frames)"),
    "BUR_cache_icons": (lambda: make_glyph_strip(44, CACHE_GLYPHS, back=(60, 30, 24)), (264, 44),
                        "Interface icon (6 frames)"),
    "BUR_gov_marker": (lambda: make_glyph_strip(16, ["crown"], color=BRASS), (16, 16), "Interface icon"),
}


def entries():
    """Every generated file: (asset name, kind, (w, h), path, status, notes, builder)."""
    out = []
    for name, (build, size, kind) in UI.items():
        out.append((name, kind, size, f"gfx/interface/BUR/{name}.dds", "final", "Interface art (gen_art.py)",
                    build))
    for i, key in enumerate(EVENT_PICTURES):
        out.append((f"BUR_evt_{key}", "Event picture", EVENT_SIZE, f"gfx/event_pictures/BUR/BUR_evt_{key}.dds",
                    "placeholder", "Provisional procedural art (gen_art.py), stamped",
                    (lambda k=key, s=100 + i: make_event_picture(k, s))))
    for key in SUPEREVENTS:
        rel = f"gfx/interface/superevents/BUR_super_{key}.dds"
        if key in import_art.SUPEREVENT_ART:
            collage = import_art.SUPEREVENT_ART[key]
            out.append((f"BUR_super_{key}", "Superevent image", SUPER_SIZE, rel, "final",
                        f"Owner's art: art_raw/{import_art.BANNER_FILE}, collage '{collage}'",
                        (lambda c=collage: import_art.banner(c, SUPER_SIZE))))
        else:
            out.append((f"BUR_super_{key}", "Superevent image", SUPER_SIZE, rel, "placeholder",
                        "Provisional procedural art (gen_art.py), stamped",
                        (lambda k=key: make_superevent(k))))
    for i, (cid, spec) in enumerate(CAST.items()):
        out.append((f"BUR_BUL_{cid}", "Leader portrait", PORTRAIT_SIZE, f"gfx/leaders/BUL/BUR_BUL_{cid}.dds",
                    "placeholder", "Provisional dossier portrait (gen_art.py), anonymous bust, stamped",
                    (lambda sp=spec, s=500 + i: make_portrait(sp, s))))
        if cid in CAST_SMALL:
            out.append((f"BUR_BUL_{cid} small", "Advisor portrait", SMALL_PORTRAIT_SIZE,
                        f"gfx/interface/ideas/BUR/BUR_BUL_{cid}_small.dds", "placeholder",
                        "Provisional dossier portrait (gen_art.py), anonymous bust, corner notch",
                        (lambda sp=spec, s=500 + i: make_small_portrait(sp, s))))
    for i, (name, spec) in enumerate(WORLD_PORTRAITS.items()):
        out.append((name, "Leader portrait (shared)", PORTRAIT_SIZE, portraits.large_path(name), "placeholder",
                    "Shared stand-in for characters outside Bulgaria (gen_art.py), anonymous bust, stamped",
                    (lambda sp=spec, s=700 + i: make_portrait(sp, s))))
        out.append((f"{name} small", "Advisor portrait (shared)", SMALL_PORTRAIT_SIZE, portraits.small_path(name),
                    "placeholder", "Shared stand-in (gen_art.py), anonymous bust, corner notch",
                    (lambda sp=spec, s=700 + i: make_small_portrait(sp, s))))
    out += owner_icons()
    colors = ideology_colors()
    for i, (key, g) in enumerate(IDEOLOGY_GLYPHS.items()):
        out.append((f"BUR_{key} icon", "Ideology icon", (32, 32), f"gfx/interface/ideologies/BUR_{key}.dds",
                    "placeholder", "Provisional emblem (gen_art.py), corner notch",
                    (lambda g=g, c=colors.get(key, (120, 120, 120)), s=900 + i: make_ideology_icon(g, c, s))))
    out.append(("Mod thumbnail", "Launcher thumbnail", (512, 512), "thumbnail.png", "placeholder",
                "Provisional (gen_art.py), stamped", lambda: make_thumbnail(42)))
    return [with_drop_in(e) for e in out]


def with_drop_in(entry):
    """A placeholder whose drop-in picture is in art_raw/ (docs/ART_PROMPTS.md) is made from it and becomes
    final. An advisor-size portrait ('<name> small') is cut from the drop-in of its large portrait."""
    name, kind, size, rel, status, notes, build = entry
    if status != "placeholder":
        return entry
    large = name[:-len(" small")] if name.endswith(" small") else None
    src = import_art.drop_in(large or name)
    if src is None:
        cell = import_art.sheet_source(name)
        if cell is None:
            return entry
        sheet, index = cell

        def build(p=sheet, i=index, s=tuple(size)):
            return import_art.from_sheet(p, i, s)
        return (name, kind, size, rel, "final", f"Owner's art: art_raw/{sheet.name}, cell {index + 1}", build)
    note = f"Owner's art: art_raw/{src.name}"
    if large:
        def build(p=src, s=tuple(size)):
            return import_art.small_from_large(import_art.from_drop(p, PORTRAIT_SIZE, "Leader portrait"), s)
    else:
        def build(p=src, s=tuple(size), k=kind):
            return import_art.from_drop(p, s, k)
    return (name, kind, size, rel, "final", note, build)


def owner_icons():
    """The owner's icon sheets at game size: every icon of every sheet (used or not, so that new content
    can pick from them by sprite name), plus spirit-sized copies of the technology icons that spirits use."""
    ia = import_art
    out = []
    for name in ia.FOCUS:
        out.append((f"BUR_goal_{name}", "Focus icon", ia.FOCUS_SIZE, focus_texture(name), "final",
                    f"Owner's art: art_raw/{ia.SHEETS['focus'].file}",
                    (lambda k=f"focus:{name}": ia.render(k, ia.FOCUS_SIZE))))
    for key in ia.spirit_icon_keys():
        kind, name = key.split(":")
        out.append((f"BUR_icon_{ia.slug(key)}", "National spirit icon", ia.SPIRIT_SIZE, spirit_texture(key),
                    "final", f"Owner's art: art_raw/{ia.SHEETS[kind].file}",
                    (lambda k=key: ia.render(k, ia.SPIRIT_SIZE))))
    for name in ia.TECH:
        out.append((f"BUR_tech_icon_{name}", "Technology icon", ia.TECH_SIZE, tech_texture(name), "final",
                    f"Owner's art: art_raw/{ia.SHEETS['tech'].file}",
                    (lambda k=f"tech:{name}": ia.render(k, ia.TECH_SIZE))))
    return out


def focus_texture(name: str) -> str:
    return f"gfx/interface/goals/BUR/BUR_goal_{name}.dds"


def spirit_texture(key: str) -> str:
    return f"gfx/interface/ideas/BUR/BUR_icon_{import_art.slug(key)}.dds"


def tech_texture(name: str) -> str:
    return f"gfx/interface/technologies/BUR/BUR_tech_icon_{name}.dds"


def ideology_colors() -> dict[str, tuple[int, int, int]]:
    text = (ROOT / "common/ideologies/00_ideologies.txt").read_text(encoding="utf-8-sig")
    out = {}
    for m in re.finditer(r"\bBUR_([a-z]+)\s*=\s*\{(.*?)\bcolor\s*=\s*\{\s*(\d+)\s+(\d+)\s+(\d+)", text, re.S):
        out.setdefault(m.group(1), (int(m.group(3)), int(m.group(4)), int(m.group(5))))
    return out


# --- docs/ASSETS.md sync ------------------------------------------------------------------------------------
_ROW_PATH = re.compile(r"^\|.*?\|.*?\|.*?\|\s*`([^`]+)`\s*\|")


def _ours(row: str) -> bool:
    """A register row written by this tool (its notes name gen_art.py or the owner's sheets)."""
    return "(gen_art.py)" in row or "Owner's art:" in row


def sync_register(rows) -> int:
    """Update, add and remove register rows so they match `rows`; return how many changed."""
    path = ROOT / "docs/ASSETS.md"
    lines = path.read_text(encoding="utf-8").split("\n")
    made = {r[3] for r in rows}
    changed = 0
    kept, by_path, last = [], {}, None
    for line in lines:
        m = _ROW_PATH.match(line)
        if m and m.group(1) not in made and _ours(line):
            changed += 1          # a file this tool no longer makes (main() deletes it)
            continue
        if m:
            by_path[m.group(1)] = len(kept)
            last = len(kept)
        kept.append(line)
    new_lines = []
    for name, kind, (w, h), rel, status, notes, _ in rows:
        row = f"| {name} | {kind} | {w} × {h} | `{rel}` | {status} | 1 | {notes} |"
        if rel in by_path:
            if kept[by_path[rel]] != row:
                kept[by_path[rel]] = row
                changed += 1
        else:
            new_lines.append(row)
    if new_lines:
        kept[last + 1:last + 1] = new_lines
        changed += len(new_lines)
    path.write_text("\n".join(kept), encoding="utf-8")
    return changed


def stale_files(rows) -> list[Path]:
    """Files listed in docs/ASSETS.md as made by this tool that it no longer makes."""
    made = {r[3] for r in rows}
    out = []
    for line in (ROOT / "docs/ASSETS.md").read_text(encoding="utf-8").split("\n"):
        m = _ROW_PATH.match(line)
        if m and m.group(1) not in made and _ours(line) and (ROOT / m.group(1)).is_file():
            out.append(ROOT / m.group(1))
    return out


def contact_sheet(images, out: Path) -> None:
    pad, col_w, row_h = 8, 230, 230
    big = [im for _, im in images if im.width > 300]
    small = [im for _, im in images if im.width <= 300]
    cols = 8
    rows = (len(small) + cols - 1) // cols
    big_h = sum(min(im.height, 420) * min(1, 900 / im.width) + pad for im in big)
    sheet = Image.new("RGB", (cols * col_w + pad, int(rows * row_h + big_h + pad * 2)), (60, 60, 60))
    for i, im in enumerate(small):
        x, y = pad + (i % cols) * col_w, pad + (i // cols) * row_h
        im2 = im.convert("RGBA")
        if im2.width < 64:
            im2 = im2.resize((im2.width * 3, im2.height * 3), Image.NEAREST)
        sheet.paste(im2, (x, y), im2)
    y = rows * row_h + pad
    for im in big:
        f = min(1.0, 900 / im.width)
        im2 = im.convert("RGB").resize((int(im.width * f), max(1, int(im.height * f))))
        if im2.height > 420:
            im2 = im2.crop((0, 0, im2.width, 420))
        sheet.paste(im2, (pad, int(y)))
        y += im2.height + pad
    sheet.save(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--only", help="only names containing this text")
    ap.add_argument("--sheet", help="also write a contact sheet PNG to this path")
    args = ap.parse_args(argv)
    rows = entries()
    if args.only:
        rows = [r for r in rows if args.only in r[0] or args.only in r[3]]
    made = []
    for name, kind, size, rel, status, notes, build in rows:
        img = build()
        if img.size != tuple(size):
            raise SystemExit(f"{name}: built {img.size}, expected {size}")
        save(img, rel)
        made.append((name, img))
    removed = []
    if not args.only:
        for f in stale_files(rows):
            f.unlink()
            removed.append(f.relative_to(ROOT).as_posix())
    # the register always lists everything the tool makes, whatever --only drew this time
    changed = sync_register(entries())
    for rel in removed:
        print(f"removed (no longer made): {rel}")
    print(f"gen_art: {len(made)} image(s) written; {changed} register row(s) added or updated")
    if args.sheet:
        contact_sheet(made, Path(args.sheet))
        print(f"contact sheet: {args.sheet}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
