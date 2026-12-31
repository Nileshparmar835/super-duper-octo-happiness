"""Silence-only tightening of the takes, then derive passage start times from the measured audio."""
import sys,json,shutil,re
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0,'../../tools')
from qwen_ryan import clean,read,SR
from ryan_delivery import MODES
work=Path('out/ryan');raw=work/'raw';raw.mkdir(exist_ok=True)
P=json.load(open('narration.json'));cfg=json.load(open('ryan.json'))
KEEP={7:.42,11:.45,16:.35}
t=0;starts=[];info=[]
for i,(_,text) in enumerate(P,1):
    f=work/f'{i:02}.wav'
    if not (raw/f.name).exists(): shutil.copy(f,raw/f.name)
    y=read(raw/f.name);y=clean(y);keep=int(KEEP.get(i,.30)*SR)
    n=len(y)//240;e=np.sqrt((y[:n*240].reshape(n,240)**2).mean(1));quiet=e<max(.0025,np.percentile(e,90)*.035)
    edges=np.flatnonzero(np.diff(np.r_[0,quiet.astype(int),0])).reshape(-1,2)
    for a,b in reversed(edges*240):
        if b-a>keep:
            m=a+keep//2;cut=b-a-keep
            r=np.linspace(0,1,240);y=np.r_[y[:m],y[m:m+240]*(1-r)+y[m+cut:m+cut+240]*r,y[m+cut+240:]]
    sf.write(f,y,SR,subtype='FLOAT')
    info.append((len(clean(y))/SR,MODES[cfg[str(i)]['tone']][1]))
speed=float(sys.argv[1])
for (L,pause),row in zip(info,P):
    row[0]=round(t,3);t+=L/speed+pause
duration=round((t+.25)*30)/30
json.dump(P,open('narration.json','w'),indent=1)
story=json.load(open('story.json'));story['duration']=duration
story['shots']=[dict(scene=i,start=r[0],text=r[1]) for i,r in enumerate(P)]
json.dump(story,open('story.json','w'),indent=1)
print('tight speech',round(sum(a for a,_ in info),2),'duration',duration)
