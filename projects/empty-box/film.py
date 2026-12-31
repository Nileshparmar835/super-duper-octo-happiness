"""Shot direction: 30 shots, one function of time -> scene description."""
import json
from math import sin,cos,pi,radians,exp
from pathlib import Path
import numpy as np
from PIL import Image
from engine import *
import art,world,cast

HERE=Path(__file__).resolve().parent
import sys
sys.path.append(str(HERE.parents[1]))
from tools.camera_moves import move_camera

# Alternate scale around the narrative beats. Preserve the clues and the overhead test.
MOVEMENT = {
    "box":"push","laugh":"establish","rival":"push","trash":"crane",
    "smile":"push","notlooked":"orbit","goon":"establish","open":"crane",
    "notinside":"pullback","flap":"push","glass":"establish","years":"orbit",
    "sunset":"establish","offer":"push","shock":"push","sweet":"orbit",
    "give":"establish","gift":"pullback",
}

TL=json.load(open(HERE/'timing.json'))
SHOTS=TL['shots'];WORDS=TL['words'];DUR=TL['duration'];FPS=30
for i,s in enumerate(SHOTS): s['end']=SHOTS[i+1]['start'] if i+1<len(SHOTS) else DUR
BY={s['id']:s for s in SHOTS}

clamp=lambda x:min(1.0,max(0.0,x))
def smooth(x): x=clamp(x);return x*x*(3-2*x)
def out3(x): x=clamp(x);return 1-(1-x)**3
def back(x): x=clamp(x);c=1.9;return 1+(c+1)*(x-1)**3+c*(x-1)**2
lerp=lambda a,b,u:np.array(a,float)*(1-u)+np.array(b,float)*u
def blink(t,phase=0): return (t+phase)%2.9<.11
def talk(t): return int(t*9)%3!=0

# ------------------------------------------------ box (local origin at its bottom centre)
BW,BH,BD=.9,.6,.7; CB=0x9a7048; CB2=0x7f5a39
def box_meshes():
    out={}
    m=Mesh()
    m.box((0,.012,0),(BW,.024,BD),CB2,CARD)
    for s in (-1,1):
        m.box((0,BH/2,s*(BD/2-.011)),(BW,BH,.022),CB,CARD,bevel=.006)
        m.box((s*(BW/2-.011),BH/2,0),(.022,BH,BD-.04),CB,CARD,bevel=.006)
    for sx in (-1,1):   # creases, dents and worn corners
        for sz in (-1,1):
            m.box((sx*(BW/2-.004),BH/2,sz*(BD/2-.004)),(.016,BH,.016),CB2,CARD)
    m.beam((-.4,.1,BD/2+.002),(-.16,.21,BD/2+.002),.004,CB2,CARD)
    m.beam((.18,.5,BD/2+.002),(.39,.44,BD/2+.002),.004,CB2,CARD)
    for k,x in enumerate((-.28,-.21)):   # "this way up" arrows
        m.box((x,.2,BD/2+.004),(.018,.13,.004),0x5b3a22,MATTE)
        for s in (-1,1): m.box((x+s*.022,.255,BD/2+.004),(.018,.065,.004),0x5b3a22,MATTE,rot=R('z',s*.7))
    out['box']=m.data()
    def flap(w,d,sx,sz,tape):   # hinge at origin, flap extends along (sx,sz)
        f=Mesh()
        c=(sx*d/2,.008,sz*d/2); size=(d,.016,w) if sx else (w,.016,d)
        f.box(c,size,CB,CARD,bevel=.005)
        for i in range(int(w/.018)):  # visible flutes on the cut edge
            u=-w/2+.009+i*.018
            p=(sx*(d+.002),.008,u) if sx else (u,.008,sz*(d+.002))
            f.ball(p,.0065,CB2,CARD,seg=4)
        if tape: f.box((0,.0175,sz*(d-.05)),(w*.98,.002,.09),0xd9b56f,(.22,0,0,0),bevel=0)
        return f.data()
    out['flap_f']=flap(BW,BD/2,0,-1,True); out['flap_b']=flap(BW,BD/2,0,1,True)
    out['flap_l']=flap(BD-.04,BW*.47,1,0,False); out['flap_r']=flap(BD-.04,BW*.47,-1,0,False)
    return out

def flap_models(base,opening):
    """opening = (front, back, sides) in radians from closed."""
    f,b,s=opening
    return [('flap_f',base@T(0,BH,BD/2)@R('x',f)),('flap_b',base@T(0,BH+.004,-BD/2)@R('x',-b)),
            ('flap_l',base@T(-BW/2,BH-.012,0)@R('z',s)),('flap_r',base@T(BW/2,BH-.012,0)@R('z',-s))]
def box_dyn(base,opening=(0,0,0)): return [('box',base)]+flap_models(base,opening)

LW,LH=.46,.296; LZ=.185   # label on the inner face of the back flap
def label_quad(flap_matrix,peel=0.0,segments=36):
    """Label grid in flap space. peel 0..1 rolls it off from the right edge."""
    r=.028; u0=1-peel; pos=[];uv=[]
    def pt(u,v):
        x=-LW/2+u*LW; lift=.0015; s=(u-u0)*LW
        if peel>0 and s>0:
            x0=-LW/2+u0*LW; top=2.25; th=min(s/r,top); extra=max(0,s-r*top)
            x=x0+r*sin(th)+extra*cos(top); lift+=r*(1-cos(th))+extra*sin(top)
        z=LZ+LH/2-v*LH
        return (x,-lift,z)
    for i in range(segments):
        a,b=i/segments,(i+1)/segments
        c=[(a,0),(a,1),(b,1),(a,0),(b,1),(b,0)]
        for u,v in c: pos.append(pt(u,v)); uv.append((u,v))
    P=np.array(pos)@flap_matrix[:3,:3].T+flap_matrix[:3,3]
    N=[]
    for i in range(0,len(P),3):
        n=unit(np.cross(P[i+1]-P[i],P[i+2]-P[i])); N+=[n]*3
    return Mesh().add(P,N,0xffffff,PAPER,uv).data()

def facing_quad(centre,w,h,eye,roll=0.0,col=(1,1,1),mat=MATTE,uv=((0,0),(1,0),(1,1),(0,1))):
    c=np.array(centre,float); z=np.array(eye,float)-c; z=unit(z)
    x=unit(np.cross((0,1,0),z)); y=np.cross(z,x)
    x,y=x*cos(roll)+y*sin(roll),y*cos(roll)-x*sin(roll)
    return quad_data([c-x*w/2+y*h/2,c+x*w/2+y*h/2,c+x*w/2-y*h/2,c-x*w/2-y*h/2],col,mat,uv)
def wall_quad(c,w,h,face=1,mat=MATTE):
    x,y,z=c;dx=w/2*face
    return quad_data([(x-dx,y+h/2,z),(x+dx,y+h/2,z),(x+dx,y-h/2,z),(x-dx,y-h/2,z)],(1,1,1),mat)
def flat_quad(c,w,d,yaw=0,mat=PAPER):
    x,y,z=c;ca,sa=cos(yaw),sin(yaw)
    P=[(x+dx*ca+dz*sa,y,z-dx*sa+dz*ca) for dx,dz in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
    return quad_data(P,(1,1,1),mat)

def cone_data(apex,base,r0,r1,col,seg=36):
    a=np.array(apex,float);b=np.array(base,float);d=unit(b-a)
    x=unit(np.cross(d,(0,0,1)));y=np.cross(d,x);pos=[];nor=[];uv=[]
    for i in range(seg):
        t0,t1=2*pi*i/seg,2*pi*(i+1)/seg
        n0=x*cos(t0)+y*sin(t0);n1=x*cos(t1)+y*sin(t1)
        q=[(a+n0*r0,n0,1),(b+n0*r1,n0,0),(b+n1*r1,n1,0),(a+n0*r0,n0,1),(b+n1*r1,n1,0),(a+n1*r0,n1,1)]
        for p,n,v in q: pos.append(p);nor.append(n);uv.append((0,v))
    return Mesh().add(pos,nor,col,MATTE,uv).data()

# ------------------------------------------------ actors
def who(role,expr='neutral',L='hip',R_='hip',**kw):
    d=dict(role=role,expr=expr,L=L,R=R_);d.update({k:v for k,v in kw.items() if v});return d
def owner(expr='neutral',L='hip',R_='hip',**kw): return who('owner',expr,L,R_,**kw)
def rival(expr='smirk',L='hip',R_='hip',**kw): return who('rival',expr,L,R_,**kw)
HAND={'up':(.372,1.57),'hold':(.07,1.03),'point':(.315,1.08),'hip':(.2,.8),'wave':(.4,1.45)}
def hand(pos,eye,side,pose):
    z=np.array(eye,float)-pos; z[1]=0; z=unit(z); x=unit(np.cross((0,1,0),z))
    dx,dy=HAND[pose]
    return np.array(pos,float)+x*(dx if side=='R' else -dx)+np.array((0,dy,0))+z*.06

SEATS=[(x,z) for z in (.5,2.0,3.5,5.0) for x in (-3.6,-2.45,1.3,2.45,3.6)]
GUEST=['a1','a2','a3','a4','a5','a6']

class Scene:
    """Collects everything visible in one frame."""
    def __init__(self,film,env,eye,tgt,fov,t):
        self.film=film;self.eye=np.array(eye,float);self.tgt=np.array(tgt,float)
        self.d=dict(env=env,eye=eye,target=tgt,fov=fov,time=t,dyn=[],quads=[],cast=[],cones=[],lights=[])
        self.t=t
    def mesh(self,name,m): self.d['dyn'].append((name,m))
    def quad(self,data,tex,mode=1): self.d['quads'].append((data,self.film.tex(tex) if tex else None,mode))
    def actor(self,spec,pos,scale=1.0,tilt=0.0,bob=0.0,shadow=True,tint=(1,.985,.965)):
        pos=np.array(pos,float)+(0,bob,0)
        z=self.eye-pos; z[1]=0; z=unit(z); x=unit(np.cross((0,1,0),z)); y=np.array((0,1.0,0))
        x,y=x*cos(tilt)+y*sin(tilt), y*cos(tilt)-x*sin(tilt)
        w,h=1.2*scale,2.4*scale; b=pos-y*.075*scale
        data=quad_data([b-x*w/2+y*h,b+x*w/2+y*h,b+x*w/2,b-x*w/2],tint)
        self.d['cast'].append((data,self.film.tex(spec)))
        if shadow: self.mesh('blob',T(*(pos+(0,.004-bob,0)))@S(scale))
    def crowd(self,mood='smile',facing='stage',skip=()):
        t=self.t
        for i,(x,z) in enumerate(SEATS):
            if i in skip or i%7==5: continue
            role=GUEST[(i*5+i//5)%6]
            behind=facing=='stage' and self.eye[2]>z+.4
            if behind: spec=dict(role=role,back=True)
            else:
                e=mood
                if mood=='laugh':
                    e='laugh' if (int(t*7+i)%4) else 'smile'
                elif mood=='smile' and i%5==2: e='bored'
                if e!='laugh' and e!='shock' and blink(t,i*.37): e='bored'
                spec=dict(role=role,expr=e,pose='sit')
            amp=.035 if mood=='laugh' else .006
            self.actor(spec,(x,0,z),bob=amp*abs(sin(t*(9 if mood=='laugh' else 2)+i*1.7)),shadow=False)
    def paddle(self,pos,side,pose,n,colour='#c8323c'):
        h=hand(pos,self.eye,side,pose)
        self.mesh('stick',T(*h))
        self.quad(facing_quad(h+(0,.34,0),.34,.34,self.eye),('paddle',n,colour))
    def auctioneer(self,expr,pose='up'):
        self.actor(dict(role='auctioneer',expr=expr,L='hip',R=pose),(-1.9,.4,-4.45),shadow=False)
    def gavel(self,angle):
        self.mesh('gavel',T(-1.55,1.62,-3.78)@R('z',0)@T(-.34,0,0)@R('z',angle)@T(.34,0,0))
    def board(self,title,price,banner=None,colour='#ffd34d'):
        self.quad(wall_quad((.2,3.35,-6.39),2.98,1.42,mat=(1,0,.12,0)),('board',title,price,colour,banner),2)
    def spot(self,strength=1.0,x=.1,z=-3.6,top=(.1,6.6,-3.0)):
        self.d['cones'].append((cone_data(top,(x,.42,z),.1,1.05,(1.0,.82,.52)),.085*strength))
    def motes(self,n=36,c=(0,2.6,-3.0),r=(2.2,2.0,1.2)):
        rng=np.random.default_rng(11)
        for i in range(n):
            p=rng.random(3)*2-1; ph=rng.random()*6
            q=np.array(c)+p*r+(sin(self.t*.4+ph)*.15,((self.t*.06+ph)%1)*.3,cos(self.t*.33+ph)*.15)
            self.mesh('mote',T(*q))

class Film:
    def __init__(self,renderer):
        self.r=renderer;self.cache={}
        renderer.mesh('hall',world.hall());renderer.mesh('exam',world.exam())
        for k,v in box_meshes().items(): renderer.mesh(k,v)
        m=Mesh().cyl((0,0,0),.28,.004,0x241a1e,MATTE,seg=24).data(); m[:,2]*=.45; renderer.mesh('blob',m)
        renderer.mesh('stick',Mesh().cyl((0,-.08,0),.018,.28,0x8a5a2b,WOOD,seg=8).data())
        g=Mesh()   # gavel: head at origin, handle running to -x
        g.cyl((0,-.1,0),.065,.2,0x6b2c18,WOOD,seg=20)
        for y in (-.075,.055): g.cyl((0,y,0),.072,.022,0xe6b54a,GOLD,seg=20)
        g.beam((0,0,0),(-.42,0,0),.022,0x8a4a22,WOOD);g.ball((-.43,0,0),.035,0x6b2c18,WOOD)
        renderer.mesh('gavel',g.data())
        renderer.mesh('dot',Mesh().ball((0,0,0),.019,0x261b22,MATTE,seg=10).data())
        renderer.mesh('arm',Mesh().beam((0,0,0),(0,.75,0),.0095,0x261b22,MATTE).data())
        renderer.mesh('mote',Mesh().ball((0,0,0),.006,0xffe9bd,glow(2.2),seg=4).data())
        l=Mesh(); l.ring((0,0,0),.11,.014,0xe6b54a,rot=R('x',pi/2)); l.beam((.09,0,.075),(.27,.01,.22),.019,0x4a1f12,WOOD)
        l.ball((.275,.01,.224),.028,0xe6b54a,GOLD); renderer.mesh('loupe',l.data())
        renderer.mesh('ribbon_x',Mesh().box((0,0,0),(BW+.03,.025,.09),0xc4232f,GLOSS).data())
        renderer.mesh('ribbon_z',Mesh().box((0,0,0),(.09,.026,BD+.03),0xc4232f,GLOSS).data())
        renderer.mesh('ribbon_v',Mesh().box((0,0,0),(.09,BH+.03,.025),0xc4232f,GLOSS).data())
        bow=Mesh()
        for s in (-1,1): bow.ring((s*.09,.06,0),.08,.022,0xc4232f,GLOSS,rot=R('z',s*-.5))
        bow.ball((0,.03,0),.04,0xc4232f,GLOSS); renderer.mesh('bow',bow.data())

    def tex(self,key):
        name=json.dumps(key,sort_keys=True) if not isinstance(key,str) else key
        if name in self.r.textures: return name
        if isinstance(key,dict):
            cast.make([key]); a=np.array(Image.open(cast.path(key)).convert('RGBA'))
        elif isinstance(key,str):
            if key=='label': a=art.label()
            elif key=='lens':
                L=Image.fromarray(art.label()).crop((1650-180,432-180,1650+180,432+180)).resize((540,540))
                from PIL import ImageDraw
                m=Image.new('L',(540,540),0);ImageDraw.Draw(m).ellipse([2,2,537,537],fill=255);L.putalpha(m);a=np.array(L)
            elif key=='wanted': a=art.wanted()
            elif key=='cheque': a=art.cheque()
            elif key=='note': a=art.banknote()
            elif key=='sunset': a=art.sunset()
            elif key=='gold': a=np.full((8,8,4),(240,190,60,255),'u1')
            elif key=='red': a=np.full((8,8,4),(200,45,55,255),'u1')
            elif key=='tag': a=self.tag()
            elif key.startswith('frame'): a=art.stampframe(int(key[5:]))
        else:
            kind=key[0]
            if kind=='paddle': a=art.paddle(key[1],key[2])
            elif kind=='board': a=art.board(key[1],key[2],key[3],key[4])
            elif kind=='sign': a=art.sign([tuple(x) for x in key[1]],key[2],key[3])
        return self.r.texture(name,a)

    def tag(self):
        from PIL import ImageDraw
        im=art.paper(640,900,(240,226,190),12);d=ImageDraw.Draw(im)
        d.ellipse([285,30,355,100],fill='#3a2a20',outline='#b88a2c',width=12)
        art.text(d,(320,185),'LOT 13',120,'#7c2f22');art.text(d,(320,295),'CONSIGNED BY',62,'#33200f')
        face=who('rival','grin');cast.make([face])
        f=Image.open(cast.path(face)).convert('RGBA').crop((170,170,630,630)).resize((430,430))
        d.rectangle([105,345,535,775],fill='#cfe0ea',outline='#33200f',width=8);im.alpha_composite(f,(105,345))
        art.text(d,(320,835),'HIM.',90,'#7c2f22')
        return np.array(im)

    # -------------------------------------------- camera
    def cam(self,t,dur,a,b,whip=(0,0,0)):
        u=clamp(t/dur); e=.7*smooth(u)+.3*u
        eye=lerp(a[0],b[0],e)+np.array(whip,float)*(1-out3(t/.34)); tgt=lerp(a[1],b[1],e)+np.array(whip,float)*.35*(1-out3(t/.34))
        move=MOVEMENT.get(SHOTS[self.shot]['id'])
        if move:
            return move_camera(eye,tgt,a[2]*(1-e)+b[2]*e,u,dur,move,1 if self.shot%2 else -1)
        # arc round the subject for real parallax, alternating direction, with a slow breathe in/out
        side=1 if self.shot%2 else -1
        rel=(R('y',side*radians(11)*(u-.5))[:3,:3])@(eye-tgt)
        eye=tgt+rel*(1+(.07*(u-.5) if self.shot%4==2 else 0))
        eye=eye+np.array((sin(t*2.1)*.012,sin(t*2.9+1)*.01,0))
        return eye,tgt,a[2]*(1-e)+b[2]*e

    def scene(self,sid,t):
        """t = seconds since the shot started (may run past its end during a dissolve)."""
        s=BY[sid];dur=s['end']-s['start'];u=clamp(t/dur);T0=s['start']+t
        self.shot=SHOTS.index(s)
        hall=world.hall_env();exam=world.exam_env()
        def S_(env,a,b,whip=(0,0,0)):
            eye,tgt,fov=self.cam(t,dur,a,b,whip);return Scene(self,env,eye,tgt,fov,T0)
        def signs(sc):
            sc.quad(wall_quad((0,5.12,-8.3),4.4,1.0),('sign',[('VANDERBRIDGE',118),('AUCTION HOUSE · EST. 1871',54)],1024,256))
            sc.quad(wall_quad((-4.35,2.55,-8.55),1.5,.55),('sign',[('SILENCE PLEASE',96)],768,256))
            sc.quad(wall_quad((4.35,2.55,-8.55),1.5,.55),('sign',[('ALL SALES FINAL',96)],768,256))
            sc.quad(wall_quad((0,3.6,10.75),4.2,1.05,face=-1),('sign',[('PADDLES UP · WALLETS OPEN',86)],1024,256))
            sc.quad(wall_quad((.1,.9,-3.19),.46,.16),('sign',[('LOT 13 · EMPTY',100)],512,192))
        def done(sc,**kw): sc.d.update(kw);return sc.d
        O=(1.2,.4,-3.45); R0=(.75,0,-.5) if sid in ('laugh',) else (-.55,0,-1.0); B=T(.1,1.3,-3.6)
        BLINK=blink(T0)

        if sid=='hook':
            hit=.2
            a=((-.95,1.95,-2.2),(-1.55,1.62,-3.8),38); wide=((.7,2.4,1.9),(.6,2.25,-4.2),50)
            eye,tgt,fov=self.cam(t,dur,a,a)
            k=out3((t-.36)/.45)
            eye=lerp(eye,lerp(wide[0],(.65,2.3,1.3),u),k);tgt=lerp(tgt,wide[1],k);fov=38+(50-38)*k
            # Follow the gavel hit out to the room, keeping the price board legible.
            eye=eye+k*np.array([-.46*u,.66,.82])
            tgt=tgt+k*np.array([-.27,.09,0])
            fov+=7*k
            sc=Scene(self,hall,eye,tgt,fov,T0);signs(sc)
            ang=-1.15*(1-clamp(t/hit)**3) if t<hit else -.16*abs(sin((t-hit)*17))*exp(-(t-hit)*7)
            sc.gavel(ang)
            sc.auctioneer('shock' if t>hit else 'grin')
            sc.actor(owner('smirk','hip','up',blink=BLINK),O,bob=.02*abs(sin(t*6))*(1-u))
            sc.paddle(O,'R','up',1,'#1f6f9e')
            sc.mesh('box',B);[sc.mesh(n,m) for n,m in flap_models(B,(0,0,0))]
            sc.board('LOT 13 · SOLD!','$1,000,000',None) if t>hit else sc.board('LOT 13','$950,000')
            sc.crowd('shock','stage');sc.spot(1.2)
            if hit<t<hit+.5:
                for i in range(14):
                    an=i*2*pi/14;r=.1+(t-hit)*1.4
                    sc.mesh('mote',T(-1.55+r*cos(an),1.6+.25*sin((t-hit)*6),-3.78+r*sin(an))@S(3*(1-(t-hit)*1.8)))
                sc.d['eye']=sc.d['eye']+np.array((sin(t*90),cos(t*77),0))*.035*exp(-(t-hit)*9)
            return done(sc,focus=float(np.linalg.norm(eye-np.array((-.2 if k>.5 else -1.55,1.7,-3.7)))),aperture=.5)
        if sid=='box':
            sc=S_(hall,((2.3,2.9,.5),(.25,1.65,-3.6),34),((1.2,2.5,-.1),(.15,1.62,-3.6),32),(.9,.1,.2))
            signs(sc);[sc.mesh(n,m) for n,m in box_dyn(B)]
            sc.board('LOT 13 · SOLD!','$1,000,000');sc.spot(1.25);sc.motes()
            sc.actor(owner('neutral','hip','hip',look=-1,blink=BLINK),(1.45,.4,-3.9))
            return done(sc,aperture=1.2)
        if sid=='notrare':
            ang=lerp((-.75,),(.45,),smooth(u))[0]
            eye=(.1+3.9*sin(ang),2.9-.3*u,-3.6+3.9*cos(ang))
            sc=Scene(self,hall,eye,(.1,1.55,-3.6),36,T0);signs(sc)
            [sc.mesh(n,m) for n,m in box_dyn(B)];sc.spot();sc.motes()
            sc.board('APPRAISAL',"$0.40",'JUST CARDBOARD','#ff8f7a')
            pop=back((t-.85)/.3)
            if t>.85: sc.quad(facing_quad((.45,2.22,-3.2),.75*pop,.28*pop,eye,-.12),('sign',[('NOT SIGNED',120)],640,240))
            return done(sc,aperture=1.3)
        if sid=='cardboard':
            sc=S_(hall,((1.25,2.3,-1.6),(.3,1.75,-3.25),32),((.95,2.12,-2.0),(.36,1.8,-3.25),28),(0,.25,.2))
            [sc.mesh(n,m) for n,m in box_dyn(B,(-.02,0,0))];sc.spot(.8)
            return done(sc,aperture=1.5)
        if sid=='laugh':
            sc=S_(hall,((-.5,2.3,-4.0),(1.35,1.15,1.0),52),((-.1,2.1,-3.4),(1.3,1.2,1.0),50),(-.8,0,0));signs(sc)
            sc.crowd('laugh','any')
            sc.actor(rival('grin','hip','point' if t>.6 else 'hip',headTilt=round(sin(t*9))*6),R0,bob=.05*abs(sin(t*10)))
            return done(sc,focus=3.6,aperture=.35)
        if sid=='rival':
            sc=S_(hall,((-.2,1.85,3.3),(-.55,1.4,-1.0),38),((-.4,1.8,2.4),(-.55,1.48,-1.0),36),(.6,0,0));signs(sc)
            sc.actor(rival('grin' if talk(t) else 'challenge','point','up',headTilt=round(sin(t*8))*5,blink=BLINK),R0,bob=.035*abs(sin(t*9)))
            sc.paddle(R0,'R','up',7);sc.crowd('laugh','any',skip=(0,1,2))
            return done(sc,aperture=1.1)
        if sid=='tag':
            sc=S_(hall,((.8,1.8,-1.4),(.48,1.57,-3.2),33),((.7,1.7,-1.6),(.5,1.56,-3.2),31),(.5,0,0))
            [sc.mesh(n,m) for n,m in box_dyn(B)];sc.spot()
            sw=.22*sin(t*9)*exp(-t*2.5)
            sc.mesh('stick',T(.5,1.86,-3.22)@R('z',.9)@S(.4,.5,.4))
            sc.quad(facing_quad((.52,1.72,-3.19),.36*back(t/.25),.506*back(t/.25),sc.eye,sw),'tag')
            return done(sc,focus=float(np.linalg.norm(sc.eye-np.array((.52,1.6,-3.19)))),aperture=1.0)
        if sid=='bucks':
            sc=S_(hall,((-1.7,1.6,3.0),(-.55,1.45,-1.0),44),((.3,1.85,2.6),(-.55,1.5,-1.0),40),(-.4,0,0));signs(sc)
            sc.actor(rival('grin' if talk(t) else 'smirk','up','up',headTilt=round(sin(t*7))*7),R0,bob=.06*abs(sin(t*7)))
            sc.paddle(R0,'R','up',7)
            sc.auctioneer('smile');sc.gavel(0);sc.crowd('laugh','any',skip=(1,2,6,7))
            sc.board('LOT 13 · SOLD!','$1,000,000')
            return done(sc,aperture=.6)
        if sid=='trash':
            sc=S_(hall,((-1.3,2.9,-2.6),(1.5,.9,2.0),56),((-.5,2.9,-2.7),(1.6,1.0,2.0),52),(0,.5,0));signs(sc)
            sc.crowd('laugh','any');sc.actor(rival('grin','point','hip',headTilt=8),R0,bob=.05*abs(sin(t*9)))
            return done(sc,aperture=.3)
        if sid=='smile':
            sc=S_(hall,((.6,2.2,1.4),(1.05,1.65,-3.45),32),((1.1,2.15,-.3),(1.1,1.82,-3.45),29),(.7,0,0));signs(sc)
            sm='smirk' if t>1.1 else 'neutral'
            sc.actor(owner(sm,'hip','hip',blink=BLINK or 2.0<t<2.14,headTilt=-6*smooth((t-1.1)/.4)),O)
            [sc.mesh(n,m) for n,m in box_dyn(T(.25,1.3,-3.6))];sc.spot(.7,1.2,-3.45);sc.motes(c=(1.0,2.4,-3.2))
            return done(sc,aperture=1.2)
        if sid=='notlooked':
            sc=S_(hall,((-.9,2.7,1.2),(.7,1.5,-3.55),42),((1.7,2.6,1.1),(.65,1.55,-3.55),40),(0,0,.4));signs(sc)
            x=lerp((2.5,),(1.15,),smooth(u/.8))[0]; walking=u<.8
            sc.actor(owner('neutral','hip','hip',look=.0 if walking else .6,blink=BLINK,headTilt=round(sin(t*8))*3 if walking else 0),(x,.4,-3.45),bob=.04*abs(sin(t*10)) if walking else 0)
            [sc.mesh(n,m) for n,m in box_dyn(B)];sc.auctioneer('bored','hip');sc.gavel(0);sc.spot();sc.board('LOT 13 · SOLD!','$1,000,000')
            sc.crowd('smile','stage')
            return done(sc,aperture=.6)
        if sid=='goon':
            sc=S_(hall,((.3,2.1,4.3),(.25,1.35,-2.2),46),((.2,1.95,3.3),(.3,1.4,-2.2),45),(-.8,0,0));signs(sc)
            sc.actor(rival('challenge' if talk(t) else 'smirk','point','hip',blink=BLINK),(-.3,0,-.6))
            sc.actor(owner('neutral','hip','hip',look=-1),O);[sc.mesh(n,m) for n,m in box_dyn(B)];sc.spot()
            sc.auctioneer('smile','hip');sc.gavel(0);sc.crowd('smile','stage',skip=(0,1,2,5,6,7))
            return done(sc,focus=4.0,aperture=.5)
        if sid=='openit':
            sc=S_(hall,((-.45,1.85,2.6),(-.65,1.5,-.6),33),((-.6,1.8,1.9),(-.65,1.55,-.6),31))
            sc.actor(rival('grin','point','point',headTilt=-6),(-.65,0,-.6),scale=1+.05*back(t/.2))
            sc.crowd('smile','any',skip=(0,1,2,5,6,7))
            return done(sc,aperture=1.3)
        if sid=='open':
            sc=S_(hall,((1.3,3.3,.7),(.49,1.8,-3.6),41),((1.75,3.68,.12),(.52,1.8,-3.6),39),(0,.2,.3));signs(sc)
            side=radians(128)*smooth((t-.25)/.55); fr=radians(140)*smooth((t-.85)/.6); bk=radians(100)*smooth((t-1.35)/.8)
            op=(fr,bk,side);[sc.mesh(n,m) for n,m in box_dyn(B,op)]
            fm=dict(flap_models(B,op))['flap_b'];sc.quad(label_quad(fm),'label')
            sc.actor(owner('neutral','point','hip',look=-1,blink=BLINK),(1.0,.4,-3.85))
            sc.spot(1.0);sc.motes()
            return done(sc,focus=float(np.linalg.norm(sc.eye-np.array((.1,1.8,-3.6)))),aperture=.8)
        if sid=='empty':
            sc=S_(hall,((.13,5.3,-2.2),(.1,1.5,-3.65),38),((.11,4.7,-2.75),(.1,1.35,-3.68),34))
            op=(radians(140),radians(100),radians(128));[sc.mesh(n,m) for n,m in box_dyn(B,op)]
            sc.spot(.45);sc.motes(18,(.1,1.8,-3.6),(.4,.4,.3))
            if t>1.15:
                for i,(dx,dy,txt) in enumerate(((-.27,2.25,'HA!'),(.28,2.12,'HA HA!'))):
                    k=back((t-1.15-i*.25)/.22)
                    if t>1.15+i*.25: sc.quad(facing_quad((.1+dx,dy,-3.35),.36*k,.17*k,sc.eye,(-.18,.15)[i]),('sign',[(txt,150)],512,256))
            return done(sc,focus=float(np.linalg.norm(sc.eye-np.array((.1,1.5,-3.65)))),aperture=.9)
        OPEN=(radians(140),radians(95),radians(128))
        fm=dict(flap_models(B,OPEN))['flap_b']; LC=(np.array((0,0,LZ,1))@fm.T)[:3]
        if sid=='notinside':
            sc=S_(hall,((2.7,2.7,1.0),(.55,1.8,-3.55),41),((1.8,2.55,.4),(.6,1.85,-3.55),38),(.5,0,0));signs(sc)
            sc.actor(owner('sly' if t>.8 else 'neutral','point','hip',look=-1,headTilt=-9*smooth((t-.7)/.3),blink=BLINK),(1.0,.4,-3.85))
            [sc.mesh(n,m) for n,m in box_dyn(B,OPEN)];sc.quad(label_quad(fm),'label');sc.spot(.8);sc.crowd('laugh','stage')
            return done(sc,aperture=1.0)
        if sid=='flap':
            sc=S_(hall,((1.2,2.9,-.4),LC*.6+np.array((.1,1.5,-3.6))*.4,34),(LC+(.12,1.0,2.3),LC+(0,-.04,0),30),(-.3,.2,0))
            [sc.mesh(n,m) for n,m in box_dyn(B,OPEN)];sc.quad(label_quad(fm),'label');sc.spot(.6)
            g=clamp(1-abs(t-.9)/.25)
            if g>0: sc.mesh('mote',T(*(LC+(.13,.08,.04)))@S(4.5*g))
            return done(sc,focus=float(np.linalg.norm(sc.eye-LC)),aperture=1.1)
        if sid=='label':
            sc=S_(hall,(LC+(-.25,.95,2.2),LC+(-.04,0,0),30),(LC+(.05,.7,1.75),LC+(.01,-.02,0),29))
            [sc.mesh(n,m) for n,m in box_dyn(B,OPEN)];sc.quad(label_quad(fm),'label');sc.spot(.3)
            return done(sc,aperture=.8)
        if sid in ('peel','corner'):
            if sid=='peel':
                sc=S_(hall,(LC+(1.0,1.0,1.7),LC+(.04,0,0),32),(LC+(.7,.85,1.7),LC+(0,0,0),31));p=.04+.34*smooth(u)
            else:
                sc=S_(hall,(LC+(-.7,.9,1.7),LC,31),(LC+(-.15,.75,1.7),LC,30))
                steps=[.38,.55,.72,.93];k=u*3.2;i=min(2,int(k));p=steps[i]+(steps[i+1]-steps[i])*smooth((k-i)*1.7)
            [sc.mesh(n,m) for n,m in box_dyn(B,OPEN)];sc.quad(label_quad(fm,p),'label');sc.spot(.3)
            # two fingers (the kit's stick-hand dot) pinching the lifting edge
            x=-LW/2+(1-p)*LW; h=(np.array((x+.02,-.075,LZ-.07,1))@fm.T)[:3]
            sc.mesh('dot',T(*h))
            sc.mesh('arm',T(*h)@R('z',-2.2)@R('x',.25))
            return done(sc,focus=float(np.linalg.norm(sc.eye-LC)),aperture=.7)

        # ---------------- examination room
        X=40
        def room(sc,note=True):
            sc.quad(wall_quad((X+1.55,2.55,-3.46),1.3,1.9,mat=(1,0,.25,0)),'sunset',2)
            sc.quad(wall_quad((X-.95,2.35,-3.38),1.0,1.33),'wanted')
            sc.quad(wall_quad((X,3.95,-3.38),3.0,.62),('sign',[('RARE PRINTS DEPT.',130)],1280,264))
            for i,(dx,dy) in enumerate(((.05,2.75),(.05,2.0),(-1.9,2.75),(-1.9,2.0),(-1.9,1.25+.25))):
                sc.quad(wall_quad((X+dx,dy,-3.37),.5,.6),'frame%d'%i)
                sc.d['dyn']
        lab=(X,1.016,0); crown=np.array((X+.275,1.02,-.097))
        def desk_label(sc): sc.quad(flat_quad(lab,.9,.58),'label')
        def loupe(sc,p,content=True):
            sc.mesh('loupe',T(*p))
            if content:
                d=np.array(p)-crown
                if np.linalg.norm(d[[0,2]])<.16: sc.quad(flat_quad((p[0],p[1]-.004,p[2]),.21,.21),'lens')
        if sid=='glass':
            sc=S_(exam,((X+1.9,2.8,5.0),(X,1.3,-.6),42),((X+.6,2.55,4.2),(X+.05,1.3,-.5),40),(1.0,0,0));room(sc);desk_label(sc)
            k=smooth(u/.85); p=lerp((X-.5,1.45,.1),(X+.02,1.12,.02),k)
            loupe(sc,p,False)
            sc.actor(owner('think','hip','point',blink=BLINK),(X-.62,0,-1.15))
            sc.actor(dict(role='collector',expr='think',L='hip',R='hip'),(X+.68,0,-1.2))
            sc.d['cones'].append((cone_data((X,4.2,.8),(X,1.0,-.05),.08,.75,(1.0,.85,.55)),.07))
            return done(sc,aperture=.8)
        if sid=='thereitis':
            sc=S_(exam,((X+.12,3.1,1.7),(X+.12,1.02,-.05),38),(crown+(0,1.2,.45),crown,30));room(sc);desk_label(sc)
            p=lerp((X-.12,1.14,.06),crown+(0,.11,0),smooth(u/.8));loupe(sc,p)
            return done(sc,focus=float(np.linalg.norm(sc.eye-crown)),aperture=.6)
        if sid=='crown':
            sc=S_(exam,(crown+(-.04,1.45,.5),crown,32),(crown+(0,1.05,.3),crown+(0,0,.01),30));room(sc);desk_label(sc)
            loupe(sc,crown+(0,.11,0))
            if t>1.5:
                k=back((t-1.5)/.3)
                sc.quad(flat_quad(crown+(0,.13,-.19),.2*k,.052*k,mat=(1,0,.3,0)),('sign',[('UPSIDE DOWN!',130)],960,250))
            return done(sc,focus=float(np.linalg.norm(sc.eye-crown)),aperture=.45)
        if sid=='years':
            sc=S_(exam,((X-2.3,2.35,1.0),(X-1.7,2.2,-3.4),44),((X-.75,2.4,.3),(X-.95,2.3,-3.4),42),(-.5,0,0));room(sc)
            yr=int(1986+40*smooth(u/.85))
            sc.quad(facing_quad(sc.tgt+(0,-.95,1.0),.62,.22,sc.eye),('sign',[(str(yr),190)],640,240))
            sc.motes(20,(X-1.2,2.4,-2.6),(1.2,1.0,.5))
            return done(sc,aperture=.6)
        col=lambda e,L='hip',R_='hip',**kw:dict(role='collector',expr=e,L=L,R=R_,**kw)
        if sid=='sunset':
            sc=S_(exam,((X-.8,2.4,4.9),(X+.3,1.45,-.8),42),((X-.2,2.25,4.3),(X+.2,1.45,-.8),40),(.6,0,0));room(sc);desk_label(sc)
            x=lerp((2.9,),(.75,),smooth(u/.75))[0]
            sc.actor(col('shock' if t>1.0 else 'smile'),(X+x,0,-1.15),bob=.04*abs(sin(t*10))*(u<.75))
            sc.actor(owner('neutral',blink=BLINK,look=1),(X-.62,0,-1.15))
            sc.d['cones'].append((cone_data((X+2.3,3.6,-3.2),(X+.2,.2,.4),.4,.9,(1.0,.6,.25)),.06))
            return done(sc,aperture=.6)
        def notes(sc,n,c):
            rng=np.random.default_rng(3)
            for i in range(n):
                p=rng.random(3); fall=(p[1]+t*.38)%1
                q=(c[0]+(p[0]-.5)*3.0+.12*sin(t*3+i),c[1]+1.9-fall*2.9,c[2]+(p[2]-.5)*1.4)
                sc.quad(facing_quad(q,.24,.12,sc.eye,sin(t*4+i*2)*.9),'note')
        if sid=='offer':
            sc=S_(exam,((X+.32,2.32,5.6),(X+.1,1.6,-.8),41),((X+.44,2.18,4.65),(X+.1,1.65,-.8),44),(0,.3,0));room(sc);desk_label(sc)
            sc.actor(col('smile','up','up'),(X+.85,0,-1.15))
            sc.actor(owner('shock' if t>1.1 else 'neutral','hip','hip'),(X-.65,0,-1.15),bob=.05*max(0,sin((t-1.1)*8))*exp(-max(0,t-1.1)*2))
            k=back((t-.5)/.35)
            if t>.5: sc.quad(facing_quad((X+.15,2.42,-.7),1.45*k,.68*k,sc.eye,.05*sin(t*5)),'cheque')
            if t>1.1: notes(sc,34,(X,1.8,-.4))
            return done(sc,focus=float(np.linalg.norm(sc.eye-np.array((X+.15,2.0,-.9)))),aperture=.6)

        # ---------------- back in the hall
        if sid=='shock':
            sc=S_(hall,((-.4,1.95,3.6),(-.5,1.45,-1.0),38),((-.55,1.85,2.3),(-.55,1.55,-1.0),32),(-.6,0,0));signs(sc)
            drop=clamp((t-.95)/.5)
            face='grin' if t<.55 else 'shock'
            sc.actor(rival(face,'hip','up' if t<.95 else 'hip'),R0,tilt=-.05*smooth((t-.7)/.5),bob=.03*abs(sin(t*9)) if t<.55 else 0)
            if t<.95: sc.paddle(R0,'R','up',7)
            else:
                h=hand(R0,sc.eye,'R','up')+(.25*drop,-1.5*drop*drop,0)
                sc.quad(facing_quad(h+(0,.34,0),.34,.34,sc.eye,drop*4),('paddle',7,'#c8323c'))
                sc.mesh('stick',T(*h)@R('z',-drop*4))
            sc.board('LABEL RESOLD','$10,000,000','TO A COLLECTOR','#8dff9a');sc.crowd('shock','any',skip=(0,1,2,6,7))
            return done(sc,aperture=.9)
        O2=(.95,.4,-3.1)
        def ribbon(sc,base,k):
            if k>0: sc.mesh('ribbon_z',base@T(0,BH+.022,0)@S(1,1,clamp(k*3)))
            if k>.25:
                for s_ in (1,-1): sc.mesh('ribbon_v',base@T(0,BH/2,s_*(BD/2+.008))@S(1,clamp((k-.25)*3),1))
            if k>.45: sc.mesh('ribbon_x',base@T(0,BH+.026,0)@S(clamp((k-.45)*3),1,1))
            if k>.75: sc.mesh('bow',base@T(0,BH+.05,0)@S(back((k-.75)*4)))
        if sid=='sweet':
            sc=S_(hall,((-.9,3.0,1.6),(.55,1.65,-3.5),38),((.8,2.75,1.1),(.55,1.65,-3.5),35),(.6,0,0));signs(sc)
            shut=1-smooth((t-.1)/.8)
            [sc.mesh(n,m) for n,m in box_dyn(B,(radians(140)*shut,radians(100)*shut,radians(128)*shut))]
            ribbon(sc,B,(t-1.0)/1.5)
            sc.actor(owner('smirk' if t>1.6 else 'neutral','point','hip',look=-1,blink=BLINK,headTilt=round(sin(t*5))*4),(1.05,.4,-3.7))
            sc.spot(1.0);sc.motes();sc.board('LOT 13','RETURNS?')
            return done(sc,aperture=.9)
        if sid=='give':
            sc=S_(hall,((.5,2.2,4.9),(.15,1.3,-1.1),40),((-.05,2.05,4.0),(-.02,1.32,-1.1),38),(.5,0,0));signs(sc)
            k=smooth((t-.25)/1.1)
            ox=lerp((1.25,),(.55,),k)[0]
            sc.actor(owner('smirk','point' if t<1.4 else 'hip','hip',blink=BLINK),(ox,0,-1.0),bob=.035*abs(sin(t*10))*(k<1))
            bx=lerp((ox-.42,),(-.22,),smooth((t-1.0)/.6))[0]
            base=T(bx,.82,-.82)@S(.62);[sc.mesh(n,m) for n,m in box_dyn(base)];ribbon(sc,base,1)
            sc.actor(rival('shock' if t<1.2 else 'stern','hold','hold'),(-.62,0,-1.05))
            sc.crowd('smile','stage',skip=(0,1,2,5,6,7))
            return done(sc,aperture=.5)
        if sid=='gift':
            sc=S_(hall,((.1,1.65,3.9),(0,1.35,-1.0),40),((.2,1.38,3.62),(-.02,1.4,-1.0),38));signs(sc)
            op=smooth((t-.15)/.4)
            base=T(-.22,.78,-.8)@S(.62);[sc.mesh(n,m) for n,m in box_dyn(base,(radians(130)*op,radians(95)*op,radians(100)*op))]
            sc.actor(rival('stern' if t<1.5 else 'bored','hold','hold',headTilt=round(7*smooth((t-1.3)/.4))),(-.48,0,-1.05))
            O3=(.42,0,-1.0)
            sc.actor(owner('grin' if t<1.6 else 'beam','up','hip'),O3,bob=.025*abs(sin(t*8)))
            h=hand(O3,sc.eye,'L','up')
            sc.quad(facing_quad(h+(0,.2,.05),.6,.39,sc.eye,-.14+.05*sin(t*6)),'label')
            sc.crowd('laugh','stage',skip=(0,1,2,5,6,7))
            rng=np.random.default_rng(8)
            for i in range(60):
                p=rng.random(3);f=(p[1]+t*.3)%1
                q=((p[0]-.5)*3.2+.08*sin(t*5+i),3.4-f*3.2,-1.4+(p[2]-.5)*1.6)
                sc.quad(facing_quad(q,.05,.08,sc.eye,t*5+i),'gold' if i%3 else 'red')
            return done(sc,aperture=.45)
        raise KeyError(sid)

    def raw(self,sid,t): return self.r.render(self.scene(sid,t))

    def frame(self,t):
        i=max(k for k,s in enumerate(SHOTS) if s['start']<=t+1e-6)
        s=SHOTS[i];lt=t-s['start']
        img=self.raw(s['id'],lt)
        if i and lt<4/FPS and s['id'] not in ('box','empty','label','corner'):
            p=SHOTS[i-1];a=smooth((lt+1/FPS)/(5/FPS))
            prev=self.raw(p['id'],t-p['start'])
            img=(prev*(1-a)+img*a).astype('u1')
        return img
