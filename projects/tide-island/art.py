import numpy as np
from math import pi
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
F=str(Path(__file__).resolve().parents[2]/'tools/fonts/LilitaOne.ttf')
def font(n): return ImageFont.truetype(F,n)
def arr(im): return np.array(im.convert('RGBA'))
def text(d,xy,s,size,fill,maxw=None,**kw):
    f=font(size)
    if maxw and f.getlength(s)>maxw: f=font(int(size*maxw/f.getlength(s)))
    d.text(xy,s,font=f,fill=fill,anchor='mm',**kw)
def paper(w,h,base=(240,222,176),seed=4):
    rng=np.random.default_rng(seed);a=np.zeros((h,w,3),'f4')+base
    for s,amp in ((6,22),(24,14),(96,8)):
        n=Image.fromarray((rng.random((max(2,h*s//w),s))*255).astype('u1')).resize((w,h),Image.BICUBIC)
        a+=(np.array(n,'f4')[:,:,None]/255-.5)*amp
    yy,xx=np.mgrid[:h,:w];edge=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy))/(w*.08)
    a*=(.78+.22*np.clip(edge,0,1))[:,:,None]
    return Image.fromarray(np.clip(a,0,255).astype('u1')).convert('RGBA')
def sign(lines,w,h,bg,fg,border):
    im=Image.new('RGBA',(w,h),bg);d=ImageDraw.Draw(im)
    d.rectangle([10,10,w-11,h-11],outline=border,width=14)
    for i,(s,sz) in enumerate(lines): text(d,(w/2,h*(i+1)/(len(lines)+1)),s,sz,fg,w-70)
    return arr(im)
def coin():
    im=Image.new('RGBA',(256,256),(0,0,0,0));d=ImageDraw.Draw(im)
    d.ellipse([8,8,248,248],fill='#f2bc2e',outline='#8a5a0c',width=12);d.ellipse([34,34,222,222],outline='#ffe49a',width=8)
    text(d,(128,132),'$1',120,'#7a4a06');return arr(im)
def tide(k):
    im=paper(640,520);d=ImageDraw.Draw(im)
    text(d,(320,62),'TIDE TABLE',72,'#1f4f7a')
    pts=[(50+i*5.4,270-110*np.sin(i/100*4*pi)) for i in range(101)]
    d.line([(50,270),(590,270)],fill='#9a8256',width=4);n=max(2,int(101*k))
    d.line(pts[:n],fill='#1d8fb3',width=12,joint='curve')
    x,y=pts[n-1];d.ellipse([x-17,y-17,x+17,y+17],fill='#d8392f')
    text(d,(180,440),'HIGH 6 HRS',46,'#33200f');text(d,(465,440),'LOW ?',54,'#d8392f')
    return arr(im)
def calendar(k,done=False):
    im=paper(640,720,(250,244,230),9);d=ImageDraw.Draw(im)
    d.rectangle([0,0,640,150],fill='#c9353f');text(d,(320,78),'MARCH',96,'white')
    for i in range(31):
        x=70+(i%7)*83;y=225+(i//7)*105;text(d,(x,y),str(i+1),50,'#2b1f1a')
    x=70+(20%7)*83;y=225+(20//7)*105
    if k>0: d.arc([x-52,y-48,x+52,y+48],-90,-90+360*min(1,k),fill='#e01f2d',width=14)
    if done: text(d,(320,675),'TODAY!',76,'#e01f2d')
    return arr(im)
def deed(k):
    im=paper(1100,1400,(243,226,180),3);d=ImageDraw.Draw(im)
    d.rectangle([45,45,1055,1355],outline='#7c4a22',width=10)
    text(d,(550,150),'ISLAND DEED',130,'#5a2f14')
    text(d,(550,260),'Sold to: PEARL',70,'#2c3f6b');text(d,(550,350),'Price: ONE DOLLAR',70,'#2c3f6b')
    for y in range(440,610,42): d.line([120,y,980-((y*7)%200),y],fill='#b39a6a',width=12)
    d.rectangle([110,640,110+880*min(1,k*1.6),760],fill='#ffe45c')
    if k>.62: d.rectangle([110,780,110+880*min(1,(k-.62)*2.7),900],fill='#ffe45c')
    text(d,(550,700),'INCLUDES ALL SAND',92,'#8a1f18',860);text(d,(550,840),'JOINED TO THE ISLAND',92,'#8a1f18',860)
    for y in range(970,1110,42): d.line([120,y,980-((y*11)%240),y],fill='#b39a6a',width=12)
    d.ellipse([720,1130,930,1310],fill='#b72d2d',outline='#6e1515',width=10);text(d,(825,1220),'SEAL',58,'#ffd9c0')
    d.line([(150+i*9,1230+30*np.sin(i*.8)*np.cos(i*.23)) for i in range(45)],fill='#1c2a55',width=7)
    return arr(im)
def radial(colour,alpha):
    y,x=np.mgrid[-1:1:128j,-1:1:128j];r=np.sqrt(x*x+y*y)
    a=np.zeros((128,128,4),'u1');a[:,:,:3]=colour;a[:,:,3]=np.clip((1-r)*4,0,1)*alpha;return a
def solid(c): return np.full((8,8,4),c+(255,),'u1')
def flag():
    im=Image.new('RGBA',(256,160),'#c9353f');d=ImageDraw.Draw(im);text(d,(128,80),"PEARL'S",70,'white',230);return arr(im)
