#!/usr/bin/env python3
"""Load every sim at phone and desktop sizes; report overflow + JS errors; save screenshots."""
import os, json, sys, threading, http.server, socketserver, functools
from pathlib import Path
from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parent.parent / 'site'
SHOTS = Path('/tmp/shots')
SHOTS.mkdir(exist_ok=True)
PORT = 8765

OVERFLOW_JS = r"""
() => {
  const vw = document.documentElement.clientWidth;
  const sw = document.documentElement.scrollWidth;
  const wide = [];
  for (const el of document.querySelectorAll('body *')) {
    if (el.closest('.physim-home')) continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0) continue;
    if (r.right > vw + 2 || r.left < -2) {
      const cs = getComputedStyle(el);
      if (cs.position === 'fixed' || cs.visibility === 'hidden') continue;
      let anc = el.parentElement, clipped = false;
      while (anc && anc !== document.body) { const o = getComputedStyle(anc).overflowX; if (o !== 'visible') { const ar = anc.getBoundingClientRect(); if (ar.right <= vw + 2) { clipped = true; break; } } anc = anc.parentElement; }
      if (clipped) continue;
      wide.push(el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).slice(0,3).join('.') : '') + ' w=' + Math.round(r.width) + ' L=' + Math.round(r.left));
    }
  }
  // keep outermost offenders only
  return { vw, sw, docH: document.documentElement.scrollHeight, vh: innerHeight, wide: wide.slice(0, 8) };
}
"""


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Q, directory=str(SITE))
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(('127.0.0.1', PORT), h)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    only = sys.argv[1:]
    pages = sorted(p.parent.relative_to(SITE) for p in SITE.rglob('index.html') if p.parent != SITE and len(p.parent.relative_to(SITE).parts) >= 2)
    if only:
        pages = [p for p in pages if any(o in str(p) for o in only)]
    httpd = serve()
    results = {}
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--no-sandbox', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
        for mode, kw in (('mobile', dict(viewport={'width': 375, 'height': 812}, device_scale_factor=2, is_mobile=True, has_touch=True)),
                         ('desktop', dict(viewport={'width': 1280, 'height': 800}))):
            ctx = br.new_context(**kw)
            for rel in pages:
                page = ctx.new_page()
                errs = []
                page.on('pageerror', lambda e, errs=errs: errs.append('pageerror: ' + str(e)[:200]))
                page.on('console', lambda m, errs=errs: m.type == 'error' and errs.append('console: ' + m.text[:200]))
                page.on('response', lambda r, errs=errs: r.status >= 400 and errs.append(f'http{r.status}: ' + r.url[-80:]))
                page.on('requestfailed', lambda r, errs=errs: errs.append('reqfail: ' + r.url[-80:]))
                page.goto(f'http://127.0.0.1:{PORT}/{rel}/', wait_until='load')
                page.wait_for_timeout(1200)
                info = page.evaluate(OVERFLOW_JS)
                name = str(rel).replace('/', '__')
                page.screenshot(path=str(SHOTS / f'{name}.{mode}.png'), full_page=(mode == 'mobile'))
                results.setdefault(str(rel), {})[mode] = {**info, 'errors': errs[:6]}
                page.close()
            ctx.close()
        br.close()
    httpd.shutdown()
    for rel, r in results.items():
        m, d = r['mobile'], r.get('desktop', {})
        flag = 'OVERFLOW' if m['sw'] > m['vw'] + 2 else 'ok'
        print(f"{rel.split('/')[-1]:48s} mobile sw={m['sw']} docH={m['docH']} {flag}  errs(m/d)={len(m['errors'])}/{len(d.get('errors', []))}")
        for w in m['wide'][:4]:
            print('      wide:', w)
        for e in (m['errors'] + d.get('errors', []))[:4]:
            print('      err:', e)
    json.dump(results, open('/tmp/test_results.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
