"""Source of truth for library batch 5 (Style DNA JSON). Sources consulted 2026-12-04.

Run:  python tools/library_src/batch5.py
Reuses the helpers from batch1.py / batch2.py (D = documented, I = inference, P = principle).
The five styles were chosen from the catalogue leads (library/catalogue.json).

How sources were read: a fetch pass reported only what each page said. Tate and V&A
pages were read in full. Wikipedia pages were read verbatim for roughly the first
40,000 characters; the rest came back as a model summary, which is not relied on here.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch1 as b  # noqa: E402
from batch1 import D, I, P, LIB, ROOT, TATE, WIKI_LICENSE  # noqa: E402
from batch2 import ref  # noqa: E402

ACCESSED = "2026-12-04"
IDS = ["op-art", "dada", "arts-and-crafts", "ukiyo-e", "psychedelic-art"]
b.REVIEWED_BY_PROFILE.update({pid: ACCESSED for pid in IDS})

WIKI_PARTIAL = "first ~40,000 characters read verbatim; the model-summarised remainder is not relied on"

PROFILES = []

# --------------------------------------------------------------- Op Art
# Tate glossary read in full; Wikipedia read verbatim from the lead to the bibliography.
PROFILES.append(b.profile(
    "movements", "op-art", "Op Art", "movement",
    "Abstract art of the 1960s built on purely geometric forms, often black and white, that makes the eye see movement, flashing, vibration, swelling or warping.",
    ["optical", "geometric", "black-and-white", "abstract", "perception", "stripes", "1960s"],
    ["good", "good", "strong", "strong", "good"],
    {"influenced_by": ["bauhaus", "constructivism", "cubism", "futurism", "dada"], "related": ["minimalism"]},
    era={"start": 1960, "end": 1970, "approximate": True,
         "label": "a major development of 1960s painting (Tate); term coined 1964; earlier examples from 1938 (Wikipedia)"},
    aliases=["Optical art", "Perceptual art"],
    review_note="Two sources: Tate read in full, Wikipedia read verbatim up to the bibliography. Tate gives the frame (geometric forms, perception); black and white, wavy lines and the list of effects come from Wikipedia only.",
    dna={
        "visual_language": {
            "color": {
                "harmony": D(["achromatic"], "ref-wikipedia", "high", "'often ... black and white, or shades of gray'; a colour strand followed from 1965 (Riley, Stanczak, Anuszkiewicz)"),
                "contrast": I("very_high", "medium", "ref-wikipedia", "black-and-white figure-ground relationship"),
                "palette": {
                    "swatches": [
                        {"hex": "#0B0B0B", "role": "dominant", "name": "black"},
                        {"hex": "#F7F7F5", "role": "background", "name": "white"},
                        {"hex": "#8A8A8A", "role": "neutral", "name": "grey"},
                    ],
                    "evidence": {"kind": "inference", "method": "expert_inference", "confidence": "low",
                                 "note": "representative values for the documented black, white and greys; not measured from artworks"},
                },
            },
            "composition": {
                "balance": I("all_over", "medium", "ref-wikipedia", "patterns cover the whole surface"),
                "rhythm": I("progressive", "medium", "ref-wikipedia", "closely spaced lines and 'distorted or manipulated geometrical patterns'"),
                "hierarchy": I("flat", "medium"),
                "focal_points": I("none", "low", note="the pattern itself is the subject"),
                "density": I("high", "medium"),
            },
            "geometry": {
                "dominant_form": D("geometric", "ref-tate", "high", "'a framework of purely geometric forms'"),
                "primitives": D(["line", "arc", "square", "circle"], "ref-wikipedia", "low", "wavy lines and curvilinear stripes are documented; squares and circles are BeHim's reading of 'geometrical patterns'"),
                "repetition": I("very_high", "high", "ref-wikipedia"),
                "curvature": D("moderate", "ref-wikipedia", "medium", "Riley's 'wavy lines'; curvilinear stripes in Vasarely's Zebras"),
            },
            "typography": {"applicable": False},
            "texture": {
                "surface": I("flat_clean", "medium", "ref-wikipedia", "hard-edged painted patterns; Alviani's aluminium surfaces are an exception"),
                "craft": D("mixed", "ref-wikipedia", "medium", "painting, serigraphy, ceramic mosaic, enamel on steel, aluminium surfaces"),
            },
            "motion": {
                "applicable": True,
                "character": I("still", "medium", "ref-wikipedia", "the movement is an optical effect of static patterns; real movement belongs to kinetic art"),
                "reduced_motion": I("static_equivalent", "high"),
            },
        },
        "principles": [
            P("Purely geometric forms are the framework for every effect", "geometry", src="ref-tate"),
            P("The subject is perception: the eye sees movement, flashing, vibration, swelling or warping", "concept", src="ref-wikipedia"),
            P("Black and white or greys, in a volatile figure-ground relationship", "color", src="ref-wikipedia"),
            P("Closely spaced, progressively distorted lines and patterns create the illusion", "composition", src="ref-wikipedia", conf="medium"),
            P("Abstract, not figurative: unlike trompe-l'oeil it represents nothing", "concept", src="ref-wikipedia"),
            P("Built on colour theory and the physiology and psychology of perception", "concept", src="ref-tate"),
        ],
        "avoid": [
            "reproducing a specific Riley, Vasarely or Soto composition",
            "high-contrast stripes or patterns over large screen areas without a photosensitivity and reduced-motion check",
            "body text set over a vibrating pattern",
            "animating the pattern so it flashes",
        ],
        "originality": {"mode": "transformative", "constraints": [
            "build new patterns from the principles (spacing, distortion, figure-ground), not from known works",
            "keep optical intensity for display areas; give reading areas a calm, flat ground",
        ]},
        "confidence": {"overall": "medium", "rationale": "Tate and Wikipedia agree on geometric forms and perceptual effects; black and white, wavy lines and the colour strand rest on Wikipedia; specific primitives are BeHim's reading."},
        "references": [
            ref("ref-tate", "Op art - Tate art term", "https://www.tate.org.uk/art/art-terms/o/op-art", TATE),
            ref("ref-wikipedia", "Op art - Wikipedia", "https://en.wikipedia.org/wiki/Op_art", WIKI_PARTIAL, WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Dada
# Tate glossary read in full; Wikipedia read verbatim up to the Music section.
PROFILES.append(b.profile(
    "movements", "dada", "Dada", "movement",
    "Anti-war, anti-art movement founded in Zurich in 1916 and spread to Berlin, Paris and New York: nonsense, chance, collage, photomontage, assemblage and readymades against traditional values in art.",
    ["anti-art", "collage", "photomontage", "chance", "readymade", "absurd", "avant-garde", "1910s"],
    ["good", "limited", "strong", "strong", "good"],
    {"influenced_by": ["cubism", "futurism"], "influenced": ["surrealism", "pop-art"],
     "contrasts_with": ["expressionism"], "uses_technique": ["collage"]},
    era={"start": 1916, "end": None, "approximate": True,
         "label": "founded in Zurich in 1916; became the basis of Surrealism in Paris after the First World War (Tate)"},
    aliases=["Dadaism"],
    review_note="Two sources: Tate read in full, Wikipedia read verbatim up to its Music section. Neither readable part covers colour or typography, so both are left out of the DNA.",
    dna={
        "visual_language": {
            "composition": {
                "depth": D("layered_collage", "ref-wikipedia", "high", "collage, chance collage, photomontage and assemblage"),
                "structure": I(["free_form", "overlapping_layers"], "medium", "ref-wikipedia", "chance collage: torn scraps dropped onto a larger sheet"),
                "alignment": I("free", "medium"),
                "balance": I("asymmetrical", "medium"),
                "hierarchy": I("multi_focal", "low"),
            },
            "geometry": {
                "dominant_form": I("mixed", "medium", "ref-wikipedia", "found fragments, photographs, cut paper and objects"),
                "primitives": I(["fragmented_facet", "rectangle"], "low", "ref-wikipedia", "torn and cut paper fragments"),
                "complexity": I("high", "medium"),
            },
            "texture": {
                "surface": D("photographic", "ref-wikipedia", "medium", "photomontage made with 'scissors and glue rather than paintbrushes'"),
                "craft": D("mixed", "ref-wikipedia", "high", "collage, photomontage, assemblage, readymades"),
                "intensity": I("high", "medium"),
            },
        },
        "principles": [
            P("Attack traditional values in art, in revolt against the war and the society that made it", "concept", src="ref-tate"),
            P("Nonsense, chance and ridicule are the methods", "concept", src="ref-wikipedia"),
            P("Make images by cutting and assembling found material: collage, photomontage, assemblage", "texture", src="ref-wikipedia"),
            P("Let chance decide placement: torn scraps dropped onto a sheet and fixed where they fall", "composition", src="ref-wikipedia"),
            P("An everyday object becomes art by being chosen: the readymade", "concept", src="ref-wikipedia"),
            P("Satire aimed at war, nationalism and cultural conformity", "concept", src="ref-wikipedia"),
        ],
        "avoid": [
            "recreating specific Höch, Hausmann, Heartfield or Schwitters works",
            "photomontage from third-party photographs without rights",
            "disorder in navigation, forms or body text: keep the disruption in display",
            "a decorative 'Dada look' with no idea or target behind it",
        ],
        "originality": {"mode": "transformative", "constraints": [
            "collage only from client, licensed or public-domain material",
            "use chance and juxtaposition as methods; don't imitate period ephemera",
        ]},
        "confidence": {"overall": "medium", "rationale": "Tate and Wikipedia agree on origin, aims and collage methods; colour and typography are not covered by the parts read, so the DNA has no colour or type."},
        "references": [
            ref("ref-tate", "Dada - Tate art term", "https://www.tate.org.uk/art/art-terms/d/dada", TATE),
            ref("ref-wikipedia", "Dada - Wikipedia", "https://en.wikipedia.org/wiki/Dada", WIKI_PARTIAL, WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Arts and Crafts
# Tate glossary and V&A long read read in full; Wikipedia read verbatim up to "Socialism".
PROFILES.append(b.profile(
    "graphic-movements", "arts-and-crafts", "Arts and Crafts", "graphic_movement",
    "British-led design reform movement (c.1880-1920): hand craft, honest materials and simple, functional design, with plant forms as flat pattern and medieval art as a model.",
    ["handcraft", "nature", "flat-pattern", "medieval", "truth-to-materials", "design-reform", "british", "victorian"],
    ["good", "good", "good", "strong", "good"],
    {"related": ["art-nouveau", "william-morris"]},
    era={"start": 1880, "end": 1920, "approximate": True,
         "label": "c.1880-1920 in Europe and North America (Wikipedia); Morris & Co. founded 1861 (Tate); the name dates from 1887 (V&A, Wikipedia)"},
    aliases=["Arts and Crafts movement"],
    review_note="Three sources: Tate and V&A read in full, Wikipedia read verbatim to its Socialism section. All agree on the ideals; colour rests on one Wikipedia sentence, and typography is not covered.",
    dna={
        "visual_language": {
            "color": {
                "saturation": D("high", "ref-wikipedia", "medium", "Morris's designs used 'bold forms and strong colours'"),
            },
            "composition": {
                "depth": D("flat", "ref-tate", "high", "'plant forms treated as flat pattern'"),
                "balance": I("all_over", "medium", "ref-tate", "wallpaper and textile repeats"),
                "rhythm": I("regular", "medium", "ref-tate", "repeating patterns"),
            },
            "geometry": {
                "dominant_form": D("organic", "ref-wikipedia", "medium", "patterns 'based on flora and fauna'"),
                "repetition": I("high", "medium", "ref-tate"),
                "complexity": I("moderate", "low", note="'simple functional design' (Tate) alongside dense plant patterns"),
            },
            "texture": {
                "craft": D("handcrafted", "ref-vam", "high", "revived hand techniques: enamelling, embroidery, calligraphy; ceramics, textiles, metalwork, furniture"),
                "surface": D("rough_material", "ref-wikipedia", "medium", "some products 'deliberately left unfinished' to show the beauty of the materials"),
                "intensity": I("moderate", "low"),
            },
        },
        "principles": [
            P("Design raised to the level of art, for the widest possible audience", "concept", src="ref-tate"),
            P("Simple, functional design without excess ornament or imitation of past styles", "concept", src="ref-tate"),
            P("Plant forms and nature treated as flat, repeating pattern", "geometry", src="ref-tate"),
            P("Truth to material, structure and function: let the material show", "texture", src="ref-wikipedia"),
            P("Designing and making stay together: work without division of labour", "concept", src="ref-vam"),
            P("Medieval art as the model for simpler, better design", "concept", src="ref-vam"),
        ],
        "avoid": [
            "copying specific Morris & Co. wallpaper or textile designs",
            "fake hand-made texture used as decoration",
            "Victorian excess ornament and imitation of past styles",
            "small text over dense pattern",
        ],
        "originality": {"mode": "transformative", "constraints": [
            "draw new patterns from observed plants rather than redrawing historic ones",
            "show real materials and process; don't simulate them as surface decoration",
        ]},
        "confidence": {"overall": "medium", "rationale": "Three sources agree on the ideals, nature motifs and hand craft; colour rests on one sentence; typography and book design are not covered."},
        "references": [
            ref("ref-tate", "Arts and Crafts - Tate art term", "https://www.tate.org.uk/art/art-terms/a/arts-and-crafts", TATE),
            ref("ref-vam", "Arts and Crafts: an introduction - Victoria and Albert Museum (last updated 4 December 2026)", "https://www.vam.ac.uk/articles/arts-and-crafts-an-introduction"),
            ref("ref-wikipedia", "Arts and Crafts movement - Wikipedia", "https://en.wikipedia.org/wiki/Arts_and_Crafts_movement", WIKI_PARTIAL, WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Ukiyo-e
# V&A article read in full; Wikipedia read verbatim for the lead, early history, criticism
# and collections (the middle sections on production and style came back only as a summary).
PROFILES.append(b.profile(
    "movements", "ukiyo-e", "Ukiyo-e", "movement",
    "Japanese woodblock prints and paintings of the 'floating world' (17th-19th c.): strong outlines, colour laid in areas from separate blocks, beauties, actors and landscapes; central to Japonisme.",
    ["japanese", "woodblock", "printmaking", "outline", "flat-color", "edo", "landscape", "japonisme"],
    ["good", "good", "strong", "strong", "strong"],
    {"influenced": ["impressionism"]},
    era={"start": 1670, "end": 1900, "approximate": True,
         "label": "17th-19th centuries, earliest works in the 1670s (Wikipedia); the V&A dates the full-colour style to 1765 and its popularity to the late Meiji period"},
    aliases=["Pictures of the floating world", "Japanese woodblock prints", "Nishiki-e"],
    review_note="Two sources: V&A read in full; Wikipedia (featured article) read verbatim except its middle sections on production and style. Composition traits such as asymmetry and cropping appear only in the summarised part, so they are low confidence or left out. The Met essay returned 429.",
    dna={
        "visual_language": {
            "color": {
                "distribution": D("blocked_flat", "ref-wikipedia", "medium", "multiple woodblocks for colour areas from the 1740s; full colour from 'ten or more blocks' (1760s)"),
                "harmony": I(["polychromatic"], "low", "ref-vam", "full-colour 'brocade pictures' (nishiki-e)"),
            },
            "composition": {
                "hierarchy": I("clear_single_focus", "medium", "ref-wikipedia", "Kiyonobu and Ando 'discarded background detail' in favour of the figure"),
                "negative_space": I("high", "low", "ref-wikipedia", "figure prints without background detail"),
                "depth": I("shallow", "low", "ref-wikipedia", "Western geometric perspective was introduced from 1734, so depth varies by period"),
                "balance": I("asymmetrical", "low", note="asymmetry appears only in the summarised part of Wikipedia"),
            },
            "geometry": {
                "dominant_form": I("organic", "medium", "ref-vam", "figures, waves and landscapes"),
                "curvature": I("high", "low"),
            },
            "texture": {
                "surface": D("paper_print", "ref-wikipedia", "high", "printed by hand onto handmade paper"),
                "craft": D("handcrafted", "ref-vam", "high", "designer, block cutter and printer; designs carved into cherry-wood blocks"),
            },
        },
        "principles": [
            P("Strong outlines define forms; outlining became the dominant style", "geometry", src="ref-wikipedia"),
            P("Colour laid in separate areas, one woodblock per colour", "color", src="ref-wikipedia"),
            P("Subjects of urban pleasure and travel: beauties, actors, landscapes, folk tales, flora and fauna", "concept", src="ref-vam"),
            P("A team craft: publisher, designer, block cutter and printer", "texture", src="ref-vam"),
            P("The figure first: background detail can be left out", "composition", src="ref-wikipedia", conf="medium"),
            P("Pictures of the 'floating world': fleeting, pleasure-seeking city life", "concept", src="ref-wikipedia"),
        ],
        "avoid": [
            "copying specific prints, such as Hokusai's Great Wave",
            "orientalist pastiche: generic 'Japanese' motifs used as decoration",
            "imitation seals, signatures or Japanese text nobody on the team can read",
            "presenting a historical print genre as timeless 'Japanese design'",
        ],
        "originality": {"mode": "transformative", "constraints": [
            "apply the methods (outline, colour areas, the figure without background) to the client's own subjects",
            "real Japanese text only from a fluent source; no fake seals or signatures",
        ]},
        "confidence": {"overall": "medium", "rationale": "V&A and Wikipedia agree on subjects, the team process and colour built from blocks; composition rests on summarised text and is low confidence; the sources date the style differently."},
        "references": [
            ref("ref-wikipedia", "Ukiyo-e - Wikipedia", "https://en.wikipedia.org/wiki/Ukiyo-e", "featured article; lead, early history, criticism and collections read verbatim; the summarised middle sections are not relied on", WIKI_LICENSE),
            ref("ref-vam", "Japanese woodblock prints (ukiyo-e) - Victoria and Albert Museum (last updated 17 April 2024)", "https://www.vam.ac.uk/articles/japanese-woodblock-prints-ukiyo-e"),
        ],
    }))

# --------------------------------------------------------------- Psychedelic art
# Tate glossary read in full; Wikipedia read verbatim for the lead, origins and 1960s.
PROFILES.append(b.profile(
    "graphic-movements", "psychedelic-art", "Psychedelic Art", "graphic_movement",
    "1960s counterculture art and posters from San Francisco (c.1966-1972): saturated, clashing colour, swirling and kaleidoscopic patterns, distortion, and ornate, warped hand lettering.",
    ["psychedelic", "1960s", "counterculture", "posters", "swirling", "saturated", "hand-lettering", "symmetry"],
    ["good", "limited", "strong", "strong", "strong"],
    {"influenced_by": ["art-nouveau", "dada", "pop-art"], "related": ["op-art", "surrealism"]},
    era={"start": 1966, "end": 1972, "approximate": True,
         "label": "flourished c.1966-1972 (Wikipedia); the 1960s, San Francisco (Tate); revived in the 2000s"},
    aliases=["Psychedelia", "Psychedelic poster art"],
    review_note="Two sources: Tate read in full (short entry), Wikipedia read verbatim for its lead, origins and 1960s sections. Lettering and symmetry come from Wikipedia only, which carries a citations warning. The V&A page returned 404.",
    dna={
        "visual_language": {
            "color": {
                "saturation": D("very_high", "ref-wikipedia", "high", "'richly saturated colors in glaring contrast'; Tate: 'Day-glo and anti-naturalistic'"),
                "contrast": D("very_high", "ref-wikipedia", "high", "'bright and/or highly contrasting colors'"),
                "harmony": I(["polychromatic"], "medium", "ref-tate"),
            },
            "composition": {
                "balance": D("symmetrical", "ref-wikipedia", "medium", "'strongly symmetrical composition'"),
                "rhythm": I("flowing", "medium", "ref-tate", "'swirling patterns'"),
                "density": I("very_high", "medium"),
                "depth": I("layered_collage", "low", "ref-wikipedia", "'morphing of objects, themes, and/or collages'"),
            },
            "geometry": {
                "dominant_form": D("organic", "ref-tate", "medium", "'swirling patterns'"),
                "primitives": D(["spiral", "circle", "whiplash_curve"], "ref-wikipedia", "medium", "spirals and concentric circles are documented; whiplash curves are BeHim's link to the documented Art Nouveau influence"),
                "curvature": I("very_high", "medium"),
                "repetition": I("high", "medium", "ref-wikipedia", "kaleidoscopic, fractal or paisley patterns"),
                "complexity": I("very_high", "medium"),
            },
            "typography": {
                "applicable": True,
                "classification": D(["hand_lettered", "decorative"], "ref-wikipedia", "high", "'elaborately ornate lettering'; hand-lettering"),
                "expressiveness": D("very_high", "ref-wikipedia", "high", "warping and transposition of positive and negative spaces"),
                "orientation": I("on_path", "low", note="lettering warped to fill shapes"),
            },
            "texture": {
                "craft": I("handcrafted", "medium", "ref-wikipedia", "hand-drawn posters and lettering; light shows of oil and dye on overhead projectors"),
            },
            "motion": {
                "applicable": True,
                "character": I("fluid_organic", "low", "ref-wikipedia", "light shows 'pulsed in rhythm to the music'"),
                "reduced_motion": I("static_equivalent", "high"),
            },
        },
        "principles": [
            P("Saturated, anti-naturalistic colour in glaring contrast", "color", src="ref-wikipedia"),
            P("Swirling, kaleidoscopic, fractal or paisley patterns, with spirals and concentric circles", "geometry", src="ref-wikipedia"),
            P("Ornate hand lettering, warped to fill shapes, swapping positive and negative space", "typography", src="ref-wikipedia"),
            P("Strong symmetry and morphing forms", "composition", src="ref-wikipedia", conf="medium"),
            P("Images refer to altered states of consciousness", "concept", src="ref-tate"),
            P("Borrows from Art Nouveau, Victoriana, Dada and Pop Art", "concept", src="ref-wikipedia"),
        ],
        "avoid": [
            "copying specific concert posters or the lettering of Griffin, Mouse and Kelley, Moscoso or Wilson",
            "drug references the client hasn't asked for",
            "warped, illegible lettering for essential information such as dates, prices and buttons",
            "flashing or pulsing animation: photosensitivity risk; respect reduced motion",
            "vibrating colour pairs behind body text",
        ],
        "originality": {"mode": "transformative", "constraints": [
            "draw new lettering for each piece instead of tracing period alphabets",
            "keep a plain, legible version of all essential information next to the ornate display",
        ]},
        "confidence": {"overall": "medium", "rationale": "Tate and Wikipedia agree on San Francisco, saturated colour and swirling patterns; lettering and symmetry rest on Wikipedia, which is flagged for missing citations."},
        "references": [
            ref("ref-tate", "Psychedelic art - Tate art term", "https://www.tate.org.uk/art/art-terms/p/psychedelic-art", TATE),
            ref("ref-wikipedia", "Psychedelic art - Wikipedia", "https://en.wikipedia.org/wiki/Psychedelic_art", WIKI_PARTIAL, WIKI_LICENSE),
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
