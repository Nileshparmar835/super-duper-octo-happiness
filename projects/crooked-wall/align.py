"""Word timings for each Ryan passage, using PocketSphinx forced alignment (offline)."""
import json,re,subprocess,sys
from pocketsphinx import Decoder
def words_of(t): return re.findall(r"[a-z']+",t.lower())
def align(wav,text):
    pcm=subprocess.check_output(['ffmpeg','-v','error','-i',str(wav),'-ar','16000','-ac','1','-f','s16le','-'])
    d=Decoder(loglevel='FATAL')
    for w,ph in (("pearl's",'P ER L Z'),('baxter','B AE K S T ER'),("baxter's",'B AE K S T ER Z')):
        if d.lookup_word(w) is None: d.add_word(w,ph,True)
    d.set_align_text(' '.join(words_of(text)))
    d.start_utt();d.process_raw(pcm,full_utt=True);d.end_utt()
    seg=[(re.sub(r'\(\d\)','',s.word),s.start_frame/100,s.end_frame/100) for s in (d.seg() or []) if not s.word.startswith(('<','[','('))]
    if len(seg)!=len(words_of(text)): return None
    return seg
if __name__=='__main__':
    for i,(t,s) in enumerate(json.load(open('narration.json')),1):
        a=align(f'out/ryan/{i:02}.wav',s)
        print(i,'ALIGN FAIL' if a is None else ' '.join(f'{w}@{b:.2f}-{e:.2f}' for w,b,e in a))
