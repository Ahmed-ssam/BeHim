#!/usr/bin/env python3
"""Extract a measured palette from an image and suggest Style DNA colour traits.

Usage:
    python analyze_palette.py IMAGE [IMAGE ...] [--colors 8] [--json] [--dna-block]

PNG works with the standard library. JPEG/WebP/GIF need the optional Pillow
package (python -m pip install Pillow).

Method (deterministic):
  1. Decode, ignore pixels with alpha < 128, subsample to <= 40,000 pixels
     with a fixed stride (no randomness).
  2. Median-cut quantization into N boxes; each swatch is the box's most
     frequent exact colour if it covers >= 20% of the box (keeps crisp flat
     colours exact despite anti-aliasing), else the box mean (photos);
     share = fraction of counted pixels.
  3. Swatches closer than delta E 8 (CIE76) are merged.
  4. Suggested traits from pixel statistics:
       temperature  share-weighted hue balance of chromatic pixels
       saturation   share-weighted HSL saturation -> 5-step scale
       contrast     lightness spread (L* 5th..95th percentile) -> scale
       value_key    median L*: <35 low_key, >65 high_key, wide spread full_range
  Multiple images are pooled into one palette.

--dna-block prints a `color` object ready to paste into a Style DNA, with
evidence.method "palette_extraction" (the only method allowed to carry share).

Exit codes: 0 ok, 2 input error.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys

from behim_lib import InputError
from image_io import delta_e, read_image, rgb_to_hex, rgb_to_hsl, rgb_to_lab

MAX_SAMPLES = 40_000
SCALE = ["very_low", "low", "moderate", "high", "very_high"]


def sample_pixels(paths: list[str]) -> list[tuple[int, int, int]]:
    pooled: list[tuple[int, int, int]] = []
    per_image = max(1, MAX_SAMPLES // max(1, len(paths)))
    for p in paths:
        _w, _h, px = read_image(p)
        opaque = [(r, g, b) for r, g, b, a in px if a >= 128]
        if not opaque:
            raise InputError(f"{p}: image has no opaque pixels")
        stride = max(1, len(opaque) // per_image)
        pooled.extend(opaque[::stride])
    return pooled


def median_cut(pixels: list[tuple[int, int, int]], n: int) -> list[list[tuple[int, int, int]]]:
    boxes = [pixels]
    while len(boxes) < n:
        # split the box with the largest channel range (ties: larger box, then order)
        best_i, best_range, best_ch = -1, -1, 0
        for i, box in enumerate(boxes):
            if len(box) < 2:
                continue
            for ch in range(3):
                vals = [p[ch] for p in box]
                rng = max(vals) - min(vals)
                if rng > best_range or (rng == best_range and best_i >= 0 and len(box) > len(boxes[best_i])):
                    best_i, best_range, best_ch = i, rng, ch
        if best_i < 0 or best_range == 0:
            break
        box = sorted(boxes.pop(best_i), key=lambda p: (p[best_ch], p))
        mid = len(box) // 2
        boxes[best_i:best_i] = [box[:mid], box[mid:]]
    return boxes


MODE_SHARE = 0.2


def box_colour(box: list[tuple[int, int, int]]) -> tuple[int, int, int]:
    """Representative colour of a box: its most frequent exact colour when that
    covers >= 20% of the box (crisp flat colour survives anti-aliased edges),
    otherwise the mean (photographic gradients)."""
    from collections import Counter
    (mode, count), = Counter(box).most_common(1)
    if count >= MODE_SHARE * len(box):
        return mode
    return tuple(round(sum(p[c] for p in box) / len(box)) for c in range(3))  # type: ignore[return-value]


def extract(paths: list[str], n: int = 8) -> dict:
    pixels = sample_pixels(paths)
    total = len(pixels)
    swatches = [{"rgb": box_colour(b), "count": len(b)} for b in median_cut(pixels, n) if b]
    # merge near-duplicates into the larger swatch, keeping its exact colour
    # (averaging would drift crisp brand colours toward their anti-aliased edges)
    swatches.sort(key=lambda s: (-s["count"], s["rgb"]))
    merged: list[dict] = []
    for s in swatches:
        for m in merged:
            if delta_e(s["rgb"], m["rgb"]) < 8:
                m["count"] += s["count"]
                break
        else:
            merged.append(dict(s))
    merged.sort(key=lambda s: (-s["count"], s["rgb"]))

    # statistics for trait suggestions
    hsl = [rgb_to_hsl(p) for p in pixels]
    lstar = sorted(rgb_to_lab(p)[0] for p in pixels)
    chromatic = [(h, s) for h, s, l in hsl if s > 0.15 and 0.12 < l < 0.92]
    warm = sum(1 for h, _ in chromatic if h < 70 or h >= 330)
    cool = sum(1 for h, _ in chromatic if 150 <= h < 290)
    if len(chromatic) < 0.05 * total:
        temperature = "neutral"
    elif warm > 1.5 * cool:
        temperature = "warm"
    elif cool > 1.5 * warm:
        temperature = "cool"
    else:
        temperature = "mixed"
    mean_sat = statistics.fmean(s for _, s, _ in hsl)
    sat_level = SCALE[min(4, int(mean_sat / 0.2))]
    p5, p95 = lstar[int(0.05 * (total - 1))], lstar[int(0.95 * (total - 1))]
    spread = p95 - p5
    contrast = SCALE[0 if spread < 20 else 1 if spread < 40 else 2 if spread < 60 else 3 if spread < 80 else 4]
    median_l = lstar[total // 2]
    value_key = "full_range" if spread >= 80 else "low_key" if median_l < 35 else "high_key" if median_l > 65 else "mid_key"

    out_swatches = []
    for i, s in enumerate(merged):
        out_swatches.append({
            "hex": rgb_to_hex(s["rgb"]),
            "share": round(s["count"] / total, 3),
            "lightness": round(rgb_to_lab(s["rgb"])[0], 1),
            "role_hint": "dominant" if i == 0 else "secondary" if i == 1 else "accent" if s["count"] / total < 0.1 else "neutral",
        })
    return {
        "images": paths,
        "sampled_pixels": total,
        "swatches": out_swatches,
        "suggested": {"temperature": temperature, "saturation": sat_level, "contrast": contrast, "value_key": value_key},
        "stats": {"mean_saturation": round(mean_sat, 3), "lstar_p5": round(p5, 1), "lstar_p95": round(p95, 1), "lstar_median": round(median_l, 1)},
    }


def dna_block(result: dict, source: str | None = None) -> dict:
    ev = {"kind": "observation", "method": "palette_extraction", "confidence": "high",
          "note": f"median-cut over {result['sampled_pixels']} sampled pixels"}
    if source:
        ev["source"] = source
    trait_ev = {**ev, "confidence": "medium", "note": "derived from pixel statistics; confirm visually"}
    roles = []
    for i, s in enumerate(result["swatches"][:16]):
        role = s["role_hint"]
        roles.append({"hex": s["hex"], "role": role, "share": s["share"]})
    sug = result["suggested"]
    return {
        "temperature": {"value": sug["temperature"], "evidence": trait_ev},
        "saturation": {"value": sug["saturation"], "evidence": trait_ev},
        "contrast": {"value": sug["contrast"], "evidence": trait_ev},
        "value_key": {"value": sug["value_key"], "evidence": trait_ev},
        "palette": {"swatches": roles, "evidence": ev},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Extract a measured palette from images.")
    parser.add_argument("images", nargs="+")
    parser.add_argument("--colors", type=int, default=8, help="target number of swatches (2-16); raise it if a small accent is missing")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--dna-block", action="store_true", help="print a Style DNA color object")
    parser.add_argument("--source", help="reference id to cite in evidence, e.g. ref-01")
    args = parser.parse_args(argv)
    if not 2 <= args.colors <= 16:
        parser.error("--colors must be between 2 and 16")
    try:
        result = extract(args.images, args.colors)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.dna_block:
        print(json.dumps(dna_block(result, args.source), indent=2))
    elif args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"{result['sampled_pixels']} pixels sampled from {len(result['images'])} image(s)")
        for s in result["swatches"]:
            bar = "#" * max(1, round(s["share"] * 40))
            print(f"  {s['hex']}  {s['share']:6.1%}  L*{s['lightness']:5.1f}  {s['role_hint']:<9} {bar}")
        sug = result["suggested"]
        print(f"suggested: temperature={sug['temperature']} saturation={sug['saturation']} contrast={sug['contrast']} value_key={sug['value_key']}")
        print("(suggestions are statistics, not judgement; confirm them visually)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
