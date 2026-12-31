"""Word times from the mastered narration, then 31 shots cut on those words."""
import json,subprocess,re
from align import align,words_of
P=json.load(open('narration.json'));story=json.load(open('story.json'));D=story['duration']
# (passage, number of words in the shot, shot id)
S=[(1,6,'hook'),(1,4,'box'),(2,4,'notrare'),(2,2,'cardboard'),(3,5,'laugh'),(3,5,'rival'),(3,3,'tag'),
(4,5,'bucks'),(4,3,'trash'),(5,5,'smile'),(5,5,'notlooked'),(6,5,'goon'),(6,2,'openit'),
(7,4,'open'),(7,4,'empty'),(8,5,'notinside'),(8,5,'flap'),(9,8,'label'),(9,4,'peel'),(9,5,'corner'),
(10,4,'glass'),(10,3,'thereitis'),(10,7,'crown'),(11,8,'years'),(12,5,'sunset'),(12,5,'offer'),
(13,5,'shock'),(14,6,'sweet'),(14,6,'give'),(15,5,'gift')]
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
