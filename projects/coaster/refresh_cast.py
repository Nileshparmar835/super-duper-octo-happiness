"""Refresh cached cast textures after drawing-only changes. Re-export for scene/pose changes."""
import json, gzip, os, functools, threading, http.server, pathlib
from playwright.sync_api import sync_playwright
from timeline import shots
root=pathlib.Path(__file__).resolve().parents[2]
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root))
with http.server.ThreadingHTTPServer(('127.0.0.1',0),handler) as server,sync_playwright() as pw:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(executable_path=os.environ.get("CHROMIUM"),args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    page=browser.new_page()
    page.goto(f'http://127.0.0.1:{server.server_port}/projects/{pathlib.Path.cwd().name}/export.html')
    cache={}
    for index in sorted({s["scene"] for s in shots}):
        path=pathlib.Path(f'out/{index}.gz')
        with gzip.open(path) as f:data=json.load(f)
        changed=False
        for group in data['groups']:
            cast=group.get('cast')
            if not cast:continue
            key=json.dumps(cast,sort_keys=True)
            if key not in cache:
                cache[key]=page.evaluate("""async cast=>{
                  const {castFrames}=await import('./scene.js')
                  return castFrames(cast).map(src=>{
                    const c=document.createElement('canvas')
                    c.width=384;c.height=768
                    c.getContext('2d').drawImage(src,0,0,384,768)
                    return c.toDataURL().split(',')[1]
                  })
                }""",cast)
            assert len(cache[key])==len(group['frames'])
            data['images'].update(zip(group['frames'],cache[key]))
            changed=True
        if changed:
            with gzip.open(path.with_suffix('.tmp'),'wt',compresslevel=1) as f:json.dump(data,f,separators=(',',':'))
            path.with_suffix('.tmp').replace(path)
    browser.close()
print('Updated',len(cache),'distinct character poses')
