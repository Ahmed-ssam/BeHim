#!/usr/bin/env python3
"""Check a web page in a real browser, at four widths, and take screenshots.

What a reviewer marks by eye, measured: sideways scroll, text running into other text,
headings wider than their box, contrast, tap targets, empty or broken pictures, the
first screen (does the h1 and the main button show?), heading order, head tags, links
that go nowhere, placeholders, motion that never stops or ignores reduced motion,
hidden content, and style fidelity (colours and fonts outside the dealt direction).

It starts the system's Chrome, Edge or Chromium in headless mode with a throwaway
profile, serves the page's folder on 127.0.0.1 only, and drives the browser over the
DevTools protocol. Requests to any other host are blocked unless --allow-network is
given (then they are listed). Nothing is installed; standard library only.

Usage:
    python browser_check.py index.html
    python browser_check.py index.html --widths 1440,390 --shots .behim/shots --json
    python browser_check.py index.html --browser "C:/Program Files/Google/Chrome/Application/chrome.exe"

Exit codes: 0 no FAIL, 1 a FAIL, 2 the page could not be checked (no browser, bad path).
Set BEHIM_BROWSER to a browser executable to override discovery.
"""

from __future__ import annotations

import argparse
import base64
import functools
import http.server
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

SIZES = {1440: 900, 1024: 768, 768: 1024, 390: 844}
LOCAL_HOSTS = ("127.0.0.1", "localhost", "[::1]")
FONT_HOSTS = ("fonts.googleapis.com", "fonts.gstatic.com")  # allowed by default so pages are judged in their real type


class CheckError(Exception):
    pass


# ----------------------------------------------------------------------------- browser discovery

def find_browser(explicit: str | None = None) -> str | None:
    cands = [explicit, os.environ.get("BEHIM_BROWSER")]
    if sys.platform.startswith("win"):
        for base in (os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)"), os.environ.get("LOCALAPPDATA")):
            if base:
                cands += [os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"),
                          os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe"),
                          os.path.join(base, "Chromium", "Application", "chrome.exe")]
    elif sys.platform == "darwin":
        cands += ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  "/Applications/Chromium.app/Contents/MacOS/Chromium",
                  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "chrome", "msedge"):
        cands.append(shutil.which(name))
    for c in cands:
        if c and os.path.isfile(c):
            return c
    return None


# ----------------------------------------------------------------------------- a minimal WebSocket client

class WebSocket:
    def __init__(self, url: str, timeout: float = 30):
        u = urllib.parse.urlparse(url)
        if u.hostname not in ("127.0.0.1", "localhost"):
            raise CheckError("refusing a DevTools address that is not on this machine")
        self.sock = socket.create_connection((u.hostname, u.port), timeout=timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (f"GET {u.path} HTTP/1.1\r\nHost: {u.hostname}:{u.port}\r\nUpgrade: websocket\r\n"
               f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.sock.sendall(req.encode())
        self.buf = bytearray()
        while b"\r\n\r\n" not in self.buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise CheckError("the browser closed the DevTools connection")
            self.buf += chunk
        head, _, rest = bytes(self.buf).partition(b"\r\n\r\n")
        if b" 101 " not in head.split(b"\r\n", 1)[0]:
            raise CheckError("the browser refused the DevTools connection")
        self.buf = bytearray(rest)

    def send(self, text: str) -> None:
        data = text.encode("utf-8")
        n = len(data)
        hdr = bytearray([0x81])
        if n < 126:
            hdr.append(0x80 | n)
        elif n < 65536:
            hdr.append(0x80 | 126)
            hdr += struct.pack(">H", n)
        else:
            hdr.append(0x80 | 127)
            hdr += struct.pack(">Q", n)
        mask = os.urandom(4)
        hdr += mask
        m = (mask * (n // 4 + 1))[:n]
        masked = (int.from_bytes(data, "big") ^ int.from_bytes(m, "big")).to_bytes(n, "big") if n else b""
        self.sock.sendall(bytes(hdr) + masked)

    def _read(self, n: int) -> bytes:
        while len(self.buf) < n:
            chunk = self.sock.recv(1 << 20)
            if not chunk:
                raise CheckError("the browser closed the DevTools connection")
            self.buf += chunk
        out = bytes(self.buf[:n])
        del self.buf[:n]
        return out

    def recv(self) -> str:
        message = bytearray()
        while True:
            b1, b2 = self._read(2)
            op, n = b1 & 0x0F, b2 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._read(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._read(8))[0]
            mask = self._read(4) if b2 & 0x80 else None
            payload = self._read(n)
            if mask:
                payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
            if op == 0x8:
                raise CheckError("the browser closed the DevTools connection")
            if op == 0x9:
                continue
            message += payload
            if b1 & 0x80 and op in (0x0, 0x1, 0x2):
                return message.decode("utf-8")

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass


class DevTools:
    """Commands and events over one page's DevTools connection."""

    def __init__(self, ws: WebSocket, allow_network: bool, allow_hosts: tuple[str, ...] = ()):
        self.ws, self.allow_network, self.allow_hosts = ws, allow_network, allow_hosts
        self.next_id, self.events = 0, []
        self.blocked: list[str] = []
        self.external: list[str] = []

    def _handle_event(self, msg: dict) -> None:
        if msg.get("method") == "Fetch.requestPaused":
            p = msg["params"]
            url = p["request"]["url"]
            host = urllib.parse.urlparse(url).hostname or ""
            local = url.startswith(("data:", "blob:", "about:")) or host in ("127.0.0.1", "localhost", "::1")
            self.next_id += 1
            if local or self.allow_network or host in self.allow_hosts:
                if not local:
                    self.external.append(url)
                self.ws.send(json.dumps({"id": self.next_id, "method": "Fetch.continueRequest", "params": {"requestId": p["requestId"]}}))
            else:
                self.blocked.append(url)
                self.ws.send(json.dumps({"id": self.next_id, "method": "Fetch.failRequest",
                                         "params": {"requestId": p["requestId"], "errorReason": "BlockedByClient"}}))
            return
        self.events.append(msg)

    def call(self, method: str, params: dict | None = None, timeout: float = 45) -> dict:
        self.next_id += 1
        mid = self.next_id
        self.ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
        end = time.time() + timeout
        while time.time() < end:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == mid:
                if "error" in msg:
                    raise CheckError(f"{method}: {msg['error'].get('message')}")
                return msg.get("result", {})
            if "method" in msg:
                self._handle_event(msg)
        raise CheckError(f"{method} timed out")

    def wait_event(self, name: str, timeout: float = 30) -> dict:
        end = time.time() + timeout
        while time.time() < end:
            for i, ev in enumerate(self.events):
                if ev.get("method") == name:
                    return self.events.pop(i)
            msg = json.loads(self.ws.recv())
            if "method" in msg:
                self._handle_event(msg)
        raise CheckError(f"timed out waiting for {name}")


# ----------------------------------------------------------------------------- serving and launching

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class QuietServer(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        pass  # the browser drops connections when it closes; that is not an error worth printing


def serve(root: Path) -> tuple[http.server.ThreadingHTTPServer, int]:
    handler = functools.partial(QuietHandler, directory=str(root))
    httpd = QuietServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


def launch(exe: str, profile: Path) -> tuple[subprocess.Popen, int]:
    args = [exe, "--headless=new", "--remote-debugging-port=0", f"--user-data-dir={profile}",
            "--no-first-run", "--no-default-browser-check", "--disable-extensions", "--disable-gpu",
            "--hide-scrollbars", "--mute-audio", "--disable-background-networking", "--disable-sync",
            "--disable-component-update", "--force-color-profile=srgb", "about:blank"]
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    port_file = profile / "DevToolsActivePort"
    end = time.time() + 20
    while time.time() < end:
        if port_file.is_file():
            try:
                lines = port_file.read_text(encoding="utf-8", errors="replace").split()
            except OSError:  # on Windows the browser may still hold the file open while writing it
                lines = []
            if lines and lines[0].isdigit():
                return proc, int(lines[0])
        if proc.poll() is not None:
            break
        time.sleep(0.1)
    proc.kill()
    raise CheckError(f"the browser didn't start: {exe}")


def page_ws_url(port: int) -> str:
    end = time.time() + 10
    while time.time() < end:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5) as r:
                targets = json.loads(r.read().decode("utf-8"))
            for t in targets:
                if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                    return t["webSocketDebuggerUrl"]
        except OSError:
            pass
        time.sleep(0.2)
    raise CheckError("no page target in the browser")


# ----------------------------------------------------------------------------- the probe (runs in the page)

PROBE_JS = r"""
(async (opts) => {
  const W = innerWidth, H = innerHeight, phone = W < 600;
  const out = [];
  const add = (check, level, el, message, fix) => out.push({check, level, selector: el ? sel(el) : null, message, fix});
  function sel(el) {
    if (!el || !el.tagName) return null;
    const parts = [];
    for (let e = el, d = 0; e && e.nodeType === 1 && d < 4; e = e.parentElement, d++) {
      let s = e.tagName.toLowerCase();
      if (e.id) { parts.unshift(s + '#' + e.id); break; }
      const cls = [...e.classList].filter(c => !/^(mo|js)$/.test(c)).slice(0, 2);
      if (cls.length) s += '.' + cls.join('.');
      parts.unshift(s);
    }
    return parts.join(' > ');
  }
  // let finite animations end (entrances), at most 4 s
  const finite = document.getAnimations().filter(a => { try { return isFinite(a.effect.getComputedTiming().endTime); } catch (e) { return false; } });
  await Promise.race([Promise.all(finite.map(a => a.finished.catch(() => null))), new Promise(r => setTimeout(r, 4000))]);
  await new Promise(r => setTimeout(r, 120));

  const visible = el => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return false;
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) return false;
    for (let e = el; e; e = e.parentElement) { if (e.tagName === 'DETAILS' && !e.open && el.tagName !== 'SUMMARY' && !e.querySelector('summary').contains(el)) return false; }
    if (el.closest('.vh, .skip, [aria-hidden="true"]')) return false;
    return true;
  };
  const ownText = el => [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 0);
  const textEls = [...document.body.querySelectorAll('h1,h2,h3,h4,p,li,a,button,summary,dt,dd,th,td,span,label,figcaption,blockquote,mark,b,strong,em')]
    .filter(el => ownText(el) && visible(el));
  const rect = el => el.getBoundingClientRect();
  const absRect = el => { const r = rect(el); return {x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height, r: r.right + scrollX, b: r.bottom + scrollY}; };

  // ---- overflow (sideways scroll)
  const sw = document.documentElement.scrollWidth;
  if (sw > W + 1) {
    const wide = [...document.body.querySelectorAll('*')].filter(e => { const r = rect(e); return r.right > W + 1 && r.width > 0; })
      .filter(e => { for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if (o !== 'visible') return false; } return true; });
    add('overflow', 'FAIL', wide[0] || null, `the page scrolls sideways: ${sw}px wide at a ${W}px screen`, 'find the element past the right edge; let it wrap or shrink');
  }

  // ---- text that runs into other text
  // Two texts under the same chain of transformed boxes (a tilted card, say) move together,
  // so they are compared by their untransformed layout; a tilted box's outer rectangle is
  // bigger than the box and would report overlaps that are not on screen.
  const moved = e => { const cs = getComputedStyle(e); return cs.transform !== 'none' || (cs.rotate && cs.rotate !== 'none') || (cs.translate && cs.translate !== 'none') || (cs.scale && cs.scale !== 'none'); };
  const chainOf = el => { const out = []; for (let e = el; e && e !== document.body; e = e.parentElement) if (moved(e)) out.push(e); return out; };
  const sameChain = (p, q) => p.length === q.length && p.every((e, k) => e === q[k]);
  const boxes = textEls.map(el => ({el, r: absRect(el), chain: chainOf(el)}));
  const flatten = document.createElement('style');
  flatten.textContent = '*{transform:none!important;rotate:none!important;translate:none!important;scale:none!important}';
  document.head.appendChild(flatten);
  boxes.forEach(b => { b.flat = b.chain.length ? absRect(b.el) : b.r; });
  flatten.remove();
  let collisions = 0;
  for (let i = 0; i < boxes.length && collisions < 6; i++) {
    for (let j = i + 1; j < boxes.length && collisions < 6; j++) {
      const a = boxes[i], b = boxes[j];
      if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
      const shared = a.chain.length && sameChain(a.chain, b.chain);
      const ra = shared ? a.flat : a.r, rb = shared ? b.flat : b.r;
      const ox = Math.min(ra.r, rb.r) - Math.max(ra.x, rb.x), oy = Math.min(ra.b, rb.b) - Math.max(ra.y, rb.y);
      if (ox > 4 && oy > 4) { collisions++; add('collide', 'FAIL', a.el, `text overlaps other text (${sel(b.el)})`, 'give both their own space; check line-height, negative margins and absolute positions'); }
    }
  }

  // ---- headings wider than their box, and h1 line count
  document.querySelectorAll('h1,h2,h3').forEach(h => {
    if (!visible(h)) return;
    const range = document.createRange(); range.selectNodeContents(h);
    const tr = range.getBoundingClientRect(), hr = rect(h);
    if (tr.right > hr.right + 2 || tr.left < hr.left - 2 || h.scrollWidth > h.clientWidth + 2)
      add('heading-overflow', 'FAIL', h, `heading text runs past its box (${Math.round(tr.width)}px in ${Math.round(hr.width)}px)`, 'a long word is wider than the column: lower the size or the tracking');
  });
  const h1 = document.querySelector('h1');
  if (h1 && visible(h1)) {
    const lh = parseFloat(getComputedStyle(h1).lineHeight) || parseFloat(getComputedStyle(h1).fontSize) * 1.1;
    const lines = Math.round(rect(h1).height / lh);
    if (lines > (phone ? 6 : 5)) add('h1-lines', 'WARN', h1, `the h1 takes ${lines} lines`, 'shorten it or lower its size');
  }

  // ---- contrast
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,/]+/).filter(Boolean).map(parseFloat); return {r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1}; };
  const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const blend = (fg, bg) => ({r: fg.r * fg.a + bg.r * (1 - fg.a), g: fg.g * fg.a + bg.g * (1 - fg.a), b: fg.b * fg.a + bg.b * (1 - fg.a), a: 1});
  const ratio = (a, b) => { const la = lum(a), lb = lum(b); return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05); };
  function backdrop(el) {
    let layers = [];
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.backgroundImage && cs.backgroundImage !== 'none' && !/radial-gradient|repeating-linear-gradient/.test(cs.backgroundImage)) return null;
      const c = parse(cs.backgroundColor);
      if (c && c.a > 0) { layers.push(c); if (c.a >= 1) break; }
    }
    let base = {r: 255, g: 255, b: 255, a: 1};
    for (let i = layers.length - 1; i >= 0; i--) base = blend(layers[i], base);
    return base;
  }
  function overArt(el) {
    const r = rect(el); const cx = r.left + r.width / 2, cy = r.top + Math.min(r.height / 2, 20);
    if (cy < 0 || cy > H || cx < 0 || cx > W) return false;
    const stack = document.elementsFromPoint(cx, cy);
    for (const s of stack) { if (s === el || el.contains(s) || s.contains(el)) continue; if (s.closest('svg, img, video, canvas')) return true; const bg = parse(getComputedStyle(s).backgroundColor); if (bg && bg.a >= 1) return false; }
    return false;
  }
  let lowContrast = 0;
  const artText = [];  // text over a picture or a gradient: measured on real pixels afterwards (art_contrast in Python)
  for (const el of textEls) {
    const cs = getComputedStyle(el);
    const fg = parse(cs.color); if (!fg) continue;
    const size = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight) >= 700;
    const need = (size >= 24 || (size >= 18.66 && bold)) ? 3 : 4.5;
    const bg = backdrop(el);
    if (!bg || overArt(el)) {
      if (fg.a > 0.05 && artText.length < 60 && cs.backgroundClip !== 'text' && cs.webkitBackgroundClip !== 'text') {
        el.setAttribute('data-bc-art', String(artText.length));
        artText.push({i: artText.length, fg: [fg.r, fg.g, fg.b], need, selector: sel(el)});
      }
      continue;
    }
    const cr = ratio(blend(fg, bg), bg);
    if (cr < need - 0.05 && lowContrast < 8) { lowContrast++; add('contrast', 'FAIL', el, `text contrast ${cr.toFixed(2)}:1, needs ${need}:1`, 'darken the text or lighten the ground (tokens --ink, --muted, --bg)'); }
  }

  // ---- tap targets (phone)
  if (phone) {
    let small = 0;
    document.querySelectorAll('a[href], button, summary, input, select, textarea, [role="button"]').forEach(el => {
      if (!visible(el) || small >= 8) return;
      const p = el.parentElement;
      if (el.tagName === 'A' && p && /^(P|LI|TD|DD|SPAN)$/.test(p.tagName) && p.textContent.trim().length > el.textContent.trim().length + 3) return;
      const r = rect(el);
      if (r.height < 44 || r.width < 24) { small++; add('tap-size', 'FAIL', el, `tap target ${Math.round(r.width)}x${Math.round(r.height)}px; needs 44px tall`, 'raise min-height to 44px'); }
    });
  }

  // ---- pictures
  document.querySelectorAll('img').forEach(img => {
    if (!img.hasAttribute('alt')) add('img-alt', 'FAIL', img, 'image without alt text', 'add alt (empty alt="" for decoration)');
    if (img.complete && img.naturalWidth === 0 && visible(img)) add('img-broken', 'FAIL', img, `image did not load: ${img.getAttribute('src')}`, 'fix the path; external images are blocked unless --allow-network');
  });
  document.querySelectorAll('.hero__art, [data-visual], .card__art').forEach(v => {
    const r = rect(v);
    const drawn = v.querySelector('svg *:not(defs):not(title), img, canvas, video, picture');
    if (r.width < 8 || r.height < 8 || !drawn) add('visual-empty', 'FAIL', v, 'a picture frame is empty or has no size', 'draw the artwork (motifs.py) or remove the frame');
  });

  // ---- the first screen (only on the first, untouched load)
  if (opts.fold && h1) {
    const hr = rect(h1);
    if (hr.bottom > H) add('hero-fold', phone ? 'WARN' : 'FAIL', h1, `the h1 ends at ${Math.round(hr.bottom)}px, below the first screen (${H}px)`, 'shorten the h1 or lower its size');
    const btn = document.querySelector('main .btn--primary, main a.btn, main button');
    if (btn && rect(btn).bottom > H) add('hero-action', phone ? 'WARN' : 'FAIL', btn, `the main button is below the first screen (${Math.round(rect(btn).bottom)}px of ${H}px)`, 'tighten the hero so its button shows without scrolling');
  }

  // ---- structure and head (once)
  if (opts.structure) {
    const h1s = [...document.querySelectorAll('h1')];
    if (h1s.length !== 1) add('one-h1', 'FAIL', h1s[1] || null, `${h1s.length} h1 elements`, 'one h1 per page');
    let last = 0;
    document.querySelectorAll('h1,h2,h3,h4,h5,h6').forEach(h => { const n = +h.tagName[1]; if (last && n > last + 1) add('heading-order', 'FAIL', h, `h${last} is followed by h${n}`, 'don\'t skip heading levels'); last = n; });
    const lang = document.documentElement.getAttribute('lang');
    if (!lang) add('lang', 'FAIL', document.documentElement, 'no lang on <html>', 'set lang to the page language');
    const title = document.title.trim();
    if (!title) add('title', 'FAIL', null, 'no <title>', 'name the client and what it is');
    else if (title.length > 70) add('title', 'WARN', null, `the title is ${title.length} characters`, 'keep it under 70');
    if (!document.querySelector('meta[name="viewport"]')) add('viewport', 'FAIL', null, 'no viewport meta', 'add <meta name="viewport" content="width=device-width, initial-scale=1">');
    if (!document.querySelector('meta[name="description"]')) add('description', 'WARN', null, 'no meta description', 'add one sentence');
    if (!document.querySelector('meta[property="og:title"]')) add('share-meta', 'WARN', null, 'no og:title', 'add share tags');
    document.querySelectorAll('a[href]').forEach(a => {
      const href = a.getAttribute('href');
      if (href === '#' || href === '' || /^javascript:/i.test(href)) add('links', 'FAIL', a, `a link goes nowhere (${href || 'empty'})`, 'link a section id, a page or a mailto:');
      else if (href.startsWith('#') && href.length > 1 && !document.getElementById(decodeURIComponent(href.slice(1)))) add('links', 'FAIL', a, `no element with id "${href.slice(1)}"`, 'add the id or fix the link');
      const name = (a.getAttribute('aria-label') || a.textContent || '').trim() || (a.querySelector('img[alt]') || {}).alt;
      if (!name) add('a11y-name', 'FAIL', a, 'a link without a name', 'give it text or aria-label');
    });
    document.querySelectorAll('button').forEach(b => { if (!(b.getAttribute('aria-label') || b.textContent).trim()) add('a11y-name', 'FAIL', b, 'a button without a name', 'give it text or aria-label'); });
    const text = document.body.innerText;
    const ph = text.match(/lorem ipsum|\bTODO\b|\[(company|client|name|insert)[^\]]*\]|placeholder text|example\.com/i);
    if (ph) add('placeholder', 'FAIL', null, `placeholder text on the page: "${ph[0]}"`, 'write the real words, or leave the part out');
    const confirm = text.match(/\[confirm:[^\]]*\]/gi);
    if (confirm) add('confirm-marks', 'WARN', null, `${confirm.length} fact(s) marked [confirm: ...]`, 'list them in the report for the client to confirm');
    // buttons: one family
    const looks = new Set();
    document.querySelectorAll('main .btn, main button, .closing .btn').forEach(b => { if (!visible(b)) return; const cs = getComputedStyle(b); looks.add([cs.borderRadius, Math.round(parseFloat(cs.height) / 8), cs.fontFamily.split(',')[0], cs.fontWeight].join('|')); });
    if (looks.size > 3) add('button-styles', 'WARN', null, `${looks.size} different button looks`, 'one primary and one secondary style');
    // left edges of section content
    const lefts = new Set();
    document.querySelectorAll('main > section .sec__head, main > section > .wrap > :first-child').forEach(e => { if (visible(e) && getComputedStyle(e).textAlign !== 'center') lefts.add(Math.round(rect(e).left)); });
    if (lefts.size > 2) add('edges', 'WARN', null, `section content starts at ${lefts.size} different left edges`, 'keep one content edge');
  }

  // ---- hidden content after load
  let hidden = 0;
  document.querySelectorAll('main h1, main h2, main h3, main p, main li').forEach(el => {
    if (hidden >= 5 || el.closest('.vh, details:not([open]), [aria-hidden="true"], .nav__links')) return;
    const cs = getComputedStyle(el);
    if (cs.display !== 'none' && (parseFloat(cs.opacity) < 0.1 || cs.visibility === 'hidden') && el.textContent.trim()) { hidden++; add('hidden-content', 'FAIL', el, 'text is still invisible after the page settled', 'don\'t hide content waiting for scroll; reveal it by default'); }
  });

  // ---- motion
  const loops = document.getAnimations().filter(a => { try { return a.playState === 'running' && a.effect.getComputedTiming().endTime === Infinity; } catch (e) { return false; } });
  if (loops.length && !document.querySelector('[data-pause], .pause, button[aria-label*="ause"]')) add('loop', 'FAIL', loops[0].effect && loops[0].effect.target, `${loops.length} animation(s) loop forever with no pause control`, 'make it finite, or add a pause button');
  if (opts.reduced) {
    const running = document.getAnimations().filter(a => a.playState === 'running');
    if (running.length) add('reduced-motion', 'FAIL', running[0].effect && running[0].effect.target, `${running.length} animation(s) run under prefers-reduced-motion: reduce`, 'stop them in @media (prefers-reduced-motion: reduce)');
  }

  // ---- style fidelity: colours and fonts outside the dealt direction
  let deal = null;
  try { deal = JSON.parse((document.getElementById('behim-deal') || {}).textContent || 'null'); } catch (e) {}
  const palette = (opts.colours && opts.colours.length ? opts.colours : (deal && deal.colours) || []).map(h => ({r: parseInt(h.slice(1, 3), 16), g: parseInt(h.slice(3, 5), 16), b: parseInt(h.slice(5, 7), 16)}));
  const fid = {colours: [], fonts: []};
  if (opts.structure && palette.length) {
    const dist = (a, b) => Math.hypot(a.r - b.r, a.g - b.g, a.b - b.b);
    const nearSeg = (c, a, b) => { const ab = [b.r - a.r, b.g - a.g, b.b - a.b], ac = [c.r - a.r, c.g - a.g, c.b - a.b]; const l = ab[0] ** 2 + ab[1] ** 2 + ab[2] ** 2 || 1; const t = Math.max(0, Math.min(1, (ab[0] * ac[0] + ab[1] * ac[1] + ab[2] * ac[2]) / l)); return dist(c, {r: a.r + ab[0] * t, g: a.g + ab[1] * t, b: a.b + ab[2] * t}); };
    const fits = c => palette.some(p => dist(c, p) < 18) || palette.some((a, i) => palette.slice(i + 1).some(b => nearSeg(c, a, b) < 14));
    const seen = new Map();
    const note = (c, el) => { if (!c || c.a < 0.2) return; const k = [c.r, c.g, c.b].map(Math.round).join(','); if (!seen.has(k)) seen.set(k, {c, el, n: 0}); seen.get(k).n++; };
    document.querySelectorAll('body *').forEach(el => {
      if (!visible(el) && el.tagName !== 'rect' && el.tagName !== 'path') return;
      if (el.closest('clipPath, mask')) return;  // shapes that cut or mask are never painted
      const cs = getComputedStyle(el);
      if (ownText(el)) note(parse(cs.color), el);
      note(parse(cs.backgroundColor), el);
      if (parseFloat(cs.borderTopWidth) > 0) note(parse(cs.borderTopColor), el);
      if (el instanceof SVGElement && cs.fill && cs.fill.startsWith('rgb')) note(parse(cs.fill), el);
    });
    for (const [k, v] of seen) if (!fits(v.c)) fid.colours.push({rgb: k, count: v.n, selector: sel(v.el)});
    if (fid.colours.length) add('palette', fid.colours.length > 3 ? 'FAIL' : 'WARN', fid.colours[0] && document.querySelector(fid.colours[0].selector), `${fid.colours.length} colour(s) outside the dealt palette: ${fid.colours.slice(0, 5).map(c => 'rgb(' + c.rgb + ')').join(', ')}`, 'use the palette tokens (--bg, --surface, --ink, --muted, --accent, --m1..--m4) or mixes of them');
    if (deal && deal.fonts && h1) {
      const fam = getComputedStyle(h1).fontFamily.split(',')[0].replace(/["']/g, '').trim();
      const ok = deal.fonts.concat(deal.web_fonts || []).some(f => f.toLowerCase() === fam.toLowerCase()) || getComputedStyle(h1).fontFamily.toLowerCase().includes(deal.fonts[0].toLowerCase());
      if (!ok) add('fonts', 'WARN', h1, `the h1 is set in "${fam}", not the dealt face (${deal.fonts[0]})`, 'keep the dealt type, or record why it changed');
    }
    if (deal && deal.fonts && document.querySelector('link[href*="fonts.googleapis.com"]')) {
      try { await document.fonts.ready; } catch (e) {}
      const loaded = new Set([...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/["']/g, '').toLowerCase()));
      const missing = deal.fonts.slice(0, 2).filter(f => !loaded.has(f.toLowerCase()));
      if (missing.length) add('fonts-loaded', 'WARN', h1, `web font(s) did not load: ${missing.join(', ')}; the page fell back to system type`, 'check the font link, or that fonts.googleapis.com is reachable');
    }
  }

  // ---- facts for diversity and the report
  const metrics = opts.structure ? {
    h1Font: h1 ? getComputedStyle(h1).fontFamily : null,
    h1Size: h1 ? parseFloat(getComputedStyle(h1).fontSize) : null,
    bodyFont: getComputedStyle(document.body).fontFamily,
    bg: getComputedStyle(document.body).backgroundColor,
    sections: [...document.querySelectorAll('main > section, main > div')].map(s => s.className || s.tagName.toLowerCase()),
    heroClass: (document.querySelector('main > section') || {}).className || null,
    height: document.documentElement.scrollHeight,
    deal
  } : null;
  return {width: W, height: H, findings: out, metrics, fidelity: fid, artText};
})
"""

# the pixel pass: hide the tagged text, then find each line box on screen
ART_HIDE_JS = r"""
(async () => {
  const s = document.createElement('style'); s.id = 'bc-art-hide';
  s.textContent = '[data-bc-art], [data-bc-art] * { color: transparent !important; -webkit-text-fill-color: transparent !important; text-shadow: none !important; text-decoration-color: transparent !important; } html { scroll-behavior: auto !important; }';
  document.head.appendChild(s); scrollTo(0, 0);
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  return true;
})()
"""
ART_RECTS_JS = r"""
(async (y) => {
  if (y !== null) { scrollTo(0, y); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); }
  const rects = [];
  document.querySelectorAll('[data-bc-art]').forEach(el => {
    // the element's own text runs only: a child with its own backing (a decorated initial on its block) is not this text's ground
    // a decorated first letter (its own colour or block) has its own ground, so it is left out too
    const cs = getComputedStyle(el), fl = getComputedStyle(el, '::first-letter');
    let skipFirst = fl.color !== cs.color || fl.backgroundImage !== 'none' || fl.float !== 'none';
    const lines = [];
    for (const n of el.childNodes) {
      if (n.nodeType !== 3 || !n.textContent.trim()) continue;
      const range = document.createRange(); range.selectNodeContents(n);
      if (skipFirst) { range.setStart(n, Math.min(n.textContent.length, n.textContent.search(/\S/) + 1)); skipFirst = false; }
      lines.push(...[...range.getClientRects()].filter(r => r.width >= 2 && r.height >= 2));
    }
    if (!lines.length) return;
    const x0 = Math.min(...lines.map(r => r.left)), y0 = Math.min(...lines.map(r => r.top));
    const x1 = Math.max(...lines.map(r => r.right)), y1 = Math.max(...lines.map(r => r.bottom));
    rects.push({i: +el.getAttribute('data-bc-art'), x: x0, y: y0, w: x1 - x0, h: y1 - y0, top: y0 + scrollY,
                lines: lines.map(r => [r.left, r.top, r.width, r.height])});
  });
  return {vw: innerWidth, vh: innerHeight, sy: scrollY, max: Math.max(0, document.documentElement.scrollHeight - innerHeight), rects};
})
"""


# ----------------------------------------------------------------------------- text over pictures, on real pixels

def _lum(rgb) -> float:
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])


def _pct(vals: list[float], q: float) -> float:
    s = sorted(vals)
    return s[min(len(s) - 1, max(0, int(q * (len(s) - 1))))]


def art_contrast(dt: "DevTools", tagged: list[dict], scale: float = 0.5) -> list[dict]:
    """Contrast of text the probe could not judge (over a picture, a gradient or a painting), measured on pixels.

    The text is made transparent, each element's line boxes are captured, and every pixel behind them is compared
    with the text colour. Returns [{i, median, p10, n}] for the elements measured."""
    if not tagged:
        return []
    import pngread  # noqa: PLC0415 (only pages with text over pictures need it)
    dt.call("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "reduce"}]})
    dt.call("Runtime.evaluate", {"expression": ART_HIDE_JS, "awaitPromise": True, "returnByValue": True})
    fg = {t["i"]: t["fg"] for t in tagged}
    done: dict[int, dict] = {}

    def rects(y):
        res = dt.call("Runtime.evaluate", {"expression": f"({ART_RECTS_JS})({json.dumps(y)})", "awaitPromise": True, "returnByValue": True})
        return res["result"]["value"]

    def measure(r: dict, vh: float, vw: float, sy: float) -> None:
        x0, y0 = max(0.0, r["x"]), max(0.0, r["y"])
        x1, y1 = min(vw, r["x"] + r["w"]), min(vh, r["y"] + r["h"])
        if x1 - x0 < 2 or y1 - y0 < 2:
            return
        # the clip is in page coordinates, so add the scroll; the rects are in screen coordinates
        shot = dt.call("Page.captureScreenshot", {"format": "png", "clip": {"x": x0, "y": y0 + sy, "width": x1 - x0, "height": y1 - y0, "scale": scale}})
        w, h, px = pngread.decode(base64.b64decode(shot["data"]))
        lt = _lum(fg[r["i"]])
        step = 2 if w * h > 40000 else 1
        vals = []
        for j in range(0, h, step):
            cy = y0 + (j + 0.5) * (y1 - y0) / h
            spans = [(lx, lx + lw) for lx, ly, lw, lh in r["lines"] if ly <= cy < ly + lh]
            if not spans:
                continue
            for i in range(0, w, step):
                cx = x0 + (i + 0.5) * (x1 - x0) / w
                if any(a <= cx < b for a, b in spans):
                    lp = _lum(px[j * w + i])
                    vals.append((max(lt, lp) + 0.05) / (min(lt, lp) + 0.05))
        if vals:
            done[r["i"]] = {"i": r["i"], "median": round(_pct(vals, 0.5), 2), "p10": round(_pct(vals, 0.1), 2), "n": len(vals)}

    info = rects(0)
    for _ in range(40):
        todo = [r for r in info["rects"] if r["i"] not in done]
        whole = [r for r in todo if r["y"] >= 0 and r["y"] + r["h"] <= info["vh"]]
        for r in whole:
            measure(r, info["vh"], info["vw"], info["sy"])
            done.setdefault(r["i"], {"i": r["i"], "skipped": True})
        todo = [r for r in info["rects"] if r["i"] not in done]
        if not todo:
            break
        nxt = min(todo, key=lambda r: r["top"])
        target = max(0, min(nxt["top"] - 24, info["max"]))
        if abs(target - info["sy"]) < 1:  # taller than the screen, or cannot scroll further: measure what shows
            for r in todo:
                if r["y"] < info["vh"] and r["y"] + r["h"] > 0:
                    measure(r, info["vh"], info["vw"], info["sy"])
                done.setdefault(r["i"], {"i": r["i"], "skipped": True})
            info = rects(None)
            continue
        info = rects(target)
    return [v for v in done.values() if not v.get("skipped")]


# ----------------------------------------------------------------------------- running

def run(page: Path, widths: list[int], shots: Path | None, root: Path | None, exe: str,
        allow_network: bool = False, colours: list[str] | None = None, full: tuple[int, ...] = (1440, 390),
        allow_fonts: bool = True) -> dict:
    page = page.resolve()
    root = (root or page.parent).resolve()
    try:
        rel = page.relative_to(root).as_posix()
    except ValueError:
        raise CheckError(f"{page} is not inside {root}")
    httpd, port = serve(root)
    profile = Path(tempfile.mkdtemp(prefix="behim-chrome-"))
    proc, wsurl, ws = None, None, None
    results = {"page": str(page), "browser": exe, "widths": [], "findings": [], "blocked": [], "external": [], "shots": []}
    try:
        proc, dport = launch(exe, profile)
        ws = WebSocket(page_ws_url(dport))
        dt = DevTools(ws, allow_network, FONT_HOSTS if allow_fonts else ())
        dt.call("Page.enable")
        dt.call("Runtime.enable")
        dt.call("Fetch.enable", {"patterns": [{"urlPattern": "*"}]})
        url = f"http://127.0.0.1:{port}/{urllib.parse.quote(rel)}"
        passes = [(w, False) for w in widths] + [(widths[0], True)]
        for i, (w, reduced) in enumerate(passes):
            h = SIZES.get(w, 900)
            dt.call("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 1, "mobile": w < 600})
            dt.call("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "reduce" if reduced else "no-preference"}]})
            dt.events.clear()
            dt.call("Page.navigate", {"url": url})
            dt.wait_event("Page.loadEventFired", timeout=40)
            opts = {"fold": not reduced, "structure": i == 0, "reduced": reduced, "colours": colours or []}
            res = dt.call("Runtime.evaluate", {"expression": f"({PROBE_JS})({json.dumps(opts)})", "awaitPromise": True,
                                               "returnByValue": True}, timeout=60)
            if "exceptionDetails" in res:
                raise CheckError("the probe failed in the page: " + json.dumps(res["exceptionDetails"])[:300])
            val = res["result"]["value"]
            for f in val["findings"]:
                f["width"] = f"{w}{' reduced-motion' if reduced else ''}"
                results["findings"].append(f)
            if val.get("metrics"):
                results["metrics"] = val["metrics"]
                results["fidelity"] = val["fidelity"]
            if not reduced:
                results["widths"].append(w)
            if shots and not reduced:
                shots.mkdir(parents=True, exist_ok=True)
                fold = dt.call("Page.captureScreenshot", {"format": "png"})
                p = shots / f"{w}-fold.png"
                p.write_bytes(base64.b64decode(fold["data"]))
                results["shots"].append(str(p))
                if w in full:
                    # the full-page capture resizes the page, which can replay entrance motion mid-shot;
                    # take it under reduced motion so it shows the settled layout (the fold shot keeps the motion)
                    dt.call("Emulation.setEmulatedMedia", {"features": [{"name": "prefers-reduced-motion", "value": "reduce"}]})
                    metrics = dt.call("Page.getLayoutMetrics")
                    ch = min(int(metrics.get("cssContentSize", metrics.get("contentSize", {})).get("height", h)), 14000)
                    shot = dt.call("Page.captureScreenshot", {"format": "png", "captureBeyondViewport": True,
                                                              "clip": {"x": 0, "y": 0, "width": w, "height": ch, "scale": 1}}, timeout=90)
                    p = shots / f"{w}-full.png"
                    p.write_bytes(base64.b64decode(shot["data"]))
                    results["shots"].append(str(p))
            if not reduced and val.get("artText"):
                # last in the pass: it hides text and scrolls the page
                tagged = {t["i"]: t for t in val["artText"]}
                bad = 0
                for m in art_contrast(dt, val["artText"]):
                    t = tagged[m["i"]]
                    results["art_text"] = results.get("art_text", 0) + 1
                    need = t["need"]
                    level = "FAIL" if m["median"] < need - 0.05 else "WARN" if m["p10"] < need - 0.05 else None
                    if level and bad < 8:
                        bad += 1
                        results["findings"].append({
                            "check": "contrast-art", "level": level, "width": str(w), "selector": t["selector"],
                            "message": f"text over a picture: {m['median']}:1 behind most of it, {m['p10']}:1 behind the worst tenth; needs {need}:1",
                            "fix": "set the words where the picture is calm, or shade under them (painted pages: --art-zone, or paint that area calmer)"})
        results["blocked"] = sorted(set(dt.blocked))
        results["external"] = sorted(set(dt.external))
    finally:
        if ws:
            ws.close()
        if proc:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
        httpd.shutdown()
        httpd.server_close()
        shutil.rmtree(profile, ignore_errors=True)
    if results["blocked"]:
        results["findings"].append({"check": "external", "level": "WARN", "width": "all", "selector": None,
                                    "message": f"{len(results['blocked'])} request(s) to other hosts were blocked: "
                                               + ", ".join(sorted({urllib.parse.urlparse(u).hostname or u for u in results['blocked']})),
                                    "fix": "inline the asset, or rerun with --allow-network if the brief allows external files"})
    results["fail"] = sum(1 for f in results["findings"] if f["level"] == "FAIL")
    results["warn"] = sum(1 for f in results["findings"] if f["level"] == "WARN")
    return results


def report(res: dict) -> str:
    lines = [f"browser_check: {res['page']}", f"  widths {', '.join(map(str, res['widths']))} + reduced motion; {Path(res['browser']).name}"]
    for f in res["findings"]:
        where = f" {f['selector']}" if f.get("selector") else ""
        lines.append(f"  {f['level']:4} {f['check']:16} @{f['width']:<6}{where}\n       {f['message']}. Fix: {f['fix']}.")
    if res.get("art_text"):
        lines.append(f"  text over pictures: {res['art_text']} measurement(s) on real pixels")
    if res.get("shots"):
        lines.append("  screenshots: " + ", ".join(Path(s).name for s in res["shots"]) + f" in {Path(res['shots'][0]).parent}")
    lines.append(f"RESULT: {'FAIL' if res['fail'] else 'PASS'} ({res['fail']} FAIL, {res['warn']} WARN)")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Check a web page in a real (headless) browser at several widths.")
    ap.add_argument("page", help="the HTML file to check")
    ap.add_argument("--widths", default="1440,1024,768,390", help="comma-separated widths (default 1440,1024,768,390)")
    ap.add_argument("--shots", default=".behim/shots", help="folder for screenshots ('' for none)")
    ap.add_argument("--root", help="folder to serve (default: the page's folder)")
    ap.add_argument("--browser", help="path to Chrome, Edge or Chromium")
    ap.add_argument("--allow-network", action="store_true", help="let the page load files from other hosts (listed)")
    ap.add_argument("--no-fonts", action="store_true", help="block Google Fonts too (by default only fonts.googleapis.com and fonts.gstatic.com may load)")
    ap.add_argument("--colours", default="", help="comma-separated hex palette for the fidelity check (default: the page's BeHim deal)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    page = Path(a.page)
    if not page.is_file():
        print(f"error: {page} not found", file=sys.stderr)
        return 2
    exe = find_browser(a.browser)
    if not exe:
        print("error: no Chrome, Edge or Chromium found; install one or set BEHIM_BROWSER", file=sys.stderr)
        return 2
    try:
        widths = [int(w) for w in a.widths.split(",") if w.strip()]
    except ValueError:
        ap.error("--widths must be numbers")
    colours = [c.strip() for c in a.colours.split(",") if c.strip()]
    res = None
    for attempt in (1, 2):
        try:
            res = run(page, widths, Path(a.shots) if a.shots else None, Path(a.root) if a.root else None, exe,
                      allow_network=a.allow_network, colours=colours, allow_fonts=not a.no_fonts)
            break
        except CheckError as e:
            # a busy machine can make the browser miss a deadline; one fresh run settles it, and the note says so
            transient = any(k in str(e) for k in ("timed out", "closed the DevTools", "didn't start", "no page target"))
            if attempt == 1 and transient:
                print(f"note: retrying once after: {e}", file=sys.stderr)
                continue
            print(f"error: {e}", file=sys.stderr)
            return 2
    print(json.dumps(res, indent=2) if a.json else report(res))
    return 1 if res["fail"] else 0


if __name__ == "__main__":
    from behim_lib import utf8_output  # print UTF-8 on Windows too

    utf8_output()
    sys.exit(main())
