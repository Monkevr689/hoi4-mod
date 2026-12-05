"""Minimal reader and writer for uncompressed 24-bit BMP files (provinces.bmp).

numpy is used when available (fast); otherwise a pure-Python path is used (slow on a full map,
fine for tests). Nothing here ever writes to the vanilla install: `write_bmp24` is used by tests and
by our own map tools on files inside the mod.
"""

from __future__ import annotations

import struct
from collections import Counter
from dataclasses import dataclass

try:  # optional acceleration
    import numpy as _np
except ImportError:  # pragma: no cover - depends on the machine
    _np = None


@dataclass
class ProvinceStats:
    pixels: int
    min_x: int
    min_y: int
    max_x: int
    max_y: int


class BmpError(Exception):
    pass


def read_header(data: bytes) -> tuple[int, int, int, int]:
    """Return (width, height, row stride, pixel data offset); height > 0 means bottom-up rows."""
    if data[:2] != b"BM":
        raise BmpError("not a BMP file")
    offset = struct.unpack_from("<I", data, 10)[0]
    header_size = struct.unpack_from("<I", data, 14)[0]
    if header_size < 40:
        raise BmpError("unsupported BMP header")
    width, height = struct.unpack_from("<ii", data, 18)
    planes, bpp = struct.unpack_from("<HH", data, 26)
    compression = struct.unpack_from("<I", data, 30)[0]
    if bpp != 24 or compression != 0:
        raise BmpError(f"expected an uncompressed 24-bit BMP, found {bpp}-bit, compression {compression}")
    stride = (width * 3 + 3) & ~3
    return width, height, stride, offset


def colour_stats(path) -> tuple[int, int, dict[tuple, ProvinceStats]]:
    """Read a 24-bit BMP and return (width, height, {(r, g, b): ProvinceStats})."""
    with open(path, "rb") as fh:
        data = fh.read()
    width, height, stride, offset = read_header(data)
    h = abs(height)
    bottom_up = height > 0
    stats: dict[tuple, ProvinceStats] = {}
    if _np is not None:
        raw = _np.frombuffer(data, dtype=_np.uint8, count=stride * h, offset=offset).reshape(h, stride)
        px = raw[:, : width * 3].reshape(h, width, 3)
        if bottom_up:
            px = px[::-1]
        # BMP stores B, G, R
        keys = (px[:, :, 2].astype(_np.uint32) << 16) | (px[:, :, 1].astype(_np.uint32) << 8) | px[:, :, 0]
        flat = keys.ravel()
        uniq, inverse, counts = _np.unique(flat, return_inverse=True, return_counts=True)
        ys, xs = _np.divmod(_np.arange(flat.size), width)
        min_x = _np.full(uniq.size, width, dtype=_np.int64)
        min_y = _np.full(uniq.size, h, dtype=_np.int64)
        max_x = _np.zeros(uniq.size, dtype=_np.int64)
        max_y = _np.zeros(uniq.size, dtype=_np.int64)
        _np.minimum.at(min_x, inverse, xs)
        _np.minimum.at(min_y, inverse, ys)
        _np.maximum.at(max_x, inverse, xs)
        _np.maximum.at(max_y, inverse, ys)
        for k in range(uniq.size):
            v = int(uniq[k])
            stats[((v >> 16) & 255, (v >> 8) & 255, v & 255)] = ProvinceStats(
                int(counts[k]), int(min_x[k]), int(min_y[k]), int(max_x[k]), int(max_y[k]))
        return width, h, stats
    for row in range(h):
        y = h - 1 - row if bottom_up else row
        start = offset + row * stride
        line = data[start:start + width * 3]
        counter = Counter(line[i:i + 3] for i in range(0, width * 3, 3))
        firsts: dict[bytes, int] = {}
        lasts: dict[bytes, int] = {}
        for x in range(width):
            k = line[x * 3:x * 3 + 3]
            if k not in firsts:
                firsts[k] = x
            lasts[k] = x
        for k, n in counter.items():
            rgb = (k[2], k[1], k[0])
            s = stats.get(rgb)
            if s is None:
                stats[rgb] = ProvinceStats(n, firsts[k], y, lasts[k], y)
            else:
                s.pixels += n
                s.min_x = min(s.min_x, firsts[k])
                s.max_x = max(s.max_x, lasts[k])
                s.min_y = min(s.min_y, y)
                s.max_y = max(s.max_y, y)
    return width, h, stats


def write_bmp24(path, width: int, height: int, pixels) -> None:
    """Write a bottom-up 24-bit BMP. `pixels[y][x]` is an (r, g, b) tuple, y = 0 at the top."""
    stride = (width * 3 + 3) & ~3
    body = bytearray()
    for y in range(height - 1, -1, -1):
        row = bytearray()
        for x in range(width):
            r, g, b = pixels[y][x]
            row += bytes((b, g, r))
        row += b"\x00" * (stride - width * 3)
        body += row
    header = struct.pack("<2sIHHI", b"BM", 54 + len(body), 0, 0, 54)
    info = struct.pack("<IiiHHIIiiII", 40, width, height, 1, 24, 0, len(body), 2835, 2835, 0, 0)
    with open(path, "wb") as fh:
        fh.write(header + info + body)
