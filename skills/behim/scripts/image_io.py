"""Image loading and colour maths for BeHim scripts. Standard library only.

* ``read_png(path)`` decodes non-interlaced PNG (bit depth 8, colour types
  0 grey, 2 RGB, 3 palette, 4 grey+alpha, 6 RGBA; also 16-bit, downsampled)
  with all five scanline filters. Adam7-interlaced PNGs are rejected with a
  clear message.
* ``read_image(path)`` uses ``read_png`` for .png and the optional Pillow
  package for other formats (JPEG, WebP, GIF...). Without Pillow, non-PNG
  input fails with an actionable message.
* Colour helpers: hex <-> RGB, RGB -> HSL, RGB -> CIELAB (D65), CIE76 delta E.

Security: input size is capped; decompression is bounded; no code execution.
"""

from __future__ import annotations

import colorsys
import math
import re
import struct
import zlib
from pathlib import Path

from behim_lib import InputError

MAX_FILE_BYTES = 40 * 1024 * 1024
MAX_PIXELS = 40_000_000
PNG_SIG = b"\x89PNG\r\n\x1a\n"

RGB = tuple[int, int, int]


# ----------------------------------------------------------------- PNG

def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def read_png(path: str | Path) -> tuple[int, int, list[tuple[int, int, int, int]]]:
    """Return (width, height, pixels) with pixels as RGBA tuples, row-major."""
    p = Path(path)
    if not p.is_file():
        raise InputError(f"{p}: file not found")
    if p.stat().st_size > MAX_FILE_BYTES:
        raise InputError(f"{p}: larger than {MAX_FILE_BYTES // (1024 * 1024)} MB")
    data = p.read_bytes()
    if not data.startswith(PNG_SIG):
        raise InputError(f"{p}: not a PNG file")
    pos = 8
    ihdr = None
    palette: list[RGB] = []
    trns: bytes = b""
    idat = bytearray()
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", chunk)
        elif ctype == b"PLTE":
            palette = [tuple(chunk[i:i + 3]) for i in range(0, len(chunk), 3)]  # type: ignore[misc]
        elif ctype == b"tRNS":
            trns = chunk
        elif ctype == b"IDAT":
            idat += chunk
        elif ctype == b"IEND":
            break
    if ihdr is None:
        raise InputError(f"{p}: missing IHDR chunk")
    width, height, depth, ctype_, _comp, _filt, interlace = ihdr
    if interlace != 0:
        raise InputError(f"{p}: interlaced PNGs are not supported; re-save without interlacing or install Pillow")
    if width * height > MAX_PIXELS:
        raise InputError(f"{p}: {width}x{height} exceeds the {MAX_PIXELS} pixel limit")
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(ctype_)
    if channels is None or depth not in (8, 16) or (ctype_ == 3 and depth != 8):
        raise InputError(f"{p}: unsupported PNG (colour type {ctype_}, bit depth {depth}); install Pillow for this file")
    bpp = channels * (depth // 8)
    stride = width * bpp
    expected = height * (stride + 1)
    d = zlib.decompressobj()
    raw = d.decompress(bytes(idat), expected + 1)
    if len(raw) < expected:
        raise InputError(f"{p}: image data is truncated or corrupt")

    pixels: list[tuple[int, int, int, int]] = []
    prev = bytearray(stride)
    for y in range(height):
        off = y * (stride + 1)
        ftype = raw[off]
        line = bytearray(raw[off + 1:off + 1 + stride])
        if ftype == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                up_left = prev[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + _paeth(left, prev[i], up_left)) & 0xFF
        elif ftype != 0:
            raise InputError(f"{p}: invalid PNG filter type {ftype} on row {y}")
        prev = line
        step = depth // 8  # 16-bit: take the high byte of each sample
        for x in range(width):
            s = [line[x * bpp + c * step] for c in range(channels)]
            if ctype_ == 0:
                a = 255
                if trns and depth == 8 and len(trns) >= 2 and s[0] == trns[1]:
                    a = 0
                pixels.append((s[0], s[0], s[0], a))
            elif ctype_ == 2:
                pixels.append((s[0], s[1], s[2], 255))
            elif ctype_ == 3:
                idx = s[0]
                if idx >= len(palette):
                    raise InputError(f"{p}: palette index out of range")
                r, g, b = palette[idx]
                a = trns[idx] if idx < len(trns) else 255
                pixels.append((r, g, b, a))
            elif ctype_ == 4:
                pixels.append((s[0], s[0], s[0], s[1]))
            else:
                pixels.append((s[0], s[1], s[2], s[3]))
    return width, height, pixels


def read_image(path: str | Path) -> tuple[int, int, list[tuple[int, int, int, int]]]:
    p = Path(path)
    if p.suffix.lower() == ".png":
        return read_png(p)
    try:
        from PIL import Image  # type: ignore
    except ImportError as exc:
        raise InputError(f"{p}: only PNG is supported without Pillow. Convert to PNG, or install the optional extra: python -m pip install Pillow") from exc
    if not p.is_file():
        raise InputError(f"{p}: file not found")
    if p.stat().st_size > MAX_FILE_BYTES:
        raise InputError(f"{p}: larger than {MAX_FILE_BYTES // (1024 * 1024)} MB")
    Image.MAX_IMAGE_PIXELS = MAX_PIXELS
    with Image.open(p) as im:
        im = im.convert("RGBA")
        return im.width, im.height, list(im.getdata())


# ----------------------------------------------------------------- colour maths

HEX_RE = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
# CSS colour syntaxes found in stylesheets, markup and SVG. Named colours ("white") and
# var()/calc() values are not resolved; nested parentheses are skipped on purpose.
CSS_COLOUR_RE = re.compile(
    # not fragment links or SVG references such as href="#feed" or url(#fade)
    r"(?<!href=\")(?<!href=')(?<!url\()"
    r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})\b"
    r"|\b(rgba?|hsla?)\(\s*([^()]*?)\s*\)",
    re.I,
)


def _channel(tok: str, full: float) -> float:
    """'50%' -> half of *full*; '128' -> 128.0."""
    tok = tok.strip().lower()
    if tok.endswith("%"):
        return float(tok[:-1]) / 100.0 * full
    return float(tok)


def _hue(tok: str) -> float:
    tok = tok.strip().lower()
    for unit, factor in (("deg", 1.0), ("turn", 360.0), ("grad", 0.9)):
        if tok.endswith(unit):
            return float(tok[: -len(unit)]) * factor
    if tok.endswith("rad"):
        return math.degrees(float(tok[:-3]))
    return float(tok)


def css_colours(text: str) -> list[tuple[RGB, float]]:
    """Every parsable CSS colour in *text* as ((r, g, b), alpha in 0..1).

    Supports #rgb, #rgba, #rrggbb, #rrggbbaa, rgb()/rgba() and hsl()/hsla(), in comma or
    space syntax with an optional "/ alpha". Unparsable values are skipped, never guessed.
    """
    out: list[tuple[RGB, float]] = []
    for m in CSS_COLOUR_RE.finditer(text):
        try:
            if m.group(1) is None:
                h = m.group(0)[1:]
                if len(h) in (3, 4):
                    h = "".join(c * 2 for c in h)
                rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
                alpha = int(h[6:8], 16) / 255.0 if len(h) == 8 else 1.0
            else:
                parts = m.group(2).replace(",", " ").replace("/", " ").split()
                if len(parts) not in (3, 4):
                    continue
                alpha = _channel(parts[3], 1.0) if len(parts) == 4 else 1.0
                if m.group(1).lower().startswith("rgb"):
                    rgb = tuple(int(round(min(255.0, max(0.0, _channel(c, 255.0))))) for c in parts[:3])
                else:
                    hue = (_hue(parts[0]) % 360.0) / 360.0
                    sat = min(1.0, max(0.0, _channel(parts[1].rstrip("%") + "%", 1.0)))
                    lig = min(1.0, max(0.0, _channel(parts[2].rstrip("%") + "%", 1.0)))
                    r, g, b = colorsys.hls_to_rgb(hue, lig, sat)
                    rgb = (int(round(r * 255)), int(round(g * 255)), int(round(b * 255)))
        except ValueError:
            continue
        out.append((rgb, max(0.0, min(1.0, alpha))))
    return out


def hex_to_rgb(h: str) -> RGB:
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise InputError(f"'#{h}' is not a hex colour")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(rgb: RGB) -> str:
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def rgb_to_hsl(rgb: RGB) -> tuple[float, float, float]:
    """Hue in degrees 0-360, saturation and lightness 0-1."""
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in rgb))
    return h * 360, s, l


def _lin(v: int) -> float:
    c = v / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb_to_lab(rgb: RGB) -> tuple[float, float, float]:
    r, g, b = (_lin(v) for v in rgb)
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = (0.2126729 * r + 0.7151522 * g + 0.0721750 * b) / 1.0
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883

    def f(t: float) -> float:
        return t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116

    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def delta_e(a: RGB, b: RGB) -> float:
    """CIE76 colour difference (about 2.3 is a just-noticeable difference)."""
    la, lb = rgb_to_lab(a), rgb_to_lab(b)
    return math.dist(la, lb)
