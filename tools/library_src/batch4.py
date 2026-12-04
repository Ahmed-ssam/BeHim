"""Source of truth for library batch 4 (Style DNA JSON). Sources consulted 2026-12-04.

Run:  python tools/library_src/batch4.py
Reuses the helpers from batch1.py / batch2.py (D = documented, I = inference, P = principle).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch1 as b  # noqa: E402
from batch1 import D, I, P, LIB, ROOT  # noqa: E402
from batch2 import ref  # noqa: E402

ACCESSED = "2026-12-04"
IDS = ["postmodern-design"]
b.REVIEWED_BY_PROFILE.update({pid: ACCESSED for pid in IDS})

PROFILES = []

# --------------------------------------------------------------- Postmodern design
# Sources read in full: V&A "What is Postmodernism?" and the open textbook chapter
# "1.8 Post Modern" (CC BY 4.0). AIGA Eye on Design: article body read verbatim,
# the remainder of the page was not. Earlier attempts (batch 3) failed with 404s.
PROFILES.append(b.profile(
    "graphic-movements", "postmodern-design", "Postmodern Design", "graphic_movement",
    "Design reaction against modernist clarity (c.1970-1990): complexity and contradiction, vivid colour, theatrical exaggeration, layered and overlapping layouts, many mixed typefaces and broken grids.",
    ["postmodern", "layered", "collage", "mixed-typefaces", "new-wave", "anti-grid", "1980s"],
    ["good", "good", "strong", "strong", "good"],
    {"influenced_by": ["swiss-international-style"], "contrasts_with": ["swiss-international-style", "minimalism"],
     "related": ["memphis-design"], "uses_technique": ["collage"]},
    era={"start": 1970, "end": 1990, "approximate": True,
         "label": "c.1970-1990 (V&A); dominant look of the 1980s; California work 1975-1995 (LACMA via AIGA)"},
    aliases=["Postmodernism (design)", "New Wave typography", "Pacific New Wave"],
    review_note="Three sources: V&A and open textbook read in full; AIGA article body read verbatim. The V&A page covers objects and attitude, not typography; type traits rest on the textbook. Sources date the style differently.",
    dna={
        "visual_language": {
            "color": {
                "saturation": D("very_high", "ref-vam", "high", "'vivid colour'"),
                "harmony": I(["polychromatic"], "medium", "ref-vam", "vivid colour plus 'multi-colored inks' (AIGA)"),
                "distribution": I("scattered", "low", "ref-textbook", "colour as part of aggressive collage"),
            },
            "composition": {
                "structure": D(["overlapping_layers", "free_form"], "ref-textbook", "high", "layers and overlapping; 'a traditional grid is not used'"),
                "hierarchy": D("layered", "ref-textbook", "medium", "mixed typefaces break traditional hierarchy"),
                "alignment": D("free", "ref-textbook", "medium", "free-style compositions that do not conform to tradition"),
                "depth": D("layered_collage", "ref-textbook", "high", "geometric shapes layered with photographs; collage (also AIGA: Greiman flyer)"),
                "density": I("high", "medium", "ref-vam", "'complexity and contradiction' over clarity and simplicity"),
                "balance": I("asymmetrical", "medium"),
            },
            "geometry": {
                "dominant_form": I("mixed", "medium", "ref-textbook", "geometric shapes layered with photographs"),
                "primitives": D(["triangle", "circle", "line", "grid"], "ref-textbook", "low", "source says 'geometric shapes'; the specific primitives are BeHim's reading"),
                "complexity": I("high", "medium", "ref-vam"),
            },
            "typography": {
                "applicable": True,
                "classification": D(["sans_serif", "display", "decorative"], "ref-textbook", "medium", "many different typefaces mixed; specific classes are BeHim's reading"),
                "expressiveness": D("very_high", "ref-textbook", "high", "type treated 'as if it were a photograph' (Punk); letterforms changed for emphasis (AIGA)"),
                "orientation": I("mixed", "medium", "ref-textbook", "dramatic, non-traditional layouts"),
                "tracking": I("varied", "low"),
                "scale_contrast": I("very_high", "medium"),
            },
            "texture": {
                "surface": D("photographic", "ref-textbook", "medium", "experimental photography and collage; V&A also describes glossy, faked or distressed surfaces"),
                "craft": D("mixed", "ref-aiga", "medium", "early digital layouts and image manipulation combined with ink and folded paper"),
                "intensity": I("high", "medium"),
            },
        },
        "principles": [
            P("Complexity and contradiction replace modernist clarity and simplicity", "concept", src="ref-vam"),
            P("Layers overlap freely; a traditional grid is not used", "composition", src="ref-textbook"),
            P("Many typefaces mixed, breaking conventional typographic hierarchy", "typography", src="ref-textbook"),
            P("Vivid colour, theatricality and exaggeration: every element is a style statement", "color", src="ref-vam"),
            P("Collage and appropriation layer photographs, geometric shapes and type", "texture", src="ref-textbook"),
            P("New digital production tools are exploited openly rather than hidden", "concept", src="ref-aiga", conf="medium"),
        ],
        "avoid": [
            "imitating a specific designer's poster or a known record or magazine cover",
            "appropriating third-party images or logos without rights",
            "difficulty for its own sake in functional text, forms and navigation",
            "text over busy collage without a contrast check",
        ],
        "originality": {"mode": "transformative", "constraints": [
            "collage only from client, licensed or public-domain fragments",
            "keep layering and type-mixing for display; keep reading text plain and accessible",
        ]},
        "confidence": {"overall": "medium", "rationale": "Three sources agree on the anti-modernist attitude, vivid colour and layering; typography detail rests on one textbook chapter; dates differ between sources."},
        "references": [
            ref("ref-vam", "What is Postmodernism? - Victoria and Albert Museum (last updated 2024)", "https://www.vam.ac.uk/articles/what-is-postmodernism"),
            ref("ref-textbook", "1.8 Post Modern - Graphic Design and Print Production Fundamentals (Graphic Communications Open Textbook Collective; BCcampus; via Lumen Learning)", "https://courses.lumenlearning.com/suny-graphicdesign/chapter/1-8-post-modern/", license_="CC BY 4.0; paraphrased"),
            ref("ref-aiga", "How California Became a Haven for Postmodern Design - AIGA Eye on Design (Margaret Andersen, 2018)", "https://eyeondesign.aiga.org/how-california-became-a-haven-for-postmodernism/", "article body read verbatim; remainder of page not read"),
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
