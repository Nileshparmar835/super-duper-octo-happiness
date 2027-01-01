import numpy as np
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
F=str(Path(__file__).resolve().parents[2]/'tools/fonts/LilitaOne.ttf')
def arr(im): return np.array(im.convert('RGBA'))
def text(d,xy,s,size,fill,maxw,**kw):
    f=ImageFont.truetype(F,size)
    if f.getlength(s)>maxw: f=ImageFont.truetype(F,int(size*maxw/f.getlength(s)))
    d.text(xy,s,font=f,fill=fill,anchor='mm',**kw)
def sign(lines,w,h,bg,fg,border,cross=False):
    im=Image.new('RGBA',(w,h),bg);d=ImageDraw.Draw(im)
    d.rectangle([10,10,w-11,h-11],outline=border,width=14)
    for i,(s,sz) in enumerate(lines): text(d,(w/2,h*(i+1)/(len(lines)+1)),s,sz,fg,w-70)
    if cross:
        d.line([40,h-40,w-40,40],fill='#e0252f',width=22)
    return arr(im)
def solid(c): return np.full((8,8,4),c+(255,),'u1')
