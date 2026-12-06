#!/usr/bin/env python3
"""Screenshot every sim at 1280x720 and save 640x360 JPEG thumbnails into build/thumbs/."""
import os, json, threading, http.server, socketserver, functools
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
BUILD = Path(__file__).resolve().parent; SITE = BUILD.parent / 'site'; OUT = BUILD / 'thumbs'; OUT.mkdir(exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', 8767), functools.partial(Q, directory=str(SITE)))
threading.Thread(target=httpd.serve_forever, daemon=True).start()
cfg = json.load(open(BUILD / 'sims.json'))
paths = []
for sec in cfg['sections']:
    for t in sec['topics']:
        for slug, _ in t['sims']:
            paths.append('/'.join(p for p in (sec['id'], t['id'], slug) if p))
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--no-sandbox', '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    ctx = br.new_context(viewport={'width': 1280, 'height': 720})
    for rel in paths:
        name = rel.replace('/', '__')
        if (OUT / f'{name}.jpg').exists(): continue
        p = ctx.new_page(); p.goto(f'http://127.0.0.1:8767/{rel}/'); p.wait_for_timeout(2500)
        p.add_style_tag(content='.physim-home,#name-modal-overlay{display:none!important}')
        p.wait_for_timeout(200)
        tmp = f'/tmp/thumb_{name}.png'; p.screenshot(path=tmp); p.close()
        Image.open(tmp).convert('RGB').resize((640, 360), Image.LANCZOS).save(OUT / f'{name}.jpg', quality=78, optimize=True, progressive=True)
        print('thumb', rel)
    br.close()
httpd.shutdown()
