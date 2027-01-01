"""29 shots. One function of time -> scene."""
import json
from math import sin,cos,pi,radians,exp
from pathlib import Path
import numpy as np
from PIL import Image
from engine import *
import art,world,cast

HERE=Path(__file__).resolve().parent
TL=json.load(open(HERE/'timing.json'));SHOTS=TL['shots'];DUR=TL['duration'];FPS=30
for i,s in enumerate(SHOTS): s['end']=SHOTS[i+1]['start'] if i+1<len(SHOTS) else DUR
BY={s['id']:s for s in SHOTS}
clamp=lambda x:min(1.0,max(0.0,x))
def smooth(x): x=clamp(x);return x*x*(3-2*x)
def out3(x): return 1-(1-clamp(x))**3
def back(x): x=clamp(x);c=1.9;return 1+(c+1)*(x-1)**3+c*(x-1)**2
def mix(a,b,u): return np.array(a,float)*(1-u)+np.array(b,float)*u
num=lambda a,b,u:a+(b-a)*u
HI,MID,LOW=1.38,.45,-.12
TOP=(0,1.08,0)

def facing_quad(c,w,h,eye,roll=0.0,mat=(.9,0,.12,0)):
    c=np.array(c,float);z=unit(np.array(eye,float)-c);x=unit(np.cross((0,1,0),z));y=np.cross(z,x)
    x,y=x*cos(roll)+y*sin(roll),y*cos(roll)-x*sin(roll)
    return quad_data([c-x*w/2+y*h/2,c+x*w/2+y*h/2,c+x*w/2-y*h/2,c-x*w/2-y*h/2],(1,1,1),mat)
def who(role,expr,L='hang',R_='hang',talk=0):
    d=dict(role=role,expr=expr,L=L,R=R_)
    if talk:d['talk']=1
    return d
def pearl(expr='smile',L='hang',R_='hip',talk=0): return who('pearl',expr,L,R_,talk)
def bax(expr='grin',L='hip',R_='hang',talk=0): return who('baxter',expr,L,R_,talk)
HAND={'up':(.29,1.75),'holdUp':(.29,1.33),'hold':(.11,1.09),'point':(.54,1.3),'hip':(.2,1.0),'hang':(.22,.82),'wave':(.37,1.6)}

class Scene:
    def __init__(self,film,env,eye,tgt,fov,t,level):
        self.film=film;self.eye=np.array(eye,float);self.tgt=np.array(tgt,float);self.t=t;self.level=level
        self.kind=env
        self.d=dict(env=world.env(env),eye=self.eye,target=self.tgt,fov=fov,time=t,level=level,
                    dyn=[('sky_n' if env=='night' else 'sky_d',T(*self.eye*(1,0,1))),('water',T(0,level,0))],quads=[],cast=[],cones=[],lights=[])
    def mesh(self,n,m): self.d['dyn'].append((n,m))
    def quad(self,c,w,h,tex,roll=0.0,mode=1): self.d['quads'].append((facing_quad(c,w,h,self.eye,roll),self.film.tex(tex),mode))
    def actor(self,spec,pos,tilt=0.0,bob=0.0,shadow=True,scale=1.0):
        pos=np.array(pos,float)+(0,bob,0)
        z=self.eye-pos;z[1]=0;z=unit(z);x=unit(np.cross((0,1,0),z));y=np.array((0,1.0,0))
        x,y=x*cos(tilt)+y*sin(tilt),y*cos(tilt)-x*sin(tilt)
        w,h=1.2*scale,2.4*scale;b=pos-y*.075*scale
        tint={'night':(.72,.78,1.0)}.get(self.kind,(1,.985,.965))
        self.d['cast'].append((quad_data([b-x*w/2+y*h,b+x*w/2+y*h,b+x*w/2,b-x*w/2],tint),self.film.tex(spec)))
        if shadow and tilt==0: self.mesh('blob',T(pos[0],pos[1]-bob+.006,pos[2])@S(1,1,.5))
    def hand(self,pos,side,pose):
        z=self.eye-pos;z[1]=0;z=unit(z);x=unit(np.cross((0,1,0),z));dx,dy=HAND[pose]
        return np.array(pos,float)+x*(dx if side=='R' else -dx)+(0,dy,0)+z*.07
    def gulls(self,c=(-2.5,4.6,-6),n=3):
        for i in range(n):
            a=self.t*.55+i*2.3;p=np.array(c)+(cos(a)*(2.2+i*.5),sin(a*1.7+i)*.3+i*.45,sin(a)*1.6)
            m=T(*p)@R('y',-a);self.mesh('gullbody',m)
            f=sin(self.t*9+i)*.55
            self.mesh('wing',m@R('z',f));self.mesh('wing',m@R('y',pi)@R('z',f))
    def crab(self,p,face=0.0):
        self.mesh('crab',T(*p)@T(0,abs(sin(self.t*11))*.02,0)@R('y',face+sin(self.t*7)*.15)@S(1.3))
    def post_sign(self,p,tex,w,h,lift=.85):
        self.mesh('post',T(*p));c=np.array(p)+(0,lift,0)
        self.quad(c+(0,0,.05),w,h,tex)
    def splash(self,c,age,n=18,sp=1.0):
        if not 0<age<.8:return
        rng=np.random.default_rng(int(abs(c[0]*31+c[2]*17))+1)
        for i in range(n):
            a=rng.random()*6.28;v=(.4+rng.random())*sp;up=1.6+rng.random()*2
            self.mesh('drop',T(c[0]+cos(a)*v*age,c[1]+up*age-4.2*age*age,c[2]+sin(a)*v*age)@S(1.3-age))

class Film:
    def __init__(self,r):
        self.r=r;r.mesh('sea',world.sea());r.mesh('sky_d',world.sky(1));r.mesh('sky_n',world.sky(0))
        r.mesh('hotel',world.hotel());r.mesh('crane',world.crane())
        for k,v in world.props().items(): r.mesh(k,v)
        r.mesh('buoy',Mesh().ring((0,0,0),.26,.085,0xe8462f,SATIN).ring((0,0,0),.26,.089,0xfdf8ec,SATIN,arc=(0,.6)).ring((0,0,0),.26,.089,0xfdf8ec,SATIN,arc=(3.14,3.74)).data())
        r.mesh('gauge',Mesh().box((0,1.3,0),(.26,2.6,.08),0xfdf8ec,SATIN).data())
        r.mesh('tick',Mesh().box((0,0,0),(.14,.035,.02),0xc9353f,SATIN).data())
    def tex(self,key):
        name=key if isinstance(key,str) else json.dumps(key,sort_keys=True)
        if name in self.r.textures:return name
        if isinstance(key,dict): cast.make([key]);a=np.array(Image.open(cast.path(key)).convert('RGBA'))
        elif isinstance(key,str):
            a={'coin':art.coin,'flag':art.flag,'gold':lambda:art.solid((245,190,50)),'pink':lambda:art.solid((235,90,120)),'teal':lambda:art.solid((40,180,170))}[key]()
        else:
            k=key[0]
            if k=='sign': a=art.sign(key[1],*key[2:])
            elif k=='tide': a=art.tide(key[1]/20)
            elif k=='cal': a=art.calendar(key[1]/20,key[2])
            elif k=='deed': a=art.deed(key[1]/24)
        return self.r.texture(name,a)
    def scene(self,sid,t):
        s=BY[sid];dur=s['end']-s['start'];u=clamp(t/dur);T0=s['start']+t;n=SHOTS.index(s)
        side=1 if n%2 else -1
        def S_(env,a,b,level=MID,whip=(0,0,0)):
            e=.7*smooth(u)+.3*u
            eye=mix(a[0],b[0],e);tgt=mix(a[1],b[1],e);fov=num(a[2],b[2],e)
            eye=tgt+R('y',side*radians(17)*(u-.5))[:3,:3]@(eye-tgt)*(1+(.2 if n%3==2 else -.08)*(u-.5))
            eye+=np.array(whip,float)*(1-out3(t/.34));tgt+=np.array(whip,float)*.35*(1-out3(t/.34))
            eye+=np.array((sin(T0*2.1)*.03,sin(T0*2.9+1)*.022,0))
            sc=Scene(self,env,eye,tgt,fov,T0,level);sc.kind=env
            # kind must be known before actors are placed
            return sc
        talk=int(T0*9)%3!=0;blink=(T0%2.8)<.12
        def face(e): return 'beam' if blink and e in('smile','neutral','grin') else e
        def done(sc,**kw): sc.d.update(kw);return sc.d
        yi=world.height
        PL=(-.6,yi(-.6,0),0);BX=(.72,yi(.72,.15),.15)
        def sold(sc,p=(1.25,None,.35)):
            x,_,z=p;sc.post_sign((x,yi(x,z)-.05,z),('sign',[['SOLD!',120],['ONE DOLLAR',64]],640,384,'#fff3d0','#c9353f','#8a5a32'),.85,.51)

        if sid=='hook':
            k=out3(t/.5)
            a=mix((2.5,8.5,11),(.5,2.9,6.2),k);sc=S_('day',(a,(0,2.0,0),44),(mix(a,(.2,2.7,5.6),k),(0,2.05,0),42))
            p=(-.25,yi(-.25,.1),.1);sc.actor(pearl(face('grin'),'hip','holdUp'),p,bob=.05*abs(sin(t*7))*(1-u))
            h=sc.hand(p,'R','holdUp');sc.quad(h+(.22,.3,.02),.4*back(t/.35),.4*back(t/.35),'coin',sin(t*6)*.25)
            sold(sc,(.8,None,.55));sc.gulls();sc.crab((-.95,yi(-.95,.9),.9))
            return done(sc,aperture=.6)
        if sid=='gone':
            lv=num(MID,HI,smooth((t-.15)/1.3))
            sc=S_('day',((.2,3.4,7.2),(0,1.7,0),44),((.0,3.0,6.0),(0,1.55,0),42),lv,(0,.6,0))
            sold(sc);sc.gulls((-1,3.6,-3))
            k=back((t-.5)/.3)
            if t>.5: sc.quad((-.35,2.9,.3),1.35*k,.45*k,('sign',[['IN 6 HOURS...',100]],768,256,'#12324a','#ffd779','#ffd779'),-.08)
            for i,x in enumerate((-.8,.3,1.0)): sc.splash((x,lv,.6-i*.3),t-.5-i*.25,12,.8)
            return done(sc,aperture=.5)
        if sid=='swallow':
            sc=S_('day',((1.9,1.95,4.6),(.1,1.6,0),42),((1.0,1.75,3.6),(.1,1.55,0),40),HI)
            bob=sin(T0*3)*.04
            sc.quad((1.0,1.55+bob,.4),.85,.51,('sign',[['SOLD!',120],['ONE DOLLAR',64]],640,384,'#fff3d0','#c9353f','#8a5a32'),.18+sin(T0*2)*.08)
            sc.mesh('board',T(-.35,HI+bob,.9)@R('y',.4)@S(.7,.08,.45));sc.crab((-.35,HI+.04+bob,.9),.3)
            for i in range(26):
                ph=(i*.137+T0*.5)%1;sc.mesh('drop',T(sin(i*7.1)*1.3,HI-.02+ph*.22,cos(i*3.3)*.9+.2)@S(.55*(1-ph)))
            sc.gulls((-1,3.4,-4))
            return done(sc,aperture=.9)
        if sid=='buy':
            sc=S_('day',((.3,2.9,7.0),(.05,2.0,0),42),((.1,2.6,5.9),(.05,2.05,0),40),MID,(-.9,0,0))
            sc.actor(pearl(face('smile'),'hang','holdUp' if t<.9 else 'hip'),PL);sc.actor(bax(face('grin'),'holdUp' if t>1.0 else 'hip','hang'),BX)
            a=sc.hand(PL,'R','holdUp');b=sc.hand(np.array(BX),'L','holdUp');k=smooth((t-.45)/.6)
            c=mix(a,b,k)+(0,sin(k*pi)*.55,.02);sc.quad(c,.26,.26,'coin',t*9 if 0<k<1 else 0)
            if t>1.1: sc.quad(sc.hand(PL,'R','hip')+(.14,.16,.05),.3,.38,('deed',0),.15)
            sold(sc,(1.12,None,.3));sc.gulls()
            return done(sc,aperture=.6)
        if sid=='laugh':
            sc=S_('day',((1.5,2.5,4.3),(.62,2.3,.1),36),((.95,2.45,3.5),(.68,2.38,.1),33),MID,(.7,0,0))
            sc.actor(bax('laugh' if talk else 'grin','hip','point'),BX,tilt=sin(t*11)*.05,bob=.06*abs(sin(t*12)))
            sc.actor(pearl('neutral','hang','hang'),(-.55,yi(-.55,-.35),-.35))
            for i,(dx,dy) in enumerate(((-.55,2.7),(.55,2.5),(-.5,1.6))):
                k=back((t-.35-i*.4)/.22)
                if t>.35+i*.4: sc.quad((.72+dx*.8,1.1+dy*.82,.6),.42*k,.21*k,('sign',[['HA!',160]],512,256,'#12324a','#ffd779','#ffd779'),(-.2,.18,.1)[i])
            return done(sc,aperture=1.0)
        if sid=='enjoy':
            bxp=num(1.55,2.3,smooth(u));lv=MID
            sc=S_('day',((1.0,3.3,9.2),(.95,1.75,.3),42),((1.3,3.0,8.3),(1.1,1.75,.3),40),lv,(-.5,0,0))
            bob=sin(T0*3.2)*.05;sc.mesh('boat',T(bxp,lv+bob,1.5)@R('z',sin(T0*2.5)*.04))
            sc.actor(bax('grin' if talk else 'smirk','wave' if int(t*4)%2 else 'up','hip',talk),(bxp,lv+.1+bob,1.5),shadow=False)
            sc.actor(pearl('neutral'),(-.25,yi(-.25,0),0));sc.gulls()
            return done(sc,aperture=.5)
        if sid=='swim':
            sc=S_('day',((-.8,2.6,4.6),(0,2.15,0),40),((-.5,2.55,4.0),(0,2.2,0),38))
            k=clamp(t/.55);p=mix((2.0,2.2,1.5),(.62,yi(.62,.4)+.12,.4),k)+(0,sin(k*pi)*1.0,0)
            sc.mesh('buoy',T(*p)@R('z',(1-k)*7)@R('x',1.35*k))
            sc.actor(pearl('shock' if t<.5 else 'bored','hip','hip'),TOP);sc.splash((1.3,MID,1.0),t-.1,22,1.4)
            return done(sc,aperture=.9)
        def umbrella(sc,p,open_):
            h=sc.hand(np.array(p),'R','hold')
            sc.mesh('umbrella',T(*(h+(0,-.05,-.12)))@R('z',-.12)@S(open_,1,open_))
        if sid=='umbrella':
            sc=S_('day',((1.7,3.2,7.2),(0,2.25,0),42),((-.9,2.8,6.0),(0,2.3,0),40),MID,(0,.5,0))
            op=.08+.92*back((t-.9)/.4)
            sc.actor(pearl(face('smile') if t<2 else 'wink','hip','hold'),TOP);umbrella(sc,TOP,op)
            x=num(1.6,.65,smooth(u));sc.crab((x,yi(x,.55),.55),-1.4);sc.gulls((-2,4.4,-6))
            return done(sc,aperture=.6)
        if sid=='tide':
            sc=S_('day',((.3,2.7,6.0),(.2,2.15,0),40),((.35,2.55,5.0),(.3,2.2,0),38),MID,(.6,0,0))
            sc.actor(pearl('think','chin','point'),(-.32,yi(-.32,0),0))
            sc.mesh('post',T(.72,yi(.72,.1)-.05,.1)@S(1,1.3,1));sc.quad((.72,2.35,.25),.92,.75,('tide',int(20*smooth(t/1.0))))
            return done(sc,aperture=.8)
        if sid=='moon':
            sc=S_('night',((1.2,1.9,6.0),(-.45,3.0,0),46),((.7,2.0,5.2),(-.5,3.15,0),44),MID,(0,-.7,0))
            sc.mesh('moon',T(-4.5,18.5,-40))
            p=(.05,yi(.05,0),0);sc.actor(pearl('think' if t<.8 else 'smile','up' if t>.5 else 'hang','holdUp'),p)
            h=sc.hand(np.array(p),'R','holdUp')+(0,-.1,0);sc.mesh('lantern',T(*h))
            sc.d['lights'].append((tuple(h+(0,0,.3)),(3.4,2.2,.9),(0,-1,0),-2))
            return done(sc,aperture=.5)
        if sid=='date':
            sc=S_('night',((.4,2.7,6.2),(.2,2.2,0),40),((.45,2.55,5.2),(.28,2.3,0),41))
            sc.actor(pearl('sly' if t>1.3 else 'think','hang','point'),(-.25,yi(-.25,0),0))
            sc.mesh('post',T(.72,yi(.72,.1)-.05,.1)@S(1,1.3,1))
            sc.quad((.78,2.35,.25),.86,.97,('cal',int(20*smooth((t-.7)/.8)),False))
            sc.d['lights'].append(((.3,2.8,1.8),(2.6,2.0,1.2),(0,-1,0),-2))
            return done(sc,aperture=.7)
        H=T(0,1.0,-17)
        def grand(sc,p=(0,4.25,-15.1),w=2.6):
            sc.quad(p,w,w*.26,('sign',[['BAXTER GRAND',120]],1024,266,'#1f4f5a','#ffd779','#e6b54a'))
        if sid=='build':
            k=smooth((t-.05)/(dur*.8))
            sc=S_('dawn',((-5,5.6,-2.5),(0,2.9,-17),50),((-1.5,4.6,-3.2),(0,3.2,-17),47),MID,(-1.5,0,0))
            sc.mesh('hotel',H@S(1,.08+.92*k,1));sc.mesh('crane',T(5.6,-.3,-17.5)@R('y',pi+.5*sin(t*1.6)))
            hy=num(1.0,5.6,k);sc.mesh('pole',T(2.4,hy,-15.8)@S(3,2.2,3));sc.mesh('board',T(2.4,hy,-15.8)@S(1.6,.5,.4))
            bob=sin(T0*3)*.05;sc.mesh('boat',T(-2.0,MID+bob,-11.5)@S(1.3))
            sc.actor(bax('grin','point','hip',talk),(-2.0,MID+.14+bob,-11.5),scale=1.25,shadow=False)
            if k>.75: grand(sc,(0,4.25,-15.1),2.8*back((k-.75)*4))
            for i in range(20):
                ph=(T0*.8+i*.19)%1;sc.mesh('grain',T(-4+i*.42,MID+ph*1.0,-15+sin(i*5)*.6)@S(3*(1-ph)))
            sc.gulls((3,7,-14))
            return done(sc,aperture=.3)
        def grandhotel(sc): sc.mesh('hotel',H);grand(sc)
        if sid=='across':
            sc=S_('day',((1.6,3.6,8.8),(0,2.3,-6),42),((.5,3.0,6.6),(0,2.2,-6),38),MID)
            grandhotel(sc);p=(-.35,yi(-.35,0),0)
            sc.actor(pearl('smile','hang','hold'),p);umbrella(sc,p,1);sc.gulls((-2,5,-9))
            return done(sc,focus=8.0,aperture=.25)
        if sid=='bigday':
            sc=S_('dawn',((-.4,2.7,6.3),(.2,2.2,0),40),((.2,2.5,4.9),(.35,2.3,0),38),MID,(-.7,0,0))
            sc.actor(pearl('wink' if t>.9 else 'smile','up' if t>.9 else 'hip','point'),(-.28,yi(-.28,0),0),bob=.07*abs(sin(t*8))*(t>.9))
            sc.mesh('post',T(.72,yi(.72,.1)-.05,.1)@S(1,1.3,1));sc.quad((.76,2.35,.25),.86,.97,('cal',20,True))
            return done(sc,aperture=.8)
        if sid=='lowest':
            lv=num(MID,.12,smooth((t-.2)/(dur-.4)))
            sc=S_('dawn',((.5,2.5,6.4),(.35,1.85,0),40),((.8,2.1,5.2),(.55,1.6,0),38),lv,(0,.7,0))
            gx,gz=.85,1.1;sc.mesh('gauge',T(gx,-.3,gz)@S(1,1.05,1))
            for i in range(11): sc.mesh('tick',T(gx-.03,i*.22,gz+.06)@S(1.4 if i%5==0 else 1,1,1))
            sc.quad((gx,lv+.05,gz+.16),.5,.16,('sign',[['SEA',150]],480,160,'#d8392f','white','white'))
            sc.actor(pearl(face('smile'),'hip','point'),(-.15,yi(-.15,0),0))
            k=back((t-1.0)/.3)
            if t>1.0: sc.quad((.3,3.05,.2),1.35*k,.45*k,('sign',[['LOWEST IN',100],['19 YEARS!',130]],768,300,'#12324a','#ffd779','#ffd779'),.05)
            return done(sc,aperture=.6)
        def fish(sc):
            for i,(x,z) in enumerate(((1.4,-4),(-.9,-6),(.3,-9),(1.2,-11),(-1.3,-3))):
                y=max(yi(x,z),sc.level)+.05+abs(sin(sc.t*7+i*2))*.22
                sc.mesh('fish',T(x,y,z)@R('y',i*1.7)@R('z',sin(sc.t*13+i)*.6))
        if sid=='pull':
            a=smooth((t-.2)/.35);b=smooth((t-.95)/.35);c=smooth((t-1.7)/.4)
            lv=num(num(num(MID,.14,a),.02,b),LOW,c)
            sc=S_('day',((8,9,9),(-.5,.3,-4),48),((6,10,10),(-.3,.2,-5),50),lv,(2,1,0))
            grandhotel(sc);fish(sc);sc.actor(pearl('grin','up','up'),TOP,scale=1.25);sc.gulls((-2,4,-7))
            return done(sc,aperture=.15)
        if sid=='tiny':
            sc=S_('day',((-1.6,2.7,5.0),(0,2.15,0),40),((-1.0,2.6,4.4),(0,2.2,0),38),LOW)
            sc.actor(pearl('beam' if t>.6 else 'grin','hip','hip'),TOP,bob=.04*abs(sin(t*7)))
            sc.crab((.75,yi(.75,.5),.5),-.6);sc.crab((-.8,yi(-.8,.7),.7),.8)
            return done(sc,aperture=.9)
        if sid=='grow':
            lv=num(.08,LOW,smooth(u))
            sc=S_('day',((1.5,6.5,6.5),(0,.4,-2.5),44),((.5,15,5),(0,0,-6),46),lv)
            fish(sc);sc.actor(pearl('smile','up','up'),TOP,scale=1.3);grandhotel(sc)
            return done(sc,aperture=.1)
        if sid=='bay':
            sc=S_('day',((2.2,2.6,-.5),(0,.4,-7),48),((1.2,1.3,-4.6),(0,.8,-13),46),LOW,(0,.8,1.5))
            grandhotel(sc);fish(sc)
            return done(sc,focus=8,aperture=.2)
        if sid=='pier':
            sc=S_('day',((0,.85,-4.2),(0,1.1,-14),52),((0,.75,-7.4),(0,1.3,-16),50),LOW)
            grandhotel(sc);sc.crab((.5,yi(.5,-7.6),-7.6),2.6);fish(sc)
            return done(sc,focus=7,aperture=.25)
        DOOR=(0,1.14,-15.0);G=.07
        if sid=='hotel':
            sc=S_('day',((1.8,.9,-8.6),(0,2.1,-16.5),56),((.4,1.3,-9.6),(0,2.55,-16.5),52),LOW,(0,-.3,.6))
            grandhotel(sc)
            sc.actor(bax('shock' if t>.7 else 'grin','up' if t>.7 else 'hip','up' if t>.7 else 'hang'),DOOR,bob=.12*abs(sin(t*12))*(t>.7)*exp(-max(0,t-.7)*2),scale=1.15)
            return done(sc,aperture=.35)
        if sid in('deed','sand'):
            if sid=='deed': a=((.25,2.55,5.0),(0,2.3,1.5),40);b=((0,2.35,4.75),(0,2.3,1.5),40);k=0
            else: a=((-.05,2.3,4.5),(0,2.26,1.5),38);b=((0,2.25,4.15),(0,2.24,1.5),37);k=smooth((t-.1)/(dur*.75))
            sc=S_('day',a,b,LOW,(0,-.5,0) if sid=='deed' else (0,0,0))
            grandhotel(sc);sc.quad((0,2.3,1.5),1.1,1.4,('deed',int(24*k)),-.03+.015*sin(T0*3))
            sc.mesh('drop',T(-.5,1.72,1.56)@S(.01))
            return done(sc,aperture=.7)
        BG=(-.62,G,-13.4)
        if sid=='lobby':
            sc=S_('day',((.3,2.0,-7.9),(-.4,1.55,-13.4),34),((-.3,1.85,-8.9),(-.55,1.65,-13.4),30),LOW,(-.8,0,0))
            grandhotel(sc);sc.actor(bax('angry','point','up' if int(t*5)%2 else 'hip',talk),BG,bob=.09*abs(sin(t*10)))
            return done(sc,aperture=.8)
        if sid=='mine':
            x=num(2.0,.55,smooth(t/1.1))
            sc=S_('day',((.2,2.3,-7.6),(0,1.5,-13.4),40),((0,2.1,-8.2),(0,1.5,-13.4),38),LOW,(.7,0,0))
            grandhotel(sc);sc.actor(bax('angry' if t<1.1 else 'shock','point' if t<1.1 else 'hang','hip'),BG)
            sc.actor(pearl('smile' if t<1.2 else 'smirk','hang','hip',talk and t>1.2),(x,G,-13.4),bob=.05*abs(sin(t*11))*(t<1.1))
            sc.quad(sc.hand(np.array((x,G,-13.4)),'L','hang')+(-.05,.2,.05),.3,.38,('deed',24),.12)
            return done(sc,aperture=.6)
        if sid=='worry':
            sc=S_('day',((-.3,2.1,-7.7),(0,1.6,-13.4),42),((0,2.0,-8.2),(0,1.65,-13.4),39),LOW)
            grandhotel(sc);sc.actor(bax('nervous','chin','hang'),BG,tilt=sin(t*24)*.018)
            sc.actor(pearl('beam' if t>.8 else 'smile','point','hip',talk),(.55,G,-13.4))
            return done(sc,aperture=.8)
        if sid=='rent':
            sc=S_('day',((.5,2.4,-7.4),(0,1.95,-13.6),40),((.1,2.2,-8.2),(0,1.95,-13.6),38),LOW,(0,.6,0))
            grandhotel(sc);k=back((t-.25)/.4)
            sc.quad((0,num(4.6,2.85,k),-13.7),1.6,.62,('sign',[['FOR RENT',150],['ASK PEARL',80]],768,300,'#fff3d0','#c9353f','#c9353f'),.06*sin(t*6)*exp(-t))
            sc.actor(pearl('grin','up','point',talk),(.6,G,-13.4));sc.actor(bax('shock' if t>.6 else 'nervous','up','up'),BG)
            return done(sc,aperture=.6)
        if sid=='dollar':
            sc=S_('sunset',((.3,2.1,-8.2),(.4,1.8,-13.4),38),((.4,2.0,-9.0),(.55,1.82,-13.4),34),LOW,(.4,0,0))
            grandhotel(sc);p=(.55,G,-13.4);sc.actor(pearl('wink','hip','holdUp'),p)
            k=back(t/.3);sc.quad(sc.hand(np.array(p),'R','holdUp')+(.05,.3,.05),.46*k,.46*k,'coin',sin(t*8)*.2)
            return done(sc,aperture=.9)
        if sid=='grain':
            sc=S_('sunset',((.1,2.4,-6.6),(-.15,1.75,-13.4),44),((0,2.2,-7.4),(-.15,1.7,-13.4),42),LOW)
            grandhotel(sc);p=(.55,G,-13.4);sc.actor(pearl('laugh' if t>.8 else 'grin','hip','point',0),p,bob=.04*abs(sin(t*10))*(t>.8))
            h=sc.hand(np.array(p),'R','point')
            for i in range(44):
                ph=(i*.023+T0*1.4)%1;sc.mesh('grain',T(h[0]+sin(i*9)*.03+.04*ph,h[1]-ph*ph*(h[1]-G),h[2])@S(1.5))
            f=smooth((t-.55)/.5);sc.actor(bax('shock','up','up'),(-.6+.85*f,G+.06*f,-13.4),tilt=1.05*f)
            k=back((t-.2)/.3)
            if t>.2: sc.quad((-.1,3.15,-13.5),1.9*k,.6*k,('sign',[['GRAINS OF SAND:',70],['9,000,000,000,000',110]],1024,320,'#12324a','#ffd779','#ffd779'))
            rng=np.random.default_rng(8)
            for i in range(50):
                q=rng.random(3);fall=(q[1]+t*.35)%1
                sc.quad(((q[0]-.5)*3+.08*sin(t*5+i),4.0-fall*3.4,-12.8+(q[2]-.5)*1.5),.05,.08,('gold','pink','teal')[i%3],t*5+i)
            return done(sc,aperture=.4)
        raise KeyError(sid)
    def raw(self,sid,t): return self.r.render(self.scene(sid,t))
    def frame(self,t):
        i=max(k for k,s in enumerate(SHOTS) if s['start']<=t+1e-6);s=SHOTS[i];lt=t-s['start']
        img=self.raw(s['id'],lt)
        if i and lt<4/FPS and s['id'] not in ('swim','dollar','sand','grain'):
            p=SHOTS[i-1];a=smooth((lt+1/FPS)/(5/FPS))
            img=(self.raw(p['id'],t-p['start'])*(1-a)+img*a).astype('u1')
        return img
