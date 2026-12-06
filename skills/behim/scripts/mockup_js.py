"""The in-browser half of mockup.py: pixel work done on a canvas in headless Chrome (decodes PNG, JPEG and WebP).

Loaded once into a blank local page as window.BH. Everything works in a 1536-pixel-wide grid: the mockup and its
clean copy are drawn at 1536 x round(1536 * h / w). Nothing here touches the network except Google Fonts.
"""

LIB = r"""
window.BH = (() => {
  const BH = {};
  const lum = (p, i) => 0.299 * p[i*4] + 0.587 * p[i*4+1] + 0.114 * p[i*4+2];
  BH.load = src => new Promise((ok, bad) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => bad(new Error('cannot decode ' + src)); i.src = src; });
  BH.draw = (img, W, H) => { const c = new OffscreenCanvas(W, H), g = c.getContext('2d', {willReadFrequently: true});
    g.imageSmoothingQuality = 'high'; g.drawImage(img, 0, 0, W, H); return g.getImageData(0, 0, W, H).data; };
  BH.init = async (mock, clean, W) => {
    const m = await BH.load(mock); BH.nw = m.naturalWidth; BH.nh = m.naturalHeight; BH.W = W; BH.H = Math.round(W * m.naturalHeight / m.naturalWidth);
    BH.M = BH.draw(m, BH.W, BH.H); BH.C = null;
    if (clean) { const c = await BH.load(clean); BH.cw = c.naturalWidth; BH.ch = c.naturalHeight; BH.C = BH.draw(c, BH.W, BH.H); }
    return {nw: BH.nw, nh: BH.nh, W: BH.W, H: BH.H, cw: BH.cw || 0, ch: BH.ch || 0};
  };
  BH.toURL = async (px, W, H, type, q) => { const c = new OffscreenCanvas(W, H); c.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(px), W, H), 0, 0);
    const b = await c.convertToBlob({type, quality: q}); return await new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(b); }); };
  BH.crop = async (which, box, scale, type, q) => { const [x0, y0, x1, y1] = box.map(Math.round), w = x1 - x0, h = y1 - y0, src = which === 'clean' ? BH.C : BH.M;
    const out = new Uint8ClampedArray(w * h * 4); for (let y = 0; y < h; y++) out.set(src.subarray(((y + y0) * BH.W + x0) * 4, ((y + y0) * BH.W + x0 + w) * 4), y * w * 4);
    return BH.toURL(out, w, h, type, q); };
  BH.cleanURL = (type, q) => BH.toURL(BH.C, BH.W, BH.H, type, q);

  // ---- masks and filling
  function dilate(src, W, H, r) { const out = new Uint8Array(W * H);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { if (!src[y*W+x]) continue;
      for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) { if (dx*dx + dy*dy > r*r + r) continue; const X = x + dx, Y = y + dy; if (X >= 0 && Y >= 0 && X < W && Y < H) out[Y*W+X] = 1; } }
    return out; }
  function rrect(M, W, H, rect, m, val) { const [x0, y0, x1, y1, rr] = rect, X0 = x0 - m, Y0 = y0 - m, X1 = x1 + m, Y1 = y1 + m, R = Math.max(0, rr + m);
    for (let y = Math.max(0, Y0 | 0); y <= Math.min(H - 1, Y1); y++) for (let x = Math.max(0, X0 | 0); x <= Math.min(W - 1, X1); x++) {
      const cx = Math.min(Math.max(x, X0 + R), X1 - R), cy = Math.min(Math.max(y, Y0 + R), Y1 - R); if ((x - cx) ** 2 + (y - cy) ** 2 <= R * R) M[y*W+x] = Math.max(M[y*W+x], val); } }
  // ink inside a box: 'diff' = differs from the reference picture; 'median' = stands out from the box's own middle tone
  BH.inkMask = (px, ref, box, rule) => {
    const W = BH.W, [x0, y0, x1, y1] = box.map(Math.round), w = x1 - x0, h = y1 - y0, d = new Float32Array(w * h);
    let med = 0;
    if (rule === 'median') { const ls = []; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) ls.push(lum(px, (y + y0) * W + x + x0)); ls.sort((a, b) => a - b); med = ls[ls.length >> 1]; }
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y + y0) * W + x + x0;
      d[y*w+x] = rule === 'diff' ? Math.abs(px[i*4] - ref[i*4]) + Math.abs(px[i*4+1] - ref[i*4+1]) + Math.abs(px[i*4+2] - ref[i*4+2]) : Math.abs(lum(px, i) - med) * 3; }
    const s = Float32Array.from(d).sort(), p99 = s[Math.min(s.length - 1, Math.floor(s.length * 0.995))], t = Math.max(54, 0.45 * p99);
    const m = new Uint8Array(w * h); for (let k = 0; k < m.length; k++) m[k] = d[k] > t ? 1 : 0;
    return {m, w, h, x0, y0, t, med};
  };
  BH.bbox = (mk) => { const {m, w, h, x0, y0} = mk; const rows = new Int32Array(h), cols = new Int32Array(w);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (m[y*w+x]) { rows[y]++; cols[x]++; }
    let a = -1, b = -1, c = -1, e = -1; for (let y = 0; y < h; y++) if (rows[y] >= 1) { if (a < 0) a = y; b = y; } for (let x = 0; x < w; x++) if (cols[x] >= 1) { if (c < 0) c = x; e = x; }
    if (a < 0) return null; return [x0 + c, y0 + a, x0 + e + 1, y0 + b + 1]; };
  BH.ink = (lines) => lines.map(L => { const mk = BH.inkMask(BH.M, BH.C, L.box, L.rule); const bb = BH.bbox(mk); if (!bb) return null;
    // the text colour: the most distinct third of the ink
    const px = BH.M, W = BH.W, sc = []; for (let y = 0; y < mk.h; y++) for (let x = 0; x < mk.w; x++) if (mk.m[y*mk.w+x]) { const i = (y + mk.y0) * W + x + mk.x0; sc.push([L.rule === 'diff' ? Math.abs(lum(px, i) - lum(BH.C, i)) : Math.abs(lum(px, i) - mk.med), i]); }
    sc.sort((p, q) => q[0] - p[0]); const top = sc.slice(0, Math.max(1, Math.round(sc.length / 3))); const col = [0, 1, 2].map(k => Math.round(top.reduce((s, p) => s + px[p[1]*4+k], 0) / top.length));
    return {bbox: bb, colour: col, count: sc.length}; });
  BH.fill = (box, holes) => { const [x0, y0, x1, y1] = box.map(Math.round), vals = [[], [], []];
    for (let y = y0 + 3; y < y1 - 3; y++) for (let x = x0 + 3; x < x1 - 3; x++) { if (holes.some(b => x >= b[0] - 3 && x <= b[2] + 3 && y >= b[1] - 3 && y <= b[3] + 3)) continue;
      const i = (y * BH.W + x) * 4; for (let k = 0; k < 3; k++) vals[k].push(BH.M[i+k]); }
    return vals.map(v => { v.sort((a, b) => a - b); return v.length ? v[v.length >> 1] : 0; }); };
  BH.edge = (box) => { const [x0, y0, x1, y1] = box.map(Math.round), out = [];   // brightest-third colour of the ring just inside the box (a border)
    for (let x = x0 + 12; x < x1 - 12; x++) for (const y of [y0, y0 + 1, y1 - 2, y1 - 1]) out.push((y * BH.W + x) * 4);
    out.sort((a, b) => lum(BH.M, b / 4) - lum(BH.M, a / 4)); const top = out.slice(0, Math.max(1, out.length / 3 | 0));
    return [0, 1, 2].map(k => Math.round(top.reduce((s, i) => s + BH.M[i+k], 0) / top.length)); };
  BH.glass = (box, holes) => { // tint T and strength a so that mockup ~ a*T + (1-a)*clean, top and bottom halves; a fixed at 0.55
    const a = 0.55, [x0, y0, x1, y1] = box.map(Math.round), mid = (y0 + y1) / 2, acc = [[0, 0, 0, 0], [0, 0, 0, 0]];
    for (let y = y0 + 4; y < y1 - 4; y++) for (let x = x0 + 4; x < x1 - 4; x++) { if (holes.some(b => x >= b[0] - 4 && x <= b[2] + 4 && y >= b[1] - 4 && y <= b[3] + 4)) continue;
      const i = (y * BH.W + x) * 4, h = y < mid ? 0 : 1; for (let k = 0; k < 3; k++) acc[h][k] += (BH.M[i+k] - (1 - a) * BH.C[i+k]) / a; acc[h][3]++; }
    return acc.map(v => v[3] ? [0, 1, 2].map(k => Math.max(0, Math.min(255, Math.round(v[k] / v[3])))) : [40, 30, 20]); };
  BH.align = (rects) => { // mean difference between mockup and clean outside the interface, on a blurred 1/16 grid
    const W = BH.W, H = BH.H, g = 16, gw = Math.floor(W / g), gh = Math.floor(H / g); let s = 0, n = 0;
    for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) { const x0 = i * g, y0 = j * g;
      if (rects.some(r => x0 + g > r[0] - 12 && x0 < r[2] + 12 && y0 + g > r[1] - 12 && y0 < r[3] + 12)) continue;
      const a = [0, 0, 0], b = [0, 0, 0]; for (let y = y0; y < y0 + g; y++) for (let x = x0; x < x0 + g; x++) { const k = (y * W + x) * 4; for (let c = 0; c < 3; c++) { a[c] += BH.M[k+c]; b[c] += BH.C[k+c]; } }
      s += (Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2])) / (3 * g * g); n++; }
    return n ? s / n : 0; };
  BH.inpaint = (spec) => {
    const W = BH.W, H = BH.H, N = W * H, px = BH.M, M = new Uint8Array(N);
    for (const L of spec.lines) {
      if (L.whole) { rrect(M, W, H, [...L.box, 0], 3, 1); continue; }  // small words: the whole box (catches the halo image models draw round letters)
      const mk = BH.inkMask(px, null, L.box, 'median'), hit = new Uint8Array(N);
      for (let y = 0; y < mk.h; y++) for (let x = 0; x < mk.w; x++) if (mk.m[y*mk.w+x]) hit[(y + mk.y0) * W + x + mk.x0] = 1;
      const d = dilate(hit, W, H, 4); for (let i = 0; i < N; i++) if (d[i]) M[i] = 1; }
    for (const s of spec.shapes) rrect(M, W, H, s.rect, s.m, s.kind === 'card' ? 2 : 1);
    const L = new Float32Array(N); for (let i = 0; i < N; i++) L[i] = lum(px, i);
    const near = dilate(M, W, H, 5), S = new Float32Array(N), WS = new Float32Array(N);
    for (let y = 2; y < H - 2; y++) for (let x = 2; x < W - 2; x++) { const i = y*W+x; if (near[i]) continue; let s = 0;
      for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) s += L[i + dy*W + dx]; S[i] = Math.abs(L[i] - s / 25); WS[i] = 1; }
    function pushpull(chs, w0) { const levels = [{w: w0, c: chs, W, H}];
      while (levels[levels.length-1].W > 1 || levels[levels.length-1].H > 1) { const f = levels[levels.length-1], cw = Math.max(1, f.W >> 1), ch = Math.max(1, f.H >> 1);
        const w = new Float32Array(cw*ch), c = chs.map(() => new Float32Array(cw*ch)), K = [1, 3, 3, 1];
        for (let j = 0; j < ch; j++) for (let i = 0; i < cw; i++) { let ws = 0, ks = 0; const acc = c.map(() => 0);
          for (let b = 0; b < 4; b++) { const y = Math.min(Math.max(2*j - 1 + b, 0), f.H - 1);
            for (let a = 0; a < 4; a++) { const x = Math.min(Math.max(2*i - 1 + a, 0), f.W - 1), k = K[a]*K[b], fi = y*f.W + x, fw = f.w[fi]*k; ws += fw; ks += k; for (let q = 0; q < c.length; q++) acc[q] += f.c[q][fi] * fw; } }
          const ci = j*cw + i; w[ci] = Math.min(1, 4 * ws / ks); for (let q = 0; q < c.length; q++) c[q][ci] = ws > 0 ? acc[q] / ws : 0; }
        levels.push({w, c, W: cw, H: ch}); }
      for (let l = levels.length - 2; l >= 0; l--) { const f = levels[l], k = levels[l+1];
        for (let y = 0; y < f.H; y++) for (let x = 0; x < f.W; x++) { const fi = y*f.W + x, wf = Math.min(1, f.w[fi]); if (wf >= 1) continue;
          const gx = Math.min(Math.max((x + 0.5) * k.W / f.W - 0.5, 0), k.W - 1), gy = Math.min(Math.max((y + 0.5) * k.H / f.H - 0.5, 0), k.H - 1);
          const x0 = Math.floor(gx), y0 = Math.floor(gy), x1 = Math.min(x0 + 1, k.W - 1), y1 = Math.min(y0 + 1, k.H - 1), tx = gx - x0, ty = gy - y0;
          for (let q = 0; q < f.c.length; q++) { const C = k.c[q]; const up = (C[y0*k.W+x0]*(1-tx) + C[y0*k.W+x1]*tx)*(1-ty) + (C[y1*k.W+x0]*(1-tx) + C[y1*k.W+x1]*tx)*ty; f.c[q][fi] = wf * f.c[q][fi] + (1 - wf) * up; }
          f.w[fi] = 1; } }
      return levels[0].c; }
    const R = new Float32Array(N), G = new Float32Array(N), B = new Float32Array(N), WK = new Float32Array(N);
    for (let i = 0; i < N; i++) { R[i] = px[i*4]; G[i] = px[i*4+1]; B[i] = px[i*4+2]; WK[i] = M[i] ? 0 : 1; }
    const [fr, fg, fb] = pushpull([R, G, B], WK), [fs] = pushpull([S], WS);
    // card areas: mirror the painting's fine texture from just above each card, fading towards its bottom
    const BR = 5, bl = [0, 1, 2].map(() => new Float32Array(N));
    for (let q = 0; q < 3; q++) { const tmp = new Float32Array(N);
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let s = 0, n = 0; for (let d = -BR; d <= BR; d++) { const X = x + d; if (X >= 0 && X < W) { s += px[(y*W+X)*4+q]; n++; } } tmp[y*W+x] = s / n; }
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let s = 0, n = 0; for (let d = -BR; d <= BR; d++) { const Y = y + d; if (Y >= 0 && Y < H) { s += tmp[Y*W+x]; n++; } } bl[q][y*W+x] = s / n; } }
    const fl = [fr, fg, fb];
    for (const s of spec.shapes) { if (s.kind !== 'card') continue; const [x0, y0, x1, y1] = s.rect, top = y0 - s.m, bot = y1 + s.m;
      for (let y = Math.max(0, top); y <= Math.min(H - 1, bot); y++) for (let x = Math.max(0, x0 - s.m); x <= Math.min(W - 1, x1 + s.m); x++) { const i = y*W+x; if (M[i] !== 2) continue;
        const qy = 2 * top - y - 3; if (qy < 0) continue; const qi = qy*W + x; if (M[qi]) continue; const t = Math.min(1, Math.max(0, (y - top) / Math.max(1, bot - top))), wgt = 0.85 * (1 - t * t);
        for (let q = 0; q < 3; q++) fl[q][i] += (px[qi*4+q] - bl[q][qi]) * wgt; } }
    let seed = 7; const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
    const n0 = new Float32Array(N); for (let i = 0; i < N; i++) if (M[i] === 1) { const u = Math.max(rnd(), 1e-6), v = rnd(); n0[i] = Math.sqrt(-2*Math.log(u)) * Math.cos(6.2832*v); }
    const out = new Uint8ClampedArray(px); let cnt = 0;
    for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) { const i = y*W+x; if (!M[i]) continue; cnt++;
      let n = 0; if (M[i] === 1) { for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) n += n0[i + dy*W + dx]; n = n / 3 * Math.min(fs[i], 5) * 1.3; }
      out[i*4] = fr[i] + n; out[i*4+1] = fg[i] + n; out[i*4+2] = fb[i] + n * 0.9; }
    BH.C = out; return {masked: cnt};
  };

  // ---- fonts: fit each line's size by ink height (or width, for scripts) and spacing by width; rank by mask overlap
  const loaded = {}, faces = {};
  BH.loadFont = async (fam) => {
    if (fam in loaded) return loaded[fam];
    const e = encodeURIComponent(fam).replace(/%20/g, '+');
    for (const q of [':ital,wght@0,300;0,400;0,500;0,600;1,300;1,400;1,500', ':ital,wght@0,400;1,400', ':wght@300;400;500;600', '']) {
      let r = null; try { r = await fetch('https://fonts.googleapis.com/css2?family=' + e + q + '&display=block'); } catch (x) { r = null; }
      if (r && r.ok) { const st = document.createElement('style'); st.textContent = await r.text(); document.head.append(st); break; } }
    try { await Promise.all(['normal 400', 'italic 400', 'normal 300', 'normal 500', 'normal 600'].map(s => document.fonts.load(s + ' 40px "' + fam + '"', 'AaGgSsThe'))); } catch (x) {}
    const fs = [...document.fonts].filter(f => f.family.replace(/["']/g, '') === fam && f.status === 'loaded');
    loaded[fam] = fs.length > 0; faces[fam] = {italic: fs.some(f => f.style === 'italic'), weights: [...new Set(fs.map(f => String(f.weight)))]};
    return loaded[fam]; };
  const tc = new OffscreenCanvas(2400, 600), t = tc.getContext('2d', {willReadFrequently: true});
  function ink(font, ls, text) { t.clearRect(0, 0, 2400, 600); t.font = font; t.letterSpacing = ls + 'px'; t.fillStyle = '#000'; t.textBaseline = 'alphabetic'; t.fillText(text, 200, 400);
    const d = t.getImageData(0, 0, 2400, 600).data; let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
    for (let y = 0; y < 600; y++) for (let x = 0; x < 2400; x++) if (d[(y*2400 + x)*4 + 3] > 127) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    return {x0, y0, w: x1 - x0 + 1, h: y1 - y0 + 1, d}; }
  BH.fit = async (lines, families) => {
    const masks = lines.map(L => { const mk = BH.inkMask(BH.M, BH.C, L.box, L.rule), bb = BH.bbox(mk); return {mk, bb}; });
    const out = {};
    for (const fam of families) {
      if (!(await BH.loadFont(fam))) continue;
      const per = [];
      for (let n = 0; n < lines.length; n++) { const L = lines[n], {mk, bb} = masks[n]; if (!bb) { per.push(null); continue; }
        if (L.italic && !faces[fam].italic) { per.push({iou: 0, noItalic: true}); continue; }
        const bw = bb[2] - bb[0], bh = bb[3] - bb[1]; let best = null;
        for (const wt of (L.script || L.italic ? ['400'] : ['300', '400', '500', '600'])) { if (wt !== '400' && !faces[fam].weights.includes(wt)) continue;
          const f = s => (L.italic ? 'italic ' : '') + wt + ' ' + s.toFixed(2) + 'px "' + fam + '"';
          const a = ink(f(100), 0, L.text); if (a.h <= 0 || a.w <= 0) continue;
          const S = L.script ? 100 * bw / a.w : 100 * bh / a.h, b = ink(f(S), 0, L.text), ls = L.script ? 0 : (bw - b.w) / Math.max(1, L.text.length - 1), c = ink(f(S), ls, L.text);
          let inter = 0, uni = 0;
          for (let y = bb[1]; y < bb[3]; y++) for (let x = bb[0]; x < bb[2]; x++) { const X = c.x0 + (x - bb[0]), Y = c.y0 + (y - bb[1]);
            const r = (X >= 0 && Y >= 0 && X < 2400 && Y < 600) && c.d[(Y*2400 + X)*4 + 3] > 127 ? 1 : 0, m = mk.m[(y - mk.y0) * mk.w + x - mk.x0]; inter += r & m; uni += r | m; }
          const iou = uni ? inter / uni : 0; if (!best || iou > best.iou) best = {iou, wt: +wt, size: S, ls, hr: c.h / bh}; }
        per.push(best); }
      out[fam] = per; }
    return {fits: out, boxes: masks.map(m => m.bb), faces: Object.fromEntries(families.filter(f => faces[f]).map(f => [f, faces[f]]))}; };

  // ---- measuring a screenshot of the built page
  BH.measure = async (shot, lines) => { const img = await BH.load(shot), px = BH.draw(img, BH.W, BH.H);
    return lines.map(L => { const mk = BH.inkMask(px, BH.C, L.box, L.rule); return BH.bbox(mk); }); };
  // the calibration render: the words alone on black, each line in pure red, green or blue (subpixel text smoothing
  // can't add a channel the colour lacks), each looked for only inside its own region
  BH.measureRGB = async (shot, items) => { const img = await BH.load(shot), px = BH.draw(img, BH.W, BH.H);
    return items.map(it => { const [x0, y0, x1, y1] = it.box.map(Math.round), c = it.ch; let a = 1e9, b = 1e9, e = -1, f = -1;
      for (let y = Math.max(0, y0); y < Math.min(BH.H, y1); y++) for (let x = Math.max(0, x0); x < Math.min(BH.W, x1); x++) {
        const i = (y * BH.W + x) * 4, v = px[i + c], o = Math.max(px[i + (c + 1) % 3], px[i + (c + 2) % 3]);
        if (v >= 70 && o <= 0.3 * v) { if (x < a) a = x; if (y < b) b = y; if (x + 1 > e) e = x + 1; if (y + 1 > f) f = y + 1; } }
      return e < 0 ? null : [a, b, e, f]; }); };
  // relative luminance of the art behind a box (10th, 50th and 90th percentiles), for the contrast guard
  BH.bgLum = (boxes) => boxes.map(box => { const [x0, y0, x1, y1] = box.map(Math.round), ch = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }, L = [];
    for (let y = Math.max(0, y0); y < Math.min(BH.H, y1); y++) for (let x = Math.max(0, x0); x < Math.min(BH.W, x1); x++) { const i = (y * BH.W + x) * 4;
      L.push(0.2126 * ch(BH.C[i]) + 0.7152 * ch(BH.C[i+1]) + 0.0722 * ch(BH.C[i+2])); }
    L.sort((a, b) => a - b); const q = p => L.length ? L[Math.min(L.length - 1, Math.floor(L.length * p))] : 0; return [q(0.1), q(0.5), q(0.9)]; });
  BH.board = async (a, b, labels, scale) => { const [A, B] = await Promise.all([BH.load(a), BH.load(b)]), top = 44, gap = 24;
    const W = Math.round((A.naturalWidth + B.naturalWidth) * scale + gap * 3), H = Math.round(Math.max(A.naturalHeight, B.naturalHeight) * scale + top + gap);
    const c = new OffscreenCanvas(W, H), g = c.getContext('2d'); g.fillStyle = '#1b1b1b'; g.fillRect(0, 0, W, H); g.imageSmoothingQuality = 'high';
    g.drawImage(A, gap, top, A.naturalWidth * scale, A.naturalHeight * scale); g.drawImage(B, gap * 2 + A.naturalWidth * scale, top, B.naturalWidth * scale, B.naturalHeight * scale);
    g.fillStyle = '#ddd'; g.font = '20px system-ui, sans-serif'; g.fillText(labels[0], gap, 30); g.fillText(labels[1], gap * 2 + A.naturalWidth * scale, 30);
    const bl = await c.convertToBlob({type: 'image/png'}); return await new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result); f.readAsDataURL(bl); }); };
  return BH;
})();
'ok'
"""
