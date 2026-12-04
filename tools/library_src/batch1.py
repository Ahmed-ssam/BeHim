"""Source of truth for library batch 1 (Style DNA JSON).

Run:  python tools/library_src/batch1.py
Writes skills/behim/library/<category>/<id>.json. The research prose lives in the
hand-written sibling <id>.md files. Every trait records how it is known:
  D(...) documented in a consulted source   (kind=documented)
  O(...) observation                         (kind=observation)
  I(...) BeHim interpretation / inference    (kind=inference, method=expert_inference)
Sources were consulted on ACCESSED; see each profile's .md "References".
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / "skills" / "behim" / "library"
ACCESSED = "2026-12-03"
REVIEWED = "2026-12-03"
REVIEWED_BY_PROFILE = {"baroque": "2026-12-04"}


def D(value, src, conf="high", note=None):
    ev = {"kind": "documented", "method": "documented_source", "confidence": conf, "source": src}
    if note:
        ev["note"] = note
    return {"value": value, "evidence": ev}


def I(value, conf="medium", src=None, note=None):
    ev = {"kind": "inference", "method": "expert_inference", "confidence": conf}
    if src:
        ev["source"] = src
    if note:
        ev["note"] = note
    return {"value": value, "evidence": ev}


def P(statement, category, kind="documented", src=None, conf="high"):
    ev = {"kind": kind, "method": "documented_source" if kind == "documented" else "expert_inference", "confidence": conf}
    if src:
        ev["source"] = src
    return {"statement": statement, "category": category, "evidence": ev}


def ref(rid, title, url, publisher_note=None, license_=None):
    r = {"id": rid, "type": "web_page", "title": title, "url": url, "accessed": ACCESSED,
         "permission": "analysis_only", "provenance": "curated"}
    if license_:
        r["license"] = license_
    if publisher_note:
        r["notes"] = publisher_note
    return r


WIKI_LICENSE = "CC BY-SA 4.0 (text); paraphrased, not reproduced"
TATE = "Tate glossary entry"


def profile(cat, pid, name, kind, summary, tags, mediums, relations, dna, era=None, aliases=None,
            status="reviewed", review_note=None):
    prof = {
        "schema_version": "1.0.0",
        "id": pid,
        "name": name,
        "aliases": aliases or [],
        "kind": kind,
        "version": "1.0.0",
    }
    if era:
        prof["era"] = era
    prof.update({
        "summary": summary,
        "tags": tags,
        "mediums": dict(zip(["web", "brand", "graphic", "print", "illustration"], mediums)),
        "relations": relations,
        "review": {"status": status, "reviewed_on": REVIEWED_BY_PROFILE.get(pid, REVIEWED), **({"notes": review_note} if review_note else {})},
        "dna": {"schema_version": "1.0.0", "id": pid, "name": name, "version": "1.0.0",
                "summary": summary, "source": {"type": "curated", "reference_ids": [r["id"] for r in dna["references"]]},
                **dna},
    })
    return cat, prof


PROFILES = []

# --------------------------------------------------------------- Bauhaus
PROFILES.append(profile(
    "movements", "bauhaus", "Bauhaus", "movement",
    "German art school (1919-1933) that unified art, craft and industrial production; reduced form to simple geometry without ornament.",
    ["geometric", "functional", "modernist", "no-ornament", "industrial-design", "german"],
    ["strong", "strong", "strong", "good", "limited"],
    {"influenced_by": ["de-stijl"], "influenced": ["swiss-international-style"], "contrasts_with": ["art-nouveau"], "related": ["constructivism"]},
    era={"start": 1919, "end": 1933, "approximate": False, "label": "Weimar 1919-25, Dessau 1925-32, Berlin 1932-33"},
    dna={
        "visual_language": {
            "composition": {
                "density": I("low", "medium", "ref-wikipedia", "follows from the documented absence of ornamentation"),
            },
            "geometry": {
                "dominant_form": D("geometric", "ref-wikipedia"),
                "primitives": D(["rectangle", "circle", "line"], "ref-wikipedia", "medium", "source names rectangles and spheres; 'line' is BeHim's addition for bands of windows/rails"),
                "complexity": I("low", "high", "ref-wikipedia"),
                "curvature": I("moderate", "low", "ref-wikipedia", "rounded corners and curved chrome pipes are documented alongside rectilinear forms"),
            },
            "texture": {
                "surface": I("flat_clean", "medium"),
                "craft": I("mixed", "medium", "ref-wikipedia", "documented aim: unite craft and mass production"),
            },
        },
        "principles": [
            P("Form is reduced to simple geometric volumes with no applied ornament", "geometry", src="ref-wikipedia"),
            P("Art, craft and industrial production are designed as one system", "concept", src="ref-wikipedia"),
            P("Design returns art to everyday life; use shapes the object", "concept", src="ref-tate"),
            P("Architecture, design and applied arts are given equal weight to fine art", "concept", src="ref-tate"),
        ],
        "avoid": ["applied ornament with no function", "historicist pastiche", "decoration that hides how a thing is made"],
        "originality": {"mode": "transformative", "constraints": ["do not reproduce the Bauhaus emblem or specific Bauhaus posters/typefaces"]},
        "confidence": {"overall": "medium", "rationale": "Form and philosophy are well documented; colour and typography were not covered by the consulted sources and are omitted."},
        "references": [
            ref("ref-tate", "Bauhaus | Tate", "https://www.tate.org.uk/art/art-terms/b/bauhaus", TATE),
            ref("ref-wikipedia", "Bauhaus - Wikipedia", "https://en.wikipedia.org/wiki/Bauhaus", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Art Nouveau
PROFILES.append(profile(
    "movements", "art-nouveau", "Art Nouveau", "movement",
    "International style in architecture and design (c.1890-1914) built on sinuous, plant-derived lines and asymmetrical whiplash curves.",
    ["organic", "ornament", "whiplash-curve", "nature", "decorative-arts", "flowing-line"],
    ["limited", "good", "strong", "strong", "strong"],
    {"influenced": ["art-deco"], "contrasts_with": ["bauhaus", "de-stijl"]},
    era={"start": 1890, "end": 1914, "approximate": True, "label": "1890s to the First World War (sources differ: c.1883-1914)"},
    dna={
        "visual_language": {
            "composition": {
                "balance": D("asymmetrical", "ref-wikipedia", "medium", "asymmetry and whiplash lines used for dynamism"),
                "rhythm": I("flowing", "high", "ref-tate"),
            },
            "geometry": {
                "dominant_form": D("organic", "ref-tate"),
                "primitives": D(["whiplash_curve", "arc", "spiral"], "ref-wikipedia", "medium", "whiplash lines documented; arc/spiral are BeHim's reading of plant curves"),
                "curvature": I("very_high", "high", "ref-tate"),
                "angularity": I("low", "medium"),
                "complexity": I("high", "medium"),
            },
            "texture": {
                "craft": I("handcrafted", "medium", "ref-wikipedia", "applied arts emphasised: glass, ceramics, metalwork, textiles"),
                "intensity": I("moderate", "low"),
            },
        },
        "principles": [
            P("Line and ornament are derived from plants and natural forms", "geometry", src="ref-tate"),
            P("Asymmetrical whiplash curves give a surface movement and energy", "composition", src="ref-wikipedia"),
            P("Fine and applied arts are treated as one practice", "concept", src="ref-wikipedia"),
            P("Ornament grows out of the structure instead of being pasted on", "concept", kind="inference", conf="medium"),
        ],
        "avoid": ["rigid orthogonal grids as the dominant structure", "historicist revival ornament", "tracing or recombining specific Mucha or Beardsley works"],
        "originality": {"mode": "transformative", "constraints": ["new plant motifs drawn from the project's own subject, never copied from historical posters"]},
        "confidence": {"overall": "medium", "rationale": "Line, form and aims documented by Tate and Wikipedia; colour not covered by verbatim sources."},
        "references": [
            ref("ref-tate", "Art nouveau | Tate", "https://www.tate.org.uk/art/art-terms/a/art-nouveau", TATE),
            ref("ref-wikipedia", "Art Nouveau - Wikipedia", "https://en.wikipedia.org/wiki/Art_Nouveau", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- De Stijl
PROFILES.append(profile(
    "movements", "de-stijl", "De Stijl", "movement",
    "Dutch movement (1917-1931) restricting form to horizontals, verticals and rectangles in primary colours plus black, white and grey.",
    ["geometric", "primary-colors", "abstraction", "neoplasticism", "asymmetry", "dutch"],
    ["strong", "strong", "strong", "good", "limited"],
    {"influenced": ["bauhaus", "swiss-international-style"], "contrasts_with": ["art-nouveau"], "related": ["constructivism"]},
    era={"start": 1917, "end": 1931, "approximate": False, "label": "journal 1917-1931"},
    aliases=["Neoplasticism", "Nieuwe Beelding"],
    dna={
        "visual_language": {
            "color": {
                "harmony": D(["triadic", "achromatic"], "ref-wikipedia", "high", "primary red, yellow, blue plus black, white, grey"),
                "distribution": I("blocked_flat", "high"),
                "contrast": I("very_high", "medium"),
                "saturation": I("high", "medium"),
                "palette": {
                    "swatches": [
                        {"hex": "#F4F1EA", "role": "background", "name": "white"},
                        {"hex": "#111111", "role": "text", "name": "black"},
                        {"hex": "#C8202A", "role": "accent", "name": "red"},
                        {"hex": "#F2C200", "role": "accent", "name": "yellow"},
                        {"hex": "#1D3F8F", "role": "accent", "name": "blue"},
                        {"hex": "#8E8E8E", "role": "neutral", "name": "grey"},
                    ],
                    "evidence": {"kind": "inference", "method": "expert_inference", "confidence": "low",
                                 "note": "representative values chosen by BeHim for the documented colour set; not measured from artworks"},
                },
            },
            "composition": {
                "balance": D("asymmetrical", "ref-wikipedia", "high", "symmetry avoided; balance by opposition"),
                "structure": I(["modular_grid"], "medium"),
                "alignment": I("strict_grid", "medium"),
            },
            "geometry": {
                "dominant_form": D("geometric", "ref-tate"),
                "primitives": D(["rectangle", "square", "line"], "ref-wikipedia"),
                "angularity": I("very_high", "high"),
                "curvature": D("very_low", "ref-wikipedia", "high", "only straight horizontal and vertical lines"),
            },
            "texture": {"surface": I("flat_clean", "medium")},
        },
        "principles": [
            P("Only horizontal and vertical lines and rectangular planes", "geometry", src="ref-wikipedia"),
            P("Primary colours plus black, white and grey, nothing else", "color", src="ref-wikipedia"),
            P("Balance comes from opposition of unequal elements, never symmetry", "composition", src="ref-wikipedia"),
            P("Abstraction of form and colour toward a universal order", "concept", src="ref-tate"),
        ],
        "avoid": ["curves", "diagonals (except deliberately, as in van Doesburg's later Elementarism)", "gradients and modelling", "symmetrical centring", "recreating specific Mondrian compositions"],
        "originality": {"mode": "transformative", "constraints": ["never reproduce a specific Mondrian or van der Leck composition; derive new proportions from the content"]},
        "confidence": {"overall": "high", "rationale": "Core rules are explicitly documented by both sources; hex values are representative only."},
        "references": [
            ref("ref-tate", "De Stijl | Tate", "https://www.tate.org.uk/art/art-terms/d/de-stijl", TATE),
            ref("ref-wikipedia", "De Stijl - Wikipedia", "https://en.wikipedia.org/wiki/De_Stijl", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Constructivism
PROFILES.append(profile(
    "movements", "constructivism", "Constructivism", "movement",
    "Russian movement (c.1915-1934) of austere, industrial, purpose-driven art: geometric forms, bold lettering, bright colour and dynamic angles.",
    ["geometric", "industrial", "dynamic", "bold-type", "propaganda-poster", "russian"],
    ["good", "good", "strong", "strong", "good"],
    {"influenced": ["bauhaus", "de-stijl", "swiss-international-style"], "related": ["de-stijl"]},
    era={"start": 1915, "end": 1934, "approximate": True, "label": "c.1915-1934 (sources differ on when it was suppressed)"},
    dna={
        "visual_language": {
            "color": {
                "saturation": D("high", "ref-wikipedia", "medium", "bright colours in NEP-era advertising"),
                "contrast": D("high", "ref-wikipedia", "medium", "contrast documented for photography"),
            },
            "composition": {
                "balance": I("dynamic_diagonal", "medium", "ref-wikipedia", "jagged angles documented in constructivist photography"),
                "hierarchy": I("typographic", "low"),
            },
            "geometry": {
                "dominant_form": D("geometric", "ref-wikipedia"),
                "angularity": I("high", "medium"),
                "primitives": I(["rectangle", "triangle", "line", "circle"], "low", note="geometric shapes are documented; the specific set is BeHim's reading"),
            },
            "typography": {
                "applicable": True,
                "weight": D("heavy", "ref-wikipedia", "medium", "bold lettering in advertising"),
                "expressiveness": I("high", "medium"),
                "orientation": I("mixed", "low"),
            },
            "texture": {"craft": I("mechanical_print", "low")},
        },
        "principles": [
            P("Art is the technical organisation of materials for a social purpose", "concept", src="ref-tate"),
            P("Geometric shapes, bold lettering and bright colour communicate directly", "composition", src="ref-wikipedia", conf="medium"),
            P("Dynamic angles and strong contrast create urgency", "composition", src="ref-wikipedia", conf="medium"),
            P("Decorative stylisation is rejected in favour of industrial construction", "concept", src="ref-wikipedia"),
        ],
        "avoid": ["decoration for its own sake", "soft, low-contrast pastel calm", "reusing Soviet political symbols or specific Rodchenko/Lissitzky works"],
        "originality": {"mode": "transformative", "constraints": ["no political iconography unless the user's brief explicitly requires it"]},
        "confidence": {"overall": "medium", "rationale": "Philosophy well documented; visual traits partly from Wikipedia sections on advertising and photography; Wikipedia page flagged as needing citations."},
        "references": [
            ref("ref-tate", "Constructivism | Tate", "https://www.tate.org.uk/art/art-terms/c/constructivism", TATE),
            ref("ref-wikipedia", "Constructivism (art) - Wikipedia", "https://en.wikipedia.org/wiki/Constructivism_(art)", "page carries a 'needs more citations' banner", WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Impressionism
PROFILES.append(profile(
    "movements", "impressionism", "Impressionism", "movement",
    "French painting movement (1860s-1886) capturing transient light out of doors with rapid, broken, visible brushwork and colour over line.",
    ["painterly", "light", "plein-air", "broken-brushwork", "atmosphere", "french"],
    ["limited", "limited", "good", "good", "strong"],
    {},
    era={"start": 1860, "end": 1886, "approximate": True, "label": "early 1860s; group exhibitions 1874-1886"},
    dna={
        "visual_language": {
            "color": {
                "saturation": D("high", "ref-wikipedia", "medium", "bold use of vivid synthetic pigments"),
                "temperature": I("mixed", "medium"),
                "value_key": I("high_key", "low", note="BeHim reading of sunlit subjects; not explicit in verbatim sources"),
            },
            "composition": {
                "structure": D(["free_form"], "ref-wikipedia", "medium", "open composition"),
                "balance": I("asymmetrical", "low", "ref-wikipedia", "unusual angles documented"),
            },
            "geometry": {"dominant_form": I("organic", "medium"), "complexity": I("high", "low")},
            "texture": {
                "surface": D("painterly", "ref-tate", "high", "rapid brushwork broken into separate dabs"),
                "intensity": I("high", "high"),
                "craft": D("handcrafted", "ref-tate"),
            },
            "lighting": {
                "applicable": True,
                "quality": I("soft", "low"),
                "shadow": I("soft_modeled", "low"),
            },
            "typography": {"applicable": False},
        },
        "principles": [
            P("Capture the momentary, transient effects of light and atmosphere", "lighting", src="ref-tate"),
            P("Colour takes precedence over line", "color", src="ref-wikipedia"),
            P("Visible, broken brushstrokes leave the artist's hand evident", "texture", src="ref-wikipedia"),
            P("Ordinary subjects seen from unusual angles with open composition", "composition", src="ref-wikipedia"),
        ],
        "avoid": ["smooth academic blending that hides the hand", "hard outlines", "static, fully resolved studio lighting", "recreating specific Monet or Renoir paintings"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "medium", "rationale": "Technique and aims well documented; lighting specifics are BeHim interpretation."},
        "references": [
            ref("ref-tate", "Impressionism | Tate", "https://www.tate.org.uk/art/art-terms/i/impressionism", TATE),
            ref("ref-wikipedia", "Impressionism - Wikipedia", "https://en.wikipedia.org/wiki/Impressionism", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Baroque (draft)
PROFILES.append(profile(
    "movements", "baroque", "Baroque", "movement",
    "European style (c.1600-1750) of drama, movement and grandeur: intense light-dark contrast, rich deep colour and the climactic moment.",
    ["dramatic", "chiaroscuro", "movement", "grandeur", "ornament", "17th-century"],
    ["limited", "limited", "good", "good", "strong"],
    {"uses_technique": ["chiaroscuro"]},
    era={"start": 1600, "end": 1750, "approximate": True, "label": "c.1600-1750 (painting from c.1590); height in Rome c.1630-1680 per Tate"},
    review_note="Promoted from draft on 2026-12-04 after adding Tate as an independent source.",
    dna={
        "visual_language": {
            "color": {
                "saturation": D("high", "ref-wikipedia-painting", "medium", "rich, deep colour"),
                "value_key": I("low_key", "medium"),
                "contrast": D("very_high", "ref-wikipedia-painting", "medium", "intense light and dark shadows"),
            },
            "composition": {
                "balance": I("dynamic_diagonal", "medium", "ref-wikipedia", "movement and contrast documented"),
                "density": D("high", "ref-wikipedia", "medium", "exuberant detail"),
                "depth": D("deep_perspective", "ref-wikipedia", "medium", "quadratura ceilings designed for the viewer's perspective"),
                "focal_points": I("few", "low"),
            },
            "geometry": {"curvature": I("high", "low", "ref-wikipedia", "domes, twisted columns"), "complexity": I("very_high", "medium")},
            "texture": {"surface": I("painterly", "medium")},
            "lighting": {
                "applicable": True,
                "direction": D("chiaroscuro", "ref-wikipedia-painting"),
                "quality": I("hard", "medium"),
                "shadow": I("deep_dramatic", "medium"),
                "tonal_range": I("very_high", "medium"),
            },
        },
        "principles": [
            P("Drama through intense contrast of light and dark", "lighting", src="ref-wikipedia-painting"),
            P("Show the climactic moment of action, full of movement", "composition", src="ref-wikipedia-painting"),
            P("Bold realism gives the impression of witnessing an actual event", "concept", src="ref-tate"),
            P("Grandeur, exuberant detail and surprise evoke awe and emotion", "concept", src="ref-wikipedia"),
            P("Space is extended illusionistically toward the viewer", "composition", src="ref-wikipedia", conf="medium"),
        ],
        "avoid": ["flat even lighting", "static frontal calm", "copying specific Caravaggio or Rubens compositions"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "medium", "rationale": "Tate confirms dynamism, realism and emotional appeal; detail on colour and ornament rests on Wikipedia."},
        "references": [
            ref("ref-tate", "Baroque | Tate", "https://www.tate.org.uk/art/art-terms/b/baroque", TATE),
            ref("ref-wikipedia-painting", "Baroque painting - Wikipedia", "https://en.wikipedia.org/wiki/Baroque_painting", "page carries a 'needs more citations' banner", WIKI_LICENSE),
            ref("ref-wikipedia", "Baroque - Wikipedia", "https://en.wikipedia.org/wiki/Baroque", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Swiss / International Typographic Style
PROFILES.append(profile(
    "graphic-movements", "swiss-international-style", "Swiss / International Typographic Style", "graphic_movement",
    "Objective graphic design built on a mathematical grid, asymmetric layout, flush-left sans-serif type, white space and photography.",
    ["grid", "typography", "sans-serif", "objective", "asymmetry", "white-space", "modernist"],
    ["strong", "strong", "strong", "strong", "poor"],
    {"influenced_by": ["constructivism", "de-stijl", "bauhaus"], "uses_technique": ["grid-systems"], "contrasts_with": ["memphis-design"]},
    era={"start": 1950, "end": None, "approximate": True, "label": "roots 1920s-30s; codified 1950s-60s (sources disagree)"},
    aliases=["International Typographic Style", "Swiss Style", "Swiss design"],
    dna={
        "visual_language": {
            "color": {"contrast": I("high", "low")},
            "composition": {
                "balance": D("asymmetrical", "ref-wikipedia-its"),
                "structure": D(["modular_grid"], "ref-wikipedia-swiss"),
                "alignment": D("flush_left", "ref-wikipedia-its"),
                "negative_space": D("high", "ref-wikipedia-swiss", "medium", "white space"),
                "density": I("low", "medium"),
                "hierarchy": I("typographic", "medium"),
            },
            "geometry": {
                "dominant_form": D("geometric", "ref-wikipedia-swiss", "medium", "simple geometric shapes in Keller's work"),
                "proportion_system": D("grid_units", "ref-wikipedia-its"),
            },
            "typography": {
                "applicable": True,
                "classification": D(["sans_serif", "grotesque"], "ref-wikipedia-its", "high", "Akzidenz-Grotesk, Helvetica"),
                "alignment": D("flush_left", "ref-wikipedia-its", "high", "flush left, ragged right"),
                "expressiveness": I("low", "medium", "ref-wikipedia-its", "documented aim of objectivity"),
                "scale_contrast": I("high", "low"),
            },
            "texture": {"surface": I("flat_clean", "medium", "ref-wikipedia-its", "photography preferred over illustration")},
        },
        "principles": [
            P("Information is presented objectively; the solution emerges from the content", "concept", src="ref-wikipedia-its"),
            P("Every layout begins with a mathematical, modular grid", "composition", src="ref-wikipedia-its"),
            P("Asymmetric layouts with flush-left, ragged-right sans-serif type", "typography", src="ref-wikipedia-its"),
            P("White space is an active part of the composition", "composition", src="ref-wikipedia-swiss", conf="medium"),
            P("Photography is preferred to illustration", "concept", src="ref-wikipedia-its"),
        ],
        "avoid": ["centred symmetrical layouts", "decorative display type chosen for personality alone", "illustration used as decoration", "justified text with uneven spacing", "recreating specific Muller-Brockmann posters"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "medium", "rationale": "Layout and type rules consistently documented; dates and the relation between the two terms are disputed."},
        "references": [
            ref("ref-wikipedia-its", "International Typographic Style - Wikipedia", "https://en.wikipedia.org/wiki/International_Typographic_Style", "Theory section flagged as possible original research", WIKI_LICENSE),
            ref("ref-wikipedia-swiss", "Swiss Style (design) - Wikipedia", "https://en.wikipedia.org/wiki/Swiss_Style_(design)", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Art Deco
PROFILES.append(profile(
    "graphic-movements", "art-deco", "Art Deco", "graphic_movement",
    "Design style of the 1920s-30s: geometric stylisation, symmetry and straight lines, luxurious or machine-age materials, later streamlined curves.",
    ["geometric", "luxury", "symmetry", "machine-age", "streamline", "decorative-arts"],
    ["good", "strong", "strong", "strong", "good"],
    {"influenced_by": ["art-nouveau", "bauhaus"], "contrasts_with": ["art-nouveau"]},
    era={"start": 1910, "end": 1939, "approximate": True, "label": "Paris 1910s; flourished 1920s-early 1930s"},
    aliases=["Deco", "Style moderne"],
    dna={
        "visual_language": {
            "color": {"saturation": I("high", "low", "ref-wikipedia", "bright, often clashing colours appear only in the summarised part of the source"), "contrast": I("high", "low")},
            "composition": {
                "balance": D("symmetrical", "ref-wikipedia", "medium", "symmetry in the prototype Stoclet Palace"),
                "structure": I(["central_axis"], "low"),
            },
            "geometry": {
                "dominant_form": D("geometric", "ref-tate"),
                "angularity": I("high", "medium"),
                "repetition": I("high", "medium"),
                "primitives": I(["zigzag", "triangle", "arc", "line"], "low", note="zigzags/chevrons from summarised source; arcs from documented streamline curves"),
            },
            "texture": {
                "surface": D("metallic_lustrous", "ref-wikipedia", "medium", "chrome plating, stainless steel, polished surfaces"),
                "craft": D("mixed", "ref-wikipedia", "medium", "craft traditionalists vs mass-production modernists"),
            },
        },
        "principles": [
            P("Geometric stylisation with symmetry and straight lines", "geometry", src="ref-wikipedia"),
            P("Luxury and modernity expressed through precious or machine-age materials", "texture", src="ref-wikipedia"),
            P("Motifs from machines and speed, and stylised motifs from ancient art", "concept", src="ref-tate"),
            P("Later phase: streamlined curves and smooth polished surfaces", "geometry", src="ref-wikipedia"),
        ],
        "avoid": ["loose organic whiplash curves as the dominant line", "literal reuse of sacred motifs from specific cultures", "copying specific posters, buildings or Erte designs"],
        "originality": {"mode": "transformative", "constraints": ["stylise motifs from the project's own world (its products, tools, landscape) rather than borrowing cultural iconography"]},
        "confidence": {"overall": "medium", "rationale": "Geometry, materials and influences documented; colour claims rest on the summarised part of Wikipedia; Art Deco was not one homogeneous style."},
        "references": [
            ref("ref-tate", "Art deco | Tate", "https://www.tate.org.uk/art/art-terms/a/art-deco", TATE),
            ref("ref-wikipedia", "Art Deco - Wikipedia", "https://en.wikipedia.org/wiki/Art_Deco", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Memphis
PROFILES.append(profile(
    "graphic-movements", "memphis-design", "Memphis Design", "graphic_movement",
    "Milan design group (1980-1987): clashing bright colour, bold pattern, geometric shapes and haphazard asymmetry against modernist restraint.",
    ["postmodern", "bright-colors", "pattern", "playful", "geometric", "1980s"],
    ["good", "good", "strong", "strong", "good"],
    {"influenced_by": ["art-deco"], "contrasts_with": ["swiss-international-style", "bauhaus"]},
    era={"start": 1980, "end": 1987, "approximate": False, "label": "founded December 1980, disbanded 1987"},
    aliases=["Memphis Group", "Memphis Milano"],
    dna={
        "visual_language": {
            "color": {
                "saturation": D("very_high", "ref-designmuseum"),
                "harmony": D(["polychromatic"], "ref-designmuseum", "medium", "clashing colours"),
                "contrast": I("high", "medium"),
                "distribution": I("blocked_flat", "medium"),
            },
            "composition": {
                "balance": D("asymmetrical", "ref-wikipedia"),
                "alignment": I("free", "medium", "ref-designmuseum", "haphazard arrangements"),
                "density": I("high", "medium"),
            },
            "geometry": {
                "dominant_form": D("geometric", "ref-designmuseum"),
                "primitives": D(["triangle"], "ref-wikipedia", "medium", "equilateral triangles in the Carlton room divider"),
                "complexity": I("moderate", "low"),
            },
            "texture": {
                "surface": D("patterned", "ref-designmuseum", "high", "bold patterns; plastic laminate and terrazzo"),
                "intensity": I("high", "medium"),
            },
        },
        "principles": [
            P("Clashing bright colour and bold pattern as joyful provocation", "color", src="ref-designmuseum"),
            P("Asymmetry and haphazard arrangement push back against modernist order", "composition", src="ref-wikipedia"),
            P("Cheap materials such as laminate and terrazzo are used with decorative intent", "texture", src="ref-wikipedia"),
            P("Playful, sometimes arbitrary allusion to earlier or exotic styles", "concept", src="ref-wikipedia"),
        ],
        "avoid": ["tasteful muted restraint", "generic 'Corporate Memphis' flat-people illustration", "copying specific Sottsass pieces such as the Carlton divider", "pattern added without a structural idea"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "medium", "rationale": "Visual character consistently documented by both sources; specific shape vocabulary is partly BeHim interpretation."},
        "references": [
            ref("ref-wikipedia", "Memphis Group - Wikipedia", "https://en.wikipedia.org/wiki/Memphis_Group", license_=WIKI_LICENSE),
            ref("ref-designmuseum", "Memphis Group: awful or awesome? - Design Museum", "https://designmuseum.org/discover-design/all-stories/memphis-group-awful-or-awesome", "no author or date shown"),
        ],
    }))

# --------------------------------------------------------------- Brutalist web
PROFILES.append(profile(
    "digital-styles", "brutalist-web-design", "Brutalist Web Design", "digital_style",
    "Raw, unadorned web design echoing early HTML: default links, monospace text, visible structure; distinct from deliberately hostile antidesign.",
    ["web", "raw", "monospace", "anti-template", "honest", "minimal"],
    ["strong", "limited", "good", "limited", "poor"],
    {"contrasts_with": ["memphis-design"]},
    era={"label": "2010s web trend (NN/g article 2017)"},
    aliases=["Web brutalism"],
    dna={
        "visual_language": {
            "color": {
                "harmony": D(["achromatic"], "ref-nngroup", "medium", "monochrome text; blue default links as the exception"),
                "saturation": I("very_low", "medium"),
                "contrast": I("high", "medium"),
            },
            "composition": {
                "density": I("moderate", "low"),
                "alignment": I("flush_left", "medium", note="default HTML flow"),
                "depth": I("flat", "high"),
            },
            "typography": {
                "applicable": True,
                "classification": D(["monospace"], "ref-nngroup"),
                "expressiveness": I("low", "medium"),
            },
            "texture": {"surface": I("flat_clean", "high"), "craft": I("digital", "high")},
            "motion": {
                "applicable": True,
                "character": I("still", "medium", note="raw brutalism avoids decoration; distracting animation belongs to antidesign"),
                "density": I("very_low", "medium"),
                "reduced_motion": I("remove", "high"),
            },
        },
        "principles": [
            P("Look raw and unadorned; let the page's structure show", "concept", src="ref-nngroup"),
            P("Use default HTML conventions such as blue links and monospace text on purpose", "typography", src="ref-nngroup"),
            P("Reject template-driven, artificial slickness", "concept", src="ref-nngroup"),
            P("Rawness must not cost usability: keep clear hierarchy and scannability", "composition", src="ref-nngroup"),
        ],
        "avoid": ["antidesign tactics: missing hierarchy, harsh colour without purpose, distracting animation, unusual cursors", "glossy gradients and soft shadows", "template hero plus three cards"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "medium", "rationale": "One analytical source (NN/g) plus a curated link directory; no encyclopedic source exists."},
        "references": [
            ref("ref-nngroup", "Brutalism and Antidesign - Nielsen Norman Group (Kate Moran, 2017)", "https://www.nngroup.com/articles/brutalism-antidesign/"),
            ref("ref-brutalistwebsites", "Brutalist Websites", "https://brutalistwebsites.com/", "curated directory of examples; defines no criteria"),
        ],
    }))

# --------------------------------------------------------------- Chiaroscuro
PROFILES.append(profile(
    "techniques", "chiaroscuro", "Chiaroscuro", "technique",
    "Light-dark technique: strong tonal contrast and graded modelling to suggest volume; tenebrism lights a subject from one source out of darkness.",
    ["lighting", "contrast", "tonal", "drama", "modelling", "tenebrism"],
    ["good", "limited", "good", "good", "strong"],
    {"related": ["baroque"]},
    aliases=["Tenebrism"],
    dna={
        "visual_language": {
            "color": {"contrast": D("very_high", "ref-wikipedia"), "value_key": I("low_key", "medium", note="especially in tenebrism")},
            "composition": {"focal_points": D("single", "ref-wikipedia", "medium", "tenebrism: dark subject lit by a single source"), "hierarchy": I("clear_single_focus", "medium")},
            "lighting": {
                "applicable": True,
                "direction": D("chiaroscuro", "ref-tate"),
                "quality": I("hard", "medium"),
                "shadow": I("deep_dramatic", "medium"),
                "tonal_range": D("very_high", "ref-wikipedia"),
                "highlight": I("sparse_points", "medium"),
            },
        },
        "principles": [
            P("Volume is modelled through graded light and shade", "lighting", src="ref-wikipedia"),
            P("Strong light-dark contrast directs attention", "lighting", src="ref-wikipedia"),
            P("Tenebrism: a single light source carves the subject out of darkness", "lighting", src="ref-wikipedia"),
        ],
        "avoid": ["flat even lighting", "many competing light sources", "darkness used only as mood with no focal light"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "high", "rationale": "Definition and characteristics documented consistently by Tate and Wikipedia."},
        "references": [
            ref("ref-tate", "Chiaroscuro | Tate", "https://www.tate.org.uk/art/art-terms/c/chiaroscuro", TATE),
            ref("ref-wikipedia", "Chiaroscuro - Wikipedia", "https://en.wikipedia.org/wiki/Chiaroscuro", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Grid systems
PROFILES.append(profile(
    "techniques", "grid-systems", "Grid Systems", "technique",
    "Column, modular and hierarchical grids of columns, gutters and margins that organise content rationally and adapt across screen sizes.",
    ["grid", "layout", "alignment", "responsive", "modular", "structure"],
    ["strong", "good", "strong", "strong", "limited"],
    {"related": ["swiss-international-style"]},
    aliases=["Typographic grid", "Modular grid", "Layout grid"],
    dna={
        "visual_language": {
            "composition": {
                "structure": D(["column_grid", "modular_grid"], "ref-nngroup"),
                "alignment": I("strict_grid", "high"),
                "rhythm": I("regular", "medium"),
            },
            "geometry": {
                "dominant_form": I("geometric", "medium"),
                "proportion_system": D("grid_units", "ref-nngroup", "high", "e.g. 8px base unit"),
                "primitives": D(["grid", "rectangle"], "ref-wikipedia"),
                "repetition": I("high", "medium"),
            },
            "typography": {"applicable": True, "alignment": I("flush_left", "low")},
        },
        "principles": [
            P("Columns, gutters and margins organise content rationally and make it easy to scan", "composition", src="ref-nngroup"),
            P("Modular grids add rows so content snaps to repeatable modules", "composition", src="ref-nngroup"),
            P("The grid adapts across screens, e.g. 12 columns on desktop, 4 on mobile", "composition", src="ref-nngroup"),
            P("Break the grid only occasionally and only for a clear reason", "composition", src="ref-nngroup"),
        ],
        "avoid": ["arbitrary misalignment", "content placed in gutters", "breaking the grid without purpose", "treating the grid as a dogma that overrides content"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "high", "rationale": "Definitions and practice documented by both sources."},
        "references": [
            ref("ref-wikipedia", "Grid (graphic design) - Wikipedia", "https://en.wikipedia.org/wiki/Grid_(graphic_design)", license_=WIKI_LICENSE),
            ref("ref-nngroup", "Using Grids in Interface Designs - Nielsen Norman Group (Kelley Gordon, 2022)", "https://www.nngroup.com/articles/using-grids-in-interface-designs/"),
        ],
    }))


def main() -> int:
    for cat, prof in PROFILES:
        target = LIB / cat / f"{prof['id']}.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(prof, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print(f"wrote {target.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
