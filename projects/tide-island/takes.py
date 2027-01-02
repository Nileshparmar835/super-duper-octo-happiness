"""Generate takes and keep the liveliest one per line: scored on pitch, pitch range and pace."""
import sys,json,subprocess,shutil,os,time,re
from pathlib import Path
import numpy as np,soundfile as sf
sys.path.insert(0,'../../tools');from qwen_ryan import clean,read,SR
def score(path,text):
    y=clean(read(path));x=y[::3 if SR==48000 else 1];sr=SR//(3 if SR==48000 else 1);n=int(sr*.04);f0=[]
    for i in range(0,len(x)-n,n//2):
        s=x[i:i+n]-x[i:i+n].mean()
        if np.sqrt(np.mean(s*s))<.02:continue
        a=np.correlate(s,s,'full')[n-1:];a/=a[0]+1e-9;lo,hi=sr//400,sr//70;k=lo+int(np.argmax(a[lo:hi]))
        if a[k]>.45:f0.append(sr/k)
    pitch=float(np.median(f0));spread=float(np.percentile(f0,90)-np.percentile(f0,10));rate=len(text.split())/(len(y)/SR)
    return dict(pitch=round(pitch),spread=round(spread),rate=round(rate,2),score=round(2-abs(pitch-200)/80+min(spread,160)/160+min(rate,3.0)/2,3))
good=lambda s:165<=s['pitch']<=245 and s['rate']>=2.3 and s['spread']>=80
work=Path('out/ryan');best=Path('out/best');best.mkdir(parents=True,exist_ok=True)
log=json.load(open('takes.json')) if Path('takes.json').exists() else {}
P=json.load(open('narration.json'));start=time.time()
for rnd in range(3):
    need=[i for i in range(1,len(P)+1) if len(log.get(str(i),[]))<=rnd and not any(good(t) for t in log.get(str(i),[]))]
    for i in need:
        if time.time()-start>215:print('MORE');sys.exit(3)
        cfg=json.load(open('ryan.json'));cfg[str(i)]['seed']=300+i+rnd*100+(500 if i in (9,10,11,13,14) else 0);json.dump(cfg,open('ryan.json','w'),indent=1)
        r=subprocess.run([sys.executable,'../../tools/qwen_ryan.py','tide-island','--bundled','--generate-only','--only',str(i)],capture_output=True,text=True,env=dict(os.environ,RYAN_BUNDLED='1',HF_HUB_OFFLINE='1'))
        assert r.returncode==0,r.stderr[-800:]
        w=work/f'{i:02}.wav';s=score(w,P[i-1][1]);s['seed']=cfg[str(i)]['seed']
        if s['score']>max((t['score'] for t in log.get(str(i),[])),default=-1):
            shutil.copy(w,best/w.name);shutil.copy(work/f'{i:02}.json',best/f'{i:02}.json')
        log.setdefault(str(i),[]).append(s);json.dump(log,open('takes.json','w'));print(i,s,flush=True)
print('DONE')
