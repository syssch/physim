"""Quick check of one built sim: python3 tools/probe.py <path-under-site> "<js expression>" [width=375] [screenshot.png]"""
import os, sys, threading, http.server, socketserver, functools, json
from playwright.sync_api import sync_playwright
SITE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','site')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
httpd=socketserver.TCPServer(('127.0.0.1',int(os.environ.get('PORT','8766'))),functools.partial(Q,directory=SITE)); threading.Thread(target=httpd.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    w=int(sys.argv[3]) if len(sys.argv)>3 else 375
    ctx=br.new_context(viewport={'width':w,'height':812},device_scale_factor=2,is_mobile=w<800,has_touch=w<800)
    p=ctx.new_page(); errs=[]
    p.on('pageerror',lambda e: errs.append(str(e))); p.on('console',lambda m: m.type=='error' and errs.append(m.text))
    p.on('response', lambda r: r.status>=400 and errs.append(f'{r.status} {r.url}'))
    p.goto(f"http://127.0.0.1:{os.environ.get('PORT','8766')}/{sys.argv[1]}/"); p.wait_for_timeout(1200)
    print(json.dumps(p.evaluate(sys.argv[2]),indent=0)[:3000]); print('errs',errs)
    if len(sys.argv)>4: p.screenshot(path=sys.argv[4], full_page=True)
    br.close()
httpd.shutdown()
