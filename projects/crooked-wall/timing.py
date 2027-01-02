"""Word times from the mastered narration, then 31 shots cut on those words."""
import json,subprocess,re
from align import align,words_of
P=json.load(open('narration.json'));story=json.load(open('story.json'));D=story['duration']
# (passage, number of words in the shot, shot id)
S=[(1,5,'hook'),(1,3,'wall'),(1,5,'nowhere'),(2,4,'nohouse'),(2,5,'crooked'),(3,7,'village'),(4,2,'reg'),(4,7,'mansion'),
(5,6,'ruins'),(5,3,'tear'),(6,7,'points'),(6,2,'nobody'),(7,5,'crew'),(7,6,'knock'),(8,7,'gap'),(9,4,'night'),(9,6,'rumble'),
(10,5,'wave'),(10,6,'racing'),(11,4,'thatwall'),(11,6,'split'),(12,4,'safe'),(12,3,'single'),(13,4,'except'),(14,7,'because'),
(15,3,'morning'),(15,5,'taps'),(15,5,'shovel'),(16,3,'enjoy')]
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
