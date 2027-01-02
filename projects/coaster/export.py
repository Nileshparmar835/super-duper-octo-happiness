import json,os,sys,pathlib,threading,functools,gzip,http.server
from timeline import shots, story
from playwright.sync_api import sync_playwright
sys_path_tools=str(__import__('pathlib').Path(__file__).resolve().parents[2]/'tools')
__import__('sys').path.insert(0,sys_path_tools)
__import__('check_references').check(__import__('pathlib').Path(__file__).resolve().parent)  # RULEBOOK 52
root=pathlib.Path(__file__).resolve().parents[2]
out=pathlib.Path('out');out.mkdir(exist_ok=True)
with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root))) as server,sync_playwright() as pw:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    page=b.new_page()
    page.on('pageerror',lambda e:print(e,flush=True))
    page.goto(f'http://127.0.0.1:{server.server_port}/projects/{pathlib.Path(__file__).resolve().parent.name}/export.html')
    page.wait_for_function('!!window.shot')
    for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else sorted({shot["scene"] for shot in shots})):
        data=page.evaluate('i=>window.shot(i)',i)
        if story.get('explainer') and not json.loads(data).get('technical'):
            raise ValueError('Implement the explainer world in technical.js before rendering.')
        with gzip.open(out/f'{i}.gz','wb',compresslevel=1) as f:f.write(data.encode())
        print(i,len(data),flush=True)
    b.close()
