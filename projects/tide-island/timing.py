"""Word times from the mastered narration, then 31 shots cut on those words."""
import json,subprocess,re
from align import align,words_of
P=json.load(open('narration.json'));story=json.load(open('story.json'));D=story['duration']
# (passage, number of words in the shot, shot id)
S=[(1,5,'hook'),(1,6,'gone'),(2,8,'swallow'),(3,6,'buy'),(3,8,'laugh'),(4,6,'enjoy'),(4,4,'swim'),(5,8,'umbrella'),
(6,4,'tide'),(6,4,'moon'),(6,5,'date'),(7,7,'build'),(7,4,'across'),(8,5,'bigday'),(8,6,'lowest'),(9,8,'pull'),
(10,4,'tiny'),(10,4,'grow'),(11,3,'bay'),(11,3,'pier'),(11,4,'hotel'),(12,5,'deed'),(12,7,'sand'),
(13,5,'lobby'),(13,5,'mine'),(14,4,'worry'),(14,5,'rent'),(15,3,'dollar'),(15,4,'grain')]
words=[]
for i,(t0,text) in enumerate(P):
    t1=P[i+1][0] if i+1<len(P) else D
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t0),'-t',str(t1-t0),'-i','out/Qwen3-Ryan.wav','/tmp/seg.wav'],check=True)
    a=align('/tmp/seg.wav',text);toks=text.split()
    assert a and len(a)==len(toks),(i+1,text,a)
    for tok,(_,b,e) in zip(toks,a): words.append(dict(w=tok,s=round(t0+b,3),e=round(t0+e,3),p=i+1))
shots=[];k=0
for p,n,sid in S:
    g=words[k:k+n];assert all(w['p']==p for w in g),(sid,[w['w'] for w in g])
    shots.append(dict(id=sid,words=[k,k+n],start=0 if k==0 else round(max(0,g[0]['s']-.1),3),text=' '.join(w['w'] for w in g)));k+=n
assert k==len(words)
json.dump(dict(words=words,shots=shots,duration=D),open('timing.json','w'),indent=1)
story['shots']=[dict(scene=i,id=s['id'],start=s['start'],text=s['text']) for i,s in enumerate(shots)]
json.dump(story,open('story.json','w'),indent=1)
for i,s in enumerate(shots):
    end=shots[i+1]['start'] if i+1<len(shots) else D
    print(i+1,s['id'],s['start'],round(end-s['start'],2),s['text'])
