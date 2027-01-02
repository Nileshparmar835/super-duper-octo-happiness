"""A seaside world: Pearl's tidal island, the sandbar, Baxter's stilted hotel."""
import numpy as np
from math import sin,cos,pi,exp
from engine import *

GOLDC=0xe6b54a
def height(x,z):
    isl=-.9+2.0*exp(-(x*x+z*z)/7.84)
    bx=x-.6*sin(z*.4)
    bar=.07-bx*bx/3.6 if -15<z<0 else -9
    flat=.05 if -21<z<=-12.5 and abs(x)<6 else -9
    head=min(1.6,(-21-z)*.45)+.05 if z<=-21 else -9
    return max(-.95,isl,bar,flat,head)

def terrain():
    m=Mesh();rng=np.random.default_rng(4)
    xs=np.r_[np.linspace(-30,-8,12),np.linspace(-7.8,7.8,70),np.linspace(8,30,12)]
    zs=np.r_[np.linspace(-45,-24,14),np.linspace(-23.6,6,130),np.linspace(6.5,20,8)]
    H=np.array([[height(x,z) for x in xs] for z in zs])
    H+=rng.normal(0,.006,H.shape)
    pos=[];nor=[];col=[]
    dry=rgb(0xf0d28c);wet=rgb(0xc79a5e);grass=rgb(0x55a84a);deep=rgb(0x6b6a52)
    def c(x,y,z):
        if (y>.93 and abs(z)<3) or (z<-22 and y>.35): return grass*(.9+.2*((x*7.3+z*3.1)%1))
        k=min(1,max(0,(y-.05)/.6));base=wet*(1-k)+dry*k
        if y<-.3: base=deep
        return base*(.95+.1*((x*13.7+z*9.1)%1))
    for j in range(len(zs)-1):
        for i in range(len(xs)-1):
            q=[(xs[i],H[j,i],zs[j]),(xs[i],H[j+1,i],zs[j+1]),(xs[i+1],H[j+1,i+1],zs[j+1]),(xs[i+1],H[j,i+1],zs[j])]
            for tri in ((0,1,2),(0,2,3)):
                p=[np.array(q[k]) for k in tri];n=unit(np.cross(p[1]-p[0],p[2]-p[0]))
                for v in p: pos.append(v);nor.append(n);col.append(c(*v))
    a=np.zeros((len(pos),15),'f4');a[:,:3]=pos;a[:,3:6]=nor;a[:,6:9]=col;a[:,9:13]=(.95,0,0,8)
    m.parts.append(a);return m

def palm(m,x,y,z,h=2.2,lean=.5):
    p=np.array((x,y-.1,z),float)
    for i in range(8):
        q=p+(lean*(i/8)**1.6*.25+.01,h/8,0)
        m.beam(tuple(p),tuple(q),.085-.005*i,0x9b6a3a,WOOD);m.ball(tuple(q),.088-.005*i,0x7d5129,WOOD,seg=8,scale=(1,.35,1));p=q
    for k in range(9):
        a=k*2*pi/9+.3;prev=p.copy()
        for s in range(1,9):
            u=s/8;q=p+np.array((cos(a)*u*1.05,.45*sin(u*pi*.8)-.3*u*u,sin(a)*u*1.05))
            m.beam(tuple(prev),tuple(q),.012,0x2f7a34,SATIN,seg=4)
            side=unit(np.cross(q-prev,(0,1,0)))*.2*(1-u*.7)
            for sg in (-1,1): m.beam(tuple(q),tuple(q+side*sg+(q-prev)*.8-(0,.05,0)),.022*(1-u*.6),0x3f9a44 if k%2 else 0x54b04a,SATIN,seg=4)
            prev=q
    for k in range(3): m.ball((p[0]+.1*cos(k*2),p[1]-.1,p[2]+.1*sin(k*2)),.09,0x6b4421,SATIN)

def sea():
    m=terrain();rng=np.random.default_rng(12)
    palm(m,-1.15,height(-1.15,-.55),-.55,2.3,-.7)
    for _ in range(70):   # grass tufts, shells, pebbles
        a,r=rng.random()*6.28,rng.random()*1.5;x,z=r*cos(a),r*sin(a)*.8;y=height(x,z)
        if abs(x)<.5 and z>-.3: continue
        for k in range(4): m.beam((x,y-.02,z),(x+rng.normal(0,.06),y+.13,z+rng.normal(0,.06)),.008,0x3f8a3a,SATIN,seg=4)
    for _ in range(60):
        x=rng.uniform(-3,3);z=rng.uniform(-14,2);y=height(x,z)
        if y<-.5: continue
        col=[0xf7efe2,0xf2a38a,0xd96f55,0x9aa0a8][int(rng.integers(4))]
        m.ball((x,y+.01,z),.03+.03*rng.random(),col,GLOSS,seg=8,scale=(1,.45,1))
    for x,z,s in ((-3.6,-3,.6),(3.9,-5.5,.8),(-4.5,-10,1.0),(5.5,1,.45),(-6,3,.7),(7,-16,1.3),(-7.5,-17,1.5)):
        for k in range(4):
            m.ball((x+rng.normal(0,s*.4),-.1+rng.random()*s*.3,z+rng.normal(0,s*.4)),s*(.35+.3*rng.random()),0x6d7480,MATTE,seg=10,scale=(1.2,.75,1))
    # lighthouse
    lx,lz=-11,-27
    m.lathe((lx,0,lz),[(2.0,0),(1.6,1.0),(0,1.2)],0x6d7480,MATTE)
    for i in range(6): m.cyl((lx,1.0+i*.85,lz),.75-i*.06,.85,0xd8392f if i%2 else 0xf6f1e6,SATIN,r2=.75-(i+1)*.06)
    m.cyl((lx,6.1,lz),.55,.6,0xffe9a8,glow(3));m.lathe((lx,6.7,lz),[(.7,0),(0,.6)],0x24404f,SATIN)
    for x in (-18,-14,12,17,21):
        for k in range(3): palm(m,x+k*.9,height(x,-30)+0,-30-k*1.3,2.4+k*.4,.4 if k%2 else -.4)
    for bx,bz in ((-16,-12),(14,-20),(18,-6)):   # distant sails
        m.box((bx,.5,bz),(1.6,.3,.6),0xb04a2c,WOOD);m.beam((bx,.6,bz),(bx,2.8,bz),.04,0x6b4421,WOOD)
        for i in range(8): m.box((bx+.35-i*.03,.95+i*.22,bz),(.9-i*.11,.2,.03),0xfdf8ec,SATIN)
    # pier across the bar
    for i in range(-22,23):
        x=i*.3;m.box((x,1.15,-6.8),(.27,.08,1.3),0xa8713f,WOOD)
    for x in np.linspace(-6.6,6.6,9):
        if abs(x)<1.0: continue
        for dz in (-.55,.55):
            m.cyl((x,-1,-6.8+dz),.09,2.13,0x6b4421,WOOD,seg=10);m.cyl((x,1.19,-6.8+dz),.04,.5,0x6b4421,WOOD,seg=8)
    for dz in (-.55,.55): m.beam((-6.6,1.66,-6.8+dz),(6.6,1.66,-6.8+dz),.035,0xf1e4c6,SATIN)
    return m.data()

def hotel():
    """Origin at the middle of the ground floor; it stands on stilts."""
    m=Mesh();P=0xf28c93;C=0xfdf1dc;T_=0x2bb3a8
    for x in np.linspace(-4.2,4.2,7):
        for z in (-1.6,1.4):
            if abs(x)<1.3 and z>0: continue
            m.cyl((x,-1.2,z),.13,2.2,0x8a5a32,WOOD,seg=12)
    m.box((0,1.05,0),(9.4,.18,4.2),0xa8713f,WOOD)
    for fl,(w,d) in enumerate(((8.6,3.2),(7.6,2.8),(5.4,2.4))):
        y=1.15+fl*1.35
        m.box((0,y+.65,-.2),(w,1.3,d),P if fl!=1 else C,MATTE,bevel=.05)
        m.box((0,y+1.32,-.2),(w+.35,.12,d+.35),C,SATIN)
        n=int(w/1.1)
        for i in range(n):
            x=-w/2+(i+.5)*w/n
            if fl==0 and abs(x)<1.1: continue
            z=-.2+d/2
            m.box((x,y+.62,z+.02),(.55,.7,.04),0x8fc9ee,glow(.2))
            m.box((x,y+.62,z+.05),(.04,.72,.02),C);m.box((x,y+.62,z+.05),(.58,.04,.02),C)
            m.ring((x,y+.97,z+.04),.29,.035,0xfdf1dc,SATIN,arc=(0,pi),seg=14)
    m.box((0,1.85,1.42),(1.7,1.4,.06),0x5a2f3f,WOOD)
    for x in (-.4,.4): m.box((x,1.8,1.47),(.66,1.2,.03),0xf2b45a,glow(.25))
    for i in range(12):   # striped awning
        m.box((-1.2+i*.218,2.68,1.75),(.218,.07,.75),0xd8392f if i%2 else C,SATIN,rot=R('x',.35))
    m.lathe((0,5.2,-.2),[(2.0,0),(1.3,.55),(.25,1.0),(0,1.05)],T_,SATIN,seg=28)
    m.beam((0,6.2,-.2),(0,7.2,-.2),.03,GOLDC,GOLD);m.box((.35,7.0,-.2),(.66,.34,.02),0xd8392f,SATIN)
    for x in (-4.4,4.4):
        m.beam((x,1.15,1.7),(x,2.6,1.7),.04,GOLDC,GOLD);m.ball((x,2.68,1.7),.13,0xffd98a,glow(3.5))
    return m.data()

def crane():
    m=Mesh();Y=0xf5b92e
    for dx in (-.25,.25):
        for dz in (-.25,.25): m.beam((dx,0,dz),(dx,7.4,dz),.05,Y,SATIN,seg=6)
    for i in range(12):
        y=i*.6
        for a,b in (((-.25,-.25),(.25,.25)),):
            m.beam((-.25,y,.25),(.25,y+.6,.25),.025,Y,SATIN,seg=4);m.beam((.25,y,.25),(-.25,y+.6,.25),.025,Y,SATIN,seg=4)
    m.box((0,7.6,0),(.7,.5,.7),Y,SATIN);m.beam((-1.5,7.8,0),(4.5,7.8,0),.09,Y,SATIN);m.beam((0,8.8,0),(4.5,7.85,0),.03,Y,SATIN,seg=4)
    m.beam((0,7.8,0),(0,8.8,0),.06,Y,SATIN);m.box((-1.4,7.55,0),(.6,.5,.5),0x6d7480)
    return m.data()

def sky(cloud):
    prof=[(70*cos(a),70*sin(a)) for a in np.linspace(-.25,pi/2,14)]
    m=Mesh().lathe((0,0,0),prof,(cloud,0,0),(1,0,0,11),seg=40);return m.data()

def props():
    out={}
    water=Mesh()
    xs=np.linspace(-65,65,14)
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(xs,xs[1:]):
            water.add([(a,0,c),(a,0,d),(b,0,d),(a,0,c),(b,0,d),(b,0,c)],[(0,1,0)]*6,0xffffff,(0,0,0,10))
    out['water']=water.data()
    u=Mesh();u.beam((0,0,0),(0,1.0,0),.018,0x5a3420,WOOD)
    for k in range(10):
        a0,a1=2*pi*k/10,2*pi*(k+1)/10;col=rgb(0xd8392f if k%2 else 0xfdf6e8)
        rings=[(0,1.18),(.3,1.12),(.55,.99),(.72,.82)]
        for (r0,y0),(r1,y1) in zip(rings,rings[1:]):
            q=[(r0*cos(a0),y0,r0*sin(a0)),(r1*cos(a0),y1,r1*sin(a0)),(r1*cos(a1),y1,r1*sin(a1)),(r0*cos(a1),y0,r0*sin(a1))]
            for tri in ((0,1,2),(0,2,3)):
                p=[np.array(q[i]) for i in tri];n=np.cross(p[1]-p[0],p[2]-p[0]);n=unit(n if np.linalg.norm(n)>1e-6 else (0,1,0))
                if n[1]<0:n=-n
                u.add(p,[n]*3,col,SATIN)
    u.ball((0,1.21,0),.035,GOLDC,GOLD);out['umbrella']=u.data()
    b=Mesh()   # rowboat, waterline at y=0
    hull=[(.02,-.14),(.55,-.08),(.86,.1),(1.0,.34)]
    for prof,col,mt in ((hull,0x9a4f24,WOOD),([(.02,-.08),(.5,-.02),(.8,.14),(.93,.33)],0x6b3a1c,WOOD)):
        h=Mesh().lathe((0,0,0),prof,col,mt,seg=36).data()
        b._xf(S(1.05,1,.52),h[:,:3],h[:,3:6],col,mt)
    r=Mesh().ring((0,0,0),.99,.035,0xfdf1dc,SATIN,rot=R('x',pi/2),seg=48).data()
    b._xf(T(0,.34,0)@S(1.05,1,.52),r[:,:3],r[:,3:6],0xfdf1dc,SATIN)
    out['boat']=b.data()
    c=Mesh();c.ball((0,.07,0),.11,0xe4572e,GLOSS,scale=(1.2,.6,.9))
    for s in (-1,1):
        for k in range(3): c.beam((s*.1,.06,(k-1)*.06),(s*.21,0,(k-1)*.09),.012,0xc23f1e,SATIN,seg=4)
        c.ball((s*.17,.13,.08),.04,0xe4572e,GLOSS);c.beam((s*.04,.11,.06),(s*.05,.18,.08),.01,0xc23f1e,SATIN,seg=4)
        c.ball((s*.05,.19,.08),.02,0x111111,GLOSS)
    out['crab']=c.data()
    g=Mesh();g.ball((0,0,0),.09,0xfdfdfa,MATTE,scale=(1,.8,1.7));g.ball((0,.04,.17),.05,0xfdfdfa);g.ball((0,.03,.23),.02,0xf5a623,SATIN,scale=(1,1,2))
    out['gullbody']=g.data()
    out['wing']=Mesh().box((.2,0,0),(.4,.015,.14),0xe8ecef).box((.44,0,-.02),(.12,.014,.08),0x39424e).data()
    post=Mesh();post.beam((0,0,0),(0,.75,0),.035,0x8a5a32,WOOD);out['post']=post.data()
    out['board']=Mesh().box((0,0,0),(1,1,.05),0x8a5a32,WOOD).data()
    out['pole']=Mesh().beam((0,0,0),(0,1,0),.014,0x261b22,MATTE).data()
    out['blob']=Mesh().cyl((0,0,0),.24,.004,0x7a5c36,MATTE,seg=20).data()
    out['drop']=Mesh().ball((0,0,0),.035,0xdff6ff,(.08,0,.35,0),seg=6).data()
    out['grain']=Mesh().ball((0,0,0),.016,0xf0c869,(.4,0,.25,0),seg=5).data()
    out['lantern']=Mesh().ball((0,0,0),.08,0xffd27a,glow(6)).ring((0,.09,0),.05,.01,GOLDC).data()
    out['moon']=Mesh().ball((0,0,0),2.6,0xfff3c4,glow(1.6),seg=28).ball((-.7,.5,2.45),.45,0xe8d79c,glow(1.2),scale=(1,1,.2)).ball((.8,-.6,2.4),.3,0xe8d79c,glow(1.2),scale=(1,1,.2)).data()
    f=Mesh();f.ball((0,0,0),.1,0xff9f43,GLOSS,scale=(1.8,.9,.5));f.box((-.22,0,0),(.1,.16,.02),0xff7a2f,SATIN,rot=R('z',.3));f.ball((.12,.03,.05),.018,0x111111,GLOSS);out['fish']=f.data()
    return out

def env(kind):
    base=dict(static='sea',reflect=False,center=(0,0,-2),half=9.0,lights=[])
    E=dict(
     day=dict(sunDir=(-.45,.9,.6),sunCol=(1.7,1.55,1.3),sky=(.55,.66,.82),gnd=(.42,.33,.22),fog=(.52,.72,.86),fogK=.012,
              skyTop=(.02,.30,.80),skyHor=(.48,.78,.97),sunSky=(-.35,.32,-1),exposure=.6),
     dawn=dict(sunDir=(-.5,.55,.55),sunCol=(1.9,1.2,.8),sky=(.55,.45,.62),gnd=(.36,.24,.2),fog=(.80,.52,.47),fogK=.013,
              skyTop=(.28,.30,.68),skyHor=(1.0,.70,.52),sunSky=(-.2,.10,-1),exposure=.68),
     night=dict(sunDir=(.3,.8,.5),sunCol=(.34,.46,.8),sky=(.16,.22,.42),gnd=(.07,.08,.12),fog=(.02,.05,.14),fogK=.012,
              skyTop=(.02,.05,.18),skyHor=(.13,.25,.48),sunSky=(.3,.3,-1),exposure=1.0),
     sunset=dict(sunDir=(-.55,.5,.6),sunCol=(2.0,1.15,.6),sky=(.52,.40,.60),gnd=(.40,.24,.18),fog=(.82,.45,.34),fogK=.012,
              skyTop=(.30,.22,.55),skyHor=(1.0,.55,.30),sunSky=(.12,.07,-1),exposure=.64))
    base.update(E[kind]);base['fog']=tuple(np.array(base['fog'])**2.2);return base
