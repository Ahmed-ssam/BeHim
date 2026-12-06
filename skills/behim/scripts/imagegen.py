#!/usr/bin/env python3
"""Get the pictures for a page designed as a picture: free in the background (Cloudflare), from your own image
tool, or from a paid image API with your own key.

mockup_brief.py writes the brief: up to three prompts, in order.
  mockup  the whole page as one picture: the art and the interface, with the page's real words
  clean   the same picture with every word, button, card and icon taken out (an edit of `mockup`)
  phone   the same painting recomposed for a tall phone screen, with no words at all (optional)
mockup.py then builds the real page. Only `mockup` is required: without `clean`, mockup.py paints the words out of
the mockup itself, and without `phone` it reflows the desktop art for phones.

Providers:
  cloudflare  Cloudflare Workers AI on its free plan (10,000 neurons a day). The skill's default, once connected:
              the user runs `--setup cloudflare` once, in their own terminal. Default model FLUX.2 [klein] 4B,
              about 156 neurons per page picture; phoenix-1.0 draws text more cleanly but uses about 3,400.
              It makes only the `mockup` picture (Cloudflare documents no way to edit one well enough to rely
              on), from the brief's short prompt when the full one is too long.
              --model flux-3-image-klein (Black Forest Labs' newer model, through the same connection) is paid:
              about $0.011 a picture from the account's AI Gateway credits, so it runs only with --yes-charge.
  manual      write PROMPTS.md to paste into ChatGPT or any image tool (free).
  openai      OpenAI Images API (gpt-image-2.x). Needs OPENAI_API_KEY. Charges your account per image.
  gemini      Google Gemini API (Nano Banana). Needs GEMINI_API_KEY or GOOGLE_API_KEY. Charges per image.
`--status` says whether Cloudflare is connected and how much of today's allowance BeHim has used, so the agent can
choose: a painted page when it is connected, BeHim's own drawn art (compose.py) when it isn't.

Pollinations' keyless API was tried on 2026-12-06 and left out: three test pictures ignored the page layout and the
style, and every picture carries its logo.

Safety:
- A paid provider runs only with --yes-charge, so nothing is ever spent by accident. The agent asks the user first.
- Cloudflare's free plan can't bill. On a paid Workers plan, BeHim still stops at 9,000 neurons a day by its own
  count, inside the free 10,000 (use by your other Cloudflare projects is not counted).
- Paid keys come from the environment only. The Cloudflare token comes from the environment
  (CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID) or from the file --setup writes in your home folder
  (~/.config/behim/cloudflare.json, or $BEHIM_CONFIG_DIR): never from the project or the command line. --setup
  asks for the token with a hidden prompt and refuses to run without a terminal, so the token never passes through
  Claude or the chat. Keys are never printed, and text a provider sends back is scrubbed of them.
- Requests go only to the provider's own host, over HTTPS. When a provider answers with a link to the picture
  (FLUX 3 on Cloudflare), the link is fetched over HTTPS with no token or key.
- A prompt that names a protected or living artist is refused (core/originality-policy.md).

The adapters follow each provider's documentation as read on 2026-12-05 (OpenAI, Gemini) and 2026-12-06
(Cloudflare), and are tested against recorded answers only. Cloudflare's page for FLUX.2 does not list its form
fields; BeHim sends prompt, width, height and seed (confirmed by the first live setup, 2026-12-06), and --setup
checks them with one tiny picture (always with the free model). FLUX 3 Image Klein follows the input and output schemas on its Cloudflare model page.

Usage:
    python imagegen.py --setup cloudflare                                      # once, in your own terminal
    python imagegen.py --status                                                # connected? how much used today?
    python imagegen.py --brief .behim/in/brief.json --provider cloudflare      # free, in the background
    python imagegen.py --brief .behim/in/brief.json --provider cloudflare --model flux-3-image-klein --yes-charge  # paid
    python imagegen.py --brief .behim/in/brief.json                            # manual: writes .behim/in/PROMPTS.md
    python imagegen.py --brief .behim/in/brief.json --provider openai --dry-run
    python imagegen.py --brief .behim/in/brief.json --provider openai --yes-charge
    python imagegen.py --check .behim/in                                       # are the pictures there, the right shape?

Exit codes: 0 done, 2 bad input, 3 the provider failed, 4 refused (no --yes-charge, not connected, no key, or
today's free allowance used up).
"""

from __future__ import annotations

import argparse
import base64
import getpass
import json
import math
import os
import random
import re
import struct
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
import webbrowser
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from behim_lib import InputError  # noqa: E402
from paint_brief import protected_names  # noqa: E402

USER_AGENT = "behim-imagegen/1.0"
TIMEOUT = 300
STEPS = ("mockup", "clean", "phone")
CONFIG_ENV = "BEHIM_CONFIG_DIR"


class ProviderError(Exception):
    """The provider answered with an error, or with no picture."""


class HTTPFailure(ProviderError):
    """An HTTP error status, with the status and any Retry-After the provider sent."""

    def __init__(self, message: str, code: int, retry_after: float | None = None):
        super().__init__(message)
        self.code, self.retry_after = code, retry_after


class Refused(Exception):
    """A paid call without --yes-charge, a provider that isn't connected, or a missing key."""


class OverBudget(Refused):
    """BeHim's share of today's free Cloudflare allowance is used up."""


def config_dir(environ=None) -> Path:
    """Where --setup keeps the Cloudflare connection and BeHim's daily count: never inside a project."""
    env = os.environ if environ is None else environ
    return Path(env[CONFIG_ENV]) if env.get(CONFIG_ENV) else Path.home() / ".config" / "behim"


# ----------------------------------------------------------------------------- pictures on disk

def sniff(data: bytes) -> str:
    """The file type from the first bytes: png, jpeg or webp ('' if none of them)."""
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if data[:3] == b"\xff\xd8\xff":
        return "jpeg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return ""


def dimensions(data: bytes) -> tuple[int, int]:
    """Width and height of a PNG, JPEG or WebP from its header, without decoding it."""
    kind = sniff(data)
    if kind == "png" and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if kind == "webp":
        chunk = data[12:16]
        if chunk == b"VP8X" and len(data) >= 30:
            return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if chunk == b"VP8 " and len(data) >= 30:
            w, h = struct.unpack("<HH", data[26:30])
            return w & 0x3FFF, h & 0x3FFF
        if chunk == b"VP8L" and len(data) >= 25:
            b = data[21:25]
            return 1 + (((b[1] & 0x3F) << 8) | b[0]), 1 + (((b[3] & 0x0F) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
    if kind == "jpeg":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            size = struct.unpack(">H", data[i + 2:i + 4])[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + size
    raise InputError("not a PNG, JPEG or WebP picture (or a damaged one)")


def find_picture(folder: Path, step: str) -> Path | None:
    for ext in ("png", "webp", "jpg", "jpeg"):
        p = folder / f"{step}.{ext}"
        if p.is_file():
            return p
    return None


def check_folder(folder: Path) -> list[str]:
    """Problems with the pictures in a folder (empty list when mockup.py can go ahead)."""
    problems, sizes = [], {}
    for step in STEPS:
        p = find_picture(folder, step)
        if not p:
            if step == "mockup":
                problems.append(f"no mockup picture: save it as {folder / 'mockup.png'} (PNG, JPEG or WebP)")
            continue
        try:
            sizes[step] = dimensions(p.read_bytes())
        except InputError as ex:
            problems.append(f"{p.name}: {ex}")
    m = sizes.get("mockup")
    if m:
        if m[0] < 1200:
            problems.append(f"mockup is {m[0]}x{m[1]}: make it at least 1200 pixels wide (1536x1024 is ideal)")
        if not 1.2 <= m[0] / m[1] <= 2.0:
            problems.append(f"mockup is {m[0]}x{m[1]}: it should be landscape, about 3:2")
        c = sizes.get("clean")
        if c and abs(c[0] / c[1] - m[0] / m[1]) > 0.02:
            problems.append(f"clean is {c[0]}x{c[1]} but mockup is {m[0]}x{m[1]}: the clean copy must have the same shape")
    ph = sizes.get("phone")
    if ph and ph[0] >= ph[1]:
        problems.append(f"phone is {ph[0]}x{ph[1]}: it should be portrait (taller than wide)")
    return problems


# ----------------------------------------------------------------------------- talking to providers

def scrub(text: str, secrets: list[str]) -> str:
    for s in secrets:
        if s:
            text = text.replace(s, "[key]")
    return text


def send(req: urllib.request.Request, secrets: list[str], opener=urllib.request.urlopen) -> bytes:
    """The answer's bytes; an HTTP error becomes an HTTPFailure with every secret scrubbed out of its text."""
    try:
        with opener(req, timeout=TIMEOUT) as r:
            return r.read()
    except urllib.error.HTTPError as ex:
        try:
            detail = ex.read().decode("utf-8", "replace")
        except Exception:  # noqa: BLE001 - the error body is only for the message
            detail = ""
        retry = None
        try:
            if ex.headers is not None and ex.headers.get("Retry-After"):
                retry = float(ex.headers.get("Retry-After"))
        except (TypeError, ValueError):
            retry = None
        raise HTTPFailure(scrub(f"HTTP {ex.code}: {detail[:600]}", secrets), ex.code, retry) from None
    except urllib.error.URLError as ex:
        raise ProviderError(scrub(f"could not reach the provider: {ex.reason}", secrets)) from None


def http_json(url: str, body: dict, headers: dict, secrets: list[str], opener=urllib.request.urlopen) -> dict:
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST", headers={"Content-Type": "application/json", "User-Agent": USER_AGENT, **headers})
    raw = send(req, secrets, opener)
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ProviderError("the provider's answer was not JSON") from None


def multipart(fields: dict) -> tuple[bytes, str]:
    """A multipart/form-data body of plain text fields, and its Content-Type."""
    boundary = "behim-" + uuid.uuid4().hex
    parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode("utf-8") for k, v in fields.items()]
    return b"".join(parts) + f"--{boundary}--\r\n".encode("ascii"), f"multipart/form-data; boundary={boundary}"


def picture_from(raw: bytes, who: str) -> bytes:
    """A picture from an answer: the raw image bytes, or JSON with a base64 `image` (Cloudflare wraps it in `result`)."""
    if sniff(raw):
        return raw
    try:
        r = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ProviderError(f"{who} sent back something that is neither a picture nor JSON") from None
    if isinstance(r, dict) and r.get("success") is False:
        errs = r.get("errors") or []
        msg = "; ".join(str(e.get("message", e)) if isinstance(e, dict) else str(e) for e in errs) or "no detail given"
        raise ProviderError(f"{who} refused: {msg[:400]}")
    res = r.get("result", r) if isinstance(r, dict) else None
    img = res.get("image") if isinstance(res, dict) else None
    if not isinstance(img, str) or not img:
        raise ProviderError(f"{who} answered without a picture: {json.dumps(r)[:300]}")
    try:
        return base64.b64decode(img, validate=True)
    except ValueError:
        raise ProviderError(f"{who}'s picture was not valid base64") from None


class Provider:
    name = ""
    env: tuple[str, ...] = ()
    pricing_note = ""
    paid = True        # charges the user's account: runs only with --yes-charge
    edits = True       # can make a picture from another one (the clean copy, the phone painting)
    max_prompt = 0     # longest prompt it takes well (0: no limit); longer ones use the brief's short version

    def __init__(self, model: str | None = None, quality: str | None = None, opener=urllib.request.urlopen, environ=None):
        env = os.environ if environ is None else environ
        self.environ = env
        self.key = next((env[k] for k in self.env if env.get(k)), "")
        self.model = model or self.default_model(env)
        self.quality = quality
        self.opener = opener
        self.seed = random.randrange(1, 2**31 - 1)

    def default_model(self, env) -> str:  # pragma: no cover - overridden
        raise NotImplementedError

    def need_key(self) -> None:
        if not self.key:
            raise Refused(f"{self.name} needs an API key in the environment ({' or '.join(self.env)}). "
                          "Set it in your shell; BeHim never reads keys from files or the command line.")

    def run(self, prompt: str, aspect: str, source: tuple[bytes, str] | None) -> tuple[bytes, dict]:
        raise NotImplementedError  # pragma: no cover


class OpenAI(Provider):
    """POST /v1/images/generations, or /v1/images/edits with the input as a data URL (JSON edits are documented)."""
    name, env = "openai", ("OPENAI_API_KEY",)
    host = "https://api.openai.com"
    sizes = {"landscape": "1536x1024", "portrait": "1024x1536"}
    # $ per 1M tokens for gpt-image-2.x, from the OpenAI pricing page as read on 2026-12-05; estimates only
    prices = {"image_out": 30.0, "image_in": 8.0, "text_in": 5.0}
    pricing_note = "OpenAI bills image tokens; the pricing page lists gpt-image-2.x image output at $30 per 1M tokens (read 2026-12-05)"

    def default_model(self, env) -> str:
        return env.get("BEHIM_OPENAI_IMAGE_MODEL") or "gpt-image-2.6-sunburst"

    def request(self, prompt: str, aspect: str, source: tuple[bytes, str] | None) -> tuple[str, dict]:
        body = {"model": self.model, "prompt": prompt, "size": self.sizes[aspect], "quality": self.quality or "high",
                "n": 1, "output_format": "png"}
        if source is None:
            return self.host + "/v1/images/generations", body
        data, kind = source
        body["images"] = [{"image_url": f"data:image/{kind};base64," + base64.b64encode(data).decode("ascii")}]
        return self.host + "/v1/images/edits", body

    def run(self, prompt, aspect, source):
        self.need_key()
        url, body = self.request(prompt, aspect, source)
        r = http_json(url, body, {"Authorization": "Bearer " + self.key}, [self.key], self.opener)
        items = r.get("data") or []
        if not items or not items[0].get("b64_json"):
            raise ProviderError("OpenAI answered without a picture" + (f": {json.dumps(r)[:300]}" if r else ""))
        return base64.b64decode(items[0]["b64_json"]), self.cost(r.get("usage") or {})

    def cost(self, usage: dict) -> dict:
        out = usage.get("output_tokens") or 0
        det = usage.get("input_tokens_details") or {}
        img_in, txt_in = det.get("image_tokens") or 0, det.get("text_tokens") or 0
        if not det:
            txt_in = usage.get("input_tokens") or 0
        usd = (out * self.prices["image_out"] + img_in * self.prices["image_in"] + txt_in * self.prices["text_in"]) / 1e6
        return {"tokens": usage, "usd_estimate": round(usd, 4)}


class Gemini(Provider):
    """POST /v1beta/interactions (Google's documented REST shape on 2026-12-05). The reader looks for the picture anywhere
    in the answer, so it also copes with the older generateContent shape (candidates/parts/inlineData)."""
    name, env = "gemini", ("GEMINI_API_KEY", "GOOGLE_API_KEY")
    host = "https://generativelanguage.googleapis.com"
    ratios = {"landscape": "3:2", "portrait": "2:3"}
    usd_per_image = {"2K": 0.0504, "1K": 0.0336}  # gemini-nano-banana-2.1 standard, pricing page as read 2026-12-05; estimate
    pricing_note = "Google's pricing page listed gemini-nano-banana-2.1 at about $0.05 per 2K image, with no free tier for image output (read 2026-12-05)"

    def default_model(self, env) -> str:
        return env.get("BEHIM_GEMINI_IMAGE_MODEL") or "gemini-nano-banana-2.1"

    def request(self, prompt, aspect, source):
        parts = [{"type": "text", "text": prompt}]
        if source is not None:
            data, kind = source
            parts.append({"type": "image", "mime_type": f"image/{kind}", "data": base64.b64encode(data).decode("ascii")})
        size = self.quality or "2K"
        body = {"model": self.model, "input": parts, "response_format": {"type": "image", "aspect_ratio": self.ratios[aspect], "image_size": size}}
        return self.host + "/v1beta/interactions", body

    def run(self, prompt, aspect, source):
        self.need_key()
        url, body = self.request(prompt, aspect, source)
        r = http_json(url, body, {"x-goog-api-key": self.key}, [self.key], self.opener)
        pics = images_in(r)
        if not pics:
            raise ProviderError("Gemini answered without a picture" + (f": {json.dumps(r)[:300]}" if r else ""))
        return base64.b64decode(pics[-1]), {"usd_estimate": self.usd_per_image.get(body["response_format"]["image_size"])}


def images_in(obj) -> list[str]:
    """Every base64 picture in a JSON answer, in document order: {type: image, data}, {inlineData|inline_data: {data}}."""
    found: list[str] = []

    def walk(o):
        if isinstance(o, dict):
            if o.get("type") == "image" and isinstance(o.get("data"), str) and len(o["data"]) > 64:
                found.append(o["data"])
            for k in ("inlineData", "inline_data"):
                v = o.get(k)
                if isinstance(v, dict) and isinstance(v.get("data"), str) and str(v.get("mimeType", v.get("mime_type", "image"))).startswith("image"):
                    found.append(v["data"])
            for k, v in o.items():
                if k not in ("inlineData", "inline_data"):
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(obj)
    return found


def cloudflare_credentials(environ) -> tuple[str, str]:
    """(account id, API token): from the environment, else from the file --setup wrote in the home folder."""
    acc, tok = environ.get("CLOUDFLARE_ACCOUNT_ID", ""), environ.get("CLOUDFLARE_API_TOKEN", "")
    if acc and tok:
        return acc, tok
    try:
        saved = json.loads((config_dir(environ) / "cloudflare.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return acc, tok
    return acc or str(saved.get("account_id", "")), tok or str(saved.get("api_token", ""))


class Cloudflare(Provider):
    """Workers AI REST: POST /client/v4/accounts/{account}/ai/run/@cf/{model} with a Bearer token.

    Neurons are from Cloudflare's pricing page as read on 2026-12-06: per 512x512 output tile and per step. FLUX.2
    takes multipart form fields; phoenix-1.0 takes JSON and answers with JPEG bytes. Both answers are handled.

    FLUX 3 Image Klein is a third-party model that Cloudflare passes on to Black Forest Labs. It is called through
    the AI Gateway envelope (POST /client/v4/accounts/{account}/ai/run with {"model", "input"}) and answers with a
    link to the picture. It is never free: Cloudflare bills it from the account's prepaid AI Gateway credits
    (Unified Billing, with a 5% fee on credits bought), so it runs only with --yes-charge."""
    name = "cloudflare"
    paid, edits, max_prompt = False, False, 2000
    host = "https://api.cloudflare.com"
    MODELS = {
        "flux-2-klein-4b": {"id": "@cf/black-forest-labs/flux-2-klein-4b", "form": "multipart", "tile": 26.05, "step": 0.0, "steps": 0},
        "phoenix-1.0": {"id": "@cf/leonardo/phoenix-1.0", "form": "json", "tile": 530.0, "step": 10.0, "steps": 25},
        # $ per output megapixel (1024x1024), Black Forest Labs' price on Cloudflare's model page, read 2026-12-06
        "flux-3-image-klein": {"id": "black-forest-labs/flux-3-image-klein", "form": "gateway", "paid": True,
                               "usd_first_mp": 0.009, "usd_more_mp": 0.001667},
    }
    FREE_MODEL = "flux-2-klein-4b"
    RESOLUTIONS = {"1k": 1.0, "1.5k": 2.25, "2k": 4.0}  # FLUX 3 sizes it offers that suit a page, in megapixels
    ratios = {"landscape": "3:2", "portrait": "2:3"}
    sizes = {"landscape": (1536, 1024), "portrait": (1024, 1536)}
    FREE_PER_DAY, DAILY_LIMIT = 10000, 9000
    pricing_note = "free on Cloudflare's free plan (10,000 neurons a day); BeHim stops at 9,000 a day"

    def __init__(self, model=None, quality=None, opener=urllib.request.urlopen, environ=None):
        super().__init__(model, quality, opener, environ)
        if self.model not in self.MODELS:
            raise InputError(f"unknown Cloudflare model {self.model!r}; use one of {', '.join(self.MODELS)}")
        self.account, self.key = cloudflare_credentials(self.environ)
        self.paid = bool(self.MODELS[self.model].get("paid"))
        self.resolution = None
        if self.paid:
            self.resolution = quality or "1.5k"
            if self.resolution not in self.RESOLUTIONS:
                raise InputError(f"{self.model} sizes are {', '.join(self.RESOLUTIONS)} (give one with --quality)")
            self.pricing_note = (f"{self.model} is billed from your Cloudflare account's AI Gateway credits, not the free neurons: "
                                 f"about ${self.usd(self.RESOLUTIONS[self.resolution]):.3f} a picture at {self.resolution}, "
                                 "plus Cloudflare's 5% fee on credits")

    def default_model(self, env) -> str:
        return env.get("BEHIM_CLOUDFLARE_IMAGE_MODEL") or self.FREE_MODEL

    def usd(self, megapixels: float) -> float:
        """Estimated price of one picture from a paid model, from its output size in megapixels (1024x1024)."""
        m = self.MODELS[self.model]
        return round(m["usd_first_mp"] + max(0.0, megapixels - 1.0) * m["usd_more_mp"], 4)

    def ready(self) -> bool:
        return bool(self.account and self.key)

    def need_key(self) -> None:
        if not self.ready():
            raise Refused("Cloudflare isn't connected. Run `python imagegen.py --setup cloudflare` in your own terminal "
                          "(a free account, about three minutes).")

    def neurons(self, w: int, h: int) -> float:
        m = self.MODELS[self.model]
        if m["form"] == "gateway":
            return 0.0  # billed in dollars from credits, not in neurons
        return round(math.ceil(w / 512) * math.ceil(h / 512) * m["tile"] + m["steps"] * m["step"], 2)

    def request(self, prompt, aspect, source):
        m = self.MODELS[self.model]
        w, h = self.sizes[aspect]
        if m["form"] == "gateway":
            return (f"{self.host}/client/v4/accounts/<account id>/ai/run",
                    {"model": m["id"], "input": {"prompt": prompt, "aspect_ratio": self.ratios[aspect],
                                                 "resolution": self.resolution, "seed": self.seed}})
        url = f"{self.host}/client/v4/accounts/<account id>/ai/run/{m['id']}"
        if m["form"] == "multipart":
            return url, {"prompt": prompt, "width": str(w), "height": str(h), "seed": str(self.seed)}
        return url, {"prompt": prompt, "width": w, "height": h, "num_steps": m["steps"], "seed": self.seed}

    # BeHim's own count of today's neurons (UTC days, as Cloudflare resets them), kept beside the connection
    def _ledger(self) -> Path:
        return config_dir(self.environ) / "cloudflare-usage.json"

    def today(self) -> str:
        return datetime.now(timezone.utc).date().isoformat()

    def used_today(self) -> float:
        try:
            d = json.loads(self._ledger().read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return 0.0
        return float(d.get("neurons", 0)) if d.get("day") == self.today() else 0.0

    def has_room(self, neurons: float) -> bool:
        return self.used_today() + neurons <= self.DAILY_LIMIT

    def _record(self, neurons: float) -> None:
        p = self._ledger()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"day": self.today(), "neurons": round(self.used_today() + neurons, 2)}), encoding="utf-8")

    def run(self, prompt, aspect, source):
        self.need_key()
        m = self.MODELS[self.model]
        if m["form"] == "gateway":
            return self._run_gateway(prompt, aspect, source)
        w, h = self.sizes[aspect]
        est = self.neurons(w, h)
        if not self.has_room(est):
            raise OverBudget(f"BeHim has used about {self.used_today():.0f} of today's free Cloudflare neurons, and this picture "
                             f"needs about {est:.0f} more, past BeHim's limit of {self.DAILY_LIMIT}. The allowance resets at "
                             "00:00 UTC.")
        _, fields = self.request(prompt, aspect, source)
        if m["form"] == "multipart":
            data, ctype = multipart(fields)
        else:
            data, ctype = json.dumps(fields).encode("utf-8"), "application/json"
        url = f"{self.host}/client/v4/accounts/{urllib.parse.quote(self.account, safe='')}/ai/run/{m['id']}"
        req = urllib.request.Request(url, data=data, method="POST",
                                     headers={"Authorization": "Bearer " + self.key, "Content-Type": ctype, "User-Agent": USER_AGENT})
        pic = picture_from(send(req, [self.key, self.account], self.opener), "Cloudflare")
        self._record(est)
        return pic, {"neurons_estimate": est, "neurons_today": round(self.used_today(), 2)}

    def _run_gateway(self, prompt, aspect, source):
        """A third-party model through the AI Gateway envelope. Paid: run_brief lets it run only with --yes-charge."""
        _, body = self.request(prompt, aspect, source)
        url = f"{self.host}/client/v4/accounts/{urllib.parse.quote(self.account, safe='')}/ai/run"
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"), method="POST",
                                     headers={"Authorization": "Bearer " + self.key, "Content-Type": "application/json", "User-Agent": USER_AGENT})
        try:
            raw = send(req, [self.key, self.account], self.opener)
        except HTTPFailure as ex:
            raise HTTPFailure(f"{ex}. {self.model} is paid on Cloudflare: the account needs AI Gateway credits "
                              "(Cloudflare dashboard: AI, AI Gateway, Credits)", ex.code, ex.retry_after) from None
        pic = gateway_picture(raw, "Cloudflare", self.opener)
        w, h = dimensions(pic)
        return pic, {"usd_estimate": self.usd(w * h / 1048576), "resolution": self.resolution}


GATEWAY_DONE = {"completed", "ready", "succeeded", "success"}
MAX_PICTURE = 40 * 1024 * 1024


def gateway_picture(raw: bytes, who: str, opener=urllib.request.urlopen) -> bytes:
    """A picture from an AI Gateway /ai/run answer. Cloudflare's model page shows {"state": "Completed", "result":
    {"image": link}}, and one of its examples {"status": "Ready", "result": {"sample": link}}; either may come inside
    Cloudflare's usual {"success": true, "result": ...}. A link is fetched without the token; base64 is accepted too."""
    if sniff(raw):
        return raw
    try:
        r = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ProviderError(f"{who} sent back something that is neither a picture nor JSON") from None
    if isinstance(r, dict) and r.get("success") is False:
        errs = r.get("errors") or []
        msg = "; ".join(str(e.get("message", e)) if isinstance(e, dict) else str(e) for e in errs) or "no detail given"
        raise ProviderError(f"{who} refused: {msg[:400]}")
    node, states = r, []
    for _ in range(4):
        if not isinstance(node, dict):
            break
        states += [node[k] for k in ("state", "status") if isinstance(node.get(k), str)]
        if isinstance(node.get("image"), str) or isinstance(node.get("sample"), str):
            break
        node = node.get("result")
    unfinished = [s for s in states if s.lower() not in GATEWAY_DONE]
    if unfinished:
        raise ProviderError(f"{who}'s run ended as {unfinished[0]!r}: {json.dumps(r)[:300]}")
    img = (node.get("image") or node.get("sample")) if isinstance(node, dict) else None
    if not isinstance(img, str) or not img:
        raise ProviderError(f"{who} answered without a picture: {json.dumps(r)[:300]}")
    if re.match(r"(?i)https?://", img):
        return download_picture(img, who, opener)
    if img.startswith("data:image/") and "," in img:
        img = img.split(",", 1)[1]
    try:
        return base64.b64decode(img, validate=True)
    except ValueError:
        raise ProviderError(f"{who}'s picture was neither a link nor valid base64") from None


def download_picture(url: str, who: str, opener=urllib.request.urlopen) -> bytes:
    """Fetch the picture a provider linked to: HTTPS only, no token or key sent, at most 40 MB, and it must be a
    PNG, JPEG or WebP. The link is left out of messages, because it may be a private, signed address."""
    parts = urllib.parse.urlsplit(url)
    if parts.scheme.lower() != "https" or not parts.hostname:
        raise ProviderError(f"{who} answered with a picture link that isn't HTTPS")
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": USER_AGENT})
    try:
        with opener(req, timeout=TIMEOUT) as r:
            data = r.read(MAX_PICTURE + 1)
    except urllib.error.HTTPError as ex:
        raise HTTPFailure(f"HTTP {ex.code} when fetching {who}'s picture", ex.code) from None
    except urllib.error.URLError as ex:
        raise ProviderError(f"could not fetch {who}'s picture: {ex.reason}") from None
    if len(data) > MAX_PICTURE:
        raise ProviderError(f"{who}'s picture is larger than {MAX_PICTURE // (1024 * 1024)} MB")
    if not sniff(data):
        raise ProviderError(f"{who}'s picture link did not lead to a PNG, JPEG or WebP picture")
    return data


PROVIDERS = {"openai": OpenAI, "gemini": Gemini, "cloudflare": Cloudflare}


def status(environ=None) -> dict:
    """Whether Cloudflare is connected, the model BeHim will ask for, and its use of today's free allowance."""
    cf = Cloudflare(None, None, urllib.request.urlopen, environ)
    used = cf.used_today()
    free = Cloudflare(Cloudflare.FREE_MODEL, None, urllib.request.urlopen, cf.environ) if cf.paid else cf
    per = free.neurons(*free.sizes["landscape"])
    out = {"cloudflare": cf.ready(), "model": cf.model, "paid": cf.paid, "neurons_today": round(used, 2), "daily_limit": cf.DAILY_LIMIT,
           "page_pictures_left": max(0, int((cf.DAILY_LIMIT - used) // per)), "config": str(config_dir(cf.environ))}
    if cf.paid:
        out["usd_per_picture_estimate"] = cf.usd(cf.RESOLUTIONS[cf.resolution])
    return out


# ----------------------------------------------------------------------------- connecting Cloudflare

SIGNUP_PAGE = "https://dash.cloudflare.com/sign-up"
TOKEN_PAGE = "https://dash.cloudflare.com/profile/api-tokens"
SETUP_TEXT = """Connect Cloudflare (free) so BeHim can make page pictures in the background.

1. If you have no Cloudflare account, make one on the free plan: {signup}
2. On {tokens} choose "Create Token", pick the "Workers AI" template, and create it.
3. Paste the token below. It stays hidden while you type, and it is saved only in your home folder:
   {path}
"""


def cf_get(path: str, token: str, opener=urllib.request.urlopen) -> dict:
    req = urllib.request.Request(Cloudflare.host + path, method="GET", headers={"Authorization": "Bearer " + token, "User-Agent": USER_AGENT})
    raw = send(req, [token], opener)
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ProviderError("Cloudflare's answer was not JSON") from None


def setup_cloudflare(*, ask=input, ask_secret=getpass.getpass, opener=urllib.request.urlopen, environ=None, say=print,
                     interactive: bool | None = None, open_page=webbrowser.open) -> Path:
    """Ask for the token (hidden), check it, find the account, make one tiny test picture, and save the connection."""
    env = os.environ if environ is None else environ
    if interactive is None:
        interactive = sys.stdin.isatty() and sys.stdout.isatty()
    if not interactive:
        raise Refused("run --setup cloudflare in your own terminal: it asks for your Cloudflare token with a hidden prompt, "
                      "so the token never passes through Claude or the chat.")
    path = config_dir(env) / "cloudflare.json"
    say(SETUP_TEXT.format(signup=SIGNUP_PAGE, tokens=TOKEN_PAGE, path=path))
    try:
        open_page(TOKEN_PAGE)
    except Exception:  # noqa: BLE001 - opening the page is only a convenience
        pass
    token = ask_secret("Cloudflare API token (hidden): ").strip()
    if not token:
        raise InputError("no token given")
    v = cf_get("/client/v4/user/tokens/verify", token, opener)
    if not (v.get("success") and (v.get("result") or {}).get("status") == "active"):
        raise ProviderError("Cloudflare says this token isn't active. Make a new one with the Workers AI template.")
    say("  token: active")
    try:
        accounts = [a for a in (cf_get("/client/v4/accounts", token, opener).get("result") or []) if a.get("id")]
    except ProviderError:
        accounts = []
    if len(accounts) == 1:
        account = accounts[0]["id"]
        say(f"  account: {accounts[0].get('name') or 'found'}")
    elif accounts:
        for i, a in enumerate(accounts, 1):
            say(f"  {i}. {a.get('name') or a['id']}")
        pick = ask("Which account should BeHim use? Type its number: ").strip()
        if not pick.isdigit() or not 1 <= int(pick) <= len(accounts):
            raise InputError("no account chosen")
        account = accounts[int(pick) - 1]["id"]
    else:
        # a Workers AI template token may not list accounts: ask, and take the ID out of a pasted dashboard address too
        typed = ask("Account ID (on your Cloudflare dashboard, or in its address after dash.cloudflare.com/): ").strip()
        found = re.search(r"(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])", typed.lower())
        account = found.group(0) if found else typed
    if not re.fullmatch(r"[0-9a-f]{32}", account):
        raise InputError("that doesn't look like a Cloudflare account ID (32 letters and digits, 0-9 and a-f)")
    # always the free model: the test must cost nothing, even when BEHIM_CLOUDFLARE_IMAGE_MODEL names a paid one
    test = Cloudflare(Cloudflare.FREE_MODEL, None, opener, {**env, "CLOUDFLARE_ACCOUNT_ID": account, "CLOUDFLARE_API_TOKEN": token})
    test.sizes = {"landscape": (256, 256), "portrait": (256, 256)}
    warning = ""
    try:
        data, cost = test.run("a small blue circle on a plain white background", "landscape", None)
        w, h = dimensions(data)
        say(f"  test picture: {w}x{h}, about {cost['neurons_estimate']:.0f} of today's free {Cloudflare.FREE_PER_DAY:,} neurons")
    except HTTPFailure as ex:
        if ex.code in (401, 403):
            raise ProviderError("the token can't use Workers AI. Make a new one with the Workers AI template.") from None
        warning = str(ex)
    except (ProviderError, InputError) as ex:
        warning = str(ex)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"account_id": account, "api_token": token}), encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    if warning:
        say(f"Saved, but the test picture failed: {warning}\nShow this message to Claude so it can fix the request.")
    else:
        say("Connected. BeHim will make page pictures with Cloudflare, at most 9,000 of the free 10,000 neurons a day.")
    say(f"To disconnect, delete {path}")
    return path


# ----------------------------------------------------------------------------- the brief

def load_brief(path: Path) -> dict:
    try:
        b = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as ex:
        raise InputError(f"cannot read the brief {path}: {ex}") from None
    if b.get("schema") != "behim.mockup-brief/1" or not isinstance(b.get("steps"), list):
        raise InputError(f"{path} is not a BeHim mockup brief (make it with mockup_brief.py)")
    for s in b["steps"]:
        if s.get("id") not in STEPS or s.get("aspect") not in ("landscape", "portrait") or not s.get("prompt"):
            raise InputError(f"bad step in {path}: {json.dumps(s)[:200]}")
        hits = protected_names(s["prompt"] + " " + str(s.get("short", "")))
        if hits:
            raise InputError(f"the {s['id']} prompt names {', '.join(hits)}: protected or living artists are never named in a prompt")
    return b


def manual_markdown(brief: dict, folder: Path) -> str:
    lines = ["# Pictures for this page", "",
             "BeHim does not draw. Paste each prompt below into ChatGPT or any image tool, **in the same chat, in order**, "
             f"and save each result into `{folder.as_posix()}` with the name shown. Then run `mockup.py` (see SKILL.md).", "",
             "Look at each picture before you save it. Make it again if a word is misspelled, if there is text you did not ask for, "
             "or if it shows a real logo or a face you recognise.", ""]
    for i, s in enumerate(brief["steps"], 1):
        opt = " (optional)" if s.get("optional") else ""
        how = "a new picture" if s.get("from") is None else f"an edit of the `{s['from']}` picture: attach it if your tool needs that"
        lines += [f"## {i}. `{s['id']}.png`{opt}: {s['aspect']}, {how}", "", "```text", s["prompt"], "```", ""]
    return "\n".join(lines)


def prompt_for(step: dict, provider: Provider) -> str:
    """The step's prompt, or its short version when the provider takes long prompts badly."""
    p = step["prompt"]
    if provider.max_prompt and len(p) > provider.max_prompt:
        p = step.get("short") or p
        if len(p) > provider.max_prompt:
            raise InputError(f"the {step['id']} prompt is {len(p)} characters; {provider.name} takes at most {provider.max_prompt}. "
                             "Make the brief again with shorter words or fewer owner rules.")
    return p


def run_brief(brief: dict, folder: Path, provider: Provider, skip: set[str], yes: bool, dry: bool, log=print) -> list[dict]:
    steps = [s for s in brief["steps"] if s["id"] not in skip]
    if not provider.edits:
        left = [s["id"] for s in steps if s.get("from")]
        steps = [s for s in steps if not s.get("from")]
        if left:
            log(f"  {provider.name} makes only new pictures, so it leaves out: {', '.join(left)}. "
                "mockup.py paints the words out of the mockup itself.")
    if dry:
        out = []
        for s in steps:
            src = (b"<the " + s["from"].encode() + b" picture>", "png") if s.get("from") else None
            url, body = provider.request(prompt_for(s, provider), s["aspect"], src)
            body = json.loads(json.dumps(body).replace(base64.b64encode(src[0]).decode() if src else "\0", "<base64 of " + str(s.get("from")) + ".png>"))
            out.append({"step": s["id"], "url": url, "body": body})
        return out
    if provider.paid and not yes:
        raise Refused(f"{provider.name} charges your account for each picture ({len(steps)} here). {provider.pricing_note}. "
                      "Run again with --yes-charge once the user has agreed to pay for it.")
    provider.need_key()
    done, files = [], {}
    for s in steps:
        source = None
        if s.get("from"):
            p = files.get(s["from"]) or find_picture(folder, s["from"])
            if not p:
                raise InputError(f"step {s['id']} edits the {s['from']} picture, which is not in {folder}")
            data = p.read_bytes()
            source = (data, sniff(data) or "png")
        log(f"  {s['id']}: asking {provider.name} ({provider.model}) for a {s['aspect']} picture...")
        data, cost = provider.run(prompt_for(s, provider), s["aspect"], source)
        kind = sniff(data)
        if not kind:
            raise ProviderError(f"{provider.name} sent back something that is not a picture for step {s['id']}")
        path = folder / f"{s['id']}.{'jpg' if kind == 'jpeg' else kind}"
        for old in folder.glob(f"{s['id']}.*"):
            if old.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and old != path:
                old.unlink()
        path.write_bytes(data)
        files[s["id"]] = path
        w, h = dimensions(data)
        done.append({"step": s["id"], "file": str(path), "size": [w, h], "provider": provider.name, "model": provider.model,
                     "seed": provider.seed, **cost})
        if cost.get("usd_estimate"):
            extra = f", about ${cost['usd_estimate']} (estimate)"
        elif "neurons_estimate" in cost:
            extra = f", about {cost['neurons_estimate']:.0f} free neurons ({cost['neurons_today']:.0f} of BeHim's 9,000 today)"
        else:
            extra = ", free"
        log(f"  {s['id']}: saved {path.name} ({w}x{h}){extra}")
    return done


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Get the pictures for a page: free in the background (Cloudflare), from your own image tool, or a paid API.")
    ap.add_argument("--brief", help="brief.json from mockup_brief.py")
    ap.add_argument("--provider", default="manual", choices=["manual", *PROVIDERS])
    ap.add_argument("--model", help="the provider's model id (cloudflare: flux-2-klein-4b or phoenix-1.0, free; "
                                    "flux-3-image-klein, paid from AI Gateway credits)")
    ap.add_argument("--quality", help="openai: low, medium, high (default high); gemini: image size 1K, 2K (default 2K); "
                                      "cloudflare flux-3-image-klein: 1k, 1.5k, 2k (default 1.5k)")
    ap.add_argument("--seed", type=int, help="cloudflare: a fixed seed; the same prompt and seed give the same picture (a new seed makes a new one)")
    ap.add_argument("--skip", action="append", default=[], choices=list(STEPS), help="leave out a step (repeatable), e.g. --skip phone")
    ap.add_argument("--out", help="folder for the pictures (default: the brief's folder)")
    ap.add_argument("--yes-charge", action="store_true", help="allow a paid provider to charge the user's account")
    ap.add_argument("--dry-run", action="store_true", help="show the requests a provider would get, and send nothing")
    ap.add_argument("--check", metavar="FOLDER", help="check the pictures in a folder and stop")
    ap.add_argument("--setup", choices=["cloudflare"], help="connect Cloudflare (the user runs this in their own terminal)")
    ap.add_argument("--status", action="store_true", help="is Cloudflare connected, and how much of today's allowance has BeHim used?")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.setup:
            setup_cloudflare()
            return 0
        if a.status:
            st = status()
            if a.json:
                print(json.dumps(st, indent=2))
            elif not st["cloudflare"]:
                print("Cloudflare: not connected. The user can connect it once with: python imagegen.py --setup cloudflare")
            elif st["paid"]:
                print(f"Cloudflare: connected, set to {st['model']}, which is paid (about ${st['usd_per_picture_estimate']:.3f} a picture "
                      "from AI Gateway credits): ask the user before running it with --yes-charge, or use --model "
                      f"{Cloudflare.FREE_MODEL} for free.")
            else:
                print(f"Cloudflare: connected; BeHim has used about {st['neurons_today']:.0f} of its {st['daily_limit']:,} neurons today "
                      f"(room for about {st['page_pictures_left']} page pictures).")
            return 0
        if a.check:
            problems = check_folder(Path(a.check))
            print(json.dumps({"ok": not problems, "problems": problems}, indent=2) if a.json else
                  ("pictures OK" if not problems else "\n".join("problem: " + p for p in problems)))
            return 0 if not problems else 2
        if not a.brief:
            raise InputError("give --brief (from mockup_brief.py), or --check FOLDER, --status, or --setup cloudflare")
        brief = load_brief(Path(a.brief))
        folder = Path(a.out) if a.out else Path(a.brief).parent
        folder.mkdir(parents=True, exist_ok=True)
        if a.provider == "manual":
            path = folder / "PROMPTS.md"
            path.write_text(manual_markdown(brief, folder), encoding="utf-8")
            print(f"Wrote {path}: paste the prompts into your image tool and save the pictures in {folder}.")
            return 0
        prov = PROVIDERS[a.provider](a.model, a.quality)
        if a.seed is not None:
            prov.seed = a.seed
        result = run_brief(brief, folder, prov, set(a.skip), a.yes_charge, a.dry_run)
        if a.json or a.dry_run:
            print(json.dumps(result, indent=2))
        else:
            total = sum(r.get("usd_estimate") or 0 for r in result)
            print(f"Done: {len(result)} picture(s) in {folder}" + (f", about ${total:.2f} in all (estimate)" if total else ", free") + ".")
        return 0
    except InputError as ex:
        print(f"imagegen: {ex}", file=sys.stderr)
        return 2
    except Refused as ex:
        print(f"imagegen: {ex}", file=sys.stderr)
        return 4
    except ProviderError as ex:
        print(f"imagegen: {a.provider}: {ex}", file=sys.stderr)
        return 3
    except KeyboardInterrupt:
        print("imagegen: stopped", file=sys.stderr)
        return 4


if __name__ == "__main__":
    sys.exit(main())
