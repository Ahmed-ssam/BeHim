"""Source of truth for library batch 2 (Style DNA JSON). Sources consulted 2026-12-04.

Run:  python tools/library_src/batch2.py
Reuses the helpers from batch1.py (D = documented, I = inference, P = principle).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch1 as b  # noqa: E402
from batch1 import D, I, P, LIB, ROOT, TATE, WIKI_LICENSE  # noqa: E402

ACCESSED = "2026-12-04"
IDS = ["rococo", "surrealism", "pop-art", "minimalism", "futurism", "william-morris",
       "piet-mondrian", "flat-design", "neobrutalism", "negative-space"]
b.REVIEWED_BY_PROFILE.update({pid: ACCESSED for pid in IDS})


def ref(rid, title, url, note=None, license_=None):
    r = {"id": rid, "type": "web_page", "title": title, "url": url, "accessed": ACCESSED,
         "permission": "analysis_only", "provenance": "curated"}
    if license_:
        r["license"] = license_
    if note:
        r["notes"] = note
    return r


def creator(entry, living, born, died, disciplines):
    cat, prof = entry
    prof["creator"] = {"living": living, "born": born, "died": died, "disciplines": disciplines}
    return cat, prof


PROFILES = []

# --------------------------------------------------------------- Rococo
PROFILES.append(b.profile(
    "movements", "rococo", "Rococo", "movement",
    "18th-century French-born style of asymmetric scrolls and counter-curves, pastel colour with white and gilding, shell and foliage ornament.",
    ["ornament", "pastel", "asymmetry", "scrolls", "playful", "18th-century"],
    ["limited", "good", "good", "good", "strong"],
    {"influenced_by": ["baroque"], "influenced": ["art-nouveau"]},
    era={"start": 1715, "end": 1780, "approximate": True, "label": "early 18th century (Tate) / c.1730-1780 (Wikipedia)"},
    aliases=["Late Baroque", "Rocaille"],
    dna={
        "visual_language": {
            "color": {
                "saturation": D("low", "ref-wikipedia", "high", "pastel colours: soft yellows, creams, pearl greys, pale blues"),
                "contrast": D("low", "ref-wikipedia", "medium", "pastels used instead of high-contrast chiaroscuro"),
                "value_key": I("high_key", "medium", "ref-wikipedia", "white and pastel grounds"),
                "temperature": I("mixed", "low"),
            },
            "composition": {
                "balance": D("asymmetrical", "ref-wikipedia", "high", "asymmetry replaced Baroque bilateral symmetry"),
                "rhythm": I("flowing", "medium"),
                "density": I("high", "medium"),
            },
            "geometry": {
                "dominant_form": D("organic", "ref-tate", "high", "short curves, scrolls, counter-curves"),
                "primitives": D(["arc", "spiral"], "ref-tate", "medium", "scrolls and counter-curves; shell and foliage motifs (Wikipedia)"),
                "curvature": I("very_high", "high"),
                "complexity": I("very_high", "medium"),
            },
            "texture": {
                "craft": D("handcrafted", "ref-wikipedia", "medium", "stucco, carved boiserie, marquetry, lacquer, ormolu"),
                "intensity": I("high", "medium"),
            },
            "lighting": {"applicable": True, "quality": I("soft", "low"), "highlight": I("broad", "low", "ref-wikipedia", "mirrors used to reflect light")},
        },
        "principles": [
            P("Short asymmetric curves, scrolls and counter-curves elaborated with fantasy", "geometry", src="ref-tate"),
            P("Light pastel palette with white and gilding instead of strong contrast", "color", src="ref-wikipedia"),
            P("Ornament drawn from shells, rock-work and foliage", "geometry", src="ref-wikipedia"),
            P("Prettiness, gaiety and intimacy rather than grandeur", "concept", src="ref-tate"),
        ],
        "avoid": ["heavy chiaroscuro contrast", "rigid bilateral symmetry", "saccharine pastiche of Boucher or Fragonard scenes"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "medium", "rationale": "Ornament, colour and composition documented; Tate and Wikipedia disagree on dates and on whether it is a reaction to or final phase of the Baroque."},
        "references": [
            ref("ref-tate", "Rococo | Tate", "https://www.tate.org.uk/art/art-terms/r/rococo", TATE),
            ref("ref-wikipedia", "Rococo - Wikipedia", "https://en.wikipedia.org/wiki/Rococo", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Surrealism
PROFILES.append(b.profile(
    "movements", "surrealism", "Surrealism", "movement",
    "Movement (1920s-1950s) seeking a 'super-reality' through dreams, chance and the unconscious: unexpected juxtapositions and uncanny scenes.",
    ["dream", "uncanny", "juxtaposition", "automatism", "conceptual", "20th-century"],
    ["limited", "good", "strong", "good", "strong"],
    {},
    era={"start": 1924, "end": 1966, "approximate": True, "label": "manifesto 1924; active 1920s-1950s"},
    dna={
        "visual_language": {
            "composition": {
                "focal_points": I("few", "low"),
                "depth": I("deep_perspective", "low", note="dreamlike scenes; not specified in verbatim sources"),
                "hierarchy": I("clear_single_focus", "low"),
            },
            "geometry": {"dominant_form": I("mixed", "low")},
            "texture": {
                "craft": D("handcrafted", "ref-tate", "medium", "automatic drawing, frottage, grattage, cadavre exquis"),
                "surface": I("rough_material", "low", "ref-tate", "frottage and grattage produce rubbed and scraped textures"),
            },
        },
        "principles": [
            P("Unexpected juxtapositions and non sequiturs create surprise", "concept", src="ref-wikipedia"),
            P("Dream logic and the unconscious balance reason", "concept", src="ref-tate"),
            P("Chance processes such as automatism generate imagery", "texture", src="ref-tate"),
            P("Find strange beauty and the uncanny in the everyday", "concept", src="ref-tate"),
        ],
        "avoid": ["borrowing signature motifs of specific artists (melting clocks, bowler hats with apples)", "random weirdness with no conceptual link", "generic AI 'surreal' imagery"],
        "originality": {"mode": "transformative", "constraints": ["every juxtaposition must come from the project's own subject and message"]},
        "confidence": {"overall": "low", "rationale": "Aims and methods documented; consulted sources say little about colour, composition or lighting, so visual traits are sparse and low-confidence."},
        "references": [
            ref("ref-tate", "Surrealism | Tate", "https://www.tate.org.uk/art/art-terms/s/surrealism", TATE),
            ref("ref-wikipedia", "Surrealism - Wikipedia", "https://en.wikipedia.org/wiki/Surrealism", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Pop art
PROFILES.append(b.profile(
    "movements", "pop-art", "Pop Art", "movement",
    "British and American movement (mid-1950s-1960s) using mass-culture imagery, hard edges, bold colour and mechanical reproduction with irony.",
    ["mass-culture", "bold-colors", "hard-edge", "halftone", "irony", "1960s"],
    ["good", "good", "strong", "strong", "strong"],
    {},
    era={"start": 1955, "end": 1970, "approximate": True, "label": "mid-1950s Britain, late 1950s USA, peak 1960s"},
    dna={
        "visual_language": {
            "color": {
                "saturation": D("very_high", "ref-wikipedia", "medium", "bold colour (Lichtenstein)"),
                "contrast": I("high", "medium"),
                "distribution": I("blocked_flat", "medium"),
            },
            "composition": {"hierarchy": I("clear_single_focus", "low")},
            "geometry": {
                "dominant_form": I("mixed", "low"),
                "repetition": D("high", "ref-wikipedia", "medium", "serialised silkscreen images (Warhol)"),
                "angularity": I("moderate", "low", "ref-tate", "hard edges and distinct forms"),
            },
            "texture": {
                "craft": D("mechanical_print", "ref-wikipedia", "high", "mechanical reproduction; silkscreen"),
                "surface": D("patterned", "ref-wikipedia", "medium", "Ben-Day dots"),
            },
        },
        "principles": [
            P("Imagery comes from mass culture: advertising, packaging, comics, film, pop music", "concept", src="ref-tate"),
            P("Hard edges, thick outlines and bold flat colour", "geometry", src="ref-wikipedia"),
            P("Mechanical reproduction and seriality", "texture", src="ref-wikipedia"),
            P("Irony that blurs high and low culture", "concept", src="ref-wikipedia"),
        ],
        "avoid": ["using real trademarks, packaging or comic characters", "halftone dots as a cheap filter with no idea behind them", "recreating specific Warhol or Lichtenstein works"],
        "originality": {"mode": "transformative", "constraints": ["build 'mass-culture' imagery from the client's own products and invented objects, never third-party brands"]},
        "confidence": {"overall": "medium", "rationale": "Sources, techniques and aims documented; British and American variants differ."},
        "references": [
            ref("ref-tate", "Pop art | Tate", "https://www.tate.org.uk/art/art-terms/p/pop-art", TATE),
            ref("ref-wikipedia", "Pop art - Wikipedia", "https://en.wikipedia.org/wiki/Pop_art", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Minimalism
PROFILES.append(b.profile(
    "movements", "minimalism", "Minimalism", "movement",
    "US art movement (late 1950s-1970s) reducing work to simple geometric forms and industrial materials, removing expressive gesture.",
    ["minimal", "geometric", "reduction", "industrial-materials", "white-space", "1960s"],
    ["strong", "strong", "good", "good", "limited"],
    {"influenced_by": ["constructivism", "bauhaus", "de-stijl"]},
    era={"start": 1959, "end": 1979, "approximate": True, "label": "late 1950s (Tate) / early 1960s (Wikipedia); flourished 1960s-70s"},
    dna={
        "visual_language": {
            "color": {
                "harmony": D(["achromatic", "neutral_plus_accent"], "ref-wikipedia", "low", "neutral colours and white elements in minimalist design; sculpture raw or solid colour"),
                "saturation": I("low", "medium"),
                "value_key": I("high_key", "low"),
            },
            "composition": {
                "density": I("very_low", "high"),
                "negative_space": I("very_high", "medium", "ref-wikipedia", "large spaces in minimalist design"),
                "hierarchy": I("flat", "low"),
            },
            "geometry": {
                "dominant_form": D("geometric", "ref-tate"),
                "primitives": D(["square", "rectangle"], "ref-tate"),
                "complexity": I("very_low", "high"),
            },
            "texture": {"surface": I("flat_clean", "medium", "ref-wikipedia", "industrial materials left raw or in solid colour")},
        },
        "principles": [
            P("Reduce form to essential geometric shapes based on the square and rectangle", "geometry", src="ref-tate"),
            P("The medium and form are the reality; nothing is represented", "concept", src="ref-tate"),
            P("Remove expressive gesture and subjectivity", "concept", src="ref-wikipedia"),
            P("Industrial materials, left raw or in solid colour", "texture", src="ref-wikipedia"),
        ],
        "avoid": ["ornament", "expressive brushwork", "visual noise", "'minimal' as an empty template with nothing to say"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "medium", "rationale": "Form and aims documented; the design-related claims come from Wikipedia's general Minimalism article."},
        "references": [
            ref("ref-tate", "Minimalism | Tate", "https://www.tate.org.uk/art/art-terms/m/minimalism", TATE),
            ref("ref-wikipedia", "Minimalism - Wikipedia", "https://en.wikipedia.org/wiki/Minimalism", "general article; the visual-arts sub-article was not read", WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Futurism
PROFILES.append(b.profile(
    "movements", "futurism", "Futurism", "movement",
    "Italian movement launched in 1909 glorifying speed and machines: lines of force, simultaneity, fragmented overlapping planes and broken colour.",
    ["dynamism", "speed", "machine-age", "fragmentation", "movement", "italian"],
    ["good", "good", "strong", "good", "strong"],
    {"influenced": ["art-deco", "constructivism", "surrealism"]},
    era={"start": 1909, "end": 1944, "approximate": True, "label": "manifesto 1909; most active 1909-1916"},
    dna={
        "visual_language": {
            "composition": {
                "balance": I("dynamic_diagonal", "medium", "ref-wikipedia", "lines of force"),
                "rhythm": I("progressive", "medium", "ref-wikipedia", "simultaneity; multiplied, blurred limbs"),
                "depth": D("layered_collage", "ref-wikipedia", "medium", "Cubist fragmented, overlapping planes"),
                "density": I("high", "medium"),
            },
            "geometry": {
                "primitives": D(["fragmented_facet", "line"], "ref-wikipedia"),
                "angularity": I("high", "medium"),
                "dominant_form": I("mixed", "low"),
            },
            "texture": {"surface": D("painterly", "ref-wikipedia", "medium", "divisionist dots and stripes; broken colour, short strokes")},
        },
        "principles": [
            P("Express dynamism, speed and the energy of modern life", "concept", src="ref-tate"),
            P("Simultaneity: show several moments of motion in one image", "composition", src="ref-wikipedia"),
            P("Lines of force and fragmented, overlapping planes", "geometry", src="ref-wikipedia"),
            P("Celebrate machines, industry and technology", "concept", src="ref-tate"),
        ],
        "avoid": ["static, centred calm", "glorifying war or violence (part of the movement's documented politics)", "recreating specific Balla or Boccioni works"],
        "originality": {"mode": "transformative", "constraints": ["use the visual language of motion only; leave out the movement's nationalist and militarist ideology"]},
        "confidence": {"overall": "medium", "rationale": "Aims and techniques documented by both sources."},
        "references": [
            ref("ref-tate", "Futurism | Tate", "https://www.tate.org.uk/art/art-terms/f/futurism", TATE),
            ref("ref-wikipedia", "Futurism - Wikipedia", "https://en.wikipedia.org/wiki/Futurism", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- William Morris
PROFILES.append(creator(b.profile(
    "creators", "william-morris", "William Morris", "creator",
    "English designer (1834-1896) of nature-based repeat patterns for wallpaper and textiles; champion of handmade craft and the Arts and Crafts movement.",
    ["pattern", "nature", "handmade", "arts-and-crafts", "textiles", "victorian"],
    ["limited", "good", "good", "strong", "strong"],
    {"influenced": ["art-nouveau", "bauhaus"]},
    era={"start": 1859, "end": 1896, "approximate": True, "label": "active c.1859 (Red House) - 1896"},
    dna={
        "visual_language": {
            "composition": {
                "balance": I("all_over", "high", note="repeat patterns for wallpaper and textiles"),
                "density": I("very_high", "medium"),
                "negative_space": I("low", "medium"),
            },
            "geometry": {
                "dominant_form": D("organic", "ref-vam", "high", "patterns inspired by gardens and hedgerows"),
                "repetition": I("very_high", "high"),
                "complexity": I("high", "medium"),
                "primitives": I(["arc", "spiral"], "low", note="BeHim reading of foliage scrolls"),
            },
            "texture": {
                "craft": D("handcrafted", "ref-vam"),
                "surface": D("patterned", "ref-vam"),
                "intensity": I("high", "medium"),
            },
        },
        "principles": [
            P("Pattern grows from observed plants of gardens and hedgerows", "geometry", src="ref-vam"),
            P("Handmade craft is valued over industrial production", "concept", src="ref-vam"),
            P("Everyday objects should be both useful and beautiful", "concept", src="ref-vam"),
            P("No hierarchy between media: crafts stand equal to fine art", "concept", src="ref-wikipedia"),
        ],
        "avoid": ["reproducing specific Morris patterns (e.g. named wallpapers and chintzes)", "machine-perfect sterile repeats", "Victorian clutter pastiche"],
        "originality": {"mode": "transformative", "constraints": ["draw new plants from the project's own region or product; design a new repeat structure"]},
        "confidence": {"overall": "medium", "rationale": "Aims and sources of motifs documented by the V&A; pattern structure is BeHim interpretation; dye and typography details were only in the summarised part of Wikipedia."},
        "references": [
            ref("ref-vam", "Introducing William Morris | V&A", "https://www.vam.ac.uk/articles/introducing-william-morris", "Victoria and Albert Museum article"),
            ref("ref-wikipedia", "William Morris - Wikipedia", "https://en.wikipedia.org/wiki/William_Morris", license_=WIKI_LICENSE),
        ],
    }), living=False, born=1834, died=1896, disciplines=["textile design", "wallpaper design", "book design", "writing"]))

# --------------------------------------------------------------- Piet Mondrian
PROFILES.append(creator(b.profile(
    "creators", "piet-mondrian", "Piet Mondrian", "creator",
    "Dutch painter (1872-1944) of Neoplasticism: three primary colours, three values and two directions, organised by a black grid on white.",
    ["geometric", "primary-colors", "grid", "abstraction", "neoplasticism", "dutch"],
    ["good", "good", "strong", "good", "limited"],
    {"member_of": ["de-stijl"]},
    era={"start": 1908, "end": 1944, "approximate": True, "label": "abstract work from c.1911; New York 1940-44"},
    dna={
        "visual_language": {
            "color": {
                "harmony": D(["triadic", "achromatic"], "ref-wikipedia", "high", "three primary colours and three primary values: black, white, grey"),
                "distribution": I("blocked_flat", "medium"),
                "contrast": I("very_high", "medium"),
            },
            "composition": {
                "structure": I(["modular_grid"], "medium", "ref-tate", "grid of black vertical and horizontal lines"),
                "alignment": I("strict_grid", "medium"),
                "rhythm": D("syncopated", "ref-tate", "medium", "late New York works: coloured lines and syncopated rhythms"),
            },
            "geometry": {
                "dominant_form": D("geometric", "ref-wikipedia"),
                "primitives": D(["line", "rectangle"], "ref-tate"),
                "curvature": D("very_low", "ref-wikipedia", "high", "two primary directions only"),
                "angularity": I("very_high", "high"),
            },
        },
        "principles": [
            P("Three primary colours, three values and two directions only", "color", src="ref-wikipedia"),
            P("A grid of black lines on a white ground organises the colour planes", "composition", src="ref-tate"),
            P("Pursuit of universal harmony through 'pure plastic art'", "concept", src="ref-wikipedia"),
            P("Late work: coloured lines and syncopated rhythm replace the black grid", "composition", src="ref-tate"),
        ],
        "avoid": ["diagonals and curves", "'Mondrian print' pastiche of red-yellow-blue boxes", "recreating any specific composition"],
        "originality": {"mode": "transformative", "constraints": ["apply the constraint system (colours, values, directions), never a recognisable composition; prefer the de-stijl movement profile for general use"]},
        "confidence": {"overall": "high", "rationale": "Core constraint system stated by both sources."},
        "references": [
            ref("ref-wikipedia", "Piet Mondrian - Wikipedia", "https://en.wikipedia.org/wiki/Piet_Mondrian", "several sections tagged 'needs more citations'", WIKI_LICENSE),
            ref("ref-tate", "Piet Mondrian 1872-1944 | Tate", "https://www.tate.org.uk/art/artists/piet-mondrian-1651", "Tate artist biography"),
        ],
    }), living=False, born=1872, died=1944, disciplines=["painting", "art theory"]))

# --------------------------------------------------------------- Flat design
PROFILES.append(b.profile(
    "digital-styles", "flat-design", "Flat Design", "digital_style",
    "Interface style popularised around 2010-2013 that removes gloss, shadows and 3D effects for simple elements, typography and flat colour.",
    ["web", "ui", "flat-colors", "minimal", "no-skeuomorphism", "2010s"],
    ["strong", "good", "good", "limited", "good"],
    {"influenced_by": ["swiss-international-style", "bauhaus"], "contrasts_with": ["neobrutalism"]},
    era={"start": 2010, "end": None, "approximate": True, "label": "Metro 2010; mainstream c.2012-2013; 'flat 2.0' after"},
    aliases=["Flat UI", "Flat 2.0", "Semi-flat"],
    dna={
        "visual_language": {
            "color": {"distribution": D("blocked_flat", "ref-wikipedia", "medium", "flat colours"), "saturation": I("high", "low", "ref-wikipedia", "iOS 7 brighter colours")},
            "composition": {"depth": D("flat", "ref-nngroup", "high", "absence of glossy or 3D effects"), "density": I("low", "medium")},
            "typography": {"applicable": True, "classification": I(["sans_serif"], "medium", "ref-wikipedia", "simple typography; Segoe in Metro"), "expressiveness": I("low", "medium")},
            "texture": {"surface": D("flat_clean", "ref-nngroup"), "craft": I("digital", "high")},
            "lighting": {"applicable": True, "shadow": D("none", "ref-wikipedia", "high", "pure flat; flat 2.0 adds subtle shadows")},
        },
        "principles": [
            P("Remove gloss, texture and 3D effects", "texture", src="ref-nngroup"),
            P("Simple elements, clear typography and flat colour", "composition", src="ref-wikipedia"),
            P("Every clickable element keeps a clear signifier (flat 2.0)", "concept", src="ref-nngroup"),
            P("Streamlined interfaces that load fast and scale responsively", "concept", src="ref-wikipedia"),
        ],
        "avoid": ["clickable elements indistinguishable from static ones", "skeuomorphic textures", "generic flat-icon plus pastel template look"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "high", "rationale": "Definition, history and usability issues documented by both sources."},
        "references": [
            ref("ref-wikipedia", "Flat design - Wikipedia", "https://en.wikipedia.org/wiki/Flat_design", license_=WIKI_LICENSE),
            ref("ref-nngroup", "Flat Design: Its Origins, Its Problems, and Why Flat 2.0 Is Better for Users - NN/g (Kate Moran, 2015)", "https://www.nngroup.com/articles/flat-design/"),
        ],
    }))

# --------------------------------------------------------------- Neobrutalism
# Promoted from draft on 2026-12-04 after two further sources were read in full
# (LogRocket 2023, HubSpot 2025). Sources disagree on colour count; recorded below.
PROFILES.append(b.profile(
    "digital-styles", "neobrutalism", "Neobrutalism", "digital_style",
    "Colourful, orderly evolution of web brutalism: thick black borders, hard unblurred offset shadows, bold high-contrast colour, loud display type and 90s retro touches.",
    ["web", "ui", "bold-colors", "thick-borders", "offset-shadow", "retro", "asymmetry"],
    ["strong", "good", "good", "limited", "limited"],
    {"influenced_by": ["brutalist-web-design"], "contrasts_with": ["flat-design"]},
    era={"label": "early-2020s web trend (LogRocket 2023; NN/g 2025)"},
    aliases=["Neubrutalism", "Neo-brutalism"],
    review_note="Promoted 2026-12-04: NN/g plus LogRocket and HubSpot, all read in full. All three are design/industry blogs; no encyclopedic source exists yet. Sources disagree on how many colours to use.",
    dna={
        "visual_language": {
            "color": {
                "saturation": D("very_high", "ref-nngroup", "high", "NN/g: bold primary colours; LogRocket: bright palettes"),
                "contrast": D("very_high", "ref-nngroup", "high", "also LogRocket ('often high contrast') and HubSpot ('sharp contrasts')"),
            },
            "composition": {
                "negative_space": D("high", "ref-nngroup", "medium", "NN/g: generous whitespace and 24-32px padding; not stated by the other two sources"),
                "structure": I(["modular_grid"], "low", "ref-nngroup", "NN/g: blocky layouts; LogRocket: grids and dividers left visible"),
                "balance": D("asymmetrical", "ref-logrocket", "medium", "LogRocket and HubSpot both cite asymmetric layouts; NN/g calls layouts orderly"),
            },
            "geometry": {"angularity": D("high", "ref-nngroup"), "curvature": I("low", "medium"), "dominant_form": D("geometric", "ref-hubspot", "medium", "HubSpot: prioritises geometric shapes")},
            "typography": {
                "applicable": True,
                "weight": D("heavy", "ref-nngroup", "high", "NN/g: bold, quirky; HubSpot: showy experimental display fonts; LogRocket: bold, enlarged headings"),
                "classification": D(["display", "sans_serif", "monospace"], "ref-logrocket", "medium", "LogRocket: sans serif still preferred; NN/g: monospace as a retro touch"),
                "expressiveness": D("high", "ref-hubspot", "medium", "typography treated as a design element in its own right"),
                "scale_contrast": D("high", "ref-logrocket", "medium", "headings enlarged and used decoratively"),
            },
            "texture": {"surface": D("flat_clean", "ref-nngroup", "medium", "NN/g: no gradients. LogRocket notes some sites add noisy, low-res textures, so this is the common case, not a rule")},
            "lighting": {"applicable": True, "shadow": D("flat_cast", "ref-logrocket", "high", "LogRocket: never blurred, usually black, offset diagonally down; NN/g: solid offset shadows")},
        },
        "principles": [
            P("Thick dark borders and hard, unblurred offset shadows instead of soft shadows or gradients", "geometry", src="ref-logrocket"),
            P("A small set of bold, high-contrast colours; every text pair still meets contrast standards", "color", src="ref-nngroup"),
            P("Loud display type does visual work; body copy stays in a neutral, readable face", "typography", src="ref-nngroup"),
            P("Raw, exposed structure: borders, dividers and controls are shown rather than polished away", "composition", src="ref-logrocket"),
            P("Interactive elements stay recognisable, with clear state changes", "concept", src="ref-nngroup"),
        ],
        "avoid": [
            "low-contrast colour pairs such as yellow on cyan",
            "decorative or condensed fonts for paragraphs",
            "cluttered, overwhelming layouts that break reading order",
            "subtle low-contrast shadows or gradients that hide boundaries",
            "cloning a known neobrutalist brand site",
        ],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "medium", "rationale": "Three industry sources agree on borders, hard shadows, contrast and bold type; colour count and the use of texture differ between them, and no scholarly source exists."},
        "references": [
            ref("ref-nngroup", "Neobrutalism: Definition and Best Practices - NN/g (Hayat Sheikh, 2025)", "https://www.nngroup.com/articles/neobrutalism/"),
            ref("ref-logrocket", "Neubrutalism in web design - LogRocket Blog (Eric Chung, 2023)", "https://blog.logrocket.com/ux-design/neubrutalism-web-design/"),
            ref("ref-hubspot", "Neo Brutalism: Your Guide to the Design Trend - HubSpot Blog (Madison Zoey Vettorino, updated 2025)", "https://blog.hubspot.com/website/neo-brutalism"),
        ],
    }))

# --------------------------------------------------------------- Negative space
PROFILES.append(b.profile(
    "techniques", "negative-space", "Negative Space", "technique",
    "Using the empty space around and between elements as an active design element that groups, separates, focuses attention and aids legibility.",
    ["white-space", "layout", "legibility", "focus", "figure-ground", "ma"],
    ["strong", "strong", "strong", "strong", "good"],
    {"related": ["grid-systems", "swiss-international-style", "minimalism"]},
    aliases=["White space", "Whitespace", "Ma"],
    dna={
        "visual_language": {
            "composition": {
                "negative_space": D("high", "ref-ixdf", "high"),
                "density": I("low", "medium"),
                "focal_points": I("few", "medium", "ref-ixdf", "space directs focus and attention"),
            },
            "typography": {"applicable": True, "text_density": I("low", "medium", "ref-ixdf", "paragraph and margin space aid comprehension")},
            "geometry": {"complexity": I("low", "low")},
        },
        "principles": [
            P("Empty space is an active element, not a passive background", "composition", src="ref-ixdf"),
            P("Balance micro space (between letters, lines, items) and macro space (between sections)", "composition", src="ref-ixdf"),
            P("Space groups related items and separates unrelated ones, creating hierarchy", "composition", src="ref-ixdf"),
            P("The empty area can form its own shape (figure-ground)", "geometry", src="ref-wikipedia"),
        ],
        "avoid": ["filling every gap", "inconsistent spacing", "passive emptiness that structures nothing"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "high", "rationale": "Concept consistently documented; quantitative effect claims in sources are second-hand and not relied on."},
        "references": [
            ref("ref-wikipedia", "Negative space - Wikipedia", "https://en.wikipedia.org/wiki/Negative_space", "tagged 'needs more citations'", WIKI_LICENSE),
            ref("ref-ixdf", "What is Negative Space? - Interaction Design Foundation", "https://ixdf.org/literature/topics/white-space"),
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
