# Art Direction: "Night Shift" editorial illustration (BeHim example)

> The publication and article are **fictional**. Style DNA:
> `night-shift-light` v1.1.0, a blend of `chiaroscuro` (65%) and
> `impressionism` (35%), manually bounded (see `style-dna.json`).

## Capability check
No image-generation tool was connected in the session that produced this
example. Per `engines/art-direction/ENGINE.md`, BeHim therefore delivers:

1. this direction document
2. an SVG value and colour study (`value-study.svg`)
3. a provider-neutral prompt pack (below)

**No final illustration was generated or inspected.**

## Message
A feature about the people who bake the neighbourhood's bread before dawn.
Readers should feel the **quiet intensity and warmth of work done while
everyone sleeps**: respect, not romance.

**Format:** a portrait 4:5 opener (e.g. 2000×2500 px). The upper-left
quarter stays dark and quiet for the headline.

## Concept routes
1. **"The only light on the street"** *(chosen)*. The oven mouth is the
   single light source. It catches the baker's hands and a peel of loaves,
   and everything else falls into darkness. A cool pre-dawn window marks the
   hour.
2. **"Flour constellation."** A top-down view of a dark work table, where
   flour dust and dough form a star map lit by one lamp. Strong idea, but
   less human.
3. **"Clock and crust."** A close-up of crust cracking under the light, with
   a wall clock at 4:10 in deep shadow. Rejected because the clock motif is
   a cliché.

## Execution direction
| Aspect | Direction | From DNA |
|---|---|---|
| **Viewpoint** | **Low angle from just beside the oven mouth, looking up past the loaves to the baker.** (The SVG study shows the value plan side-on; final art must use this unusual angle.) | impressionism: ordinary subject from an unusual angle |
| **Focal point** | The baker's hands and the front loaf. The largest value contrast sits here | chiaroscuro: single focus, contrast directs attention |
| **Eye path** | Lit hands → loaves → rim-lit edge of face → cool window → headline zone | visual hierarchy |
| **Value plan** | About 70% near-black field, 20% umber mid-tones, 8% warm lit zone, 2% cool window | low_key, very_high tonal range |
| **Light** | One hard, warm source from the oven at lower left. Deep shadows. Sparse specular points on flour dust and crust. No fill light | tenebrism |
| **Colour** | Saturated broken colour **only inside the lit zone**: oven glow `#E9A23B` and flour light `#F6E3B4`, with umber `#3A2A20` shadows, a dark field `#14110F`, and the window `#4B6A73` | bounded impressionist colour |
| **Texture and medium** | Visible broken brushwork in the lit zone; strokes follow form. The dark zones are smoother and quieter | painterly, high intensity |
| **Form** | Organic, believable anatomy and objects. Detail concentrated at the focal point | organic, high complexity at focus only |
| **People** | A specific, working person: a flour-dusted apron, forearms, a concentrated expression. Not a mascot, and not a stereotype | brief's avoid list |

## Avoid
- teal-and-orange grading by default
- glossy, over-rendered skin
- romanticised "rustic baker" stereotypes
- a centred, symmetrical "epic" pose
- lens-flare and floating-particle clichés (the dust stays sparse and is
  motivated by flour)
- recreations of specific tenebrist paintings

## Prompt pack (provider-neutral)
```
CONCEPT: The oven is the only light on the street — a baker at 4 a.m.
SUBJECT & ACTION: A baker slides a wooden peel of three loaves out of a deck oven; flour dust hangs in the light; concentrated, tired, focused expression.
COMPOSITION: Portrait 4:5. Low viewpoint beside the oven mouth looking up past the loaves to the baker. Focal point: hands and front loaf in the lower-left third. Upper-left quarter left dark and empty for a headline.
LIGHT: Single hard warm light from the oven at lower left; deep black shadows; no fill light; sparse bright highlights on crust and flour dust; faint warm rim light on the side of the face.
PALETTE: near-black #14110F field (~70%), umber #3A2A20 mid-tones (~20%), oven glow #E9A23B and flour light #F6E3B4 only in the lit zone (~8%), one small cool pre-dawn window #4B6A73 at upper right (~2%).
TEXTURE/MEDIUM: Painterly; visible broken brushstrokes in the lit area following the form; smoother, quieter darks.
FORM: Natural anatomy, real working clothes, believable bakery equipment; detail concentrated at the hands and loaves.
AVOID: teal-and-orange grading, glossy over-rendered skin, centred symmetrical pose, lens flare, heavy floating particles, rustic-baker stereotype, any recognisable existing painting composition, any text or logos in the image.
FORMAT: 2000x2500 px, keep top-left 40% x 30% quiet for headline.
```
The pack contains no artist names, trademarks or real people.

## Before using an external image tool
Sending the prompt to an image service shares this brief with that
provider. BeHim asks for approval first. Check that provider's terms
regarding commercial use of outputs.
