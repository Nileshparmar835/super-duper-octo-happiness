"""All painted textures: label, signs, digital board, stamps, paddles."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
F=str(Path(__file__).resolve().parents[2]/'tools/fonts/LilitaOne.ttf')
def font(n): return ImageFont.truetype(F,n)
def arr(im): return np.array(im.convert('RGBA'))
def text(d,xy,s,size,fill,maxw=None,**kw):
    f=font(size)
    if maxw and f.getlength(s)>maxw: f=font(int(size*maxw/f.getlength(s)))
    d.text(xy,s,font=f,fill=fill,anchor='mm',**kw)
def sign(lines,w=1024,h=256,bg='#1f3a46',fg='#ffd779',border='#d9a83c'):
    im=Image.new('RGBA',(w,h),bg);d=ImageDraw.Draw(im)
    d.rectangle([10,10,w-11,h-11],outline=border,width=12);d.rectangle([30,30,w-31,h-31],outline=border,width=4)
    n=len(lines)
    for i,(s,sz) in enumerate(lines): text(d,(w/2,h*(i+1)/(n+1)),s,sz,fg,w-90)
    return arr(im)
def board(title,price,colour='#ffd34d',banner=None):
    im=Image.new('RGBA',(1024,480),'#0d1c2e');d=ImageDraw.Draw(im)
    for y in range(0,480,8): d.line([0,y,1024,y],fill='#12263d',width=2)
    text(d,(512,82),title,76,'#8fe3ff',960)
    text(d,(512,260),price,190,colour,950,stroke_width=3,stroke_fill='#3a2400')
    if banner:
        d.rectangle([140,370,884,452],fill='#c22b33');text(d,(512,410),banner,66,'white',700)
    return arr(im)
def paper(w,h,base=(226,200,148),seed=4):
    rng=np.random.default_rng(seed)
    a=np.zeros((h,w,3),'f4')+base
    for s,amp in ((6,26),(24,16),(96,9),(384,7)):
        n=Image.fromarray((rng.random((max(2,h*s//w),s))*255).astype('u1')).resize((w,h),Image.BICUBIC)
        a+=(np.array(n,'f4')[:,:,None]/255-.5)*amp*np.array([1,1,.8])
    a+=rng.normal(0,3.5,(h,w,1))
    yy,xx=np.mgrid[:h,:w]
    edge=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy))/ (w*.09)
    a*=(.72+.28*np.clip(edge,0,1))[:,:,None]
    return Image.fromarray(np.clip(a,0,255).astype('u1')).convert('RGBA')
def crown(size,colour='#d79a18'):
    im=Image.new('RGBA',(size,size),(0,0,0,0));d=ImageDraw.Draw(im);s=size/100
    pts=[(10,78),(8,30),(32,54),(50,14),(68,54),(92,30),(90,78)]
    d.polygon([(x*s,y*s) for x,y in pts],fill=colour,outline='#4a2c08',width=max(2,int(3*s)))
    d.rectangle([10*s,78*s,90*s,92*s],fill=colour,outline='#4a2c08',width=max(2,int(3*s)))
    for x,y in ((8,28),(50,12),(92,28)): d.ellipse([(x-7)*s,(y-7)*s,(x+7)*s,(y+7)*s],fill='#c23b3b',outline='#4a2c08',width=max(2,int(2*s)))
    for x in (28,50,72): d.ellipse([(x-4)*s,81*s,(x+4)*s,89*s],fill='#2c6f9e')
    return im
def stamp(w=520,h=620,flip=True,caption='ROYAL POST'):
    im=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rectangle([14,14,w-15,h-15],fill='#f4ead2')
    for x in range(14,w-10,40):
        for y in (14,h-15): d.ellipse([x-13,y-13,x+13,y+13],fill=(0,0,0,0))
    for y in range(14,h-10,40):
        for x in (14,w-15): d.ellipse([x-13,y-13,x+13,y+13],fill=(0,0,0,0))
    d.rectangle([52,52,w-53,h-53],fill='#24507c',outline='#0f2c4a',width=8)
    text(d,(w/2,105),caption,62,'#fff3d0',w-140)
    d.ellipse([w/2-170,h/2-175,w/2+170,h/2+165],fill='#e9dcb8',outline='#c9a24a',width=10)
    c=crown(270)
    if flip:c=c.rotate(180)
    im.alpha_composite(c,(w//2-135,h//2-140))
    text(d,(w/2,h-105),'ONE SHILLING',52,'#fff3d0',w-140)
    return im
def label():
    W,H=2048,1320
    im=paper(W,H);d=ImageDraw.Draw(im);ink='#3b2718'
    d.rectangle([60,60,W-61,H-61],outline='#7c2f22',width=10);d.rectangle([84,84,W-85,H-85],outline='#7c2f22',width=3)
    text(d,(700,200),'ROYAL PARCEL POST',130,'#7c2f22',1150)
    text(d,(700,320),'EXPRESS  ·  HANDLE WITH CARE',60,ink,1100)
    d.line([120,390,1270,390],fill=ink,width=5)
    for y,s in ((510,'TO:  Mr. A. Penrose'),(660,'14 Harbour Lane'),(810,'Kingsford')):
        text(d,(660,y),s,104,'#2c3f6b');d.line([150,y+70,1200,y+70],fill='#8b7356',width=3)
    text(d,(380,990),'No. 0047-B',76,ink)
    # microprinting: only readable through the glass
    micro='ROYAL PARCEL POST · GENUINE ISSUE · 1924 · '*5
    for y in (1180,1206): d.text((110,y),micro,font=font(20),fill='#6b4a2a')
    im.alpha_composite(stamp(),(1390,130))
    cx,cy=1330,720
    for r in (175,140):d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(60,40,40,190),width=8)
    text(d,(cx,cy-40),'KINGSFORD',46,(60,40,40,220));text(d,(cx,cy+40),'3 MAY 1924',44,(60,40,40,220))
    for i in range(5):d.line([(cx+170+x,cy-70+i*34+12*np.sin(x/30)) for x in range(0,430,10)],fill=(60,40,40,160),width=6)
    rng=np.random.default_rng(9)
    st=Image.new('RGBA',(W,H),(0,0,0,0));sd=ImageDraw.Draw(st)
    for _ in range(26):
        x,y,r=rng.integers(0,W),rng.integers(0,H),rng.integers(10,90);sd.ellipse([x-r,y-r,x+r,y+r],fill=(120,80,30,int(rng.integers(15,45))))
    im.alpha_composite(st.filter(ImageFilter.GaussianBlur(9)))
    return arr(im)
def wanted():
    im=paper(720,960,(235,214,165),7);d=ImageDraw.Draw(im)
    text(d,(360,110),'WANTED',150,'#8a2b20')
    text(d,(360,225),'THE UPSIDE-DOWN CROWN',54,'#33200f',650)
    im.alpha_composite(stamp(360,430),(180,290))
    text(d,(360,790),'SEARCHED SINCE 1986',54,'#33200f',640);text(d,(360,880),'40 YEARS. NOTHING.',50,'#8a2b20',640)
    return arr(im)
def stampframe(i):
    im=Image.new('RGBA',(320,380),'#efe4c8')
    st=stamp(280,340,flip=False,caption=['HARBOUR','JUBILEE','AIR MAIL','COLONY','PENNY','CORONET'][i%6])
    hue=np.array(st);hue[:,:,:3]=np.roll(hue[:,:,:3],i%3,axis=2) if i%2 else hue[:,:,:3]
    im.alpha_composite(Image.fromarray(hue),(20,20));return arr(im)
def paddle(n,colour='#c8323c'):
    im=Image.new('RGBA',(256,256),(0,0,0,0));d=ImageDraw.Draw(im)
    d.ellipse([6,6,250,250],fill=colour,outline='#2b1a14',width=12);d.ellipse([36,36,220,220],fill='#fff3d8')
    text(d,(128,130),str(n),120,'#2b1a14');return arr(im)
def cheque():
    im=paper(1024,480,(232,240,218),3);d=ImageDraw.Draw(im)
    d.rectangle([24,24,999,455],outline='#2e6a4a',width=14)
    text(d,(512,100),'PAY THE MAN IN OVERALLS',56,'#2e4a3a',900)
    text(d,(512,265),'$10,000,000',180,'#1f6b3c',920)
    text(d,(720,400),'~ A. Collector ~',56,'#2c3f6b')
    return arr(im)
def banknote():
    im=Image.new('RGBA',(256,128),'#8fc270');d=ImageDraw.Draw(im)
    d.rectangle([8,8,247,119],outline='#2f6036',width=7);d.ellipse([90,22,166,106],fill='#d5ecc0',outline='#2f6036',width=5)
    text(d,(128,66),'$',68,'#2f6036');return arr(im)
def radial(colour,alpha=150):
    y,x=np.mgrid[-1:1:128j,-1:1:128j];r=np.sqrt(x*x+y*y)
    a=np.zeros((128,128,4),'u1');a[:,:,:3]=colour;a[:,:,3]=np.clip((1-r)*1.6,0,1)*alpha
    return a
def sunset():
    h=512;g=np.linspace(0,1,h)[:,None]
    top=np.array([92,92,170]);mid=np.array([255,150,90]);low=np.array([255,214,130])
    c=np.where(g[:,:,None]<.6,top+(mid-top)*(g[:,:,None]/.6),mid+(low-mid)*((g[:,:,None]-.6)/.4))
    im=Image.fromarray(np.repeat(c,512,1).astype('u1')).convert('RGBA');d=ImageDraw.Draw(im)
    d.ellipse([180,300,330,450],fill='#fff0b8')
    for x in range(0,512,52):
        hh=60+(x*37)%90;d.rectangle([x,512-hh,x+44,512],fill='#47324f')
        for yy in range(512-hh+12,500,22):d.rectangle([x+10,yy,x+18,yy+9],fill='#ffd27a')
    return arr(im)
