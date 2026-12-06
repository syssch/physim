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


def head(title, root):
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
</head>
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


def home():
    total = sum(len(t['sims']) for s in cfg['sections'] for t in s['topics'])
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
                chips.append(f'<a href="#{anchor}" class="shrink-0 px-3 py-1.5 rounded-full bg-white/10 hover:bg-white/20 text-sm whitespace-nowrap">{topic["icon"]} {esc(topic["title"])}</a>')
                body.append(f"""    <div id="{anchor}" class="mt-6" data-topic>
      <h3 class="text-base sm:text-lg font-semibold text-slate-700 mb-3">{topic['icon']} {esc(topic['title'])}</h3>""")
            else:
                chips.append(f'<a href="#{anchor}" class="shrink-0 px-3 py-1.5 rounded-full bg-white/10 hover:bg-white/20 text-sm whitespace-nowrap">{topic["icon"]} {esc(sec["title"])}</a>')
                body.append('    <div class="mt-4" data-topic>')
            body.append('    <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3 sm:gap-5">')
            for slug, title in topic['sims']:
                body.append(card(sec, topic, slug, title))
            body.append('    </div>\n    </div>')
        body.append('  </section>')

    page = head('PhySim · Physics Simulations', '') + f"""<body class="bg-slate-50 text-slate-800 min-h-screen">
<header class="bg-gradient-to-br from-blue-900 via-blue-800 to-indigo-900 text-white">
  <div class="max-w-6xl mx-auto px-4 sm:px-6 pt-8 pb-5 sm:pt-12">
    <div class="flex items-center gap-3">
      <img src="favicon.svg" alt="" width="44" height="44" class="w-11 h-11">
      <div>
        <h1 class="text-3xl sm:text-4xl font-bold tracking-tight">PhySim</h1>
        <p class="text-blue-200 text-sm sm:text-base">Interactive physics simulations · Sing Yin Secondary School</p>
      </div>
    </div>
    <p class="mt-5 max-w-2xl text-blue-100 text-sm sm:text-base">{total} simulations for HKDSE Physics and Junior Science. They work on computers, tablets and phones. Tap a card to open it.</p>
    <div class="mt-5 relative max-w-md">
      <svg class="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/></svg>
      <input id="q" type="search" placeholder="Search simulations…" autocomplete="off" class="w-full pl-10 pr-4 py-2.5 rounded-xl text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-4 focus:ring-blue-300">
    </div>
  </div>
  <nav class="sticky top-0 z-10 bg-blue-950/95 backdrop-blur">
    <div class="chips max-w-6xl mx-auto px-4 sm:px-6 py-2.5 flex gap-2 overflow-x-auto" style="scrollbar-width:none">
      {''.join(chips)}
    </div>
  </nav>
</header>
<main class="max-w-6xl mx-auto px-4 sm:px-6 pb-16">
{chr(10).join(body)}
  <p id="none" class="hidden mt-10 text-center text-slate-500">No simulations match your search.</p>
</main>
<footer class="border-t border-slate-200 py-6 text-center text-xs text-slate-500">
  Sing Yin Secondary School · Physics Department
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
