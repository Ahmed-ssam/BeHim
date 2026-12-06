"""Decode a PNG into RGB pixels with the standard library only (zlib), for browser screenshots.

Handles what Chrome writes: 8-bit greyscale, grey + alpha, RGB and RGBA, non-interlaced, all five row filters.
Alpha is dropped (screenshots are opaque). Palette, 16-bit and interlaced images raise ValueError.
"""

from __future__ import annotations

import struct
import zlib

SIGNATURE = b"\x89PNG\r\n\x1a\n"
CHANNELS = {0: 1, 2: 3, 4: 2, 6: 4}  # colour type -> samples per pixel


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def decode(data: bytes) -> tuple[int, int, list[tuple[int, int, int]]]:
    """(width, height, [(r, g, b), ...] row by row)."""
    if data[:8] != SIGNATURE:
        raise ValueError("not a PNG")
    pos, idat, head = 8, [], None
    while pos < len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", chunk)
        elif kind == b"IDAT":
            idat.append(chunk)
        elif kind == b"IEND":
            break
    if not head:
        raise ValueError("PNG without a header")
    w, h, depth, ctype, _, _, interlace = head
    if depth != 8 or ctype not in CHANNELS or interlace:
        raise ValueError(f"unsupported PNG (depth {depth}, colour type {ctype}, interlace {interlace})")
    n = CHANNELS[ctype]
    raw = zlib.decompress(b"".join(idat))
    stride = w * n
    prev = bytearray(stride)
    px: list[tuple[int, int, int]] = []
    for y in range(h):
        base = y * (stride + 1)
        f = raw[base]
        row = bytearray(raw[base + 1:base + 1 + stride])
        if f == 1:
            for i in range(n, stride):
                row[i] = (row[i] + row[i - n]) & 255
        elif f == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                row[i] = (row[i] + ((row[i - n] if i >= n else 0) + prev[i]) // 2) & 255
        elif f == 4:
            for i in range(stride):
                row[i] = (row[i] + _paeth(row[i - n] if i >= n else 0, prev[i], prev[i - n] if i >= n else 0)) & 255
        elif f != 0:
            raise ValueError(f"bad PNG row filter {f}")
        if n >= 3:
            px.extend((row[i], row[i + 1], row[i + 2]) for i in range(0, stride, n))
        else:
            px.extend((row[i], row[i], row[i]) for i in range(0, stride, n))
        prev = row
    return w, h, px
