"""Small image toolkit with no dependencies: marked placeholder drawing, a 5x7 bitmap font, writers
for TGA (32-bit), DDS (uncompressed B8G8R8A8) and PNG, and header readers for size checks.

Placeholders must never be mistaken for final art (docs/ASSETS.md): every one gets a magenta
border, diagonal stripes and, where it fits, the word PLACEHOLDER and the asset name.
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path
from typing import Optional

MAGENTA = (255, 0, 255, 255)
WHITE = (255, 255, 255, 255)
BACK = (38, 42, 48, 255)
STRIPE = (58, 62, 70, 255)

# 5x7 font: each glyph is 7 rows of 5 bits (MSB = left column).
_FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11), "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E), "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F), "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F), "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E), "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11), "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11), "N": (0x11, 0x11, 0x19, 0x15, 0x13, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E), "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D), "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E), "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E), "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A), "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04), "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E), "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F), "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02), "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E), "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E), "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    "_": (0, 0, 0, 0, 0, 0, 0x1F), "-": (0, 0, 0, 0x1F, 0, 0, 0), ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
}
GLYPH_W, GLYPH_H, ADVANCE = 5, 7, 6


class Canvas:
    """RGBA pixels, rows top to bottom."""

    def __init__(self, width: int, height: int, fill=BACK):
        self.width, self.height = width, height
        self.px = [[fill] * width for _ in range(height)]

    def set(self, x: int, y: int, rgba) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            self.px[y][x] = rgba

    def rect(self, x0, y0, x1, y1, rgba) -> None:
        for y in range(max(0, y0), min(self.height, y1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.width, x1)):
                row[x] = rgba

    def text_width(self, text: str, scale: int = 1) -> int:
        return (len(text) * ADVANCE - 1) * scale if text else 0

    def text(self, x: int, y: int, text: str, rgba, scale: int = 1) -> None:
        for n, ch in enumerate(text.upper()):
            glyph = _FONT.get(ch, _FONT["-"])
            gx = x + n * ADVANCE * scale
            for row, bits in enumerate(glyph):
                for col in range(GLYPH_W):
                    if bits & (1 << (GLYPH_W - 1 - col)):
                        self.rect(gx + col * scale, y + row * scale,
                                  gx + (col + 1) * scale, y + (row + 1) * scale, rgba)


def draw_placeholder(width: int, height: int, label: str = "") -> Canvas:
    c = Canvas(width, height)
    # diagonal stripes, so a placeholder never looks like a plain dark panel
    for y in range(height):
        for x in range(width):
            if (x + y) % 8 < 2:
                c.px[y][x] = STRIPE
    border = 1 if min(width, height) < 40 else 2
    c.rect(0, 0, width, border, MAGENTA)
    c.rect(0, height - border, width, height, MAGENTA)
    c.rect(0, 0, border, height, MAGENTA)
    c.rect(width - border, 0, width, height, MAGENTA)
    word = "PLACEHOLDER"
    inner_w = width - 2 * border - 2
    if c.text_width(word) <= inner_w and height >= GLYPH_H + 2 * border + 2:
        scale = max(1, min(inner_w // c.text_width(word), (height // 3) // GLYPH_H, 4))
        tw, th = c.text_width(word, scale), GLYPH_H * scale
        label_fits = bool(label) and height >= th + GLYPH_H + 3 * border + 6
        ty = (height - th) // 2 - (GLYPH_H // 2 + 2 if label_fits else 0)
        c.text((width - tw) // 2, ty, word, MAGENTA, scale)
        if label_fits:
            text = label.upper()
            while text and c.text_width(text) > inner_w:
                text = text[:-1]
            c.text((width - c.text_width(text)) // 2, ty + th + 3, text, WHITE)
    else:
        # too small for text (small flags): a solid magenta corner block marks it
        size = max(2, min(width, height) // 2)
        c.rect(0, 0, size, size, MAGENTA)
    return c


# -- writers ------------------------------------------------------------------------------

def write_tga(path, canvas: Canvas) -> None:
    """Uncompressed 32-bit TGA, bottom-left origin, 8 alpha bits."""
    header = struct.pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, canvas.width, canvas.height, 32, 0x08)
    body = bytearray()
    for row in reversed(canvas.px):
        for r, g, b, a in row:
            body += bytes((b, g, r, a))
    Path(path).write_bytes(header + bytes(body))


def write_dds(path, canvas: Canvas) -> None:
    """Uncompressed DDS, 32 bits per pixel (B8G8R8A8), no mipmaps."""
    w, h = canvas.width, canvas.height
    flags = 0x1 | 0x2 | 0x4 | 0x8 | 0x1000  # CAPS | HEIGHT | WIDTH | PITCH | PIXELFORMAT
    pixel_format = struct.pack("<II4sIIIII", 32, 0x41, b"\0\0\0\0", 32,
                               0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    header = struct.pack("<4sIIIIIII", b"DDS ", 124, flags, h, w, w * 4, 0, 0)
    header += b"\0" * 44 + pixel_format + struct.pack("<IIIII", 0x1000, 0, 0, 0, 0)
    body = bytearray()
    for row in canvas.px:
        for r, g, b, a in row:
            body += bytes((b, g, r, a))
    Path(path).write_bytes(header + bytes(body))


def write_png(path, canvas: Canvas) -> None:
    raw = bytearray()
    for row in canvas.px:
        raw.append(0)
        for r, g, b, a in row:
            raw += bytes((r, g, b, a))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 6, 0, 0, 0)
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                           + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


WRITERS = {".tga": write_tga, ".dds": write_dds, ".png": write_png}


def image_size(path) -> Optional[tuple[int, int]]:
    """(width, height) from the file header of a TGA, DDS or PNG, or None if unreadable."""
    with open(path, "rb") as fh:
        head = fh.read(32)
    suffix = Path(path).suffix.lower()
    try:
        if suffix == ".png" and head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
        if suffix == ".dds" and head[:4] == b"DDS ":
            h, w = struct.unpack("<II", head[12:20])
            return w, h
        if suffix == ".tga" and len(head) >= 18:
            return struct.unpack("<HH", head[12:16])
    except struct.error:
        return None
    return None
