"""Source of truth for library batch 3 (Style DNA JSON). Sources consulted 2026-12-04.

Run:  python tools/library_src/batch3.py
Reuses the helpers from batch1.py / batch2.py.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch1 as b  # noqa: E402
from batch1 import D, I, P, LIB, ROOT, TATE, WIKI_LICENSE  # noqa: E402
from batch2 import ref, creator  # noqa: E402

ACCESSED = "2026-12-04"
IDS = ["renaissance", "expressionism", "abstract-expressionism", "cubism", "biomorphism",
       "alphonse-mucha", "skeuomorphism", "glassmorphism", "collage"]
b.REVIEWED_BY_PROFILE.update({pid: ACCESSED for pid in IDS})

PROFILES = []

# --------------------------------------------------------------- Renaissance
PROFILES.append(b.profile(
    "movements", "renaissance", "Renaissance", "movement",
    "European revival of classical art (c.1400-1600): naturalistic, three-dimensional figures, linear perspective and systematic study of light.",
    ["classical", "naturalism", "perspective", "proportion", "humanism", "15th-century"],
    ["limited", "good", "good", "good", "strong"],
    {"influenced": ["baroque"], "uses_technique": ["chiaroscuro"]},
    era={"start": 1400, "end": 1600, "approximate": True, "label": "Italy from c.1400 (Wikipedia: 1350-1620); High Renaissance c.1500-1530"},
    aliases=["Early Renaissance", "High Renaissance"],
    dna={
        "visual_language": {
            "composition": {
                "depth": D("deep_perspective", "ref-wikipedia", "medium", "systematic linear perspective (Piero); illusionistic architectural space (Mantegna)"),
                "balance": I("symmetrical", "low"),
                "structure": I(["central_axis"], "low"),
            },
            "geometry": {
                "proportion_system": I("classical_canon", "medium", "ref-wikipedia", "correct proportion contrasted with medieval hierarchical scale"),
                "dominant_form": I("mixed", "low"),
            },
            "texture": {
                "surface": I("painterly", "medium"),
                "craft": D("handcrafted", "ref-wikipedia", "medium", "fresco, tempera, then oil adopted in Italy c.1475"),
            },
            "lighting": {
                "applicable": True,
                "shadow": I("soft_modeled", "medium", "ref-wikipedia", "light modelling for volume; chiaroscuro and sfumato only in the summarised portion"),
                "quality": I("soft", "low"),
            },
        },
        "principles": [
            P("Naturalistic, solid, three-dimensional figures", "concept", src="ref-wikipedia"),
            P("Linear perspective builds a coherent illusionistic space", "composition", src="ref-wikipedia"),
            P("Classical antiquity combined with contemporary scientific knowledge", "concept", src="ref-wikipedia"),
            P("Light is studied systematically to model form", "lighting", src="ref-wikipedia"),
        ],
        "avoid": ["medieval hierarchical scale", "flat gold-ground space (unless deliberately Northern)", "recreating specific masterpieces such as the Last Supper or Mona Lisa"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "medium", "rationale": "Tate and the National Gallery define the period; visual traits rest on Wikipedia's verbatim sections."},
        "references": [
            ref("ref-tate", "Renaissance | Tate", "https://www.tate.org.uk/art/art-terms/r/renaissance", TATE),
            ref("ref-wikipedia", "Renaissance art - Wikipedia", "https://en.wikipedia.org/wiki/Renaissance_art", license_=WIKI_LICENSE),
            ref("ref-nationalgallery", "Renaissance | Glossary | National Gallery, London", "https://www.nationalgallery.org.uk/paintings/glossary/renaissance"),
        ],
    }))

# --------------------------------------------------------------- Expressionism
PROFILES.append(b.profile(
    "movements", "expressionism", "Expressionism", "movement",
    "Early-20th-century German-centred movement expressing inner emotion through distorted forms, intense non-naturalistic colour and free, textured paint.",
    ["emotional", "distortion", "intense-color", "gestural", "german", "20th-century"],
    ["limited", "good", "strong", "good", "strong"],
    {"influenced": ["abstract-expressionism"], "contrasts_with": ["impressionism"]},
    era={"start": 1905, "end": 1933, "approximate": True, "label": "Die Brucke 1905, Der Blaue Reiter 1911; predominant 1910-1930"},
    dna={
        "visual_language": {
            "color": {
                "saturation": D("very_high", "ref-tate", "high", "intense, non-naturalistic colour"),
                "temperature": I("mixed", "low"),
                "contrast": I("high", "medium"),
            },
            "composition": {"balance": I("dynamic_diagonal", "low"), "hierarchy": I("clear_single_focus", "low")},
            "geometry": {"angularity": I("high", "low", "ref-tate", "distorted forms"), "dominant_form": I("organic", "low")},
            "texture": {
                "surface": D("painterly", "ref-tate", "high", "free brushwork; paint applied generously and highly textured"),
                "intensity": I("very_high", "medium"),
                "craft": D("handcrafted", "ref-tate"),
            },
        },
        "principles": [
            P("Express subjective emotion and inner experience over physical reality", "concept", src="ref-tate"),
            P("Distort form for emotional effect", "geometry", src="ref-wikipedia"),
            P("Intense, non-naturalistic colour", "color", src="ref-tate"),
            P("Free, generous, highly textured paint handling", "texture", src="ref-tate"),
        ],
        "avoid": ["polite naturalism", "decorative prettiness with no feeling", "recreating specific Munch, Kirchner or Schiele works"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "medium", "rationale": "Tate gives clear visual traits; the movement is 'notoriously difficult to define' (Wikipedia)."},
        "references": [
            ref("ref-tate", "Expressionism | Tate", "https://www.tate.org.uk/art/art-terms/e/expressionism", TATE),
            ref("ref-wikipedia", "Expressionism - Wikipedia", "https://en.wikipedia.org/wiki/Expressionism", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Abstract Expressionism
PROFILES.append(b.profile(
    "movements", "abstract-expressionism", "Abstract Expressionism", "movement",
    "American post-war movement (1940s-1950s) of abstract yet emotional painting: gestural action painting and contemplative fields of single colour.",
    ["abstract", "gestural", "color-field", "new-york-school", "large-scale", "1950s"],
    ["good", "good", "strong", "good", "good"],
    {"influenced_by": ["surrealism", "expressionism", "cubism", "futurism", "bauhaus"], "influenced": ["pop-art", "minimalism"]},
    era={"start": 1943, "end": 1962, "approximate": True, "label": "1940s-1950s; dominance declined by the early 1960s"},
    aliases=["New York School", "Action painting", "Color field painting"],
    dna={
        "visual_language": {
            "color": {"distribution": D("dominant_field", "ref-tate", "medium", "colour-field strand: large areas of a single colour")},
            "composition": {"hierarchy": I("flat", "low", note="all-over composition appears only in the summarised portion"), "focal_points": I("none", "low")},
            "geometry": {"dominant_form": I("organic", "low"), "complexity": I("moderate", "low", note="ranges from busy action paintings to simple colour fields")},
            "texture": {
                "surface": D("painterly", "ref-tate", "high", "gestural brushstrokes; poured or trailed paint (Pollock)"),
                "craft": D("handcrafted", "ref-tate"),
                "intensity": I("high", "medium"),
            },
        },
        "principles": [
            P("Abstract yet expressive and emotional", "concept", src="ref-tate"),
            P("Gesture and an impression of spontaneity carry meaning", "texture", src="ref-tate"),
            P("Large fields of a single colour invite contemplation", "color", src="ref-tate"),
            P("Art drawn from the unconscious through automatism", "concept", src="ref-tate"),
        ],
        "avoid": ["fake 'splatter' textures used as decoration", "small timid scale", "recreating specific Pollock or Rothko works"],
        "originality": {"mode": "transformative", "constraints": ["choose one strand (action or colour field) per piece unless deliberately blending"]},
        "confidence": {"overall": "medium", "rationale": "Two very different strands; the label covers artists with very different styles (Wikipedia)."},
        "references": [
            ref("ref-tate", "Abstract expressionism | Tate", "https://www.tate.org.uk/art/art-terms/a/abstract-expressionism", TATE),
            ref("ref-wikipedia", "Abstract expressionism - Wikipedia", "https://en.wikipedia.org/wiki/Abstract_expressionism", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Cubism
PROFILES.append(b.profile(
    "movements", "cubism", "Cubism", "movement",
    "Paris movement (c.1907-1920s) showing several viewpoints at once through fragmented, interwoven planes; flatness over illusionistic depth.",
    ["fragmentation", "multiple-viewpoints", "geometric", "planes", "collage", "paris"],
    ["good", "good", "strong", "good", "strong"],
    {"influenced": ["futurism", "constructivism", "de-stijl", "art-deco"], "uses_technique": ["collage"]},
    era={"start": 1907, "end": 1925, "approximate": True, "label": "c.1907-08 onward; Analytical 1908/10-12, Synthetic c.1912-14"},
    aliases=["Analytical Cubism", "Synthetic Cubism"],
    dna={
        "visual_language": {
            "color": {
                "saturation": D("low", "ref-tate", "medium", "Analytical phase: muted blacks, greys, ochres; Synthetic phase brighter"),
                "temperature": I("warm", "low", "ref-tate", "ochres"),
            },
            "composition": {
                "depth": D("flat", "ref-tate", "high", "flatness of the canvas emphasised over illusion of depth"),
                "structure": D(["overlapping_layers"], "ref-tate", "medium", "interwoven planes and lines"),
            },
            "geometry": {
                "dominant_form": D("geometric", "ref-tate", "medium", "'geometric outlines, cubes' (Vauxcelles)"),
                "primitives": D(["fragmented_facet"], "ref-wikipedia"),
                "angularity": I("high", "medium"),
                "complexity": I("high", "medium"),
            },
            "texture": {"surface": D("patterned", "ref-wikipedia", "medium", "Synthetic phase: newspaper print and patterned paper")},
        },
        "principles": [
            P("Show several viewpoints of a subject at once", "composition", src="ref-tate"),
            P("Break objects into planes and reassemble them", "geometry", src="ref-wikipedia"),
            P("Emphasise the flat picture surface instead of single-point perspective", "composition", src="ref-tate"),
            P("Bring real materials into the work through collage (Synthetic phase)", "texture", src="ref-tate"),
        ],
        "avoid": ["single fixed-viewpoint perspective", "faceting applied as a surface filter without a viewpoint idea", "recreating specific Picasso, Braque or Gris works"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "high", "rationale": "Core approach and phases documented by both sources; scholars dispute origins and the phase labels."},
        "references": [
            ref("ref-tate", "Cubism | Tate", "https://www.tate.org.uk/art/art-terms/c/cubism", TATE),
            ref("ref-wikipedia", "Cubism - Wikipedia", "https://en.wikipedia.org/wiki/Cubism", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Biomorphism
PROFILES.append(b.profile(
    "techniques", "biomorphism", "Biomorphism", "technique",
    "Abstract forms that evoke living things - plants and the body - used in 1930s art and in organic architecture and industrial design.",
    ["organic", "biomorphic", "abstract", "soft-forms", "nature", "organic-design"],
    ["good", "strong", "good", "good", "strong"],
    {"related": ["surrealism", "art-nouveau"]},
    era={"start": 1935, "end": None, "approximate": True, "label": "term from the 1930s (Grigson 1935); in design to the present"},
    aliases=["Biomorphic", "Organic design", "Biomorphic design"],
    dna={
        "visual_language": {
            "geometry": {
                "dominant_form": D("organic", "ref-tate"),
                "primitives": D(["blob"], "ref-wikipedia", "medium", "shapeless, vaguely spherical hints of biology"),
                "curvature": I("very_high", "high"),
                "angularity": I("very_low", "high"),
                "complexity": I("low", "medium", note="abstracted rather than literal"),
            },
            "composition": {"rhythm": I("flowing", "medium"), "balance": I("asymmetrical", "low")},
            "texture": {"intensity": I("low", "low", note="smooth continuous surfaces are BeHim's reading; not documented")},
        },
        "principles": [
            P("Abstract forms that evoke living forms without depicting them", "geometry", src="ref-tate"),
            P("Design elements modelled on natural shapes and patterns", "geometry", src="ref-wikipedia"),
            P("Nature can be a subtle reference rather than a literal one", "concept", src="ref-wikipedia"),
        ],
        "avoid": ["forcing natural shapes onto functional parts where they hurt use", "generic random 'blob' backgrounds", "recreating specific Arp, Miro or Hepworth works"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "medium", "rationale": "Definition well documented; colour, texture and lighting not covered."},
        "references": [
            ref("ref-tate", "Biomorphic | Tate", "https://www.tate.org.uk/art/art-terms/b/biomorphic", TATE),
            ref("ref-wikipedia", "Biomorphism - Wikipedia", "https://en.wikipedia.org/wiki/Biomorphism", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Alphonse Mucha
# Promoted from draft on 2026-12-04: Cambridge University Library blog read in full
# as an independent second source (it confirms pastels, halos and floral framing).
PROFILES.append(creator(b.profile(
    "creators", "alphonse-mucha", "Alphonse Mucha", "creator",
    "Czech painter and graphic artist (1860-1939), a leading Art Nouveau designer: tall theatre and advertising posters of women framed by halos and flowers, in mainly pastel colour.",
    ["art-nouveau", "poster", "illustration", "ornament", "pastel", "packaging", "czech"],
    ["limited", "good", "strong", "strong", "strong"],
    {"member_of": ["art-nouveau"]},
    era={"start": 1888, "end": 1939, "approximate": True, "label": "Paris from 1887/88; Gismonda poster 1894; Slav Epic 1912-1926"},
    review_note="Promoted 2026-12-04 with Cambridge University Library (read in full) as an independent second source. Line quality, lettering and print technique are still not documented by any source read; those traits stay low confidence or absent.",
    dna={
        "visual_language": {
            "color": {"saturation": D("low", "ref-cambridge", "high", "Cambridge: 'mainly pastel colours'; Wikipedia: delicate pastels in the Gismonda poster")},
            "composition": {
                "hierarchy": D("clear_single_focus", "ref-wikipedia", "medium", "rainbow-shaped arch behind the head focuses attention on the face"),
                "focal_points": I("single", "medium"),
                "structure": I(["central_axis", "framed_panels"], "low"),
                "density": I("high", "low", "ref-cambridge", "figures surrounded by halos or flower decorations"),
            },
            "geometry": {
                "primitives": D(["arc", "circle"], "ref-cambridge", "medium", "halos (Cambridge) and a halo-like arch (Wikipedia)"),
                "dominant_form": I("organic", "medium", "ref-cambridge", "flower decoration and figures in sensual poses"),
                "curvature": I("high", "low"),
            },
            "texture": {"craft": I("handcrafted", "medium", note="fine draftsmanship (Wikipedia)")},
        },
        "principles": [
            P("A halo or arch frames the figure and focuses attention on the face", "composition", src="ref-wikipedia"),
            P("The figure is surrounded by floral decoration that fills the frame", "geometry", src="ref-cambridge"),
            P("Mainly pastel colour, carried by fine draftsmanship", "color", src="ref-cambridge"),
            P("One decorative language spans posters, packaging, menus and interiors, erasing the line between fine and applied art", "concept", src="ref-cambridge", conf="medium"),
            P("Tall, life-size poster formats give the figure presence", "composition", src="ref-wikipedia", conf="medium"),
        ],
        "avoid": ["the 'Mucha woman with flowing hair' cliche", "recreating Gismonda or other specific posters", "pastel text that fails contrast"],
        "originality": {"mode": "transformative", "constraints": ["use the framing device, floral surround and draftsmanship, never a recognisable Mucha figure or panel layout; prefer the art-nouveau profile for general use"]},
        "confidence": {"overall": "medium", "rationale": "Two independent sources agree on pastels, halos and floral framing; line, lettering and print technique are undocumented here."},
        "references": [
            ref("ref-wikipedia", "Alphonse Mucha - Wikipedia", "https://en.wikipedia.org/wiki/Alphonse_Mucha", license_=WIKI_LICENSE),
            ref("ref-wikipedia-slav-epic", "The Slav Epic - Wikipedia", "https://en.wikipedia.org/wiki/The_Slav_Epic", license_=WIKI_LICENSE),
            ref("ref-cambridge", "Alphonse Mucha, master of Art Nouveau - Cambridge University Library, European collections blog (Manuel del Campo, 2018)", "https://languagecollections-blog.lib.cam.ac.uk/2018/01/25/alphonse-mucha-master-of-art-nouveau/"),
        ],
    }), living=False, born=1860, died=1939, disciplines=["painting", "illustration", "poster design", "decorative art"]))

# --------------------------------------------------------------- Skeuomorphism
PROFILES.append(b.profile(
    "digital-styles", "skeuomorphism", "Skeuomorphism", "digital_style",
    "Interface style borrowing real-world objects - realistic textures, shadows and gradients - to make digital tools familiar; dominant until c.2013.",
    ["web", "ui", "realistic", "3d", "texture", "metaphor"],
    ["good", "limited", "limited", "poor", "good"],
    {"contrasts_with": ["flat-design"], "related": ["glassmorphism"]},
    era={"start": 1980, "end": 2013, "approximate": True, "label": "GUI convention since the 1980s; mainstream style until iOS 7 (2013)"},
    aliases=["Skeuomorphic design", "Realism (UI)"],
    dna={
        "visual_language": {
            "color": {"distribution": D("gradient_continuous", "ref-nngroup", "medium", "gradients for a 3D effect")},
            "composition": {"depth": D("shallow", "ref-nngroup", "medium", "three-dimensional effect from shadows and gradients")},
            "texture": {"surface": D("photographic", "ref-nngroup", "medium", "realistic textures such as leather, wood, paper"), "intensity": I("high", "medium"), "craft": I("digital", "high")},
            "lighting": {"applicable": True, "shadow": D("soft_modeled", "ref-nngroup"), "highlight": I("broad", "low")},
        },
        "principles": [
            P("Real-world metaphors make a new interface feel familiar", "concept", src="ref-nngroup"),
            P("Realistic textures, shadows and gradients create a 3D effect", "texture", src="ref-nngroup"),
            P("Physical cues work as signifiers that help users learn", "concept", src="ref-wikipedia"),
        ],
        "avoid": ["clunky physical-mimicry interactions (e.g. tilting a phone to choose options)", "ornate textures that clutter and slow loading", "analog gauges where precision matters"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "high", "rationale": "Definition, history, benefits and drawbacks documented by both sources."},
        "references": [
            ref("ref-wikipedia", "Skeuomorph - Wikipedia", "https://en.wikipedia.org/wiki/Skeuomorph", license_=WIKI_LICENSE),
            ref("ref-nngroup", "Skeuomorphism - NN/g (Megan Chan, 2024)", "https://www.nngroup.com/articles/skeuomorphism/"),
        ],
    }))

# --------------------------------------------------------------- Glassmorphism
PROFILES.append(b.profile(
    "digital-styles", "glassmorphism", "Glassmorphism", "digital_style",
    "UI style (named 2020) of frosted-glass layers: translucency and background blur for depth, thin light borders, over vivid colour gradients.",
    ["web", "ui", "translucent", "blur", "frosted-glass", "2020s"],
    ["strong", "limited", "limited", "poor", "limited"],
    {"related": ["skeuomorphism", "flat-design"]},
    era={"start": 2020, "end": None, "approximate": False, "label": "term coined 2020; precursors Windows Aero; Liquid Glass 2025"},
    aliases=["Frosted glass UI", "Acrylic material", "Liquid Glass"],
    dna={
        "visual_language": {
            "color": {
                "distribution": D("gradient_continuous", "ref-wikipedia", "medium", "distinct colour gradients behind surfaces"),
                "saturation": D("high", "ref-wikipedia", "medium", "vibrant colours"),
            },
            "composition": {"depth": D("shallow", "ref-nngroup", "high", "translucency levels create depth between layers")},
            "geometry": {"curvature": D("moderate", "ref-wikipedia", "medium", "rounded edges")},
            "texture": {"surface": D("glossy_digital", "ref-nngroup", "high", "frosted glass: opacity plus background blur"), "craft": I("digital", "high")},
            "lighting": {"applicable": True, "quality": D("soft", "ref-wikipedia", "medium"), "highlight": I("broad", "low", "ref-nngroup", "gradient fill mimics light reflecting off glass")},
        },
        "principles": [
            P("Translucency and background blur separate foreground from background", "texture", src="ref-nngroup"),
            P("A thin light stroke and subtle gradient suggest a glass edge", "geometry", src="ref-nngroup"),
            P("More transparent surfaces read as closer to the user", "composition", src="ref-wikipedia"),
            P("Text must meet contrast requirements; respect reduce-transparency settings", "concept", src="ref-nngroup"),
        ],
        "avoid": ["text over busy, unblurred backgrounds", "glass on every surface", "custom blur materials where the platform already provides one"],
        "originality": {"mode": "transformative"},
        "confidence": {"overall": "high", "rationale": "Mechanics and accessibility guidance documented by NN/g; history by Wikipedia."},
        "references": [
            ref("ref-nngroup", "Glassmorphism: Definition and Best Practices - NN/g (Megan Brown, 2024)", "https://www.nngroup.com/articles/glassmorphism/"),
            ref("ref-wikipedia", "Glassmorphism - Wikipedia", "https://en.wikipedia.org/wiki/Glassmorphism", license_=WIKI_LICENSE),
        ],
    }))

# --------------------------------------------------------------- Collage
PROFILES.append(b.profile(
    "techniques", "collage", "Collage", "technique",
    "Assembling paper, photographs, fabric and other fragments onto a support so that juxtaposed parts form a new whole; photomontage uses photographs.",
    ["collage", "photomontage", "juxtaposition", "mixed-media", "layering", "fragments"],
    ["good", "good", "strong", "strong", "strong"],
    {"related": ["cubism", "surrealism", "pop-art", "constructivism"]},
    era={"start": 1912, "end": None, "approximate": True, "label": "artists' technique from the early 20th century (earlier precedents disputed)"},
    aliases=["Papier colle", "Photomontage"],
    dna={
        "visual_language": {
            "composition": {
                "depth": D("layered_collage", "ref-tate"),
                "structure": D(["overlapping_layers"], "ref-wikipedia", "medium", "assembly of different forms"),
                "balance": I("asymmetrical", "low"),
            },
            "geometry": {"dominant_form": I("mixed", "medium"), "complexity": I("high", "medium")},
            "texture": {
                "craft": D("handcrafted", "ref-tate", "high", "paper, photographs, fabric and ephemera stuck to a support"),
                "surface": I("paper_print", "medium"),
                "intensity": I("high", "medium"),
            },
        },
        "principles": [
            P("Disparate fragments are assembled into a new whole", "composition", src="ref-wikipedia"),
            P("Juxtaposition of recognisable elements creates new meaning", "concept", src="ref-wikipedia"),
            P("Real materials and ephemera enter the work", "texture", src="ref-tate"),
            P("Photomontage recombines photographs, often as commentary", "concept", src="ref-tate-photomontage"),
        ],
        "avoid": ["using copyrighted photos or magazine imagery without rights", "random scrapbook layering with no idea", "recreating specific Hoch, Heartfield or Hamilton works"],
        "originality": {"mode": "transformative", "constraints": ["source fragments only from the client's own assets, licensed stock, public-domain material or newly made elements"]},
        "confidence": {"overall": "high", "rationale": "Definition, materials and history documented by Tate and Wikipedia."},
        "references": [
            ref("ref-tate", "Collage | Tate", "https://www.tate.org.uk/art/art-terms/c/collage", TATE),
            ref("ref-wikipedia", "Collage - Wikipedia", "https://en.wikipedia.org/wiki/Collage", "page carries a 'needs more citations' banner", WIKI_LICENSE),
            ref("ref-tate-photomontage", "Photomontage | Tate", "https://www.tate.org.uk/art/art-terms/p/photomontage", TATE),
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
