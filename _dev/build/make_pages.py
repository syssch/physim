#!/usr/bin/env python3
"""Generate the PhySim home page, section/topic redirect pages, 404 page and favicon."""
import json, shutil, html
from pathlib import Path

BUILD = Path(__file__).resolve().parent
SITE = BUILD.parent / 'site'
cfg = json.load(open(BUILD / 'sims.json'))
esc = html.escape

FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
           '<rect width="64" height="64" rx="14" fill="#1e3a8a"/>'
           '<ellipse cx="32" cy="32" rx="22" ry="9" fill="none" stroke="#93c5fd" stroke-width="3"/>'
           '<ellipse cx="32" cy="32" rx="22" ry="9" fill="none" stroke="#93c5fd" stroke-width="3" transform="rotate(60 32 32)"/>'
           '<ellipse cx="32" cy="32" rx="22" ry="9" fill="none" stroke="#93c5fd" stroke-width="3" transform="rotate(120 32 32)"/>'
           '<circle cx="32" cy="32" r="5" fill="#fbbf24"/></svg>')


def head(title, root, extra=''):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="Interactive physics simulations for HKDSE Physics and Junior Science, Sing Yin Secondary School.">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{root}assets/vendor/tailwind.css">
<link rel="stylesheet" href="{root}assets/vendor/inter/inter.css">
<style>
  body {{ font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif; }}
  html {{ scroll-behavior: smooth; scroll-padding-top: 72px; }}
  .card:hover img {{ transform: scale(1.03); }}
  .card img {{ transition: transform .25s ease; }}
  .chips::-webkit-scrollbar {{ display: none; }}
</style>
{extra}</head>
"""


def sim_path(sec, topic, slug):
    return '/'.join(p for p in (sec['id'], topic['id'], slug) if p)


def card(sec, topic, slug, title):
    rel = sim_path(sec, topic, slug)
    thumb = f"assets/thumbs/{rel.replace('/', '__')}.jpg"
    tag = topic['title'] if topic['id'] else sec['title']
    return f"""      <a href="{rel}/" class="card group block bg-white rounded-2xl overflow-hidden shadow-sm ring-1 ring-slate-200 hover:shadow-lg hover:ring-blue-300 transition focus:outline-none focus-visible:ring-4 focus-visible:ring-blue-400" data-search="{esc((title + ' ' + tag).lower())}">
        <div class="aspect-video overflow-hidden bg-slate-100"><img src="{thumb}" alt="" loading="lazy" width="640" height="360" class="w-full h-full object-cover"></div>
        <div class="p-3 sm:p-4">
          <h3 class="font-semibold text-slate-800 leading-snug group-hover:text-blue-700">{esc(title)}</h3>
          <p class="text-xs text-slate-500 mt-1">{esc(tag)}</p>
        </div>
      </a>"""


HOME_EXTRA = """  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/vendor/fonts/fonts.css">
<meta name="theme-color" content="#0f2147">
<style>
  :root {
    --navy-950: #0a1936;
    --navy-900: #0f2147;
    --navy-800: #18346e;
    --blue-600: #2563eb;
    --blue-400: #60a5fa;
    --gold: #fbbf24;
    --ink: #0f172a;
    --muted: #475569;
  }
  body { background: #f8fafc; color: var(--ink); }
  html { scroll-padding-top: 126px; }
  .nowrap { white-space: nowrap; }
  .skip-link {
    position: absolute; left: 12px; top: -60px; z-index: 101;
    padding: 10px 16px; border-radius: 10px; background: var(--gold);
    color: var(--navy-950); font-weight: 700; text-decoration: none;
    transition: top .15s ease;
  }
  .skip-link:focus { top: 64px; }

  /* PhySim search box inside the canonical hero banner */
  .stat-pill .mono { font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 12px; color: #93c5fd; }
  .hero-search { position: relative; width: min(100%, 420px); }
  .hero-search svg {
    position: absolute; left: 14px; top: 50%; transform: translateY(-50%);
    width: 18px; height: 18px; color: var(--muted); pointer-events: none;
  }
  .hero-search input {
    width: 100%; padding: 12px 16px 12px 42px; border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, .28); background: #fff; color: var(--ink);
    font-size: 15px; box-shadow: 0 10px 26px rgba(2, 6, 23, .28);
  }
  .hero-search input::placeholder { color: #64748b; }
  .hero-search input:focus-visible { outline: 3px solid var(--gold); outline-offset: 2px; }

  /* Sticky topic chips */
  .chips-nav {
    position: sticky; top: 52px; z-index: 20;
    background: rgba(10, 25, 54, .96); backdrop-filter: blur(10px);
    border-top: 1px solid rgba(255, 255, 255, .08);
    border-bottom: 1px solid rgba(96, 165, 250, .25);
  }
  .chips {
    max-width: 1152px; margin: 0 auto; padding: 10px 24px;
    display: flex; gap: 8px; overflow-x: auto; scrollbar-width: none;
  }
  .chips a {
    flex: 0 0 auto; padding: 7px 14px; border-radius: 999px;
    background: rgba(255, 255, 255, .08); border: 1px solid rgba(255, 255, 255, .14);
    color: #e2e8f0; font-size: 13px; font-weight: 500; white-space: nowrap; text-decoration: none;
    transition: background .15s ease, border-color .15s ease, color .15s ease;
  }
  .chips a:hover, .chips a:focus-visible {
    background: rgba(96, 165, 250, .22); border-color: var(--blue-400); color: #fff;
  }

  main h2 { font-family: 'Plus Jakarta Sans', 'Inter', sans-serif; letter-spacing: -.02em; }
  main h2 + span { font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 12px; }

  /* Shared footer */
  .site-footer {
    background: var(--navy-950); color: #cbd5e1;
    border-top: 3px solid var(--gold);
  }
  .footer-inner {
    max-width: 1152px; margin: 0 auto; padding: 26px 24px;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px;
  }
  .site-footer { font-size: 13px; }
  .footer-credit { font-size: 13px; }
  .footer-links { display: flex; flex-wrap: wrap; gap: 18px; }
  .footer-links a {
    font-size: 13px; font-weight: 500; color: #93c5fd; text-decoration: none;
  }
  .footer-links a:hover, .footer-links a:focus-visible { color: var(--gold); text-decoration: underline; }

  a:focus-visible, input:focus-visible { outline-offset: 2px; }
  @media (max-width: 640px) {
    .chips { padding: 10px 16px; }
    .footer-inner { padding: 22px 16px; }
  }

/* ---------- Canonical SYSS Physics top bar (identical on all five sites) ---------- */
.syss-bar {
  position: sticky;
  top: 0;
  z-index: 100;
  background: #0b1b3a;
  border-bottom: 1px solid rgba(147, 197, 253, 0.24);
  color: #ffffff;
  font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
}
.syss-bar-inner {
  max-width: 1200px;
  margin: 0 auto;
  min-height: 52px;
  padding: 0 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px 20px;
  flex-wrap: wrap;
}
.syss-bar-brand {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif;
  font-size: 14px;
  font-weight: 800;
  letter-spacing: -0.01em;
  color: #ffffff;
  text-decoration: none;
  white-space: nowrap;
}
.syss-bar-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: #fbbf24;
  box-shadow: 0 0 0 3px rgba(251, 191, 36, 0.22);
  flex-shrink: 0;
}
.syss-bar-links {
  display: flex;
  align-items: center;
  gap: 4px;
  flex-wrap: wrap;
}
.syss-bar-link {
  display: inline-flex;
  align-items: center;
  padding: 6px 12px;
  border-radius: 999px;
  border: 1px solid transparent;
  color: #cbd5e1;
  font-size: 13px;
  font-weight: 600;
  text-decoration: none;
  white-space: nowrap;
  transition: background-color 0.16s ease, color 0.16s ease, border-color 0.16s ease;
}
.syss-bar-link:hover,
.syss-bar-link:focus-visible {
  background: rgba(255, 255, 255, 0.12);
  color: #ffffff;
  outline: none;
}
.syss-bar-link.is-active {
  background: rgba(251, 191, 36, 0.16);
  border-color: rgba(251, 191, 36, 0.5);
  color: #fde68a;
}
@media (max-width: 640px) {
  .syss-bar-inner { padding: 0 12px; gap: 8px; flex-wrap: nowrap; }
  .syss-bar-brand { font-size: 13px; gap: 7px; }
  .syss-bar-dot { width: 8px; height: 8px; }
  .syss-bar-links { min-width: 0; flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; }
  .syss-bar-links::-webkit-scrollbar { display: none; }
  .syss-bar-link { padding: 5px 9px; font-size: 12px; }
}
@media print {
  .syss-bar { display: none; }
}
/* ---------- Canonical SYSS Physics bottom bar (same style as top bar) ---------- */
.syss-footer {
  margin-top: auto;
  background: #0b1b3a;
  border-top: 1px solid rgba(147, 197, 253, 0.24);
  color: #ffffff;
  font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
}
.syss-footer-inner {
  max-width: 1200px;
  margin: 0 auto;
  min-height: 52px;
  padding: 0 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px 20px;
  flex-wrap: wrap;
}
@media (max-width: 640px) {
  .syss-footer-inner { padding: 0 12px; gap: 8px; flex-wrap: nowrap; }
  .syss-footer .syss-bar-brand { font-size: 13px; gap: 7px; }
  .syss-footer .syss-bar-dot { width: 8px; height: 8px; }
  .syss-footer .syss-bar-links { min-width: 0; flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; }
  .syss-footer .syss-bar-links::-webkit-scrollbar { display: none; }
  .syss-footer .syss-bar-link { padding: 5px 9px; font-size: 12px; }
}
@media print {
  .syss-footer { display: none; }
}

/* ---------- Canonical SYSS Physics hero banner (PhySim, PhO, IOAA) ---------- */
.hero-banner {
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, #0c1936 0%, #162c5c 58%, #17346c 100%) !important;
  color: #f8fafc;
  border-bottom: 1px solid rgba(148, 163, 184, 0.16);
}
.hero-banner .hero-ornament {
  position: absolute;
  right: -70px;
  top: 50%;
  transform: translateY(-50%);
  width: 400px;
  height: 400px;
  opacity: 0.2;
  pointer-events: none;
}
.hero-banner .header-inner,
.hero-banner .hero-inner {
  position: relative;
  z-index: 1;
  max-width: 1200px;
  margin: 0 auto;
  padding: 22px 20px 30px;
}
.hero-banner .hero-top-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px 20px;
  flex-wrap: wrap;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(147, 197, 253, 0.16);
}
.hero-banner .hero-brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif;
  font-size: 15px;
  font-weight: 800;
  color: #ffffff;
  text-decoration: none;
  white-space: nowrap;
}
.hero-banner .hero-brand img {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  flex-shrink: 0;
}
.hero-banner .hero-brand small {
  font-family: 'JetBrains Mono', ui-monospace, monospace;
  font-size: 11.5px;
  font-weight: 500;
  color: #93c5fd;
}
.hero-banner .hero-badge {
  display: inline-flex;
  align-items: center;
  padding: 6px 12px;
  border-radius: 999px;
  background: rgba(251, 191, 36, 0.14);
  border: 1px solid rgba(251, 191, 36, 0.34);
  color: #fde68a;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}
.hero-banner .header-body {
  margin-top: 20px;
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(300px, 0.95fr);
  gap: 24px 36px;
  align-items: end;
}
.hero-banner .hero-eyebrow {
  margin: 0 0 8px;
  font-family: 'JetBrains Mono', ui-monospace, monospace;
  font-size: 11.5px;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #fbbf24;
}
.hero-banner .hero-title {
  margin: 0;
  font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif;
  font-size: clamp(30px, 4vw, 48px);
  font-weight: 800;
  line-height: 1.12;
  letter-spacing: -0.03em;
  color: #ffffff;
}
.hero-banner .hero-title span { color: #93c5fd; }
.hero-banner .hero-desc,
.hero-banner .hero-lead {
  margin: 14px 0 0;
  color: #cbd5e1;
  font-size: 15px;
  line-height: 1.62;
  max-width: 56ch;
}
.hero-banner .hero-stats,
.hero-banner .stat-pills {
  margin-top: 16px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.hero-banner .hero-stat,
.hero-banner .stat-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(147, 197, 253, 0.28);
  color: #e2e8f0;
  font-size: 12.5px;
  font-weight: 600;
}
.hero-banner .hero-stat strong,
.hero-banner .stat-pill strong {
  color: #fbbf24;
  font-family: 'JetBrains Mono', ui-monospace, monospace;
}
.hero-banner .hero-cta,
.hero-banner .hero-cta-row > a {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-top: 20px;
  padding: 10px 18px;
  border-radius: 10px;
  background: #2563eb;
  border: 1px solid rgba(147, 197, 253, 0.35);
  color: #ffffff;
  font-size: 13.5px;
  font-weight: 700;
  text-decoration: none;
  box-shadow: 0 8px 20px -6px rgba(37, 99, 235, 0.6);
  transition: background 0.16s ease;
}
.hero-banner .hero-cta:hover,
.hero-banner .hero-cta-row > a:hover {
  background: #1d4ed8;
}
.hero-banner .hero-cta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 0;
}
.hero-banner .hero-cta-row > a { margin-top: 0; }
.hero-banner .hero-actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: 0;
}
@media (max-width: 820px) {
  .hero-banner .header-body { grid-template-columns: 1fr; }
  .hero-banner .hero-ornament { width: 300px; height: 300px; opacity: 0.14; }
}
</style>
"""


def home():
    total = sum(len(t['sims']) for s in cfg['sections'] for t in s['topics'])
    topics = sum(len(s['topics']) for s in cfg['sections'])
    chips, body = [], []
    for sec in cfg['sections']:
        body.append(f"""  <section id="{sec['id']}" class="mt-10 first:mt-6" data-section>
    <div class="flex items-baseline gap-3 mb-1">
      <h2 class="text-2xl sm:text-3xl font-bold text-slate-900">{esc(sec['title'])}</h2>
      <span class="text-sm text-slate-500">{esc(sec['subtitle'])}</span>
    </div>""")
        for topic in sec['topics']:
            anchor = topic['id'] or sec['id']
            if topic['id']:
                chips.append(f'<a href="#{anchor}">{topic["icon"]} {esc(topic["title"])}</a>')
                body.append(f"""    <div id="{anchor}" class="mt-6" data-topic>
      <h3 class="text-base sm:text-lg font-semibold text-slate-700 mb-3">{topic['icon']} {esc(topic['title'])}</h3>""")
            else:
                chips.append(f'<a href="#{anchor}">{topic["icon"]} {esc(sec["title"])}</a>')
                body.append('    <div class="mt-4" data-topic>')
            body.append('    <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3 sm:gap-5">')
            for slug, title in topic['sims']:
                body.append(card(sec, topic, slug, title))
            body.append('    </div>\n    </div>')
        body.append('  </section>')

    page = head('PhySim · Physics Simulations', '', HOME_EXTRA) + f"""<body class="bg-slate-50 text-slate-800 min-h-screen">
  <div class="syss-bar">
    <div class="syss-bar-inner">
      <a class="syss-bar-brand" href="https://syssch.github.io/">
        <span class="syss-bar-dot" aria-hidden="true"></span>SYSS Physics
      </a>
      <nav class="syss-bar-links" aria-label="SYSS Physics platforms">
        <a class="syss-bar-link" href="https://syssch.github.io/">Home</a>
        <a class="syss-bar-link" href="https://syssch.github.io/physics/">DSE Practice</a>
        <a class="syss-bar-link is-active" aria-current="page" href="https://syssch.github.io/physim/">PhySim</a>
        <a class="syss-bar-link" href="https://syssch.github.io/phyo/">PhO</a>
        <a class="syss-bar-link" href="https://syssch.github.io/ioaa/">IOAA</a>
      </nav>
    </div>
  </div>
<a class="skip-link" href="#sites">Skip to simulations</a>
<header class="hero hero-banner">
  <svg class="hero-ornament" viewBox="0 0 400 400" fill="none" aria-hidden="true">
    <circle cx="200" cy="200" r="168" stroke="#93C5FD" stroke-width="1.2"/>
    <ellipse cx="200" cy="200" rx="168" ry="66" stroke="#93C5FD" stroke-width="1.4" transform="rotate(32 200 200)"/>
    <ellipse cx="200" cy="200" rx="168" ry="66" stroke="#93C5FD" stroke-width="1.4" transform="rotate(-32 200 200)"/>
    <circle cx="200" cy="200" r="10" fill="#FBBF24"/>
    <circle cx="342" cy="112" r="5" fill="#FFFFFF"/>
  </svg>
  <div class="hero-inner">
    <div class="hero-top-row">
      <a href="./" class="brand hero-brand" id="brand-home">
        <img src="favicon.svg" alt="" width="40" height="40">
        <span>PhySim</span>
      </a>
      <span class="hero-badge">{total} Interactive Simulations</span>
    </div>
    <div class="header-body">
      <div class="header-copy">
        <p class="hero-eyebrow">Sing Yin Secondary School</p>
        <h1 class="hero-title">PhySim</h1>
        <p class="hero-lead">Explore {total} interactive simulations for HKDSE Physics and Junior Science. Experiment with mechanics, waves, electricity, astronomy and more — on computers, tablets and phones.</p>
        <div class="hero-stats stat-pills" id="hero-stats" aria-label="Simulation overview">
          <span class="stat-pill"><strong>{total}</strong> simulations</span>
          <span class="stat-pill"><strong>{topics}</strong> topics</span>
          <span class="stat-pill"><span class="mono">HKDSE</span> Physics &amp; Junior Science</span>
        </div>
        <div class="hero-cta-row"><a class="hero-cta" href="#physics">Browse all simulations <span aria-hidden="true">↓</span></a></div>
      </div>
      <div class="header-actions">
        <div class="hero-search">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/></svg>
          <input id="q" type="search" placeholder="Search simulations…" aria-label="Search simulations" autocomplete="off">
        </div>
      </div>
    </div>
  </div>
</header>
<nav class="chips-nav" aria-label="Simulation topics">
  <div class="chips">
    {''.join(chips)}
  </div>
</nav>
<main id="sites" class="max-w-6xl mx-auto px-4 sm:px-6 pb-16">
{chr(10).join(body)}
  <p id="none" class="hidden mt-10 text-center text-slate-500">No simulations match your search.</p>
</main>
  <footer class="syss-footer">
    <div class="syss-footer-inner">
      <a class="syss-bar-brand" href="https://syssch.github.io/">
        <span class="syss-bar-dot" aria-hidden="true"></span>SYSS Physics
      </a>
      <nav class="syss-bar-links" aria-label="SYSS Physics platforms">
        <a class="syss-bar-link" href="https://syssch.github.io/">Home</a>
        <a class="syss-bar-link" href="https://syssch.github.io/physics/">DSE Practice</a>
        <a class="syss-bar-link is-active" aria-current="page" href="https://syssch.github.io/physim/">PhySim</a>
        <a class="syss-bar-link" href="https://syssch.github.io/phyo/">PhO</a>
        <a class="syss-bar-link" href="https://syssch.github.io/ioaa/">IOAA</a>
      </nav>
    </div>
  </footer>
<script>
(function () {{
  var q = document.getElementById('q'), cards = [].slice.call(document.querySelectorAll('[data-search]'));
  q.addEventListener('input', function () {{
    var t = q.value.trim().toLowerCase(), any = false;
    cards.forEach(function (c) {{ var m = !t || c.getAttribute('data-search').indexOf(t) >= 0; c.style.display = m ? '' : 'none'; any = any || m; }});
    document.querySelectorAll('[data-topic]').forEach(function (s) {{ s.style.display = s.querySelector('[data-search]:not([style*="none"])') ? '' : 'none'; }});
    document.querySelectorAll('[data-section]').forEach(function (s) {{ s.style.display = s.querySelector('[data-topic]:not([style*="none"])') ? '' : 'none'; }});
    document.getElementById('none').classList.toggle('hidden', any);
  }});
}})();
</script>
</body>
</html>
"""
    (SITE / 'index.html').write_text(page)


def redirect(rel_dir, target_from_root, title):
    d = SITE / rel_dir
    depth = len(Path(rel_dir).parts)
    root = '../' * depth
    url = root + target_from_root
    d.mkdir(parents=True, exist_ok=True)
    if (d / 'index.html').exists():
        return
    (d / 'index.html').write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>{esc(title)}</title>
<meta http-equiv="refresh" content="0; url={url}"><link rel="canonical" href="{url}">
</head><body><p><a href="{url}">{esc(title)}</a></p></body></html>
""")


def main():
    (SITE / 'favicon.svg').write_text(FAVICON)
    thumbs = SITE / 'assets' / 'thumbs'
    thumbs.mkdir(parents=True, exist_ok=True)
    for f in (BUILD / 'thumbs').glob('*.jpg'):
        shutil.copy(f, thumbs)
    home()
    for sec in cfg['sections']:
        redirect(sec['id'], f"#{sec['id']}", sec['title'])
        for t in sec['topics']:
            if t['id']:
                redirect(f"{sec['id']}/{t['id']}", f"#{t['id']}", t['title'])
    nf = head('Page not found · PhySim', '/physim/') + """<body class="bg-slate-50 min-h-screen flex items-center justify-center p-6 text-center">
<div><h1 class="text-2xl font-bold text-slate-800">Page not found</h1>
<p class="mt-2 text-slate-600">That simulation may have moved.</p>
<a href="/physim/" class="inline-block mt-5 px-5 py-2.5 rounded-xl bg-blue-700 text-white font-semibold">All simulations</a></div>
</body></html>
"""
    (SITE / '404.html').write_text(nf)


if __name__ == '__main__':
    main()
