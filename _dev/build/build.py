#!/usr/bin/env python3
"""Build the PhySim GitHub Pages site from the working sim sources.

work/<section>/<topic>/<slug>.html  ->  site/<section>/<topic>/<slug>/index.html
CDN dependencies are swapped for local copies under site/assets/vendor/.
"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

BUILD = Path(__file__).resolve().parent
WORK = BUILD.parent / 'work'
SITE = BUILD.parent / 'site'
NM = BUILD / 'node_modules'

CDN_SUBS = [
    (r'<script[^>]*src="https://cdn\.tailwindcss\.com[^"]*"[^>]*>\s*</script>',
     '<link rel="stylesheet" href="{R}assets/vendor/tailwind.css">'),
    (r'<script([^>]*)src="https://cdnjs\.cloudflare\.com/ajax/libs/three\.js/r128/three\.min\.js"',
     r'<script\1src="{R}assets/vendor/three.min.js"'),
    (r'<script([^>]*)src="https://cdn\.jsdelivr\.net/npm/three@0\.128\.0/build/three\.min\.js"',
     r'<script\1src="{R}assets/vendor/three.min.js"'),
    (r'<script([^>]*)src="https://cdn\.jsdelivr\.net/npm/three@0\.128\.0/examples/js/controls/OrbitControls\.js"',
     r'<script\1src="{R}assets/vendor/OrbitControls.js"'),
    (r'<script([^>]*)src="https://cdn\.jsdelivr\.net/npm/chart\.js"',
     r'<script\1src="{R}assets/vendor/chart.umd.js"'),
    (r'<script([^>]*)src="https://cdnjs\.cloudflare\.com/ajax/libs/chartjs-plugin-annotation/3\.0\.1/chartjs-plugin-annotation\.min\.js"',
     r'<script\1src="{R}assets/vendor/chartjs-plugin-annotation.min.js"'),
    (r'<script([^>]*)src="https://cdn\.jsdelivr\.net/npm/chartjs-plugin-annotation@3\.0\.1/dist/chartjs-plugin-annotation\.min\.js"',
     r'<script\1src="{R}assets/vendor/chartjs-plugin-annotation.min.js"'),
    (r'<script([^>]*)src="https://cdn\.jsdelivr\.net/npm/mathjax@3/es5/tex-mml-chtml\.js"',
     r'<script\1src="{R}assets/vendor/mathjax/tex-mml-chtml.js"'),
    (r'<link[^>]*href="https://cdnjs\.cloudflare\.com/ajax/libs/font-awesome/6\.[0-9.]+/css/all\.min\.css"[^>]*>',
     '<link rel="stylesheet" href="{R}assets/vendor/fontawesome/css/all.min.css">'),
    (r'<link[^>]*href="https://fonts\.googleapis\.com/css2\?family=Inter[^"]*"[^>]*>',
     '<link rel="stylesheet" href="{R}assets/vendor/inter/inter.css">'),
    (r'<link[^>]*rel="preconnect"[^>]*>\s*', ''),
    (r"@import url\('https://fonts\.googleapis\.com/css2\?family=Comic\+Neue[^']*'\);",
     "@import url('{R}assets/vendor/comic-neue/comic-neue.css'); @import url('{R}assets/vendor/inter/inter.css');"),
    (r"@import url\('https://fonts\.googleapis\.com/css2\?family=Inter[^']*'\);",
     "@import url('{R}assets/vendor/inter/inter.css');"),
    (r'"https://cdn\.jsdelivr\.net/npm/three@0\.160\.0/build/three\.module\.js"',
     '"{R}assets/vendor/three-0.160/three.module.js"'),
    (r'"https://cdn\.jsdelivr\.net/npm/three@0\.160\.0/examples/jsm/"',
     '"{R}assets/vendor/three-0.160/addons/"'),
    (r"https://cdn\.jsdelivr\.net/npm/three@0\.160\.0/examples/fonts/helvetiker_regular\.typeface\.json",
     "{R}assets/vendor/three-0.160/fonts/helvetiker_regular.typeface.json"),
    (r"https://s3-us-west-2\.amazonaws\.com/s\.cdpn\.io/141228/(earth[a-z0-9]+\.jpg)",
     r"{R}assets/img/\1"),
    (r"https://freesvg\.org/img/Hello-World-earth\.png", "{R}assets/img/Hello-World-earth.png"),
]

THREE160_ADDONS = ['controls/OrbitControls.js', 'geometries/ParametricGeometry.js', 'loaders/FontLoader.js',
                   'geometries/TextGeometry.js', 'lines/Line2.js', 'lines/LineMaterial.js',
                   'lines/LineGeometry.js', 'renderers/CSS2DRenderer.js']


def copy_three160(v):
    src = NM / 'three160/examples/jsm'
    dst = v / 'three-0.160'
    if dst.exists():
        shutil.rmtree(dst)
    (dst / 'addons').mkdir(parents=True)
    shutil.copy(NM / 'three160/build/three.module.js', dst)
    todo, seen = list(THREE160_ADDONS), set()
    while todo:
        rel = todo.pop()
        if rel in seen:
            continue
        seen.add(rel)
        f = src / rel
        (dst / 'addons' / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, dst / 'addons' / rel)
        for imp in re.findall(r"from\s+'(\.[^']+)'", f.read_text()):
            todo.append(os.path.normpath(os.path.join(os.path.dirname(rel), imp)))
    (dst / 'fonts').mkdir()
    shutil.copy(NM / 'three160/examples/fonts/helvetiker_regular.typeface.json', dst / 'fonts')



def vendor():
    v = SITE / 'assets' / 'vendor'
    v.mkdir(parents=True, exist_ok=True)
    shutil.copy(NM / 'three/build/three.min.js', v)
    shutil.copy(NM / 'three/examples/js/controls/OrbitControls.js', v)
    shutil.copy(NM / 'chart.js/dist/chart.umd.js', v)
    shutil.copy(NM / 'chartjs-plugin-annotation/dist/chartjs-plugin-annotation.min.js', v)
    # MathJax: combined component + fonts + tex extensions (skip the huge speech engine)
    mj = v / 'mathjax'
    if mj.exists():
        shutil.rmtree(mj)
    (mj / 'output/chtml/fonts').mkdir(parents=True)
    shutil.copy(NM / 'mathjax/es5/tex-mml-chtml.js', mj)
    shutil.copytree(NM / 'mathjax/es5/output/chtml/fonts/woff-v2', mj / 'output/chtml/fonts/woff-v2')
    fa = v / 'fontawesome'
    if fa.exists():
        shutil.rmtree(fa)
    (fa / 'css').mkdir(parents=True)
    shutil.copy(NM / '@fortawesome/fontawesome-free/css/all.min.css', fa / 'css')
    shutil.copytree(NM / '@fortawesome/fontawesome-free/webfonts', fa / 'webfonts')
    inter = v / 'inter'
    inter.mkdir(exist_ok=True)
    css = []
    for w in (400, 500, 600, 700):
        f = f'inter-latin-{w}-normal.woff2'
        shutil.copy(NM / '@fontsource/inter/files' / f, inter)
        css.append("@font-face{font-family:'Inter';font-style:normal;font-display:swap;"
                   f"font-weight:{w};src:url({f}) format('woff2');}}")
    (inter / 'inter.css').write_text('\n'.join(css) + '\n')
    cn = v / 'comic-neue'
    cn.mkdir(exist_ok=True)
    css = []
    for w in (400, 700):
        f = f'comic-neue-latin-{w}-normal.woff2'
        shutil.copy(NM / '@fontsource/comic-neue/files' / f, cn)
        css.append("@font-face{font-family:'Comic Neue';font-style:normal;font-display:swap;"
                   f"font-weight:{w};src:url({f}) format('woff2');}}")
    (cn / 'comic-neue.css').write_text('\n'.join(css) + '\n')
    copy_three160(v)
    img = SITE / 'assets' / 'img'
    if (BUILD / 'img').exists():
        shutil.copytree(BUILD / 'img', img, dirs_exist_ok=True)


def tailwind(tw_files):
    cfg = BUILD / 'tailwind.config.js'
    cfg.write_text('module.exports = { content: %s, theme: { extend: {} }, plugins: [] };\n'
                   % json.dumps([str(f) for f in tw_files]))
    inp = BUILD / 'tw-input.css'
    inp.write_text('@tailwind base;\n@tailwind components;\n@tailwind utilities;\n')
    subprocess.run([str(NM / '.bin/tailwindcss'), '-c', str(cfg), '-i', str(inp), '-o',
                    str(SITE / 'assets/vendor/tailwind.css'), '--minify'], check=True,
                   stderr=subprocess.DEVNULL)


META = {}
for _sec in json.load(open(BUILD / 'sims.json'))['sections']:
    for _t in _sec['topics']:
        for _slug, _title in _t['sims']:
            META['/'.join(x for x in (_sec['id'], _t['id'], _slug) if x)] = (_title, _t['id'] or _sec['id'])


def build_sim(src: Path, rel: Path):
    html = src.read_text()
    title, anchor = META[str(rel)]
    html = re.sub(r'<title>[\s\S]*?</title>', f'<title>{title} · PhySim</title>', html, count=1)
    depth = len(rel.parts)  # e.g. physics/force-and-motion/slug -> 3 levels below root
    R = '../' * depth
    uses_tw = 'cdn.tailwindcss.com' in html
    for pat, rep in CDN_SUBS:
        html = re.sub(pat, rep.replace('{R}', R), html)
    left = re.findall(r'(?:src|href)="(https?://[^"]+)"', html)
    left = [u for u in left if not u.startswith('https://syssch.github.io')]
    if left:
        print('  WARNING external refs left in', rel, left)
    inject_head = f'<link rel="icon" href="{R}favicon.svg" type="image/svg+xml">\n<link rel="stylesheet" href="{R}assets/sim.css">\n'
    if 'name="viewport"' not in html:
        inject_head = '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n' + inject_head
    html = html.replace('</head>', inject_head + '</head>', 1)
    html = re.sub(r'(<head[^>]*>)', r'\1\n<script src="' + R + 'assets/sim-early.js"></script>', html, count=1)
    up = '../' * (depth - 1)
    html = re.sub(r'</body>(?![\s\S]*</body>)', f'<script src="{R}assets/sim.js" data-root="{R}#{anchor}"></script>\n</body>', html)
    out = SITE / rel / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    return uses_tw


def main():
    if SITE.exists():
        for p in SITE.iterdir():
            if p.name != '.git':
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    SITE.mkdir(exist_ok=True)
    vendor()
    shutil.copy(BUILD / 'assets/sim.css', SITE / 'assets')
    shutil.copy(BUILD / 'assets/sim.js', SITE / 'assets')
    shutil.copy(BUILD / 'assets/sim-early.js', SITE / 'assets')
    tw_files = []
    for src in sorted(WORK.rglob('*.html')):
        relp = src.relative_to(WORK).with_suffix('')
        if build_sim(src, relp):
            tw_files.append(src)
    tailwind([*tw_files, BUILD / 'make_pages.py'])  # home page generator also uses Tailwind classes
    if (BUILD / 'make_pages.py').exists():
        subprocess.run([sys.executable, str(BUILD / 'make_pages.py')], check=True)
    (SITE / '.nojekyll').write_text('')
    shutil.copy(BUILD / 'site_README.md', SITE / 'README.md')
    print('built', sum(1 for _ in SITE.rglob('index.html')), 'pages')


if __name__ == '__main__':
    main()
