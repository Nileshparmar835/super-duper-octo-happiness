"""A snowy mountain village, Otto's chevron wall and Reginald's mansion."""
import numpy as np
from math import sin,cos,pi,atan2,exp
from engine import *
SNOW=0xdfe8f6; STONE_=0x8b8f9c; GOLDC=0xe6b54a
APEX=np.array((0.,0,-9.));GAP=np.array((3.8,0,-6.15))
def height(x,z):
    h=min(3.6,max(0,-11-z)*.35)
    return h+(.25*sin(x*.7)*sin(z*.5) if z<-11 else 0)
def arm(s): return np.array((.8*s,0,.6))
def outward(s): return np.array((.6*s,0,-.8))

def terrain(m):
    xs=np.linspace(-34,34,90);zs=np.linspace(-64,18,110);pos=[];nor=[];col=[]
    rng=np.random.default_rng(3);J=rng.normal(0,.012,(len(zs),len(xs)))
    H=np.array([[height(x,z) for x in xs] for z in zs])+J
    base=rgb(SNOW)
    for j in range(len(zs)-1):
        for i in range(len(xs)-1):
            q=[(xs[i],H[j,i],zs[j]),(xs[i],H[j+1,i],zs[j+1]),(xs[i+1],H[j+1,i+1],zs[j+1]),(xs[i+1],H[j,i+1],zs[j])]
            for tri in ((0,1,2),(0,2,3)):
                p=[np.array(q[k]) for k in tri];n=unit(np.cross(p[1]-p[0],p[2]-p[0]))
                for v in p: pos.append(v);nor.append(n);col.append(base*(.97+.05*((v[0]*3.1+v[2]*5.7)%1)))
    a=np.zeros((len(pos),15),'f4');a[:,:3]=pos;a[:,3:6]=nor;a[:,6:9]=col;a[:,9:13]=(.75,0,0,8);m.parts.append(a)

def pine(m,x,z,s=1.0):
    y=height(x,z)
    m.cyl((x,y,z),.11*s,.5*s,0x5a3a24,WOOD,seg=8)
    for k in range(3):
        yy=y+(.35+k*.52)*s;r=(.82-k*.2)*s
        m.lathe((x,yy,z),[(0,0),(r,0),(0,.85*s)],0x1f5c4a,MATTE,seg=11,flute=.18)
        m.lathe((x,yy+.4*s,z),[(r*.54,0),(0,.47*s)],SNOW,MATTE,seg=11,flute=.12)

def chalet(m,x,z,w=2.2,wall=0x9a5a32,roof=0x8a2f33):
    m.box((x,.75,z),(w,1.5,1.7),wall,WOOD,bevel=.04)
    for i in range(6): m.box((x,.18+i*.25,z+.86),(w+.02,.03,.02),0x6b3a1e,WOOD)
    for s in (-1,1):
        rot=R('z',-s*.62)
        m.box((x+s*w*.29,1.93,z),(w*.72,.12,2.1),roof,MATTE,rot=rot)
        m.box((x+s*w*.29,2.03,z),(w*.72,.14,2.14),SNOW,MATTE,rot=rot,bevel=.06)
    for k in range(5): m.box((x,1.5+k*.14,z+.8),(w*(1-k*.2)*.95,.14,.1),wall,WOOD)
    for dx in (-w*.27,w*.27):
        m.box((x+dx,.85,z+.87),(.46,.52,.03),0xffd27a,glow(1.5))
        m.box((x+dx,.85,z+.9),(.04,.54,.02),0x4a2a18);m.box((x+dx,.85,z+.9),(.48,.04,.02),0x4a2a18)
        m.box((x+dx,.55,z+.93),(.58,.09,.14),SNOW,MATTE,bevel=.04)
    m.box((x+w*.25,2.35,z-.3),(.28,.6,.28),STONE_,STONE);m.box((x+w*.25,2.69,z-.3),(.36,.1,.36),SNOW)

def mansion(m):
    x,z=5.8,-2.4;P=0xb9789c;C=0xf4e7d4
    m.box((x,1.3,z),(3.2,2.6,2.4),P,STONE,bevel=.05)
    for y in (.08,1.3,2.62): m.box((x,y,z),(3.4,.14,2.6),C,SATIN)
    for i in range(4):
        dx=-1.2+i*.8
        for y in (.72,1.95):
            m.box((x+dx,y,z+1.22),(.42,.7,.03),0xffd98a,glow(1.6));m.ring((x+dx,y+.35,z+1.23),.22,.035,GOLDC,arc=(0,pi),seg=14)
            m.box((x+dx,y,z+1.25),(.035,.7,.02),GOLDC,GOLD)
    for dx in (-1.62,1.62):
        m.lathe((x+dx,0,z+1.15),[(.2,0),(.15,.15),(.13,2.4),(.22,2.55),(.22,2.65)],C,SATIN,seg=20,flute=.08)
    m.lathe((x,2.69,z),[(1.9,0),(1.1,.55),(.2,.85),(0,.9)],0x4a2f6a,SATIN,seg=4,rot=R('y',pi/4))
    # chimney: the only thing left showing after the avalanche
    m.box((5.2,3.6,z),(.74,1.4,.74),0xa8503c,STONE)
    m.box((5.2,4.33,z),(.9,.1,.9),C,SATIN)

def lamp(m,x,z):
    m.cyl((x,0,z),.045,2.0,0x2f3440,SATIN,seg=8);m.ball((x,2.1,z),.14,0xffd98a,glow(4));m.box((x,2.28,z),(.34,.08,.34),SNOW)

def land():
    m=Mesh();terrain(m);rng=np.random.default_rng(8)
    for x,z,h,r in ((0,-48,25,17),(-19,-44,18,14),(18,-46,21,15),(-31,-34,13,11),(31,-36,15,11),(9,-56,30,16),(-10,-57,27,15)):
        base=0
        m.lathe((x,base,z),[(r,0),(r*.55,h*.5),(0,h)],0x586a8c,MATTE,seg=13,flute=.14)
        m.lathe((x,base+h*.52,z),[(r*.55,0),(r*.28,h*.27),(0,h*.49)],SNOW,MATTE,seg=13,flute=.16)
    for _ in range(90):
        x=rng.uniform(-22,22);z=rng.uniform(-28,12)
        if -10<x<10 and -12<z<8: continue
        if abs(x)<4 and z<-11: continue
        pine(m,x,z,.8+rng.random()*.9)
    for x,z,s in ((-7.6,2.5,1.1),(7.9,3.6,1.0),(-8.5,-1,1.3),(9,-1.5,1.2)): pine(m,x,z,s)
    chalet(m,-4.6,-2.2,2.3);chalet(m,-3.9,2.3,2.0,0x7d4a2c,0x2f5f7a);chalet(m,6.6,4.4,2.1,0xa8683a,0x2f6a48);chalet(m,-6.6,.6,1.9,0x8a4a30,0x7a3a6a)
    mansion(m)
    for x,z in ((-2.4,-3.6),(5.9,2.2),(-6.0,3.6)): lamp(m,x,z)
    for i in range(26):   # trodden path
        z=8-i*.55;m.cyl((sin(i*.5)*.25,-.015,z),.38+.05*(i%3),.022,0xc6d3e8,MATTE,seg=12)
    return m.data()

def blocks(m,s,qa,qb,rows=3):
    d=arm(s);ang=atan2(-d[2],d[0]);rng=np.random.default_rng(int(qa*10)+s+5)
    for r in range(rows):
        q=qa+(.28 if r%2 else 0)
        while q<qb-.15:
            L=min(.62,qb-q);p=APEX+d*(q+L/2)
            shade=rgb(STONE_)*(.82+.34*rng.random())
            m.box((p[0],.22+r*.43,p[2]),(L-.03,.4,.56+rng.random()*.08),shade,(.9,0,0,9),rot=R('y',ang),bevel=.07)
            q+=L
    n=int((qb-qa)/.5)+1
    for i in range(n):
        p=APEX+d*(qa+(i+.5)*(qb-qa)/n)
        m.ball((p[0],rows*.43+.02,p[2]),.3,SNOW,(.75,0,0,8),seg=8,scale=(1.15,.42,1.15))
GQ=(GAP[0]/.8-.8, GAP[0]/.8+.8)
def wall():
    m=Mesh();blocks(m,-1,0,10);blocks(m,1,0,GQ[0]);blocks(m,1,GQ[1],10)
    m.box((0,.66,-9),(.9,1.32,.9),STONE_,(.9,0,0,9),rot=R('y',pi/4),bevel=.08);m.ball((0,1.36,-9),.5,SNOW,MATTE,scale=(1,.45,1))
    return m.data()
def gapwall():
    m=Mesh();blocks(m,1,GQ[0],GQ[1]);return m.data()

def sky(cloud):
    prof=[(70*cos(a),70*sin(a)) for a in np.linspace(-.25,pi/2,14)]
    return Mesh().lathe((0,0,0),prof,(cloud,0,0),(1,0,0,11),seg=40).data()

def props():
    out={};rng=np.random.default_rng(5)
    c=Mesh()
    for _ in range(34):
        p=rng.normal(0,.55,3)*(1,.5,1);r=.2+.32*rng.random()
        c.ball(tuple(p),r*.85,rgb(0xf4f8ff)*(.93+.07*rng.random()),(.9,0,.1,8),seg=9)
    for _ in range(60):
        p=rng.normal(0,.85,3)*(1,.65,1);c.ball(tuple(p),.04+.05*rng.random(),0xffffff,(1,0,.3,0),seg=3)
    out['clump']=c.data()
    f=Mesh()
    for _ in range(330):
        f.ball((rng.uniform(-7,7),rng.uniform(0,7),rng.uniform(-7,7)),.014+.012*rng.random(),0xffffff,glow(.5),seg=3)
    out['flakes']=f.data()
    out['drift']=Mesh().lathe((0,0,0),[(3.5,0),(3.15,1.6),(2.45,2.9),(1.3,3.55),(0,3.7)],SNOW,(.75,0,0,8),seg=36).data()
    out['rock']=Mesh().box((0,0,0),(.52,.36,.5),STONE_,(.9,0,0,9),bevel=.09).data()
    h=Mesh();h.beam((0,0,0),(0,.42,0),.022,0x8a5a32,WOOD);h.box((0,.44,0),(.22,.11,.12),0x596070,(.35,1,0,0));out['hammer']=h.data()
    s=Mesh();s.beam((0,0,0),(0,.9,0),.024,0x8a5a32,WOOD);s.box((0,1.04,0),(.32,.3,.04),0xc9353f,SATIN);s.beam((-.11,0,0),(.11,0,0),.024,0x8a5a32,WOOD);out['shovel']=s.data()
    out['blob']=Mesh().cyl((0,0,0),.24,.004,0x9fb2d4,MATTE,seg=20).data()
    l=Mesh();l.ball((0,0,0),.09,0xffd27a,glow(6)).ring((0,.1,0),.055,.012,GOLDC);out['lantern']=l.data()
    out['moon']=Mesh().ball((0,0,0),2.4,0xf4f0ff,glow(1.3),seg=28).data()
    out['spark']=Mesh().ball((0,0,0),.04,0xffd34d,glow(4),seg=5).data()
    out['post']=Mesh().beam((0,0,0),(0,1,0),.04,0x6b4421,WOOD).data()
    return out

def env(kind):
    base=dict(static='land',reflect=False,center=(0,0,-4),half=11.0,lights=[])
    E=dict(
     day=dict(sunDir=(-.5,.75,.55),sunCol=(1.75,1.45,1.12),sky=(.30,.44,.78),gnd=(.30,.30,.40),fog=(.60,.74,.92),fogK=.010,
              skyTop=(.08,.30,.72),skyHor=(.60,.80,.97),sunSky=(-.4,.3,-1),exposure=.46),
     gold=dict(sunDir=(-.7,.45,.55),sunCol=(2.0,1.25,.65),sky=(.40,.40,.70),gnd=(.30,.24,.30),fog=(.86,.62,.55),fogK=.010,
              skyTop=(.22,.25,.62),skyHor=(1.0,.66,.46),sunSky=(-.35,.14,-1),exposure=.54),
     night=dict(sunDir=(.35,.75,.55),sunCol=(.34,.48,.95),sky=(.09,.14,.36),gnd=(.04,.05,.11),fog=(.06,.12,.28),fogK=.011,
              skyTop=(.02,.05,.18),skyHor=(.12,.24,.48),sunSky=(.3,.3,-1),exposure=.85))
    base.update(E[kind]);base['fog']=tuple(np.array(base['fog'])**2.2);return base
