# A page designed as a picture (mockup first)

The image model designs the page: the art, the layout and the look of the interface, all at once, so they agree.
BeHim rebuilds that picture as a real website: real words, links, keyboard and screen-reader support, measured
contrast, and a layout that holds from a phone to a wide screen. Image models are good at the look and bad at
text and structure; BeHim does the part they do badly (D-025).

## 1. The prompts

```bash
python mockup_brief.py --content content.json --master gustav-klimt --headline "Bread / *baked* / at dawn" --lead "..."
python mockup_brief.py --content content.json --style "moody oil painting, candle light" --out .behim/in
```

- The words come from `content.json` (the brief's facts, `schemas/page-content.schema.json`). Image models
  misspell long text, so the headline is at most 48 characters ('/' breaks a line, `*word*` is the accent), the
  short line under it at most 90, and each menu, button or card label at most 22. The page uses the same words.
- The look comes from a master's painting block (`--master`), the user's own words (`--style`), or both.
- Write `--subject` yourself from the brief's world (the trade, the place, the materials), never an artist or a
  work. A protected or living artist is never named, and the script refuses a brief that names one.
- `kit/mockup-rules.json` adds BeHim's rules to every prompt, then the owner's (`"owner"`; last, so they win).
- `--layout hero-cards` (headline left, glass cards along the bottom) or `hero-centre`. `--no-phone` drops the
  phone painting.

The brief has up to three prompts for **one chat, in order**: `mockup` (the whole page, 1536x1024), `clean` (an
edit of the mockup with every word, button, card and icon removed) and `phone` (the painting recomposed for a
tall screen, no words; optional).

## 2. The pictures

```bash
python imagegen.py --status                                             # is Cloudflare connected?
python imagegen.py --brief .behim/in/brief.json --provider cloudflare  # free, in the background
python imagegen.py --brief .behim/in/brief.json                        # manual: writes PROMPTS.md, free
python imagegen.py --brief .behim/in/brief.json --provider openai --dry-run
python imagegen.py --check .behim/in
```

- **Cloudflare (the default once connected).** Free: Workers AI's free plan, FLUX.2 [klein] 4B, about 156 of
  the 10,000 daily neurons per picture; BeHim stops at 9,000 a day. It makes only `mockup` (from the brief's
  `short` prompt, which keeps the same words), so `mockup.py` paints the words out itself and reflows the art
  for phones. If the picture isn't a web page with a calm headline area, make it again with a new `--seed`, at
  most twice; then compose the page with the master's drawn art instead. The user connects Cloudflare once with
  `imagegen.py --setup cloudflare` **in their own terminal**: never ask for the token in chat.
  `--model flux-3-image-klein` (newer, same connection) is **paid**, about $0.011 a picture from the user's
  AI Gateway credits: use it only when the user asks for it or agrees to the price, with `--yes-charge`. If
  `--status` says the chosen model is paid, ask before running it.
- **Not connected:** compose the page with the master's drawn art (`compose.py`), and say in one line that
  connecting Cloudflare gives painted pages.
- **Manual.** The user pastes each prompt from `PROMPTS.md` into ChatGPT or any image tool and saves
  `mockup.png`, `clean.png` and `phone.png` into the folder. Nothing is installed, sent or paid for.
- **An image API** (`--provider openai` or `gemini`) uses the user's own key from the environment
  (`OPENAI_API_KEY`, `GEMINI_API_KEY` or `GOOGLE_API_KEY`) and **charges the user's account for each picture**.
  Show the `--dry-run` first, say plainly that it costs money and roughly how much, and add `--yes-charge` only
  after the user says yes in this conversation. Never ask for a key in chat, never write one to a file.
- **Look at every picture before going on.** Make it again if there is a real logo, a face you recognise, or a
  signature; if the clean copy still shows any interface or has redrawn the painting; or if the headline area is
  busy. From a paid model or the user's own tool, also make it again if a word is misspelled or there is text
  nobody asked for. From the free Cloudflare model, expect misspelled and stray words (seen in every test picture
  on 2026-12-06): the page uses the content's words anyway, so judge the layout (a calm headline area, the
  headline, line, button, menu and cards where the prompt put them) and `erase` the rest.

## 3. The layout

Look at the mockup and write `layout.json`: what each piece of the interface is and where it sits. The words are
the page's real words from the content, **never read off the picture** (it may misspell them).

```bash
python mockup.py find --mockup .behim/in/mockup.png --clean .behim/in/clean.png    # candidate boxes, in reading order
```

```json
{
  "schema": "behim.layout/1",
  "mockup": "mockup.png", "clean": "clean.png", "phone": "phone.png", "content": "content.json",
  "lang": "en", "title": "Page title", "description": "One sentence.", "alt": "What the picture shows.",
  "nav": {"font": "sans",
          "logo": {"text": "Brand", "box": [158, 14, 336, 72], "font": "script"},
          "links": [{"text": "Home", "box": [572, 24, 650, 58], "href": "#top", "current": true, "underline_box": [583, 61, 635, 64]}],
          "right": [{"kind": "icon", "icon": "search", "box": [1287, 25, 1326, 62]},
                    {"kind": "button", "text": "Contact", "box": [1357, 19, 1474, 65], "text_box": [1376, 28, 1456, 57], "href": "#contact"}]},
  "hero": [{"role": "h1", "font": "serif", "lines": [{"text": "The", "box": [168, 150, 310, 226]},
                                                    {"text": "Surreal", "box": [158, 222, 440, 302], "italic": true}]},
           {"role": "lead", "font": "sans", "lines": [{"text": "One short line.", "box": [160, 392, 456, 421]}]},
           {"role": "button", "text": "Start", "box": [166, 479, 391, 532], "text_box": [186, 488, 340, 524], "arrow_box": [346, 498, 367, 515], "href": "#start"}],
  "card_font": "serif",
  "cards": [{"box": [108, 883, 526, 980], "thumb": [137, 897, 244, 962], "title": {"text": "Artworks", "box": [262, 906, 378, 952]},
             "arrow_box": [481, 920, 504, 941], "href": "#artworks"}]
}
```

- A box is `[x0, y0, x1, y1]` in the mockup's own pixels. A text box holds one line's letters with a few pixels of
  room and none of the next line's letters. Buttons give the whole pill (`box`) and the words (`text_box`). Give a
  link's `underline_box` only where the mockup draws an underline.
- Roles: `eyebrow`, `h1` (exactly one), `lead`, `text`, `button`. Font groups: `serif`, `sans`, `script`, `mono`.
  Icons: arrow, search, menu, cart, user, heart, play, close, mail, globe, bag.
- `"erase"`: things the picture shows that the page doesn't use, painted out of the art and never rebuilt: a
  garbled extra line (a box: only its letters go), an empty card or a made-up logo mark
  (`{"box": [...], "shape": true, "radius": 14}`: the whole shape goes). Without a clean copy, `mockup.py find`
  can't run: give rough boxes and let the build measure the letters inside them. Where an erased line sat between
  two lines of the headline (or any hero text), the lines above it move down to the picture's own line spacing,
  so no hole is left. The lead, the button and the cards stay where they are.
- A menu bar the model painted into the picture (a solid band across the top) is found by the build. On phones
  the words start below it.
- **What the picture left out.** Give every menu link and card the content has, even when the picture shows
  fewer. A link or a card title with no `box` is one the picture left out. For an added link, BeHim spaces the
  whole menu again, evenly, round the picture's menu centre. An added title sits in its card the way the
  nearest shown title sits in its own. For a card the picture doesn't draw at all, give the card's `box` where
  it belongs in the row. These lines are placed, not matched: `build-report.json` lists them under `placed`,
  and the "within N px" figure counts only the lines the picture shows.
- Line sizes come from the picture's letters, but letter spacing stays readable: where the picture's word is
  narrower than the real one, the letters get smaller rather than squeezed. Menu links share one size and weight.
- Every `#id` a link points to becomes a section below the hero, from `content.json`. One with no content gets a
  plainly marked placeholder to fill in; BeHim never invents the copy.

## 4. The build

```bash
python mockup.py build .behim/in/layout.json --out site/ [--content content.json]
```

In the system's Chrome or Edge it: uses the clean copy if it really matches the mockup outside the interface
(else paints the words out of the mockup); fits about a hundred free Google Fonts to every line and picks, per
font group, the family whose letters overlap the mockup's best; samples the colours; writes `index.html` and
`style.css` with everything placed in the picture's own grid and a reflowed phone layout; screenshots the page
and corrects each line's size, spacing and position until its letters land on the mockup's; then runs
`browser_check.py`. The font fit is cached next to the mockup, so a rebuild after a layout fix is quick.

Before saying the page matches, **look at `site/shots/board.png`** (the mockup beside the rebuilt page) and the
phone screenshot. `build-report.json` gives the chosen fonts, each line's remaining error in pixels and whether
the check passed. The font is the nearest free family, not the model's own (it has none).

One run makes one landing page. Each extra page is a new brief for now.
