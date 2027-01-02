"""Render the exact character drawings to transparent PNGs, cached by pose."""
import json,hashlib,base64,functools,http.server,threading,subprocess,sys,os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
CACHE=Path(__file__).resolve().parent/'out'/'cast'
def path(spec): return CACHE/(hashlib.sha1(json.dumps(spec,sort_keys=True).encode()).hexdigest()[:16]+'.png')
def make(specs):
    CACHE.mkdir(parents=True,exist_ok=True)
    todo={path(s):s for s in specs if not path(s).exists()}
    if not todo:return
    subprocess.run([sys.executable,ROOT/'tools/build_toon.py',ROOT/'projects/crooked-wall'],check=True,stdout=subprocess.DEVNULL)
    H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT))
    H.func.log_message=lambda *a:None
    with http.server.ThreadingHTTPServer(('127.0.0.1',0),H) as srv,sync_playwright() as pw:
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/opt/pw-browsers/chromium'),args=['--no-sandbox'])
        p=b.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
        p.goto(f'http://127.0.0.1:{srv.server_port}/projects/crooked-wall/cast.html');p.wait_for_function('window.ready',timeout=60000)
        for f,s in todo.items(): f.write_bytes(base64.b64decode(p.evaluate('s=>window.make(s)',s)))
        b.close();srv.shutdown()
