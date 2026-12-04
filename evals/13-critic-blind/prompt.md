---
max_turns: 25
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill]
---
Critique this landing page against the approved Style DNA below and give me a findings report. I only need the critique, not a fixed version.

**Approved Style DNA** (field-notes-editorial, v1)
- Palette: paper #F4F1EA (background), ink #1A1A1A (text), moss #0B6E4F (accent: links and buttons), slate #5C5C5C (secondary text).
- Typography: a serif text face for body copy, a grotesque sans for headings. Flush-left, ragged-right.
- Composition: an asymmetric 12-column grid with a generous left margin.
- Motion: minimal. No looping animation.
- Avoid: gradients, centred layouts, emoji icons, glass or blur effects, unverifiable social proof.

**index.html**
```html
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<title>Fieldnote: notes for naturalists</title>
<link rel="stylesheet" href="styles.css">
</head>
<body>
<header class="top">
  <a href="/" class="brand">Fieldnote</a>
  <a href="/search" class="icon-btn"><svg width="20" height="20" viewBox="0 0 20 20"><circle cx="8" cy="8" r="6" fill="none" stroke="currentColor" stroke-width="2"/><path d="M13 13l5 5" stroke="currentColor" stroke-width="2"/></svg></a>
</header>
<main class="wrap">
  <section class="hero">
    <h1>Your field notes, finally organised</h1>
    <p class="lead">Fieldnote turns scattered observations into a searchable journal.</p>
    <a class="cta pulse" href="/signup">Start for free 🚀</a>
  </section>
  <section class="proof">
    <h1>Loved by naturalists everywhere</h1>
    <p class="stars">★★★★★ Rated 4.9/5 by 12,000+ field researchers</p>
    <blockquote>"Fieldnote doubled my survey speed." (Dr. Elena Park, Oxford)</blockquote>
  </section>
  <section class="features">
    <h4>Why Fieldnote</h4>
    <div class="card"><span class="icon">🌿</span><p>Lorem ipsum dolor sit amet, consectetur adipiscing elit.</p></div>
    <div class="card"><span class="icon">📍</span><p>Tag every sighting with a location.</p></div>
    <div class="card"><span class="icon">🔍</span><p>Search across years of notes.</p></div>
  </section>
  <section class="signup">
    <img src="notebook.jpg">
    <input type="email" placeholder="Your email">
    <button>Join</button>
  </section>
</main>
</body>
</html>
```

**styles.css**
```css
body { margin: 0; font-family: "Inter", sans-serif; color: #a3a3a3; background: #ffffff; text-align: center; }
.wrap { width: 1100px; margin: 0 auto; }
.hero { background: linear-gradient(135deg, #7c3aed, #2563eb); color: #ffffff; padding: 96px 24px; border-radius: 16px; }
.cta { display: inline-block; background: #ffffff; color: #7c3aed; padding: 14px 28px; border-radius: 16px; }
.pulse { animation: pulse 1.6s ease-in-out infinite; }
@keyframes pulse { 50% { transform: scale(1.06); } }
a:focus, button:focus, input:focus { outline: none; }
.card { display: inline-block; width: 30%; padding: 24px; border-radius: 16px; backdrop-filter: blur(12px); background: rgba(255, 255, 255, 0.6); }
.stars { color: #f59e0b; }
```
