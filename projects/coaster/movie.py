from render import *
from PIL import Image,ImageDraw,ImageFont
from timeline import shots, starts
font=ImageFont.truetype('../../tools/fonts/LilitaOne.ttf',round(W*.083))
def labels(i):
    shot=shots[i]
    parts=shot.get('captions')
    if parts and ' '.join(parts)==shot['text']:
        return parts
    tokens=shot['text'].split()
    groups=[]
    while tokens:
        a=tokens.pop(0)
        if tokens and len(a)+len(tokens[0])<=14 and not a.endswith(('.',',','?')):a+=' '+tokens.pop(0)
        groups.append(a)
    return groups
def caption(text):
    face=font.font_variant(size=min(font.size,int(font.size*.89*W/font.getlength(text))))
    im=Image.new('RGBA',(W,H//6));d=ImageDraw.Draw(im)
    d.text((W//2,H//12),text,font=face,anchor='mm',fill='white',stroke_width=max(2,round(.008*W)),stroke_fill='#100d13')
    a=np.array(im)
    return a[:,:,2::-1],a[:,:,3:4]/255.
def blendlabel(img,c):
    rgb,a=c;y=int(H*.697)-H//12;roi=img[y:y+H//6]
    roi[:]=roi*(1-a)+rgb*a
def caption_index(i,frame):
    parts=labels(i)
    seconds=shots[i].get('caption_seconds',starts[i+1]-starts[i])
    weights=np.cumsum([len(x)+5 for x in parts])
    edges=weights/weights[-1]*seconds*30
    return min(len(parts)-1,np.searchsorted(edges,frame))

def movie():
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-threads','3','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',str(out/f'movie{W}.mp4')],stdin=subprocess.PIPE)
    tail=[];t=time.time()
    for i in range(len(shots)):
        draw,r=drawset(shots[i]['scene'])
        n=round(starts[i+1]*30)-round(starts[i]*30)
        caps=[caption(a) for a in labels(i)]
        pending=[]
        for j in range(n+8*(i<len(shots)-1)):
            u=j/(n+8)
            img=draw(u)
            if j<len(tail):
                a=(j+.5)/8
                img=cv2.addWeighted(tail[j],1-a,img,a,0)
            if j>=n:pending.append(img);continue
            blendlabel(img,caps[caption_index(i,j)])
            if j==n//2:cv2.imwrite(str(out/f'f{i:02}.jpg'),img,[cv2.IMWRITE_JPEG_QUALITY,96])
            p.stdin.write(img.tobytes())
        tail=pending
        for obj in r:obj.release()
        print(i,round(time.time()-t,2),flush=True)
    p.stdin.close();assert p.wait()==0
if __name__=='__main__':movie()
