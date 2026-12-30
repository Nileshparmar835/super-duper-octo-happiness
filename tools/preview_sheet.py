"""Run a project's sheet.html locally and export its canvas, without encoding video."""
import argparse
import base64
import functools
import http.server
import pathlib
import os
import threading
from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("project")
parser.add_argument("--compare",action="store_true",help="Compare all rendered midpoints with the study sheet")
parser.add_argument("--cast",action="store_true",help="Show reference crops and the current lead designs")
parser.add_argument("--poses",action="store_true",help="Render the recurring cast in twelve fixed poses")
parser.add_argument("--lighting",action="store_true",help="Build the six-camera coaster lighting study")
parser.add_argument("output", type=pathlib.Path)
args = parser.parse_args()
project = (root / "projects" / args.project).resolve()
page_path = (project / ("lighting.html" if args.lighting else "poses.html" if args.poses else "cast.html" if args.cast else "compare.html" if args.compare else "sheet.html")).relative_to(root)
if not (root / page_path).is_file():
    parser.error(f"Missing {page_path}")
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server, sync_playwright() as pw:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM"),
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        page = browser.new_page()
        page.on("pageerror", lambda error: print(error))
        page.goto(f"http://127.0.0.1:{server.server_port}/{page_path}")
        page.wait_for_function("window.ready || window.err", timeout=240000)
        if error := page.evaluate("window.err"):
            raise RuntimeError(error)
        mime = "image/jpeg" if args.output.suffix.lower() in (".jpg",".jpeg") else "image/png"
        png = page.locator("#sheet").evaluate("(c, type) => c.toDataURL(type, .94).split(',')[1]", mime)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(base64.b64decode(png))
        browser.close()
    finally:
        server.shutdown()
