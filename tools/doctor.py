"""Validate a production folder before a long render."""
import json
from pathlib import Path
import re
import subprocess
import sys
import os

project=Path.cwd()
root=project.parents[1]
if (project/'episode.json').exists():
    from plan_episode import process
    process(project)
sys.path.insert(0,str(project))
from timeline import shots, starts
from playwright.sync_api import sync_playwright
from render import ctx
from importlib.metadata import version

for path in ['characters/park_leads.js','characters/park-poses.png','tools/fonts/LilitaOne.ttf',
             'engine/web/lib/three.module.js','reference/ricks-study/coaster_sheet.jpg']:
    if not (root/path).is_file():
        raise SystemExit('Missing '+path)
for name in ['scene.js','export.html','movie.py','surfaces.py','atmosphere.py',project.name+'_cast.js']:
    if not Path(name).is_file():raise SystemExit('Missing '+name)
print('Graphics',ctx.info['GL_RENDERER'])
print('Speech',version('supertonic'),version('onnxruntime'))
encoders=subprocess.check_output(['ffmpeg','-v','error','-encoders'],text=True)
for codec in ('libx264','aac'):
    if codec not in encoders:raise SystemExit('Missing codec '+codec)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    page=browser.new_page()
    if not page.evaluate("!!document.createElement('canvas').getContext('webgl2')"):
        raise SystemExit('Chromium lacks WebGL2')
    browser.close()
if Path('narration.json').exists():
    rows=json.loads(Path('narration.json').read_text(encoding='utf8'))
    times=[r[0] for r in rows]+[starts[-1]]
    if not rows or times[0]<0 or any(a>=b for a,b in zip(times,times[1:])):
        raise SystemExit('Check narration times')
    for row in rows:
        if len(row) not in (2,3,4) or not row[1].strip() or (len(row)>2 and not .90<=row[2]<=1.15):
            raise SystemExit('Check narration row '+str(row))
    def words(s):
        return re.findall('[a-z0-9]+',re.sub(r'<[^>]+>','',s.lower()))
    if words(' '.join(r[1] for r in rows)) != words(' '.join(r['text'] for r in shots)):
        print('REVIEW  Captions differ from spoken words. Check abbreviations, numbers and old text.')
if Path('audio/bed.wav').exists():
    length=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','audio/bed.wav']))
    if abs(length-starts[-1])>.04:raise SystemExit('Bed duration differs from story')
print('Ready',len(shots),'shots,',starts[-1],'seconds')
