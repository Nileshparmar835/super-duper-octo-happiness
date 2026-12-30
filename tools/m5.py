"""Narrate and master a timed short with the selected M5 preset."""
import json
from pathlib import Path
import subprocess as sp
import tempfile
import numpy as np
import soundfile as sf
from m5_models import prepare
from series_style import signature, stamp

def process(args, **kwargs):
    return sp.run(['ffmpeg','-hide_banner','-nostats','-y',*map(str,args)],check=True,**kwargs)

def narrate(project):
    signature(project)
    model=prepare()
    import onnxruntime as ort
    ort.disable_telemetry_events()
    from supertonic import TTS
    engine=TTS(model_dir=str(model),auto_download=False,intra_op_num_threads=2,inter_op_num_threads=1)
    style=engine.get_voice_style('M5')
    sr=engine.sample_rate
    story=json.loads((project/'story.json').read_text(encoding='utf8'))
    custom=project/'narration.json'
    lines=json.loads(custom.read_text(encoding='utf8')) if custom.exists() else [(s['start'],s['text']) for s in story['shots']]
    track=np.zeros(round(story['duration']*sr),dtype='f')
    starts=[round(row[0]*sr) for row in lines]+[len(track)]
    if not lines or min(starts)<0 or min(np.diff(starts))<=0:
        raise ValueError('Invalid narration timeline')
    report_rows=[]
    for i,row in enumerate(lines):
        start,end=starts[i:i+2]
        rate=row[2] if len(row)>2 else 1.
        if not .90<=rate<=1.15:
            raise ValueError('Voice speed outside bounds')
        np.random.seed(row[3] if len(row)>3 else 312+11*i)
        y=engine.synthesize(row[1],style,total_steps=12,speed=rate,lang='en')[0].ravel()
        natural=len(y)/sr
        n=sr//200
        h=np.max(abs(y[:len(y)//n*n].reshape(-1,n)),1)
        active=np.flatnonzero(h>max(.0015,h.max()*.008))
        if not len(active):
            raise ValueError(f'Silent narration at {row[0]}')
        y=y[max(0,active[0]*n-int(.057*sr)):min(len(y),active[-1]*n+int(.082*sr))]
        k=np.clip(len(y)/max(1,end-start-sr*.13),max(.92,.90/rate),1.15/rate)
        if abs(k-1)>.032:
            raw=process(['-v','error','-f','f32le','-ar',sr,'-ac',1,'-i','-','-af',f'atempo={k:.7f}','-f','f32le','-'],input=y.astype('<f4').tobytes(),stdout=sp.PIPE)
            y=np.frombuffer(raw.stdout,'<f4').copy()
        if len(y)>end-start:
            raise ValueError(f'Shorten the line at {row[0]}s or give it a wider window.')
        actual=rate*(float(k) if abs(k-1)>.032 else 1)
        report_rows.append(dict(start=row[0],text=row[1],seed=row[3] if len(row)>3 else 312+11*i,
                                raw_seconds=round(natural,3),rate=round(actual,4),
                                gap_seconds=round((end-start-len(y))/sr,3)))
        fade=np.linspace(0,1,min(len(y)//2,int(.04*sr)))
        y[:len(fade)]*=fade
        y[-len(fade):]*=fade[::-1]
        track[start:start+len(y)]=y*min(.119/np.sqrt(np.mean(y**2)),.89/abs(y).max())
        print(f'M5 {i+1}/{len(lines)}   {row[0]}s   {len(y)/sr:.2f}s',flush=True)
    dest=project/'out'/'M5.wav'
    with tempfile.TemporaryDirectory(dir=dest.parent) as folder:
        pcm=Path(folder)/'pcm.wav'
        sf.write(pcm,track,sr,subtype='FLOAT')
        fx='highpass=f=80,equalizer=f=255:t=q:w=1.2:g=-1.6,equalizer=f=2750:t=q:w=1.1:g=1.4,acompressor=threshold=0.118:ratio=2.1:attack=17:release=125:knee=2,loudnorm=I=-19:TP=-3:LRA=7'
        report=process(['-i',pcm,'-af',fx+':print_format=json','-f','null','-'],stderr=sp.PIPE,text=True).stderr
        j=json.loads(report[report.rindex('{'):report.rindex('}')+1])
        fx+=f":measured_I={j['input_i']}:measured_LRA={j['input_lra']}:measured_TP={j['input_tp']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
        master=Path(folder)/'master.wav'
        process(['-v','error','-i',pcm,'-af',fx,'-ar',48000,'-c:a','pcm_f32le',master])
        master.replace(dest)
    stamp(project,dest,passages=report_rows)
    return dest

if __name__=='__main__':
    print(narrate(Path.cwd()))
