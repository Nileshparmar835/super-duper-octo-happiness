"""Reference caption style (white Lilita, ink stroke, y=69.7%) with the spoken word lit gold."""
import json,re
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent
F=str(HERE.parents[1]/'tools/fonts/LilitaOne.ttf')
TL=json.load(open(HERE/'timing.json'))
def groups():
    out=[];W=TL['words'];cur=[]
    breaks={s['words'][0] for s in TL['shots']}
    for i,w in enumerate(W):
        if cur and (i in breaks or len(cur)>=3 or len(' '.join(x['w'] for x in cur+[w]))>16 or cur[-1]['w'].rstrip('"').endswith(('.','?','!',','))):
            out.append(cur);cur=[]
        cur.append(w)
    out.append(cur);return out
G=groups()
@lru_cache(maxsize=256)
def render(gi,hi,W):
    k=W/1080;g=G[gi];words=[x['w'].replace('"','') for x in g]
    size=int(96*k)
    f=ImageFont.truetype(F,size)
    while f.getlength(' '.join(words))>W*.88: size-=2;f=ImageFont.truetype(F,size)
    total=f.getlength(' '.join(words));h=int(190*k)
    im=Image.new('RGBA',(W,h),(0,0,0,0));d=ImageDraw.Draw(im);x=(W-total)/2
    for i,word in enumerate(words):
        d.text((x,h/2),word,font=f,anchor='lm',fill='#ffd23f' if i==hi else '#ffffff',stroke_width=max(2,int(9*k)),stroke_fill='#1d1418')
        x+=f.getlength(word+' ')
    return np.array(im)
def apply(frame,t):
    """frame: BGR uint8."""
    H,W=frame.shape[:2]
    gi=None
    for i,g in enumerate(G):
        end=G[i+1][0]['s']-.04 if i+1<len(G) else TL['duration']
        if g[0]['s']-.06<=t<min(end,g[-1]['e']+.45): gi=i
    if gi is None:return frame
    hi=max([j for j,w in enumerate(G[gi]) if w['s']-.04<=t],default=0)
    c=render(gi,hi,W);h=c.shape[0];y=int(H*.697)-h//2
    a=c[:,:,3:]/255.0;roi=frame[y:y+h]
    frame[y:y+h]=(roi*(1-a)+c[:,:,2::-1]*a).astype('u1')
    return frame
