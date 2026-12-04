#!/usr/bin/env python3
"""Controlled Style Blending: merge 2-5 Style DNAs into one coherent DNA + decision log.

Usage:
    python blend_styles.py REQUEST.json [--out blended.json] [--project-dir DIR]

REQUEST (schemas/blend-request.schema.json):
    {"id": "geometric-nouveau", "name": "Geometric Nouveau",
     "sources": [{"id": "bauhaus", "weight": 60},
                 {"id": "art-nouveau", "weight": 25},
                 {"path": "my-dna.json", "weight": 15}],
     "constraints": {"color.temperature": "warm"}}

Sources resolve by `path` (relative to the request file) or by `id`
(library index first, then custom profile roots).

Rules (semantics in schemas/vocabulary.json):
  ordinal traits   weighted mean over the 5-step scale, rounded half-up
  set traits       weighted union; keep items backed by >= 25% of present weight
  range traits     weighted mean of min and max
  nominal traits   weighted vote; if the loser conflicts with the winner it is
                   logged as conflict_resolved with the rejected value
  booleans         'applicable' is true if any source marks it true
  palette          swatches drawn in proportion to weight; only the top source
                   keeps 'dominant'/'background' roles
  principles       tiered by source weight: >=0.5 dominant, >=0.2 secondary,
                   else supporting
  constraints      override everything and are logged
  originality      the most restrictive source mode wins
  confidence       the lowest source confidence (a blend is never more certain
                   than its weakest input)

Coherence review (a decision gets a "review" note; the CLI lists them):
  muddy middle     ordinal sources >= 3 steps apart, so the mean lands on a
                   value that may read as neither style
  minority extreme an extreme ordinal value (very_low/very_high) adopted from a
                   single source carrying < 50% of the weight
  minority only    any trait defined only by a source with < 25% of the weight
  near tie         a conflict resolved by a weight margin under 0.10

The result is validated against the Style DNA schema; exit 1 if invalid.
Weights express influence priority, not literal pixel ratios.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import sys
from pathlib import Path
from typing import Any

from behim_lib import (
    CONFIDENCE_ORDER, INDEX_PATH, LIBRARY_DIR, InputError, custom_roots, dump_json,
    load_json, load_schema, validate, validate_dna, write_text,
)

ORIGINALITY_STRICTNESS = ["transformative", "homage_with_distance", "principle_only"]
SET_KEEP_THRESHOLD = 0.25
MAX_PRINCIPLES = 20
MUDDY_SPREAD = 3          # ordinal steps between the lowest and highest source value
MINORITY_EXTREME = 0.5    # single-source extreme ordinal values below this weight are flagged
MINORITY_ONLY = 0.25      # any single-source trait below this weight is flagged
NEAR_TIE = 0.10           # conflict margins below this are flagged


# ------------------------------------------------------------------ loading

def _extract_dna(obj: Any, where: str) -> dict:
    if isinstance(obj, dict) and "dna" in obj and "kind" in obj:
        obj = obj["dna"]
    if not isinstance(obj, dict):
        raise InputError(f"{where}: not a Style DNA object")
    errors, _ = validate_dna(obj)
    if errors:
        raise InputError(f"{where}: source DNA is invalid:\n  " + "\n  ".join(errors[:10]))
    return obj


def resolve_source(src: dict, base: Path, project_dir: Path | None) -> dict:
    if "path" in src:
        p = (base / src["path"]).resolve()
        return _extract_dna(load_json(p), str(p))
    sid = src["id"]
    if INDEX_PATH.is_file():
        for e in load_json(INDEX_PATH).get("profiles", []):
            if e["id"] == sid:
                p = LIBRARY_DIR / e["path"]
                return _extract_dna(load_json(p), str(p))
    for _label, root in custom_roots(project_dir):
        p = root / sid / "profile.json"
        if p.is_file():
            return _extract_dna(load_json(p), str(p))
    raise InputError(f"source '{sid}' not found in the library index or custom profile roots")


# ------------------------------------------------------------------ helpers

def _round_half_up(x: float) -> int:
    return int(math.floor(x + 0.5))


def _min_conf(levels: list[str]) -> str:
    known = [lv for lv in levels if lv in CONFIDENCE_ORDER]
    return min(known, key=CONFIDENCE_ORDER.index) if known else "unknown"


def _conflicts(vocab: dict, trait: str, a: Any, b: Any) -> bool:
    for pair in vocab.get("conflicts", {}).get(trait, []):
        if {a, b} == set(pair):
            return True
    return False


def _blend_evidence(confs: list[str], note: str) -> dict:
    return {"kind": "inference", "method": "expert_inference", "confidence": _min_conf(confs), "note": note}


def _set_path(dna: dict, trait: str, value: dict) -> None:
    cat, name = trait.split(".", 1)
    dna["visual_language"].setdefault(cat, {})[name] = value


def _get_constraint_target(trait: str) -> tuple[str, str]:
    if trait.count(".") != 1:
        raise InputError(f"constraint key '{trait}' must look like 'category.trait'")
    return tuple(trait.split("."))  # type: ignore[return-value]


# ------------------------------------------------------------------ blending

def blend(sources: list[tuple[str, float, dict]], request: dict, vocab: dict) -> dict:
    total = sum(w for _, w, _ in sources)
    sources = [(sid, w / total, dna) for sid, w, dna in sources]
    sources.sort(key=lambda s: -s[1])  # stable: ties keep request order
    weight_of = {sid: w for sid, w, _ in sources}
    ordinal = set(vocab["ordinal"])
    set_traits = set(vocab["set"])
    range_traits = set(vocab["range"])
    scale = vocab["ordinal_scale"]

    out: dict[str, Any] = {
        "schema_version": "1.0.0",
        "id": request["id"],
        "name": request["name"],
        "version": "1.0.0",
        "source": {"type": "blend"},
        "visual_language": {},
        "principles": [],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "unknown"},
    }
    decisions: list[dict] = []

    # references are namespaced per source so ids from different sources cannot collide
    refs: list[dict] = []
    ref_maps: dict[str, dict[str, str]] = {}
    for sid, _, dna in sources:
        ref_maps[sid] = {}
        for r in dna.get("references", []):
            new_id = f"ref-{sid}-{r['id'][4:]}"[:64]
            ref_maps[sid][r["id"]] = new_id
            refs.append({**r, "id": new_id})

    def remap(ev: Any, sid: str) -> Any:
        ev = copy.deepcopy(ev)
        if isinstance(ev, dict) and ev.get("source") in ref_maps[sid]:
            ev["source"] = ref_maps[sid][ev["source"]]
        return ev

    # gather trait paths in a stable order
    paths: list[str] = []
    for _, _, dna in sources:
        for cat, traits in dna.get("visual_language", {}).items():
            for name in traits:
                p = f"{cat}.{name}"
                if p not in paths:
                    paths.append(p)

    for path in paths:
        cat, name = path.split(".", 1)
        present = [(sid, w, dna["visual_language"][cat][name]) for sid, w, dna in sources
                   if name in dna.get("visual_language", {}).get(cat, {})]
        pw = sum(w for _, w, _ in present)

        if name == "applicable":
            _set_bool = any(v is True for _, _, v in present)
            out["visual_language"].setdefault(cat, {})["applicable"] = _set_bool
            continue

        confs = [(t.get("evidence") or {}).get("confidence", "unknown") for _, _, t in present]

        if name == "palette":
            swatches: list[dict] = []
            seen: set[str] = set()
            for rank, (sid, w, t) in enumerate(present):
                take = max(1, _round_half_up(w / pw * 8))
                for sw in t.get("swatches", [])[:take]:
                    key = sw["hex"].lower()
                    if key in seen:
                        continue
                    seen.add(key)
                    sw = {k: v for k, v in sw.items() if k != "share"}  # shares are not meaningful after blending
                    if rank > 0 and sw["role"] in ("dominant", "background"):
                        sw["role"] = "secondary"
                    swatches.append(sw)
            _set_path(out, path, {"swatches": swatches[:12], "evidence": _blend_evidence(confs, "palette drawn from sources in proportion to weight")})
            decisions.append({"trait": path, "action": "union" if len(present) > 1 else "single_source",
                              "result": [s["hex"] for s in swatches[:12]],
                              "explanation": "swatches taken from each source in proportion to weight; only the leading source keeps dominant/background roles"})
            continue

        values = [t["value"] for _, _, t in present]

        review: str | None = None
        if len(present) == 1:
            sid, w_only = present[0][0], present[0][1]
            result = copy.deepcopy(values[0])
            action, expl, rejected = "single_source", f"only '{sid}' defines this trait", None
            if path in ordinal and result in (scale[0], scale[-1]) and w_only < MINORITY_EXTREME:
                review = (f"minority extreme: '{result}' comes only from '{sid}' ({w_only:.0%} of the weight) "
                          f"and is adopted at full strength; soften it, confine it to one zone, or confirm it")
            elif w_only < MINORITY_ONLY:
                review = (f"minority only: defined only by '{sid}' ({w_only:.0%} of the weight); "
                          f"keep it only if it serves the direction")
        elif path in ordinal:
            idx = sum(w * scale.index(v) for (_, w, _), v in zip(present, values)) / pw
            result = scale[min(len(scale) - 1, _round_half_up(idx))]
            same = len(set(values)) == 1
            action = "shared" if same else "weighted_mean"
            expl = "all sources agree" if same else f"weighted position {idx:.2f} on {scale[0]}..{scale[-1]}"
            rejected = None
            positions = [scale.index(v) for v in values]
            if max(positions) - min(positions) >= MUDDY_SPREAD:
                review = (f"muddy middle: sources range from '{scale[min(positions)]}' to '{scale[max(positions)]}', "
                          f"so '{result}' may read as neither style; pick a side or split by zone "
                          f"(e.g. display vs body, hero vs content)")
        elif path in set_traits:
            scores: dict[str, float] = {}
            order: list[str] = []
            for (_, w, _), v in zip(present, values):
                for item in v:
                    if item not in scores:
                        order.append(item)
                    scores[item] = scores.get(item, 0.0) + w
            kept = [i for i in sorted(order, key=lambda i: (-scores[i], order.index(i))) if scores[i] / pw >= SET_KEEP_THRESHOLD]
            if not kept:
                kept = [max(order, key=lambda i: scores[i])]
            result = kept
            rejected = [i for i in order if i not in kept] or None
            same = all(set(v) == set(values[0]) for v in values)
            action = "shared" if same else "union"
            expl = "all sources agree" if same else f"kept items backed by >= {int(SET_KEEP_THRESHOLD * 100)}% of weight"
        elif path in range_traits:
            lo = sum(w * v["min"] for (_, w, _), v in zip(present, values)) / pw
            hi = sum(w * v["max"] for (_, w, _), v in zip(present, values)) / pw
            result = {"min": _round_half_up(lo), "max": _round_half_up(hi)}
            action, expl, rejected = "weighted_mean", "weighted mean of each source's range", None
        else:  # nominal
            tally: dict[Any, float] = {}
            first_seen: list[Any] = []
            for (_, w, _), v in zip(present, values):
                key = json.dumps(v, sort_keys=True)
                if key not in tally:
                    first_seen.append(key)
                tally[key] = tally.get(key, 0.0) + w
            win_key = max(first_seen, key=lambda k: (tally[k], -first_seen.index(k)))
            result = json.loads(win_key)
            losers = [json.loads(k) for k in first_seen if k != win_key]
            hard = [lv for lv in losers if isinstance(lv, str) and isinstance(result, str) and _conflicts(vocab, path, result, lv)]
            if not losers:
                action, expl, rejected = "shared", "all sources agree", None
            elif hard:
                action, rejected = "conflict_resolved", hard
                expl = f"'{result}' (weight {tally[win_key]:.2f}) conflicts with {hard}; higher-priority value kept"
                runner_up = max(tally[k] for k in first_seen if k != win_key)
                if tally[win_key] - runner_up < NEAR_TIE:
                    review = (f"near tie: '{result}' won by {tally[win_key] - runner_up:.2f} of the weight over a "
                              f"conflicting value; confirm the choice with the user")
            else:
                action, rejected = "weighted_vote", losers
                expl = f"'{result}' carries the most weight ({tally[win_key]:.2f}); alternatives are compatible secondary readings"

        trait_obj: dict[str, Any] = {"value": result}
        if action != "single_source":
            trait_obj["evidence"] = _blend_evidence(confs, f"blended: {action}")
        else:
            ev = present[0][2].get("evidence")
            if ev:
                trait_obj["evidence"] = remap(ev, present[0][0])
        _set_path(out, path, trait_obj)
        dec = {"trait": path, "action": action, "result": result, "explanation": expl}
        if rejected:
            dec["rejected"] = rejected
        if review:
            dec["review"] = review
        decisions.append(dec)

    # constraints override
    for trait, value in (request.get("constraints") or {}).items():
        cat, name = _get_constraint_target(trait)
        before = out["visual_language"].get(cat, {}).get(name, {}).get("value")
        _set_path(out, trait, {"value": value, "evidence": {"kind": "documented", "method": "user_stated", "confidence": "high", "note": "hard constraint from the request"}})
        for d in decisions:
            if d["trait"] == trait:
                d.pop("review", None)  # the user has decided this trait
        decisions.append({"trait": trait, "action": "constraint_override", "result": value, "rejected": before,
                          "explanation": "user requirement overrides style traits"})

    # principles
    tiered: list[tuple[int, float, dict]] = []
    seen_statements: set[str] = set()
    for sid, w, dna in sources:
        tier = "dominant" if w >= 0.5 else "secondary" if w >= 0.2 else "supporting"
        for pr in dna.get("principles", []):
            key = pr["statement"].strip().lower()
            if key in seen_statements:
                continue
            seen_statements.add(key)
            p = {k: copy.deepcopy(v) for k, v in pr.items() if k not in ("tier", "from", "evidence")}
            if "evidence" in pr:
                p["evidence"] = remap(pr["evidence"], sid)
            p["tier"], p["from"] = tier, sid
            tiered.append((["dominant", "secondary", "supporting"].index(tier), -w, p))
    tiered.sort(key=lambda t: (t[0], t[1]))
    out["principles"] = [p for _, _, p in tiered[:MAX_PRINCIPLES]]
    if len(tiered) > MAX_PRINCIPLES:
        decisions.append({"trait": "principles", "action": "union", "result": MAX_PRINCIPLES,
                          "explanation": f"{len(tiered) - MAX_PRINCIPLES} lowest-tier principle(s) dropped to stay within {MAX_PRINCIPLES}"})

    # avoid, originality, confidence, references
    avoid: list[str] = []
    for _, _, dna in sources:
        for a in dna.get("avoid", []):
            if a not in avoid:
                avoid.append(a)
    for a in request.get("avoid", []):
        if a not in avoid:
            avoid.append(a)
    if avoid:
        out["avoid"] = avoid

    modes = [dna.get("originality", {}).get("mode", "transformative") for _, _, dna in sources]
    out["originality"]["mode"] = max(modes, key=ORIGINALITY_STRICTNESS.index)
    constraints: list[str] = []
    for _, _, dna in sources:
        for c in dna.get("originality", {}).get("constraints", []):
            if c not in constraints:
                constraints.append(c)
    if constraints:
        out["originality"]["constraints"] = constraints

    out["confidence"] = {
        "overall": _min_conf([dna.get("confidence", {}).get("overall", "unknown") for _, _, dna in sources]),
        "rationale": "lowest overall confidence among the blended sources",
    }

    if refs:
        out["references"] = refs
        out["source"]["reference_ids"] = [r["id"] for r in refs]

    out["blend"] = {
        "sources": [{"id": sid, "weight": round(w, 3)} for sid, w, _ in sources],
        "decisions": decisions,
    }
    out["summary"] = "Blend of " + ", ".join(f"{sid} ({w:.0%})" for sid, w, _ in sources) + "."
    return out


# ------------------------------------------------------------------ CLI

def run(request_path: Path, project_dir: Path | None) -> tuple[dict | None, list[str]]:
    request = load_json(request_path)
    errs = validate(request, load_schema("blend-request.schema.json"))
    if errs:
        return None, ["request: " + e for e in errs]
    vocab = load_schema("vocabulary.json")
    base = request_path.resolve().parent
    sources = []
    for s in request["sources"]:
        dna = resolve_source(s, base, project_dir)
        sources.append((s.get("id") or dna["id"], float(s["weight"]), dna))
    ids = [sid for sid, _, _ in sources]
    if len(set(ids)) != len(ids):
        return None, [f"request: the same source appears twice ({ids})"]
    result = blend(sources, request, vocab)
    errors, _ = validate_dna(result)
    return result, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Blend 2-5 BeHim Style DNAs with weights.")
    parser.add_argument("request", type=Path, help="blend request JSON")
    parser.add_argument("--out", type=Path, help="write blended DNA here (default: stdout)")
    parser.add_argument("--project-dir", type=Path, help="project root for custom profile lookup")
    args = parser.parse_args(argv)
    try:
        result, errors = run(args.request, args.project_dir)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        return 1
    text = dump_json(result)
    reviews = [d for d in result["blend"]["decisions"] if d.get("review")]
    if args.out:
        write_text(args.out, text)
        print(f"wrote {args.out} ({len(result['blend']['decisions'])} decisions, {len(reviews)} to review)")
    else:
        sys.stdout.write(text)
    for d in reviews:
        print(f"review: {d['trait']}: {d['review']}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
