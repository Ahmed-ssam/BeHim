#!/usr/bin/env python3
"""Static critic scan for web output: the Visual Critic's mechanical first pass.

Usage:
    python critic_scan.py page.html [more.html|styles.css ...] [--dna style-dna.json] [--brief brief.txt] [--json]

Local stylesheets linked from the HTML (<link rel="stylesheet" href="...">) and
<style> blocks are read automatically. Remote URLs are never fetched.

What it checks (each finding names its rule so the critic can confirm, accept
with a DNA reason, or reject it):
  A  accessibility in markup: lang, one h1, heading order, alt text, form
     labels, accessible names, landmarks, zoom, tabindex, vague link text
  C  CSS function: removed focus outlines, motion without reduced-motion,
     layout-property or 'all' transitions, infinite animation, too many font
     families, justified text, tiny type
  H  honesty: placeholder Latin, unverifiable numbers, ratings, testimonials,
     and claims about the client's product or terms that copy often invents
     (H04: "no card needed", guarantees, integrations, compliance, uptime).
     With --brief (the user's request saved as text), H04 skips claims the
     brief also makes; without it, every such claim is flagged for checking
  G  generic patterns (translation.md blocklist): purple-blue gradients,
     gradient text, emoji icons, uniform radius, framework-default greys,
     glass blur, blurred blobs, three-icon-card grids, hype copy
  D  DNA fidelity (needs --dna): off-palette colours (D01), centred text when
     the DNA is flush-left (D02), script or decorative faces the DNA does not
     name (D03), rounded corners when the DNA curvature is low (D04), looping
     motion when the DNA motion density is low (D05)

What it cannot do: see layout, rendering, computed contrast, responsive
behaviour, or whether a pattern is justified by the DNA. It is evidence for
core/critic.md, never a verdict on its own.

Exit codes: 0 no blocking findings, 1 blocking findings, 2 input error.
"""

from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

from behim_lib import InputError
from image_io import css_colours

SEVERITY_ORDER = {"B": 0, "M": 1, "m": 2}
MAX_BYTES = 5 * 1024 * 1024
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
GENERIC_FAMILIES = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "inherit", "initial",
                    "unset", "emoji", "math", "fangsong", "-apple-system", "blinkmacsystemfont", "ui-sans-serif",
                    "ui-serif", "ui-monospace", "ui-rounded"}
FRAMEWORK_GREYS = {"#6B7280", "#9CA3AF", "#4B5563", "#374151", "#D1D5DB", "#64748B", "#94A3B8", "#475569"}
LAYOUT_PROPS = r"\b(width|height|top|left|right|bottom|margin|padding|max-width|max-height)\b"
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\U0001F000-\U0001F2FF☀-☄☆-➿⭐⭕]")
STARS_RE = re.compile("[★☆]{3,}|\\b[45](\\.\\d)?\\s*(/\\s*5|stars?|-star)\\b", re.I)
STAT_RE = re.compile(r"\b\d[\d,.]*\s*(?:k|m|million|thousand)?\s*\+?\s*(?:users|customers|teams|companies|businesses|"
                     r"downloads|reviews|members|clients|installs)\b|\btrusted by\b|\b\d{2,3}\s*%\s*(?:faster|more|less|"
                     r"increase|growth|better|fewer|cheaper|uptime)\b|\baward[- ]winning\b|#1\b", re.I)
TESTIMONIAL_RE = re.compile(r"\b(CEO|CTO|COO|CMO|founder|co-founder|head of|VP|director)\b", re.I)
HYPE_RE = re.compile(r"\b(unlock|supercharge|seamless(?:ly)?|revolutioni[sz]e|next[- ]level|all[- ]in[- ]one|"
                     r"game[- ]changer|empower|effortless(?:ly)?|cutting[- ]edge|world[- ]class|streamline|"
                     r"skyrocket|10x)\b", re.I)
LOREM_RE = re.compile(r"\blorem ipsum\b|\bdolor sit amet\b", re.I)
VAGUE_LINKS = {"click here", "here", "read more", "learn more", "more", "this", "link"}
# Claims about the client's product or terms that copy often invents (H04). Each is flagged unless the
# brief makes the same claim or the text marks it as a placeholder to confirm.
PRODUCT_CLAIMS = [(label, [re.compile(p, re.I) for p in patterns]) for label, patterns in (
    ("payment terms", (r"\bno (?:credit )?card\b", r"\bcard (?:is )?not (?:required|needed)\b",
                       r"\bwithout a (?:credit )?card\b")),
    ("cancellation terms", (r"\bcancel (?:at )?any ?time\b", r"\bno (?:contracts?|commitment|lock-in)\b")),
    ("guarantee", (r"\bmoney[- ]back\b", r"\bguarantee[sd]?\b", r"\brisk[- ]free\b")),
    ("pricing promise", (r"\bfree forever\b", r"\bbefore (?:your|the) trial ends\b", r"\bno hidden (?:fees|costs)\b")),
    ("security or compliance", (r"\bSOC ?2\b", r"\bISO ?27001\b", r"\bGDPR[- ](?:compliant|ready)\b", r"\bHIPAA\b",
                                r"\bend-to-end encrypt\w*", r"\bbank[- ](?:grade|level)\b")),
    ("uptime or support", (r"\b\d{2}(?:\.\d+)?\s*% uptime\b", r"\b24/7\b", r"\bround[- ]the[- ]clock\b")),
    ("integration", (r"\bintegrates? with\b", r"\bimports? (?:from|your)\b", r"\bexports? (?:as|to)\b",
                     r"\bsyncs? with\b")),
    ("set-up time", (r"\bset ?up in (?:minutes|\d+)\b", r"\bin (?:under )?\d+ minutes\b")),
)]
CONFIRM_RE = re.compile(r"\[(?:confirm|to confirm|tbc|placeholder)\b", re.I)


def finding(rule, severity, dimension, file, line, message, fix):
    return {"rule": rule, "severity": severity, "dimension": dimension, "file": str(file), "line": line,
            "message": message, "fix": fix}


def read_text(path: Path) -> str:
    if not path.is_file():
        raise InputError(f"{path}: file not found")
    if path.stat().st_size > MAX_BYTES:
        raise InputError(f"{path}: larger than 5 MB")
    return path.read_text(encoding="utf-8", errors="replace")


# ------------------------------------------------------------------ HTML tree

class Node:
    __slots__ = ("tag", "attrs", "children", "parent", "line", "text")

    def __init__(self, tag, attrs, parent, line):
        self.tag, self.attrs, self.parent, self.line = tag, dict(attrs), parent, line
        self.children: list[Node] = []
        self.text: list[str] = []

    def iter(self):
        yield self
        for c in self.children:
            yield from c.iter()

    def all_text(self) -> str:
        parts = list(self.text)
        for c in self.children:
            parts.append(c.all_text())
        return " ".join(p for p in parts if p).strip()

    def ancestors(self):
        n = self.parent
        while n is not None:
            yield n
            n = n.parent


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {}, None, 1)
        self.cur = self.root
        self.styles: list[tuple[str, int]] = []   # (css, start line)
        self.inline: list[tuple[str, int]] = []   # style="" attributes
        self._in_style = False
        self._style_line = 0

    def handle_starttag(self, tag, attrs):
        line = self.getpos()[0]
        node = Node(tag, [(k, v or "") for k, v in attrs], self.cur, line)
        self.cur.children.append(node)
        if node.attrs.get("style"):
            self.inline.append((node.attrs["style"], line))
        if tag == "style":
            self._in_style, self._style_line = True, line
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.cur.tag == tag:
            self.cur = self.cur.parent

    def handle_endtag(self, tag):
        if tag == "style":
            self._in_style = False
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        if self._in_style:
            self.styles.append((data, self._style_line))
        elif self.cur.tag not in ("script",) and data.strip():
            self.cur.text.append(data.strip())


def accessible_name(node: Node, ids: dict[str, Node]) -> str:
    for attr in ("aria-label", "title"):
        if node.attrs.get(attr, "").strip():
            return node.attrs[attr].strip()
    if node.attrs.get("aria-labelledby"):
        return " ".join(ids[i].all_text() for i in node.attrs["aria-labelledby"].split() if i in ids).strip()
    name = node.all_text()
    if not name:
        name = " ".join(n.attrs.get("alt", "") for n in node.iter() if n.tag == "img").strip()
    if not name:
        name = " ".join(n.all_text() for n in node.iter() if n.tag == "title").strip()  # inline SVG <title>
    return name


def scan_html(path: Path, text: str, brief: str | None = None) -> tuple[list[dict], list[tuple[str, int, Path]]]:
    tb = TreeBuilder()
    tb.feed(text)
    root = tb.root
    nodes = list(root.iter())
    ids = {n.attrs["id"]: n for n in nodes if n.attrs.get("id")}
    out: list[dict] = []
    f = path.name

    html = next((n for n in nodes if n.tag == "html"), None)
    if html is None or not html.attrs.get("lang", "").strip():
        out.append(finding("A01", "B", "accessibility", f, html.line if html else 1,
                           "<html> has no lang attribute (WCAG 3.1.1)", 'add lang="en" (or the page language)'))

    heads = [(int(n.tag[1]), n) for n in nodes if re.fullmatch(r"h[1-6]", n.tag)]
    h1 = [n for lvl, n in heads if lvl == 1]
    if len(h1) != 1:
        out.append(finding("A02", "B", "accessibility", f, h1[1].line if len(h1) > 1 else 1,
                           f"{len(h1)} <h1> elements; the checklist requires exactly one",
                           "keep one h1 for the page title; demote the others"))
    prev = 0
    for lvl, n in heads:
        if prev and lvl > prev + 1:
            out.append(finding("A03", "M", "accessibility", f, n.line,
                               f"heading level jumps from h{prev} to h{lvl}", f"use h{prev + 1} or restructure"))
        prev = lvl

    for n in nodes:
        if n.tag == "img" and "alt" not in n.attrs and n.attrs.get("role") not in ("presentation", "none") \
                and n.attrs.get("aria-hidden") != "true":
            out.append(finding("A04", "B", "accessibility", f, n.line,
                               f"<img src=\"{n.attrs.get('src', '')[:40]}\"> has no alt attribute",
                               'add alt text, or alt="" if purely decorative'))

    label_for = {n.attrs.get("for") for n in nodes if n.tag == "label"}
    for n in nodes:
        if n.tag in ("input", "select", "textarea"):
            if n.attrs.get("type", "text").lower() in ("hidden", "submit", "button", "reset", "image"):
                continue
            labelled = (n.attrs.get("id") in label_for or n.attrs.get("aria-label", "").strip()
                        or n.attrs.get("aria-labelledby") or any(a.tag == "label" for a in n.ancestors()))
            if not labelled:
                extra = " (a placeholder is not a label)" if n.attrs.get("placeholder") else ""
                out.append(finding("A05", "B", "accessibility", f, n.line,
                                   f"<{n.tag}> has no label{extra}", "add a visible <label for=...>"))

    for n in nodes:
        if n.tag in ("a", "button") and (n.tag == "button" or "href" in n.attrs):
            name = accessible_name(n, ids)
            if not name:
                out.append(finding("A06", "B", "accessibility", f, n.line, f"<{n.tag}> has no accessible name",
                                   "add visible text or aria-label"))
            elif n.tag == "a" and name.lower().strip(" .…→") in VAGUE_LINKS:
                out.append(finding("A10", "m", "accessibility", f, n.line, f'vague link text "{name}"',
                                   "say where the link goes"))

    if not any(n.tag == "main" or n.attrs.get("role") == "main" for n in nodes):
        out.append(finding("A07", "M", "accessibility", f, 1, "no <main> landmark", "wrap the primary content in <main>"))

    vp = next((n for n in nodes if n.tag == "meta" and n.attrs.get("name", "").lower() == "viewport"), None)
    if vp is None:
        out.append(finding("A08", "M", "function", f, 1, "no viewport meta tag",
                           '<meta name="viewport" content="width=device-width, initial-scale=1">'))
    else:
        content = vp.attrs.get("content", "").replace(" ", "").lower()
        m = re.search(r"maximum-scale=([\d.]+)", content)
        if "user-scalable=no" in content or "user-scalable=0" in content or (m and float(m.group(1)) < 2):
            out.append(finding("A08", "B", "accessibility", f, vp.line, "viewport meta disables or limits zoom (WCAG 1.4.4)",
                               "remove user-scalable=no and maximum-scale"))

    for n in nodes:
        try:
            if int(n.attrs.get("tabindex", "0")) > 0:
                out.append(finding("A09", "M", "accessibility", f, n.line, f"positive tabindex={n.attrs['tabindex']}",
                                   "use 0 or -1 and fix the DOM order"))
        except ValueError:
            pass

    # honesty and copy
    for n in nodes:
        if n.tag in ("script", "style"):
            continue
        for t in n.text:
            if LOREM_RE.search(t):
                out.append(finding("H01", "M", "honesty", f, n.line, "placeholder Latin left in the copy",
                                   "write real copy or a clearly labelled placeholder"))
            m = STAT_RE.search(t)
            if m:
                out.append(finding("H02", "M", "honesty", f, n.line, f'unverified claim "{m.group(0)}"',
                                   "use a real, sourced figure or label it as placeholder; BeHim never invents facts"))
            if STARS_RE.search(t):
                out.append(finding("H02", "M", "honesty", f, n.line, "star rating with no source",
                                   "remove, or cite the real rating source"))
            if CONFIRM_RE.search(t):
                continue
            for label, patterns in PRODUCT_CLAIMS:
                for rx in patterns:
                    m = rx.search(t)
                    if not m or (brief is not None and rx.search(brief)):
                        continue  # the brief makes the same claim
                    where = "not in the brief" if brief is not None else "check that the brief says so"
                    out.append(finding("H04", "M", "honesty", f, n.line, f'{label} claim "{m.group(0)}": {where}',
                                       "keep it only if the user gave this fact; otherwise remove it or mark it "
                                       "[confirm: ...] on the page"))
    for n in nodes:
        if n.tag in ("blockquote", "figure") or "testimonial" in n.attrs.get("class", "").lower():
            if TESTIMONIAL_RE.search(n.all_text()):
                out.append(finding("H03", "M", "honesty", f, n.line, "testimonial attributed to a named role",
                                   "use only real, permitted quotes, or mark it as a placeholder"))
                break

    hype = sorted({m.group(0).lower() for n in nodes if n.tag not in ("script", "style")
                   for t in n.text for m in HYPE_RE.finditer(t)})
    if hype:
        out.append(finding("G07", "m", "genericness", f, 1, f"generic marketing words: {', '.join(hype)}",
                           "say what the product concretely does"))

    for n in nodes:
        t = " ".join(n.text)
        if t and EMOJI_RE.search(t) and len(EMOJI_RE.sub("", t).strip()) == 0 and n.tag not in ("script", "style"):
            out.append(finding("G03", "M", "genericness", f, n.line, f"emoji used as an icon: {t[:6]}",
                               "use drawn icons that follow the DNA geometry, or no icon"))

    for n in nodes:  # three sibling "cards", each with an icon/emoji/svg/img and a heading
        cards = [c for c in n.children if any(d.tag in ("h3", "h4") for d in c.iter())
                 and any(d.tag in ("svg", "img", "i") or EMOJI_RE.search(" ".join(d.text)) for d in c.iter())]
        if len(cards) == 3 and len(n.children) == 3:
            out.append(finding("G09", "m", "genericness", f, n.line, "three-icon-card feature grid (default SaaS skeleton)",
                               "use a layout the DNA motivates, or justify this one"))

    sheets = [(href, n.line) for n in nodes if n.tag == "link" and "stylesheet" in n.attrs.get("rel", "").lower()
              for href in [n.attrs.get("href", "")] if href]
    linked = []
    for href, _line in sheets:
        if re.match(r"^[a-z]+:|^//", href, re.I):
            continue  # remote: never fetched
        p = (path.parent / href.split("?")[0].split("#")[0]).resolve()
        if p.is_file():
            linked.append(p)
    css_chunks = [(c, ln, path) for c, ln in tb.styles] + [("x{" + s + "}", ln, path) for s, ln in tb.inline]
    return out, css_chunks + [(read_text(p), 1, p) for p in linked]


# ------------------------------------------------------------------ CSS

def parse_css(css: str, start_line: int = 1):
    """Yield (selector, prop, value, line, context) for every declaration. context = enclosing @-rules."""
    css = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), css, flags=re.S)
    decls = []

    def line_at(i):
        return start_line + css.count("\n", 0, i)

    def walk(i, end, context):
        while i < end:
            j = css.find("{", i, end)
            if j < 0:
                return
            head = css[i:j].strip().split(";")[-1].strip()
            depth, k = 1, j + 1
            while k < end and depth:
                depth += {"{": 1, "}": -1}.get(css[k], 0)
                k += 1
            body_start, body_end = j + 1, k - 1
            if head.startswith("@") and not head.lower().startswith(("@font-face", "@page")):
                walk(body_start, body_end, context + [head])
            else:
                pos = body_start
                for part in css[body_start:body_end].split(";"):
                    if ":" in part:
                        prop, val = part.split(":", 1)
                        decls.append((head, prop.strip().lower(), val.strip(), line_at(pos + len(part) - len(part.lstrip())), context))
                    pos += len(part) + 1
            i = k

    walk(0, len(css), [])
    return decls


def hsl_of(rgb):
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb))
    return h * 360, s, l


def scan_css(chunks) -> list[dict]:
    out: list[dict] = []
    decls = []
    for css, line, path in chunks:
        decls += [(sel, prop, val, ln, ctx, path.name) for sel, prop, val, ln, ctx in parse_css(css, line)]

    has_rm = any("prefers-reduced-motion" in " ".join(ctx).lower() for *_, ctx, _f in decls)
    moving = [(sel, prop, val, ln, f) for sel, prop, val, ln, ctx, f in decls
              if prop in ("transition", "animation", "animation-name", "transition-property")
              and val.lower() not in ("none", "0s", "0")
              and "prefers-reduced-motion" not in " ".join(ctx).lower()]
    keyframes = [(sel, prop, val, ln, ctx, f) for sel, prop, val, ln, ctx, f in decls
                 if any(c.lower().startswith(("@keyframes", "@-webkit-keyframes")) for c in ctx)]
    if (moving or keyframes) and not has_rm:
        sel, prop, val, ln, f = moving[0] if moving else keyframes[0][:4] + (keyframes[0][5],)
        out.append(finding("C02", "B", "accessibility", f, ln,
                           f"{len(moving)} transition/animation declaration(s) and no prefers-reduced-motion media query",
                           "add @media (prefers-reduced-motion: reduce) with a stated alternative for each animation"))

    for sel, prop, val, ln, f in moving:
        v = val.lower()
        if prop in ("transition", "transition-property") and (re.search(r"(^|[\s,])all\b", v) or re.search(LAYOUT_PROPS, v)):
            out.append(finding("C03", "M", "function", f, ln, f"{sel}: transition on '{val[:50]}'",
                               "animate only transform and opacity"))
        if prop == "animation" and "infinite" in v:
            out.append(finding("C09", "M", "accessibility", f, ln, f"{sel}: infinite animation",
                               "stop within 5 s or add a pause control (WCAG 2.2.2)"))
    for sel, prop, val, ln, ctx, f in decls:
        if prop == "animation-iteration-count" and "infinite" in val.lower():
            out.append(finding("C09", "M", "accessibility", f, ln, f"{sel}: infinite animation",
                               "stop within 5 s or add a pause control (WCAG 2.2.2)"))
    for sel, prop, val, ln, ctx, f in keyframes:
        if re.fullmatch(LAYOUT_PROPS, prop):
            out.append(finding("C03", "M", "function", f, ln, f"keyframes animate layout property '{prop}'",
                               "animate only transform and opacity"))
            break

    killed = [(sel, ln, f) for sel, prop, val, ln, ctx, f in decls
              if prop == "outline" and val.lower().split()[0] in ("none", "0")
              and (":focus" in sel or re.search(r"(^|,)\s*(\*|a|button|input)\s*(,|$)", sel))]
    restored = any(":focus" in sel and ((prop == "outline" and val.lower().split()[0] not in ("none", "0"))
                                        or prop in ("box-shadow", "border", "border-color", "background", "text-decoration"))
                   for sel, prop, val, ln, ctx, f in decls)
    if killed and not restored:
        sel, ln, f = killed[0]
        out.append(finding("C01", "B", "accessibility", f, ln, f"'{sel}' removes the focus outline and nothing restores it",
                           "use :focus-visible with a 3:1 outline"))

    families = []
    for sel, prop, val, ln, ctx, f in decls:
        if prop in ("font-family", "font") and "var(" not in val:
            fam = val.split(",")[0].strip().strip("'\"").lower() if prop == "font-family" else None
            if prop == "font":
                m = re.search(r"[\d.]+(px|rem|em|%)\S*\s+(.+)$", val)
                fam = m.group(2).split(",")[0].strip().strip("'\"").lower() if m else None
            if fam and fam not in GENERIC_FAMILIES and fam not in families:
                families.append(fam)
    if len(families) > 2:
        out.append(finding("C04", "M", "function", chunks[0][2].name if chunks else "", 1,
                           f"{len(families)} font families: {', '.join(families)}", "use at most 2 families"))

    for sel, prop, val, ln, ctx, f in decls:
        v = val.lower()
        if prop == "text-align" and v.startswith("justify"):
            out.append(finding("C05", "M", "accessibility", f, ln, f"{sel}: justified text", "use flush-left text"))
        if prop == "font-size":
            m = re.match(r"([\d.]+)(px|rem)\b", v)
            if m and ((m.group(2) == "px" and float(m.group(1)) < 12) or (m.group(2) == "rem" and float(m.group(1)) < 0.75)):
                out.append(finding("C08", "M", "accessibility", f, ln, f"{sel}: font-size {val}", "keep text at 12px or more"))
        if "gradient(" in v:
            hues = [hsl_of(rgb) for rgb, a in css_colours(val) if a > 0]
            purple = any(250 <= h <= 300 and s >= 0.35 for h, s, l in hues)
            blue = any(200 <= h < 250 and s >= 0.35 for h, s, l in hues)
            if purple and blue:
                out.append(finding("G01", "M", "genericness", f, ln, f"{sel}: purple-to-blue gradient",
                                   "use the DNA palette and distribution; no default SaaS gradient"))
        if prop in ("background-clip", "-webkit-background-clip") and v == "text":
            out.append(finding("G02", "m", "genericness", f, ln, f"{sel}: gradient text", "only if the DNA calls for it"))
        if prop in ("color",):
            for rgb, a in css_colours(val):
                if "#{:02X}{:02X}{:02X}".format(*rgb) in FRAMEWORK_GREYS:
                    out.append(finding("G05", "m", "genericness", f, ln, f"{sel}: framework default grey {val}",
                                       "derive muted text from the palette and check contrast"))
        if prop in ("backdrop-filter", "-webkit-backdrop-filter") and "blur" in v:
            out.append(finding("G06", "m", "genericness", f, ln, f"{sel}: glass blur (backdrop-filter)",
                               "only if the DNA calls for glassmorphism"))
    by_sel: dict[tuple[str, str], dict[str, str]] = {}
    for sel, prop, val, ln, ctx, f in decls:
        by_sel.setdefault((f, sel), {})[prop] = val
    for (f, sel), props in by_sel.items():
        if "blur(" in props.get("filter", "") and re.search(r"50%|999", props.get("border-radius", "")):
            out.append(finding("G08", "m", "genericness", f, 1, f"{sel}: blurred decorative blob",
                               "remove, or tie the shape to the DNA geometry"))

    radii = [val.strip().lower() for sel, prop, val, ln, ctx, f in decls if prop == "border-radius"]
    if len(radii) >= 4:
        top = max(set(radii), key=radii.count)
        m = re.fullmatch(r"([\d.]+)(px|rem)", top)
        if m and radii.count(top) / len(radii) >= 0.8:
            px = float(m.group(1)) * (16 if m.group(2) == "rem" else 1)
            if 6 <= px <= 16:
                out.append(finding("G04", "m", "genericness", decls[0][5], 1,
                                   f"uniform border-radius {top} on {radii.count(top)} of {len(radii)} rules",
                                   "derive corner treatment from the DNA geometry"))
    return out


# ------------------------------------------------------------------ DNA fidelity

def _trait(dna: dict, path: str):
    cat, name = path.split(".")
    t = (dna.get("visual_language") or {}).get(cat, {}).get(name)
    return t.get("value") if isinstance(t, dict) else None


def scan_dna_fidelity(chunks, dna_path: str) -> list[dict]:
    """D02-D05: compare CSS decisions with the DNA's alignment, type, curvature and motion traits."""
    from behim_lib import load_json
    data = load_json(dna_path)
    dna = data["dna"] if isinstance(data, dict) and "dna" in data and "kind" in data else data
    decls = []
    for css, line, path in chunks:
        decls += [(sel, prop, val, ln, ctx, path.name) for sel, prop, val, ln, ctx in parse_css(css, line)]
    out: list[dict] = []
    first_file = chunks[0][2].name if chunks else ""

    align = {_trait(dna, "composition.alignment"), _trait(dna, "typography.alignment")}
    if align & {"flush_left", "strict_grid"}:
        centred = [(sel, ln, f) for sel, prop, val, ln, ctx, f in decls
                   if prop == "text-align" and val.lower().startswith("center")]
        if len(centred) >= 2:
            sels = ", ".join(s for s, _, _ in centred[:5])
            out.append(finding("D02", "M", "fidelity", centred[0][2], centred[0][1],
                               f"DNA alignment is flush-left, but {len(centred)} rules centre text ({sels})",
                               "set text flush left on the grid; centre only where the DNA allows it"))

    classes = set(_trait(dna, "typography.classification") or [])
    if classes and not classes & {"script", "hand_lettered", "decorative", "display"}:
        for sel, prop, val, ln, ctx, f in decls:
            if prop in ("font-family", "font") and re.search(r"(^|,)\s*(cursive|fantasy)\s*(;|$|,)", val.lower()):
                out.append(finding("D03", "M", "fidelity", f, ln,
                                   f"{sel}: a script/decorative face ('{val[:40]}') but the DNA type is {', '.join(sorted(classes))}",
                                   "use a face of the DNA's classification; check the DNA avoid list"))
                break

    curvature = _trait(dna, "geometry.curvature")
    if curvature in ("very_low", "low"):
        rounded = []
        for sel, prop, val, ln, ctx, f in decls:
            if prop == "border-radius":
                m = re.match(r"([\d.]+)(px|rem|%)", val.strip().lower())
                if m:
                    px = float(m.group(1)) * (16 if m.group(2) == "rem" else 1)
                    if m.group(2) == "%" or px >= 8:
                        rounded.append((sel, ln, f))
        if len(rounded) >= 3:
            out.append(finding("D04", "M", "fidelity", rounded[0][2], rounded[0][1],
                               f"DNA curvature is {curvature}, but {len(rounded)} rules round corners by 8px or more",
                               "use square or barely rounded corners that follow the grid"))

    if _trait(dna, "motion.density") in ("very_low", "low"):
        loops = [(sel, ln, f) for sel, prop, val, ln, ctx, f in decls
                 if (prop == "animation" and "infinite" in val.lower())
                 or (prop == "animation-iteration-count" and "infinite" in val.lower())]
        if loops:
            out.append(finding("D05", "M", "fidelity", loops[0][2], loops[0][1],
                               f"DNA motion density is {_trait(dna, 'motion.density')}, but {len(loops)} rule(s) loop forever",
                               "remove decorative motion; keep only functional feedback"))
    return out


# ------------------------------------------------------------------ main

def scan(paths: list[str], dna: str | None = None, brief: str | None = None) -> list[dict]:
    findings: list[dict] = []
    brief_text = None
    if brief:
        bp = Path(brief)
        if not bp.is_file():
            raise InputError(f"{bp}: brief file not found")
        brief_text = bp.read_text(encoding="utf-8", errors="replace")
    css_chunks = []
    files: list[Path] = []
    for p in map(Path, paths):
        text = read_text(p)
        files.append(p)
        if p.suffix.lower() in (".html", ".htm"):
            fs, chunks = scan_html(p, text, brief_text)
            findings += fs
            css_chunks += chunks
        elif p.suffix.lower() == ".css":
            css_chunks.append((text, 1, p))
        else:
            raise InputError(f"{p}: only .html, .htm and .css are scanned")
    seen, unique = set(), []
    for c in css_chunks:  # a stylesheet passed explicitly and also linked is scanned once
        key = (str(Path(c[2]).resolve()), c[1], hash(c[0]))
        if key not in seen:
            seen.add(key)
            unique.append(c)
    findings += scan_css(unique)
    if dna:
        findings += scan_dna_fidelity(unique, dna)
        from compare_palette import compare
        sheets = sorted({str(Path(c[2])) for c in unique} | {str(f) for f in files})
        res = compare(dna, sheets)
        off = res["off_palette"]
        if off:
            findings.append(finding("D01", "M", "fidelity", ", ".join(Path(s).name for s in sheets), 1,
                                    f"{len(off)} colour(s) off the DNA palette: " + ", ".join(r["colour"] for r in off[:8]),
                                    "map every colour to a DNA role, or record a derived tone in the DNA"))
    findings.sort(key=lambda d: (SEVERITY_ORDER[d["severity"]], d["file"], d["line"], d["rule"]))
    return findings


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Static critic scan of HTML/CSS (evidence, not a verdict).")
    ap.add_argument("files", nargs="+", help=".html/.htm/.css files")
    ap.add_argument("--dna", help="Style DNA or library profile, to flag off-palette colours")
    ap.add_argument("--brief", help="the user's brief as a text file, so H04 skips product claims it makes")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        found = scan(args.files, args.dna, args.brief)
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    counts = {s: sum(1 for x in found if x["severity"] == s) for s in ("B", "M", "m")}
    if args.json:
        print(json.dumps({"findings": found, "counts": counts,
                          "scope": "static source scan; rendering, layout and computed contrast not inspected"}, indent=2))
    else:
        for x in found:
            print(f"[{x['severity']}] {x['rule']} {x['file']}:{x['line']}  {x['message']}\n      fix: {x['fix']}")
        print(f"{counts['B']} blocking, {counts['M']} major, {counts['m']} minor "
              f"(static scan; rendering, layout and computed contrast not inspected)")
    return 1 if counts["B"] else 0


if __name__ == "__main__":
    sys.exit(main())
