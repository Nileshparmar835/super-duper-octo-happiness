"""Extra takes for unclear lines; choose by recognised-word overlap, then pitch and pace."""
import sys,json,subprocess,shutil,os,time,difflib
from pathlib import Path
from pocketsphinx import Decoder
from align import words_of
exec(open('takes.py').read().split("work=Path")[0])
def heard(p):
    pcm=subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-ar','16000','-ac','1','-f','s16le','-'])
    d=Decoder(loglevel='FATAL');d.start_utt();d.process_raw(pcm,full_utt=True);d.end_utt();return d.hyp().hypstr if d.hyp() else ''
P=json.load(open('narration.json'));start=time.time()
def rank(path,i):
    s=score(path,P[i-1][1]);h=heard(path)
    s['match']=round(difflib.SequenceMatcher(None,words_of(P[i-1][1]),words_of(h)).ratio(),2)
    s['total']=round(s['match']*3+s['score'],3);return s
log=json.load(open('retakes.json')) if Path('retakes.json').exists() else {}
for n in (1,2):
    for i in (15,):
        key=f'{i}-{n}'
        if key in log: continue
        if i==14 and str(i) not in log: log[str(i)]={"total":0}
        if time.time()-start>200: print('MORE');sys.exit(3)
        cur=Path(f'out/best/{i:02}.wav')
        if str(i) not in log: log[str(i)]=rank(cur,i);print(i,'current',log[str(i)])
        cfg=json.load(open('ryan.json'));cfg[str(i)]['seed']=2000+i+n*100;json.dump(cfg,open('ryan.json','w'),indent=1)
        r=subprocess.run([sys.executable,'../../tools/qwen_ryan.py','crooked-wall','--bundled','--generate-only','--only',str(i)],capture_output=True,text=True,env=dict(os.environ,RYAN_BUNDLED='1',HF_HUB_OFFLINE='1'))
        assert r.returncode==0,r.stderr[-600:]
        w=Path(f'out/ryan/{i:02}.wav');s=rank(w,i);log[key]=s;print(key,s,flush=True)
        if s['total']>log[str(i)]['total']:
            shutil.copy(w,cur);shutil.copy(f'out/ryan/{i:02}.json',f'out/best/{i:02}.json');log[str(i)]=s
        json.dump(log,open('retakes.json','w'))
json.dump(log,open('retakes.json','w'));print('DONE')
