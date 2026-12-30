"""Generate timed Qwen3-TTS Ryan passages and master the reviewed performance."""
import argparse
import os
import sys
import hashlib
import json
import re
import subprocess as sp
import time
from pathlib import Path

import numpy as np
if __package__:
    from .ryan_delivery import delivery
else:
    from ryan_delivery import delivery

ROOT=Path(__file__).resolve().parents[1]
MODEL_SHA='c75ace85fa79a897d2b0f6fa05aa9e5ffd6abb869e556f7cf66b35cf87ad12f1'
SR=24000

def audio(options, pcm=None):
    return sp.check_output(['ffmpeg','-nostdin','-v','error','-y',*map(str,options)],input=pcm)

def read(path):
    return np.frombuffer(audio(['-i',path,'-ar',SR,'-ac',1,'-f','f32le','-']),'<f4').copy()

def clean(samples):
    env=np.max(abs(samples[:len(samples)//120*120].reshape(-1,120)),axis=1)
    idx=np.flatnonzero(env>max(.002,env.max()*.012))
    if not len(idx):raise ValueError('Empty take')
    return samples[max(0,idx[0]*120-1320):(idx[-1]+1)*120+1920]

def tighten(y,window):
    # Preserve speech and at least 125 ms of each long quiet interval.
    excess=len(y)-round((window-.08)*SR*1.07)
    if excess<=0:return y
    env=np.sqrt(np.mean(y[:len(y)//120*120].reshape(-1,120)**2,axis=1))
    silent=env<max(.0015,np.percentile(env,90)*.026)
    edges=np.flatnonzero(np.diff(np.r_[0,silent,0]))
    spans=[(120*a,120*b) for a,b in edges.reshape(-1,2) if b-a>30]
    for a,b in reversed(spans):
        n=min(excess,b-a-3000)
        if n<120:continue
        m=(a+b-n)//2
        ramp=np.linspace(0,1,120)
        y[m:m+120]=y[m:m+120]*(1-ramp)+y[m+n:m+n+120]*ramp
        y=np.r_[y[:m+120],y[m+n+120:]]
        excess-=n
    return y

def tempo(y,k):
    return np.frombuffer(audio(['-f','f32le','-ar',SR,'-ac',1,'-i','-','-af',f'atempo={k:.7f}','-f','f32le','-'],y.astype('<f4').tobytes()),'<f4').copy()

def plan_voice(project,lines,duration):
    spec=json.loads((project/'ryan.json').read_text()) if (project/'ryan.json').exists() else {}
    story=json.loads((project/'story.json').read_text(encoding='utf8'))
    for i,row in enumerate(lines):
        j=i+1
        window=(lines[j][0] if j<len(lines) else duration)-row[0]
        text=re.sub('<[^>]+>','',row[1]).strip()
        cfg=spec.get(str(j),{})
        alt=cfg.get('delivery',text)
        if re.findall(r"[a-z0-9]+",text.lower())!=re.findall(r"[a-z0-9]+",alt.lower()):
            raise ValueError(f'Delivery may only change punctuation for passage {j}')
        text=alt
        performance=delivery(story,lines,i,cfg)
        direction=performance['direction']
        seed=cfg.get('seed',row[3] if len(row)>3 else 4710+j)
        if not text or not isinstance(direction,str) or not direction.strip():
            raise ValueError(f'Missing words or direction for passage {j}')
        if type(seed) is not int or not 0<=seed<2**32:
            raise ValueError(f'Invalid seed for passage {j}')
        gap=min(performance['pause'],window*.2)
        yield dict(line=j,start=row[0],window=round(window,6),text=text,seed=seed,
                   review_pacing=len(text.split())/(window-gap)>3.1,**performance)


def save_plan(project,lines,duration):
    cues=list(plan_voice(project,lines,duration))
    output=project/'out'/'ryan-directions.json'
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(cues,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    for cue in cues:
        print(cue['line'],cue['tone'],'REVIEW PACING' if cue['review_pacing'] else '',cue['text'])
    print(output)
    return cues


def synth(args,project,work,lines,duration):
    cues=save_plan(project,lines,duration)
    model_id=MODEL_SHA
    loaded=None
    if args.bundled:
        sys.path.insert(0,str(ROOT/'qwen3-tts'))
        import ryan
        ryan.restore()
        model_id=json.loads((ryan.ROOT/'checksums.json').read_text())['customvoice-1.7b/model.safetensors']
    elif hashlib.file_digest(args.model.open('rb'),'sha256').hexdigest()!=MODEL_SHA:
        raise ValueError('Expected the speech.cpp Q5_K 1.7B CustomVoice model')
    for cue in cues:
        j=cue['line']
        if args.only and j not in args.only:continue
        text,seed,window,direction=(cue[k] for k in ('text','seed','window','direction'))
        dest=work/f'{j:02}.wav'
        config=dict(text=text,seed=seed,direction=direction,model=model_id)
        record=dest.with_suffix('.json')
        if not dest.exists() or not record.exists() or json.loads(record.read_text())!=config:
            start=time.time()
            tmp=dest.with_suffix('.new.wav')
            if args.bundled:
                if loaded is None:
                    loaded=ryan.load_model('auto')
                takes=list(ryan.plan([dict(text=text,direction=direction,seed=seed,pause_ms=0)],seed))
                ryan.render(takes,tmp,'auto',model=loaded)
            else:
                sp.run([args.speech,'tts',args.model,'--voice','ryan','--language','en','--device','cpu',
                        '--threads',str(args.threads),'--instructions',direction,'--temperature','0.75',
                        '--seed',str(seed),'--max-seconds',str(max(8,window*2)),'-o',tmp,text],check=True)
            clean(read(tmp))
            tmp.replace(dest)
            record.write_text(json.dumps(config,indent=2))
            print('generated in',round(time.time()-start,2),'seconds',flush=True)
        raw=clean(read(dest))
        print(j, 'raw',round(len(raw)/SR,3),'window',round(window,3),'ratio',round(len(raw)/SR/window,3),flush=True)

def master(project,work,lines,duration):
    total=round(SR*duration)
    track=np.zeros(total,'f')
    starts=[round(row[0]*SR) for row in lines]+[total]
    stats=[]
    story=json.loads((project/'story.json').read_text(encoding='utf8'))
    spec=json.loads((project/'ryan.json').read_text()) if (project/'ryan.json').exists() else {}
    for i,(a,b) in enumerate(zip(starts,starts[1:])):
        y=clean(read(work/f'{i+1:02}.wav'))
        y=tighten(y,(b-a)/SR)
        perf=delivery(story,lines,i,spec.get(str(i+1),{}))
        pause=min(perf['pause'],(b-a)/SR*.2)
        k=float(np.clip(len(y)/(b-a-SR*pause),.90,1.15))
        if .98<=k<=1 and len(y)<b-a:k=1.
        if k!=1:y=tempo(y,k)
        if len(y)>b-a:raise ValueError(f'Retake passage {i+1}, exceeds window by {(len(y)-b+a)/SR:.3f}s')
        fade=np.linspace(0,1,int(SR*.04))
        y[:len(fade)]*=fade
        y[-len(fade):]*=fade[::-1]
        y*=min(.115*10**(perf['gain_db']/20)/np.sqrt(np.mean(y**2)),.91/max(abs(y)))
        track[a:a+len(y)]=y
        stats.append(dict(line=i+1,tone=perf["tone"],start=a/SR,speed=k,gap=(b-a-len(y))/SR))
    flags=['-f','f32le','-ar',str(SR),'-ac','1','-i','-']
    fx='highpass=f=80,acompressor=threshold=0.14:ratio=2:attack=15:release=110:makeup=1.2,loudnorm=I=-19:LRA=7:TP=-3'
    stderr=sp.run(['ffmpeg','-nostdin','-hide_banner','-nostats',*flags,'-af',fx+':print_format=json','-f','null','-'],input=track.tobytes(),stderr=sp.PIPE,check=True).stderr.decode()
    j=json.loads(stderr[stderr.rindex('{'):stderr.rindex('}')+1])
    fx+=f":measured_I={j['input_i']}:measured_LRA={j['input_lra']}:measured_TP={j['input_tp']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
    dest=project/'out'/'Qwen3-Ryan.wav'
    audio([*flags,'-af',fx,'-ar',48000,'-c:a','pcm_s24le',dest],track.tobytes())
    from series_style import stamp
    passages=[]
    for entry,row in zip(stats,lines):
        cfg=json.loads((work/f"{entry['line']:02}.json").read_text())
        passages.append(dict(tone=entry['tone'],start=row[0],text=row[1],rate=entry['speed'],gap_seconds=entry['gap'],seed=cfg['seed']))
    stamp(project,dest,passages=passages,model_sha256=cfg["model"])
    print(dest)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('project',nargs='?',default='coaster')
    p.add_argument('--bundled',action='store_true',default=os.getenv('RYAN_BUNDLED')=='1',
                   help='Read local CustomVoice weights instead of downloading GGUF')
    p.add_argument('--model',type=Path)
    p.add_argument('--speech')
    p.add_argument('--threads',type=int,default=6)
    p.add_argument('--only',type=int,nargs='+')
    p.add_argument('--plan',action='store_true',help='Preview directions without loading a model')
    p.add_argument('--generate-only',action='store_true')
    args=p.parse_args()
    project=ROOT/'projects'/args.project
    from series_style import signature
    signature(project)
    lines=json.loads((project/'narration.json').read_text(encoding='utf8'))
    duration=json.loads((project/'story.json').read_text(encoding='utf8'))['duration']
    if args.plan:
        save_plan(project,lines,duration)
        sys.exit(0)
    if not args.bundled and args.model is None:
        from ryan_setup import prepare
        binary,args.model=prepare()
        args.speech=args.speech or binary
    args.speech=args.speech or 'speech'
    work=project/'out'/'ryan'
    work.mkdir(exist_ok=True,parents=True)
    synth(args,project,work,lines,duration)
    if not args.generate_only and not args.only:master(project,work,lines,duration)
