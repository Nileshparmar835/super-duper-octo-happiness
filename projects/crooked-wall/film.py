"""29 shots. One function of time -> scene."""
import json
from math import sin,cos,pi,radians,exp,atan2
from pathlib import Path
import numpy as np
from PIL import Image
from engine import *
import art,world,cast
from world import APEX,GAP,arm,outward,height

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

def facing_quad(c,w,h,eye,roll=0.0,mat=(.9,0,.12,0)):
    c=np.array(c,float);z=unit(np.array(eye,float)-c);x=unit(np.cross((0,1,0),z));y=np.cross(z,x)
    x,y=x*cos(roll)+y*sin(roll),y*cos(roll)-x*sin(roll)
    return quad_data([c-x*w/2+y*h/2,c+x*w/2+y*h/2,c+x*w/2-y*h/2,c-x*w/2-y*h/2],(1,1,1),mat)
def who(role,expr,L='hang',R_='hang',talk=0):
    d=dict(role=role,expr=expr,L=L,R=R_)
    if talk:d['talk']=1
    return d
otto=lambda e='smile',L='hang',R_='hip',talk=0:who('otto',e,L,R_,talk)
reg=lambda e='smirk',L='hip',R_='hang',talk=0:who('reg',e,L,R_,talk)
HAND={'up':(.29,1.75),'holdUp':(.29,1.33),'hold':(.11,1.09),'point':(.54,1.3),'hip':(.2,1.0),'hang':(.22,.82),'wave':(.37,1.6)}

class Scene:
    def __init__(self,film,kind,eye,tgt,fov,t):
        self.film=film;self.kind=kind;self.eye=np.array(eye,float);self.tgt=np.array(tgt,float);self.t=t
        self.d=dict(env=world.env(kind),eye=self.eye,target=self.tgt,fov=fov,time=t,quads=[],cast=[],cones=[],lights=[],
                    dyn=[('sky_n' if kind=='night' else 'sky_d',T(*self.eye*(1,0,1)))])
    def mesh(self,n,m): self.d['dyn'].append((n,m))
    def quad(self,c,w,h,tex,roll=0.0): self.d['quads'].append((facing_quad(c,w,h,self.eye,roll),self.film.tex(tex),1))
    def actor(self,spec,pos,tilt=0.0,bob=0.0,shadow=True,scale=1.0):
        pos=np.array(pos,float)+(0,bob,0)
        z=self.eye-pos;z[1]=0;z=unit(z);x=unit(np.cross((0,1,0),z));y=np.array((0,1.0,0))
        x,y=x*cos(tilt)+y*sin(tilt),y*cos(tilt)-x*sin(tilt)
        w,h=1.2*scale,2.4*scale;b=pos-y*.075*scale
        tint=(.74,.80,1.0) if self.kind=='night' else (1,.985,.965)
        self.d['cast'].append((quad_data([b-x*w/2+y*h,b+x*w/2+y*h,b+x*w/2,b-x*w/2],tint),self.film.tex(spec)))
        if shadow: self.mesh('blob',T(pos[0],pos[1]-bob+.01,pos[2])@S(1,1,.5))
    def hand(self,pos,side,pose):
        z=self.eye-pos;z[1]=0;z=unit(z);x=unit(np.cross((0,1,0),z));dx,dy=HAND[pose]
        return np.array(pos,float)+x*(dx if side=='R' else -dx)+(0,dy,0)+z*.08
    def snowfall(self,speed=.8):
        c=self.tgt*(1,0,1)
        for k in range(2):
            y=-((self.t*speed+k*3.5)%7)
            self.mesh('flakes',T(c[0]+sin(self.t*.6+k)*.25,y+k*0,c[2]))
            self.mesh('flakes',T(c[0]+sin(self.t*.6+k)*.25,y+7,c[2]))
    def clump(self,p,s=1.0,spin=0.0): self.mesh('clump',T(*p)@R('y',spin)@R('x',spin*.7)@S(s))

def slope(x,z): return np.array((x,height(x,z)+.5,z))
_ball=Mesh().ball((0,0,0),1.0,0xffffff,MATTE,seg=12).data()
_ball[:,14]=1.0
def powder(sc,spots,alpha=.17):
    parts=[]
    for p,r in spots:
        d=_ball.copy();d[:,:3]=d[:,:3]*r*np.array((1.2,.85,1.2),'f4')+np.array(p,'f4');d[:,6:9]=(.80,.88,.98);parts.append(d)
    if parts: sc.d['cones'].append((np.concatenate(parts),alpha*.85))
def avalanche(sc,p,gap=True,strength=1.0):
    """p: 0..1 coming down the mountain, 1..2 splitting along both arms and through the gap."""
    rng=np.random.default_rng(12)
    for i in range(46):
        a,b,c,d=rng.random(4);x=(a-.5)*11;lag=b*.35
        q=p-lag
        if q<=0: continue
        start=slope(x*1.3,-27+c*2);hit=APEX+np.array((x*.35,0,-1.3-c*1.2))
        if q<=1:
            z=num(start[2],hit[2],q);xx=num(start[0],hit[0],q)
            pos=slope(xx,z)+(0,abs(sin(q*23+i))*.35,0);s=(.5+1.0*q)*(.7+d*.6)
        else:
            u=clamp(q-1);side=1 if x>0 else -1
            along=abs(x)*.3+u*13
            pos=APEX+arm(side)*along+outward(side)*(.9+c*1.4)+(0,.35+.4*d*(1-u)+.9*exp(-u*6),0)
            s=(1.15-u*.4)*(.7+d*.6)
        sc.clump(pos,s*strength,q*6+i)
        if i%2==0: powder(sc,[(np.array(pos)+(c-.5,.5+d*.9,d-.8),s*strength*(1.0+d*.8))],.10)
        if i%3==0:
            for k in range(3): sc.mesh('spark_w',T(*(np.array(pos)+(sin(q*31+k*2+i)*1.3,.5+abs(sin(q*19+k+i))*1.6,cos(q*23+k)*1.0)))@S(1.4))
    if gap and p>1.05:
        for i in range(14):
            u=((p-1.05)*1.5-i*.06)
            if u<=0: continue
            u=min(u,1.0)
            a=GAP+(0,.4,-1.6);b=GAP+(0,.6,.5);c=np.array((5.4,1.6,-2.8))
            pos=mix(a,b,u*2) if u<.5 else mix(b,c,(u-.5)*2)
            sc.clump(pos+(sin(i*5)*.35,abs(sin(u*9+i))*.25,cos(i*3)*.3),.55+u*.35,u*8+i)
            if i%2==0: powder(sc,[(pos+(0,.7,0),.5+u*.7)],.12)

class Film:
    def __init__(self,r):
        self.r=r;r.mesh('land',world.land());r.mesh('wall',world.wall());r.mesh('gapwall',world.gapwall())
        r.mesh('sky_d',world.sky(1));r.mesh('sky_n',world.sky(0))
        for k,v in world.props().items(): r.mesh(k,v)
        r.mesh('spark_w',Mesh().ball((0,0,0),.045,0xffffff,(1,0,.45,0),seg=4).data())
    def tex(self,key):
        name=key if isinstance(key,str) else json.dumps(key,sort_keys=True)
        if name in self.r.textures:return name
        if isinstance(key,dict): cast.make([key]);a=np.array(Image.open(cast.path(key)).convert('RGBA'))
        elif isinstance(key,str): a=art.solid({'gold':(245,190,50),'red':(220,70,70),'teal':(60,180,190)}[key])
        else: a=art.sign(key[1],*key[2:])
        return self.r.texture(name,a)
    def scene(self,sid,t):
        s=BY[sid];dur=s['end']-s['start'];u=clamp(t/dur);T0=s['start']+t;n=SHOTS.index(s)
        side=1 if n%2 else -1
        def S_(env,a,b,whip=(0,0,0)):
            e=.65*smooth(u)+.35*u
            eye=mix(a[0],b[0],e);tgt=mix(a[1],b[1],e);fov=num(a[2],b[2],e)
            eye=tgt+R('y',side*radians(15)*(u-.5))[:3,:3]@(eye-tgt)
            eye+=np.array(whip,float)*(1-out3(t/.34));tgt+=np.array(whip,float)*.35*(1-out3(t/.34))
            eye+=np.array((sin(T0*2.1)*.025,sin(T0*2.9+1)*.018,0))
            return Scene(self,env,eye,tgt,fov,T0)
        talk=int(T0*9)%3!=0;blink=(T0%2.8)<.12
        def face(e): return 'beam' if blink and e in('smile','neutral','grin') else e
        def done(sc,**kw): sc.d.update(kw);return sc.d
        def walls(sc,gap_open=False,grow=1.0):
            sc.mesh('wall',S(1,grow,1))
            if not gap_open: sc.mesh('gapwall',S(1,grow,1))
        def pop(sc,at,pos,w,h,lines,bg='#fff6dd',fg='#a8252d',border='#a8252d',roll=0.0,cross=False,tw=768,th=300):
            k=back((t-at)/.28)
            if t>at: sc.quad(pos,w*k,h*k,('sign',lines,tw,th,bg,fg,border,cross),roll)
        def villagers(sc,expr,spots,bob=0.0,L='hang',R_='hang'):
            for i,(role,p) in enumerate(spots):
                e=expr
                if expr=='laugh' and (int(T0*7)+i)%4==0: e='smile'
                sc.actor(who(role,e,L,R_ if i%2 else L),p,bob=bob*abs(sin(T0*10+i*1.7)))
        V=[('v1',(-1.5,0,-1.2)),('v2',(.1,0,-2.2)),('v3',(1.5,0,-1.4))]
        def rubble(sc,age):
            rng=np.random.default_rng(6)
            for i in range(15):
                a,b,c=rng.random(3);x=GAP[0]+(a-.5)*1.3;z=GAP[2]+(b-.5)*.4
                vz=1.6+c*2.2;vy=2.2+b*2
                y=max(.16,.3+(i%3)*.4+vy*age-5*age*age);air=min(age,.75)
                sc.mesh('rock',T(x+(a-.5)*1.6*air,y,z+vz*air)@R('x',air*7*c)@R('z',air*6*a))

        if sid=='hook':
            p=(-1.6,0,-7.2)
            k=smooth((t-.5)/1.15)
            sc=S_('gold',((-1.5,2.1,-3.6),(-1.6,1.6,-7.2),40),((-1.5,2.1,-3.6),(-1.6,1.6,-7.2),40))
            sc=Scene(self,'gold',mix((-1.35,1.95,-4.3),(7,8.5,7.5),k),mix((-1.6,1.75,-7.2),(-.4,.6,-6),k),num(34,50,k),T0)
            walls(sc);sc.actor(otto(face('grin'),'hip','holdUp'),p,bob=.06*abs(sin(t*9)),scale=1.1)
            h=sc.hand(np.array(p),'R','holdUp');sc.mesh('hammer',T(*h)@R('z',-.6+.9*abs(sin(t*9))))
            pop(sc,.2,(-1.6,num(2.42,4.2,k),-7.0),num(.74,3.4,k),num(.30,1.35,k),[['10 YEARS',170]],'#a8252d','#fff6dd','#fff6dd');sc.snowfall()
            return done(sc,aperture=.35)
        if sid=='wall':
            sc=S_('gold',((-.9,3.4,.2),(-2.0,1.5,-7.0),40),((.2,3.1,-.4),(-2.0,1.5,-7.0),38),(-1.2,0,0))
            g=.25+.75*smooth(u/.85);walls(sc,grow=g);p=(-2.1,0,-6.1)
            sc.actor(otto('stern' if int(t*8)%2 else 'grin','hip','up' if int(t*6)%2 else 'point'),p)
            sc.mesh('hammer',T(*sc.hand(np.array(p),'R','point'))@R('z',-1.2+abs(sin(t*10))))
            for i in range(9):
                q=(T0*3+i*.37)%1;sc.mesh('spark',T(-2.4+cos(i*2)*q*.7,1.3*g+sin(q*pi)*.4,-7.0+sin(i*3)*q*.5)@S(1-q))
            pop(sc,0,(-1.9,3.05,-7),1.3,.55,[['YEAR %d'%(1+int(9*u)),150]],'#12324a','#ffd779','#ffd779',tw=640,th=260);sc.snowfall()
            return done(sc,aperture=.5)
        if sid=='nowhere':
            sc=S_('day',((3,6,0),(0,.8,-8),46),((7,17,9),(0,0,-8),48),(0,-1,0));walls(sc)
            sc.actor(otto('smile','up','up'),(0,0,-7.4),scale=1.5);sc.snowfall()
            return done(sc,aperture=.1)
        if sid=='nohouse':
            sc=S_('day',((1.2,3.0,-1.2),(0,1.5,-8),44),((-.6,2.8,-2.0),(0,1.6,-8),42),(1.2,0,0));walls(sc)
            sc.actor(otto(face('neutral'),'hang','hang'),(0,0,-6.9))
            pop(sc,.1,(-.42,3.25,-6.8),.95,.48,[['NO HOUSE',140]],roll=.08,cross=True,tw=640,th=320)
            pop(sc,.9,(.45,2.6,-6.6),.95,.48,[['NO GARDEN',130]],roll=-.08,cross=True,tw=640,th=320);sc.snowfall()
            return done(sc,aperture=.6)
        if sid=='crooked':
            sc=S_('day',((0,13,5.5),(0,0,-6.5),46),((3.5,19,3),(0,0,-6),46),(0,2,0));walls(sc)
            sc.actor(otto('smile','up','up'),(0,0,-7.5),scale=1.7)
            pop(sc,.8,(0,2.5,-12.5),5.2,1.5,[['ONE CROOKED WALL',120]],'#12324a','#ffd779','#ffd779',tw=1024,th=280);sc.snowfall()
            return done(sc,aperture=.05)
        if sid=='village':
            sc=S_('day',((.2,2.4,4.6),(0,1.35,-1.8),42),((-.4,2.9,6.4),(0,1.4,-2.2),44));walls(sc)
            villagers(sc,'laugh',V,.08,'hip','point');sc.actor(otto('neutral'),(-.6,0,-6.6))
            for i,(x,y) in enumerate(((-1.4,2.9),(1.3,2.7),(.1,3.35))): pop(sc,.3+i*.45,(x,y,-1.4),.8,.4,[['HA!',170]],'#12324a','#ffd779','#ffd779',(-.2,.18,0)[i],tw=512,th=256)
            sc.snowfall()
            return done(sc,aperture=.6)
        RG=(1.5,0,-2.4)
        if sid=='reg':
            sc=S_('day',((1.7,2.1,.4),(1.5,1.8,-2.4),32),((2.0,2.2,2.0),(1.55,1.65,-2.4),36),(1.0,0,0));walls(sc)
            sc.actor(reg('sly' if t>.5 else 'smirk','hip','holdUp'),RG,bob=.03*abs(sin(t*6)));sc.snowfall()
            return done(sc,aperture=.9)
        if sid=='mansion':
            sc=S_('gold',((2.2,1.4,3.6),(4.0,1.0,-2.4),46),((1.4,3.4,7.0),(4.0,2.1,-2.4),44),(0,-.7,0));walls(sc)
            sc.actor(reg('grin','hip','wave' if int(t*4)%2 else 'up'),(3.0,0,-.6))
            rng=np.random.default_rng(2)
            for i in range(14):
                q=rng.random(3);tw=max(0,sin(T0*7+i*2.1))
                sc.mesh('spark',T(4.3+q[0]*3,.6+q[1]*3.4,-1.0+q[2]*.3)@S(1.6*tw))
            pop(sc,.9,(3.9,4.6,-2.0),2.7,.72,[['FANCIEST IN TOWN',110]],'#3a1f5a','#ffd779','#ffd779',tw=1024,th=270);sc.snowfall()
            return done(sc,aperture=.5)
        if sid=='ruins':
            sc=S_('day',((.9,2.2,2.8),(1.15,1.55,-2.6),42),((.6,2.4,2.2),(1.0,1.6,-2.8),40),(-.8,0,0));walls(sc)
            sc.actor(reg('angry' if talk else 'stern','point','up' if int(t*3)%2 else 'hip',talk),RG,bob=.06*abs(sin(t*9)));sc.snowfall()
            return done(sc,aperture=.6)
        if sid=='tear':
            sc=S_('day',((1.5,2.1,2.4),(1.5,1.75,-2.4),34),((1.5,2.0,1.7),(1.5,1.75,-2.4),32));walls(sc)
            sc.actor(reg('shock' if t<.25 else 'angry','up','up',talk),RG,tilt=sin(t*30)*.03,scale=1+.06*back(t/.2))
            pop(sc,.35,(1.5,2.72,-2.2),1.35,.45,[['TEAR IT DOWN!',120]],'#a8252d','#fff6dd','#fff6dd',-.05,tw=900,th=300)
            sc.d['eye']=sc.d['eye']+np.array((sin(t*70),cos(t*61),0))*.02*exp(-t*3)
            return done(sc,aperture=.8)
        def plaque(sc):
            sc.mesh('post',T(-1.25,0,-6.4)@S(1,1.5,1));sc.quad((-1.25,1.85,-6.35),1.15,.68,('sign',[['AVALANCHE',110],['WINTER 1927',90]],640,380,'#c9b58a','#3a2a18','#3a2a18'),-.05)
        if sid=='points':
            sc=S_('day',((.4,1.7,.4),(-.5,1.8,-9),46),((.8,2.3,2.4),(-.6,3.2,-22),52),(0,.5,0));walls(sc);plaque(sc)
            sc.actor(otto('stern' if t<1.5 else 'nervous','up' if t>.5 else 'hang','hip'),(-.3,0,-5.6),scale=1.05);sc.snowfall()
            return done(sc,aperture=.25)
        if sid=='nobody':
            sc=S_('day',((0,2.3,2.4),(0,1.45,-3.4),42),((0,2.5,4.0),(0,1.45,-3.4),44),(.9,0,0));walls(sc)
            sc.actor(otto('bored','up','hang'),(0,0,-5.8))
            for i,(role,x) in enumerate((('v1',-.85),('v2',.9))):
                sc.actor(who(role,'laugh' if int(T0*5+i)%2 else 'smile','hip','hang'),(x,0,-1.8),bob=.05*abs(sin(T0*9+i*2)))
            pop(sc,.75,(0,3.3,-4),1.9,.5,[['nobody looks',120]],'#12324a','#fff6dd','#fff6dd',tw=900,th=240);sc.snowfall()
            return done(sc,aperture=.7)
        CREW=(GAP[0]-.5,0,-4.6)
        if sid=='crew':
            sc=S_('day',((1.0,2.6,1.4),(3.0,1.2,-5.4),44),((1.6,2.4,.4),(3.2,1.2,-5.4),40),(-1,0,0));walls(sc)
            w=smooth(u/.8)
            for i,(role,x0,x1,z) in enumerate((('crew',1.5,3.1,-4.8),('crew',.8,2.2,-4.2))):
                p=(num(x0,x1,w),0,z);sc.actor(who(role,'grin' if i else 'stern','hang','holdUp'),p,bob=.06*abs(sin(t*11+i*2))*(u<.8))
                sc.mesh('hammer',T(*sc.hand(np.array(p),'R','holdUp'))@R('z',-.5)@S(1.6))
            sc.actor(reg('smirk','hip','point'),(4.5,0,-4.4));sc.snowfall()
            return done(sc,aperture=.5)
        if sid=='knock':
            hit=.55;sc=S_('day',((.9,2.4,-1.0),(3.6,1.0,-6.0),42),((1.5,2.9,.8),(3.7,1.0,-5.9),44))
            walls(sc,gap_open=t>hit)
            p=(2.6,0,-4.9);sw=-.9 if t<hit-.18 else (.9 if t<hit+.1 else -.2)
            sc.actor(who('crew','grin' if t>hit else 'stern','hang','up' if t<hit-.18 else 'point'),p)
            sc.mesh('hammer',T(*sc.hand(np.array(p),'R','up' if t<hit-.18 else 'point'))@R('z',-sw)@S(2.2))
            if t>hit:
                rubble(sc,t-hit)
                for i in range(20):
                    a=i*2.4;q=min(1,(t-hit)*1.6);sc.mesh('spark',T(GAP[0]+cos(a)*q*1.4,.8+sin(a*1.7)*q,-5.6+sin(a)*q*.6)@S(2.2*(1-q)))
                sc.d['eye']=sc.d['eye']+np.array((sin(t*80),cos(t*67),0))*.07*exp(-(t-hit)*6)
            pop(sc,1.4,(3.7,2.6,-6),1.5,.55,[['ONE LITTLE GAP',110]],'#12324a','#ffd779','#ffd779',tw=900,th=300);sc.snowfall()
            return done(sc,aperture=.5)
        if sid=='gap':
            sc=S_('gold',((1.5,2.8,.2),(3.75,1.4,-5.6),42),((2.2,2.45,-.7),(3.85,1.45,-5.7),39),(.7,0,0))
            walls(sc,gap_open=True);rubble(sc,2.0)
            sc.actor(reg('grin' if t>.8 else 'smile','hip','wave' if int(t*3)%2 else 'up'),(3.55,0,-4.3),bob=.03*abs(sin(t*6)));sc.snowfall()
            return done(sc,aperture=.5)
        if sid=='night':
            sc=S_('night',((3,3.4,9),(-.5,2.4,-5),48),((-1.5,3.0,7),(-.5,2.6,-6),46),(0,.8,0));walls(sc,gap_open=True)
            sc.mesh('moon',T(-7,16,-40));sc.snowfall(1.0)
            pop(sc,.6,(0,4.6,-3),2.8,.75,[['ONE FREEZING NIGHT',110]],'#12324a','#dff0ff','#dff0ff',tw=1024,th=270)
            return done(sc,aperture=.2)
        if sid=='rumble':
            sc=S_('night',((1.5,2.2,-.6),(0,1.9,-14),50),((.5,2.6,1.0),(0,3.0,-20),48),(0,-.6,0));walls(sc,gap_open=True)
            k=smooth((t-.4)/1.4)
            rng=np.random.default_rng(4)
            for i in range(30):
                a,b,c=rng.random(3);z=-25+b*4+k*3*c
                sc.clump(slope((a-.5)*13,z),k*(.4+c*1.3),i+t*2)
                if i%2==0 and k>0: powder(sc,[(slope((a-.5)*13,z)+(0,.8+k*c,0),k*(1.0+c*2))],.15)
            p=(-.35,0,-5.4);sc.actor(otto('shock' if t>.9 else 'nervous','hang','holdUp'),p)
            h=sc.hand(np.array(p),'R','holdUp');sc.mesh('lantern',T(*h));sc.d['lights'].append((tuple(h+(0,0,.4)),(3.0,2.0,.8),(0,-1,0),-2))
            sc.snowfall(1.4)
            sc.d['eye']=sc.d['eye']+np.array((sin(T0*53),cos(T0*47),0))*.06*k
            return done(sc,aperture=.15)
        if sid=='wave':
            sc=S_('night',((2.5,2.6,-5),(0,2.6,-17),52),((3.5,3.4,-2.5),(0,2.0,-14),50));walls(sc,gap_open=True)
            avalanche(sc,num(.35,.8,u),gap=False,strength=1.25);sc.snowfall(1.6)
            sc.d['eye']=sc.d['eye']+np.array((sin(T0*61),cos(T0*49),0))*.07
            return done(sc,aperture=.1)
        if sid=='racing':
            sc=S_('night',((.4,2.2,4.4),(0,1.8,-5),46),((.2,2.4,6.4),(0,2.2,-7),50),(0,0,-1.2));walls(sc,gap_open=True)
            avalanche(sc,num(.72,1.02,u),gap=False,strength=1.15)
            for i,(role,x) in enumerate((('v1',-1.3),('v2',0),('v3',1.35))):
                sc.actor(who(role,'shock','up','up'),(x,0,-1.4-.3*(i==1)),bob=.09*abs(sin(T0*13+i*2)))
            sc.d['lights'].append(((0,2.8,1.0),(3.0,2.3,1.4),(0,-1,0),-2));sc.snowfall(1.8)
            sc.d['eye']=sc.d['eye']+np.array((sin(T0*57),cos(T0*51),0))*.05
            return done(sc,aperture=.35)
        if sid=='thatwall':
            sc=S_('night',((1.3,3.4,-.6),(-.4,1.4,-8),42),((.5,2.7,-2.2),(-.4,1.55,-8),39),(1,0,0));walls(sc,gap_open=True)
            avalanche(sc,num(.9,1.03,u),gap=False)
            sc.actor(otto('wink' if t>.7 else 'smirk','hip','hip'),(-.4,0,-6.9),scale=1.1)
            sc.d['lights'].append(((0,3,-5.5),(3.2,2.4,1.4),(0,-1,0),-2));sc.snowfall(1.4)
            return done(sc,aperture=.4)
        if sid=='split':
            sc=S_('night',((1,13,3),(0,0,-8),46),((3,18,6),(0,0,-6),48),(0,1.5,0));walls(sc,gap_open=True)
            avalanche(sc,num(.98,1.75,smooth(u*1.05)),gap=False,strength=1.2)
            pop(sc,.9,(0,3.2,-14),5.2,1.6,[['SPLIT IN TWO!',150]],'#12324a','#ffd779','#ffd779',tw=1024,th=300)
            return done(sc,aperture=.05)
        CHEER=[('v1',(-2.1,0,.2)),('v2',(-.5,0,-.8)),('v3',(1.3,0,.3))]
        if sid=='safe':
            sc=S_('gold',((-1.5,3.4,6.6),(-1.0,1.2,-2),46),((1.2,3.0,6.0),(.4,1.3,-2),44),(-1.2,0,0));walls(sc,gap_open=True)
            villagers(sc,'grin',CHEER,.03,'hip','wave')
            for i,(x,y,z) in enumerate(((-3.4,3.2,-1.2),(-2.2,3.1,2.4),(2.4,3.2,2.8))):
                pop(sc,.25+i*.35,(x*.75,y,z),.8,.36,[['SAFE',160]],'#2f8a55','#fff6dd','#fff6dd',tw=512,th=232)
            sc.snowfall(.5)
            return done(sc,aperture=.35)
        if sid=='single':
            sc=S_('gold',((.4,2.0,3.6),(0,1.6,-1.6),40),((.9,2.7,6.0),(0,1.5,-1.8),44));walls(sc,gap_open=True)
            villagers(sc,'laugh',V,.2,'up','up');sc.actor(otto(face('smile'),'hip','up'),(.9,0,-3.4))
            for i in range(44):
                a=(i*.618)%1;f=((i*.37)%1+t*.4)%1
                sc.quad(((a-.5)*4,3.8-f*3.4,-.8+sin(i)*.6),.05,.08,('gold','red','teal')[i%3],t*6+i)
            return done(sc,aperture=.5)
        if sid=='except':
            sc=S_('night',((-1.0,3.0,3.4),(1.6,1.4,-4),46),((1.4,3.2,3.6),(4.2,1.6,-4),44));walls(sc,gap_open=True)
            avalanche(sc,num(1.02,1.35,u),gap=True)
            sc.actor(reg('shock' if t>1.0 else 'smile','up' if t>1.0 else 'hip','up' if t>1.0 else 'hang'),(3.6,0,-1.0),bob=.1*abs(sin(t*12))*(t>1.0))
            sc.d['lights'].append(((3.5,3,.5),(3.2,2.4,1.4),(0,-1,0),-2));sc.snowfall(1.2)
            return done(sc,aperture=.35)
        def drift(sc,k): sc.mesh('drift',T(5.8,0,-2.4)@S(.35+.65*k,k,.35+.65*k))
        if sid=='because':
            sc=S_('night',((.6,3.6,-1.2),(3.9,1.2,-5.6),44),((-.6,5.0,2.2),(4.4,1.4,-4.4),48));walls(sc,gap_open=True)
            avalanche(sc,num(1.3,1.9,u),gap=True);drift(sc,smooth((t-.45)/1.4))
            pop(sc,.35,(4.4,3.6,-6),2.1,.64,[['THE ONLY GAP',120]],'#a8252d','#fff6dd','#fff6dd',tw=900,th=280);sc.snowfall(1.2)
            sc.d['lights'].append(((2,4,-3),(3.0,2.4,1.6),(0,-1,0),-2))
            return done(sc,aperture=.25)
        CH=(5.2,3.02,-2.4)   # Reginald standing in the chimney
        def peek(sc,k,expr,L='hang',R_='hang',talk_=0):
            sc.actor(reg(expr,L,R_,talk_),(CH[0],num(2.2,CH[1],k),CH[2]),shadow=False)
        OT=(3.15,3.05,-1.55)
        if sid=='morning':
            sc=S_('gold',((-1.0,3.0,6.0),(3.4,2.0,-3),46),((.8,4.4,4.2),(4.8,3.2,-2.4),40),(-1.5,0,0));walls(sc,gap_open=True)
            drift(sc,1);peek(sc,smooth((t-.4)/.5),'bored')
            pop(sc,.05,(3.6,6.2,-2.4),2.6,.7,[['NEXT MORNING',130]],'#fff6dd','#3a2a6a','#3a2a6a',tw=900,th=260);sc.snowfall(.3)
            return done(sc,aperture=.25)
        if sid=='taps':
            sc=S_('gold',((2.4,4.6,4.0),(4.15,3.85,-2.0),40),((3.0,4.7,3.2),(4.2,3.9,-2.0),39),(-.6,0,0));walls(sc,gap_open=True)
            drift(sc,1);tap=int(t*5)%2
            sc.actor(otto('smile','hip','point' if tap else 'hold'),(3.5,3.12,-1.5),shadow=False)
            peek(sc,smooth((t-.75)/.35),'nervous')
            for i,at in enumerate((.15,.55)):
                if at<t<at+.5: pop(sc,at,(4.5+i*.3,5.3+i*.15,-2.0),.62,.34,[['TAP!',170]],'#12324a','#ffd779','#ffd779',(-.15,.15)[i],tw=480,th=260)
            sc.snowfall(.3)
            return done(sc,aperture=.5)
        def shovel(sc,k):
            a=np.array((3.9,3.9,-1.45));b=np.array((4.75,3.95,-1.85))
            p=mix(a,b,k)+(0,sin(k*pi)*.3,0);sc.mesh('shovel',T(*p)@R('z',-.5+1.0*k))
        if sid=='shovel':
            sc=S_('gold',((3.2,4.6,3.6),(4.15,3.9,-1.9),40),((2.8,4.7,4.4),(4.1,3.9,-1.9),42));walls(sc,gap_open=True)
            drift(sc,1);k=smooth((t-.5)/.7)
            sc.actor(otto('grin','hip','point'),(3.45,3.12,-1.5),shadow=False)
            peek(sc,1,'shock' if t<1.0 else 'bored','hip','hold' if t>1.0 else 'hang');shovel(sc,k);sc.snowfall(.3)
            return done(sc,aperture=.5)
        if sid=='enjoy':
            sc=S_('gold',((3.2,4.7,3.8),(4.15,3.85,-1.9),42),((.2,6.6,10),(2.9,2.3,-3.2),48));walls(sc,gap_open=True)
            drift(sc,1)
            sc.actor(otto('wink' if t>.8 else 'grin','hip','up',talk and t<1.2),(3.35,3.1,-1.4),shadow=False)
            peek(sc,1,'stern','hang','holdUp');sc.mesh('shovel',T(4.85,3.9,-1.85)@R('z',.4))
            villagers(sc,'laugh',[('v1',(1.4,0,-1.0)),('v2',(2.5,0,.2)),('v3',(.3,0,.1))],.16,'point','up')
            sc.snowfall(.4)
            return done(sc,aperture=.25)
        raise KeyError(sid)
    def raw(self,sid,t): return self.r.render(self.scene(sid,t))
    def frame(self,t):
        i=max(k for k,s in enumerate(SHOTS) if s['start']<=t+1e-6);s=SHOTS[i];lt=t-s['start']
        img=self.raw(s['id'],lt)
        if i and lt<4/FPS and s['id'] not in ('tear','knock','single','enjoy'):
            p=SHOTS[i-1];a=smooth((lt+1/FPS)/(5/FPS))
            img=(self.raw(p['id'],t-p['start'])*(1-a)+img*a).astype('u1')
        return img
