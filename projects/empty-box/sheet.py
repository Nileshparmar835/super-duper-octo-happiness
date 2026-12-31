import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;TL=json.load(open(HERE/'timing.json'))
F=str(HERE.parents[1]/'tools/fonts/LilitaOne.ttf')
W,H,L=360,640,110;cols=6
files=sorted((HERE/'out/stills-camera-v2').glob('*.jpg'));rows=(len(files)+cols-1)//cols
im=Image.new('RGB',(cols*(W+12)+12,150+rows*(H+L+12)),'#14111a');d=ImageDraw.Draw(im)
d.text((24,30),"He Bought the World's Most Expensive Empty Box",font=ImageFont.truetype(F,58),fill='#ffd23f')
d.text((24,105),f"PREVIEW · {len(files)} shots · {TL['duration']:.1f} s · 9:16 · awaiting approval",font=ImageFont.truetype(F,30),fill='white')
f1=ImageFont.truetype(F,24);f2=ImageFont.truetype(F,20)
for i,(p,s) in enumerate(zip(files,TL['shots'])):
    x=12+(i%cols)*(W+12);y=150+(i//cols)*(H+L+12)
    im.paste(Image.open(p).resize((W,H),Image.LANCZOS),(x,y))
    end=TL['shots'][i+1]['start'] if i+1<len(files) else TL['duration']
    d.text((x+4,y+H+6),f"{i+1:02}  {s['start']:.1f}–{end:.1f} s",font=f1,fill='#8fe3ff')
    line='';ly=y+H+40
    for w in s['text'].split():
        if f2.getlength(line+w)>W-8: d.text((x+4,ly),line,font=f2,fill='white');ly+=26;line=''
        line+=w+' '
    d.text((x+4,ly),line,font=f2,fill='white')
im.save(HERE/'out/Preview-Camera-v2.jpg',quality=90);print(im.size)
