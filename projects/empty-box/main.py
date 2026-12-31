"""python main.py still <shot_id> [u] | sheet | proof <first> <last>"""
import sys,time,json,os
from pathlib import Path
import cv2,numpy as np
from engine import Renderer
from film import Film,SHOTS,BY,FPS,DUR
import captions
HERE=Path(__file__).resolve().parent;OUT=HERE/'out'
# moment of each shot shown on the preview sheet (fraction of its length)
PICK=dict(hook=.85,laugh=.8,flap=.62,thereitis=.9,crown=.85,shock=.7,give=.9,gift=.6,empty=.85,tag=.8,open=.92,years=.8,offer=.85,sweet=.95,corner=.55,notrare=.7)
def prewarm(film,times):
    """Draw every character pose in one browser session before rendering."""
    specs={}
    real=film.tex
    def collect(key):
        if isinstance(key,dict): specs[json.dumps(key,sort_keys=True)]=key;return 'x'
        return real(key)
    film.tex=collect
    for t in times:
        i=max(k for k,s in enumerate(SHOTS) if s['start']<=t+1e-6)
        film.scene(SHOTS[i]['id'],t-SHOTS[i]['start'])
        if i and t-SHOTS[i]['start']<4/FPS: film.scene(SHOTS[i-1]['id'],t-SHOTS[i-1]['start'])
    film.tex=real
    import cast;cast.make(list(specs.values()))
    print('poses',len(specs),flush=True)
def still(film,sid,u=None):
    s=BY[sid];u=PICK.get(sid,.65) if u is None else u
    t=s['start']+u*(s['end']-s['start'])
    return captions.apply(film.frame(t),t)
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='still':
        r=Renderer(int(os.environ.get('W',540)),int(os.environ.get('W',540))*16//9);f=Film(r)
        ids=[s['id'] for s in SHOTS] if sys.argv[2]=='all' else sys.argv[2:]
        prewarm(f,[BY[i]['start']+PICK.get(i,.65)*(BY[i]['end']-BY[i]['start']) for i in ids])
        for sid in ids:
            t=time.time();cv2.imwrite(f'/tmp/{sid}.jpg',still(f,sid));print(sid,round(time.time()-t,2),flush=True)
    elif cmd=='sheet':
        (OUT/'stills-camera-v2').mkdir(exist_ok=True,parents=True);r=Renderer(1080,1920);f=Film(r);prewarm(f,[s['start']+PICK.get(s['id'],.65)*(s['end']-s['start']) for s in SHOTS]);start=time.time()
        for i,s in enumerate(SHOTS):
            p=OUT/'stills-camera-v2'/f'{i+1:02}-{s["id"]}.jpg'
            if p.exists():continue
            if time.time()-start>240: print('MORE');sys.exit(3)
            cv2.imwrite(str(p),still(f,s['id']),[cv2.IMWRITE_JPEG_QUALITY,94]);print(p.name,flush=True)
        print('DONE')
    elif cmd=='proof' or cmd=='final':
        W=360 if cmd=='proof' else 1080
        d=OUT/(cmd+'-parts-camera-v2');d.mkdir(exist_ok=True,parents=True)
        total=round(DUR*FPS);chunk=150 if cmd=='proof' else 45;r=Renderer(W,W*16//9);f=Film(r);prewarm(f,[n/FPS for n in range(total)]);start=time.time();last=0
        for a in range(0,total,chunk):
            p=d/f'{a:05}.mp4'
            if p.exists():continue
            if time.time()-start+last*1.15>270: print('MORE at',a,'of',total);sys.exit(3)
            t0=time.time()
            import subprocess
            enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{W*16//9}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast' if cmd=='proof' else 'medium','-crf','22' if cmd=='proof' else '17','-pix_fmt','yuv420p',str(p)+'.tmp.mp4'],stdin=subprocess.PIPE)
            for n in range(a,min(a+chunk,total)):
                t=n/FPS;enc.stdin.write(captions.apply(f.frame(t),t).tobytes())
            enc.stdin.close();assert enc.wait()==0;os.rename(str(p)+'.tmp.mp4',p);last=time.time()-t0;print(a,round(last,1),flush=True)
        print('DONE')
