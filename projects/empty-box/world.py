"""The auction world: a gilded hall and a collector's examination room."""
import numpy as np
from math import sin,cos,pi
from engine import *
import art

GOLDC=0xe6b54a; CREAM=0xf4e6c8; TEAL=0x2f6f78; MAHOG=0x7a2f1d; DARKWOOD=0x5a2a18; RED=0xb3212e

def column(m,x,z,h,y=0):
    m.box((x,y+.12,z),(.62,.24,.62),0xd9cbb0,STONE)
    m.lathe((x,y+.24,z),[(.28,0),(.3,.06),(.22,.13)],GOLDC,GOLD)
    m.lathe((x,y+.37,z),[(.21,0),(.215,h*.3),(.185,h-.72)],CREAM,MARBLE_C,seg=32,flute=.09)
    top=y+h-.35
    m.lathe((x,top,z),[(.19,0),(.23,.05),(.2,.1),(.3,.24),(.34,.28)],GOLDC,GOLD)
    for k in range(8):
        a=k*pi/4; m.ball((x+.25*cos(a),top+.16,z+.25*sin(a)),.055,GOLDC,GOLD)
    m.box((x,y+h-.03,z),(.72,.1,.72),GOLDC,GOLD)
MARBLE_C=STONE

def chair(m,x,z,face=1):
    """face=+1: backrest on +z side (sitter looks toward -z, the stage)."""
    for dx in (-.24,.24):
        for dz in (-.22,.22):
            m.lathe((x+dx,0,z+dz),[(.022,0),(.035,.2),(.026,.44)],GOLDC,GOLD,seg=8)
    m.box((x,.47,z),(.58,.09,.55),RED,VELVET,bevel=.035)
    m.box((x,.43,z),(.62,.04,.59),GOLDC,GOLD)
    bz=z+face*.27
    for dx in (-.27,.27): m.beam((x+dx,.45,bz),(x+dx,1.05,bz+face*.07),.024,GOLDC,GOLD)
    m.box((x,.9,bz+face*.055),(.5,.34,.07),RED,VELVET,bevel=.03)
    m.ring((x,1.07,bz+face*.07),.27,.022,GOLDC,arc=(0,pi),seg=16)

def chandelier(m,x,y,z):
    m.beam((x,y+.35,z),(x,8.0,z),.018,GOLDC,GOLD)
    m.lathe((x,y-.15,z),[(0,0),(.1,.1),(.05,.3),(.14,.42),(.03,.55)],GOLDC,GOLD)
    for tier,(r,h,n) in enumerate(((.62,0,12),(.36,.3,8))):
        m.ring((x,y+h,z),r,.022,GOLDC,rot=R('x',pi/2))
        for k in range(n):
            a=k*2*pi/n; px,pz=x+r*cos(a),z+r*sin(a)
            m.beam((x,y+h+.06,z),(px,y+h,pz),.012,GOLDC,GOLD,seg=5)
            m.cyl((px,y+h,pz),.022,.12,CREAM,SATIN,seg=6)
            m.ball((px,y+h+.16,pz),.04,0xffd489,glow(5),seg=6,scale=(.8,1.4,.8))
            for d in (0,1,2): m.ball((px,y+h-.07-d*.07,pz),.022-.004*d,0xdff2ff,(.08,1,.55,0),seg=4)

def stanchion(m,x,z):
    m.lathe((x,0,z),[(.16,0),(.17,.03),(.04,.08),(.032,.8),(.055,.86),(.025,.9),(.06,.96),(0,1.0)],GOLDC,GOLD)
def rope(m,a,b):
    pts=[(a[0]+(b[0]-a[0])*t,.86-.2*sin(pi*t),a[1]+(b[1]-a[1])*t) for t in np.linspace(0,1,13)]
    for p,q in zip(pts,pts[1:]): m.beam(p,q,.03,RED,VELVET)

def plant(m,x,z):
    m.lathe((x,0,z),[(0,0),(.2,0),(.3,.45),(.33,.5),(.27,.52)],GOLDC,GOLD)
    rng=np.random.default_rng(int(abs(x*10+z))+3)
    for _ in range(80):
        a,h,r=rng.random()*6.28,rng.random(),rng.random()
        rr=.1+.45*r*(1-h*.5)
        m.ball((x+rr*cos(a),.65+h*1.1,z+rr*sin(a)),.09,[0x2c6b3a,0x3f8a46,0x57a24d][int(rng.integers(3))],SATIN,seg=6,scale=(1.3,.35,.8))

def hall():
    m=Mesh(); quads=[]
    m.add(*_plane((-8,0,-9),(8,0,11)),0xffffff,MARBLE)
    # walls: teal damask above mahogany wainscot, gilt rails
    for zz,face in ((-9,1),(11,-1)):
        m.box((0,4.6,zz-face*.15),(16.4,7.0,.3),TEAL,WALL)
        m.box((0,.62,zz+face*.02),(16,1.24,.1),MAHOG,WOOD)
        for y,hh in ((1.28,.08),(5.9,.14),(6.3,.06),(.07,.14)): m.box((0,y,zz+face*.1),(16,hh,.08),GOLDC,GOLD)
        for i in range(-7,8):
            x=i*1.05
            for dx in (-.42,.42): m.box((x+dx,.65,zz+face*.09),(.035,.82,.03),GOLDC,GOLD)
            for y in (.24,1.06): m.box((x,y,zz+face*.09),(.87,.035,.03),GOLDC,GOLD)
    for xx,face in ((-8,1),(8,-1)):
        m.box((xx-face*.15,4,1),(.3,8,20.4),TEAL,WALL)
        m.box((xx+face*.02,.62,1),(.1,1.24,20),MAHOG,WOOD)
        for y,hh in ((1.28,.08),(5.9,.14),(.07,.14)): m.box((xx+face*.1,y,1),(.08,hh,20),GOLDC,GOLD)
        for z in (-6,-1.5,3,7.5):
            # tall arched window
            m.box((xx+face*.06,3.4,z),(.04,3.0,1.5),0xcfe6ff,glow(1.5))
            for dz in (-.78,0,.78): m.box((xx+face*.1,3.4,z+dz),(.06,3.1,.07),GOLDC,GOLD)
            for y in (1.9,3.4,4.9): m.box((xx+face*.1,y,z),(.06,.08,1.6),GOLDC,GOLD)
            m.ring((xx+face*.1,4.9,z),.78,.05,GOLDC,rot=R('y',pi/2),arc=(0,pi))
    for z in (-8.4,-3.8,.8,5.4,9.8):
        for x in (-7.4,7.4): column(m,x,z,6.4)
    for x in (-5.4,5.4): column(m,x,-8.5,6.4)
    for x in (-3.2,3.2):
        column(m,x,-8.5,5.4); column(m,x*1.15,10.5,5.6)
    # gilt arch and crest
    for r,t in ((3.05,.09),(2.8,.045)): m.ring((0,4.5,-8.8),r,t,GOLDC,arc=(0,pi),seg=60)
    for k in range(15):
        a=pi*k/14; m.beam((0,4.5,-8.86),(2.75*cos(a),4.5+2.75*sin(a),-8.86),.02,GOLDC,GOLD)
    m.ball((0,4.5,-8.8),.55,GOLDC,GOLD,seg=20,scale=(1,1,.4))
    # velvet curtains
    for side in (-1,1):
        for i in range(12):
            x=side*(3.45+i*.15); z=-8.55+.11*(i%2)
            m.cyl((x,0,z),.11,6.0,RED if i%2 else 0x8e1826,VELVET,seg=10)
        m.ring((side*4.3,2.1,-8.42),.55,.05,GOLDC,rot=R('x',.35),arc=(pi*1.1,pi*1.9))
    for i in range(-18,19):  # valance
        m.ball((i*.45,6.6,-8.7),.3,RED,VELVET,seg=10,scale=(.9,1,.5)); m.ball((i*.45,6.28,-8.7),.045,GOLDC,GOLD)
    # stage
    m.box((0,.18,-4.8),(9.0,.36,4.4),MAHOG,WOOD)
    m.box((0,.38,-4.8),(9.1,.045,4.5),RED,CARPET)
    m.box((0,.365,-2.52),(9.14,.075,.08),GOLDC,GOLD)
    m.box((0,.04,-2.56),(9.12,.08,.06),GOLDC,GOLD)
    for i in range(-8,9):
        x=i*.52; m.box((x,.2,-2.59),(.42,.22,.02),DARKWOOD,WOOD)
        m.ring((x,.2,-2.57),.07,.012,GOLDC,seg=14)
    for i,(y,z) in enumerate(((.09,-2.24),(.25,-2.45))): m.box((0,y/1,z),(2.0,.18,.28),0xd9cbb0,STONE)
    m.box((0,.006,3.4),(1.25,.012,11.0),RED,CARPET)
    for s in (-1,1): m.box((s*.66,.012,3.4),(.05,.012,11),GOLDC,GOLD)
    # podium
    px,pz=-1.9,-3.98
    m.box((px,.47,pz),(1.3,.14,.75),DARKWOOD,WOOD)
    m.box((px,.98,pz),(1.1,.9,.6),MAHOG,WOOD)
    m.box((px,1.47,pz+.02),(1.34,.09,.78),DARKWOOD,WOOD)
    m.box((px,1.425,pz+.02),(1.26,.02,.72),GOLDC,GOLD)
    m.box((px,.98,pz+.305),(.82,.66,.02),DARKWOOD,WOOD)
    for dx in (-.43,.43): m.box((px+dx,.98,pz+.32),(.03,.72,.02),GOLDC,GOLD)
    for y in (.62,1.34): m.box((px,y,pz+.32),(.9,.03,.02),GOLDC,GOLD)
    m.ring((px,.98,pz+.325),.21,.025,GOLDC)
    for k in range(10):
        a=k*pi/5; m.beam((px,.98,pz+.325),(px+.18*cos(a),.98+.18*sin(a),pz+.325),.012,GOLDC,GOLD,seg=5)
    for dx in (-.56,.56):
        m.lathe((px+dx,.54,pz+.3),[(.06,0),(.04,.08),(.055,.2),(.035,.45),(.055,.7),(.04,.8),(.06,.86)],GOLDC,GOLD,seg=12)
    # gavel block
    m.cyl((-1.55,1.515,-3.78),.13,.05,DARKWOOD,WOOD,seg=20); m.ring((-1.55,1.566,-3.78),.11,.008,GOLDC,rot=R('x',pi/2))
    # lot pedestal
    bx,bz=.1,-3.6
    m.box((bx,.47,bz),(1.05,.14,.85),0xd9cbb0,STONE)
    m.lathe((bx,.54,bz),[(.36,0),(.38,.05),(.25,.12),(.21,.3),(.24,.55),(.34,.62),(.4,.66)],CREAM,STONE,seg=32,flute=.06)
    for y in (.66,1.14): m.ring((bx,y,bz),.265 if y<1 else .33,.022,GOLDC,rot=R('x',pi/2))
    m.box((bx,1.225,bz),(1.08,.05,.86),GOLDC,GOLD)
    m.box((bx,1.272,bz),(1.0,.05,.8),0x46215e,VELVET,bevel=.025)
    # chairs and ropes
    for z in (.5,2.0,3.5,5.0):
        for x in (-3.6,-2.45,1.3,2.45,3.6): chair(m,x,z)
    for s in (-1,1):
        for z in (-1.6,.2,2.0,3.8,5.6): stanchion(m,s*4.6,z)
        for a,b in zip((-1.6,.2,2.0,3.8),(.2,2.0,3.8,5.6)): rope(m,(s*4.6,a),(s*4.6,b))
    for x,z in ((-4.0,-6.6),(4.0,-6.6),(-6.2,-1),(6.2,-1),(-6,6),(6,6)): plant(m,x,z)
    for x,y,z in ((-3.4,5.0,-4.2),(3.4,5.0,-4.2),(0,5.9,0),(-3.4,5.3,4),(3.4,5.3,4),(0,5.2,7.5)): chandelier(m,x,y,z)
    # hanging digital board
    for x in (-1.2,1.6):
        m.beam((x,4.1,-6.42),(x,8,-6.42),.018,GOLDC,GOLD)
    m.box((.2,3.35,-6.46),(3.1,1.56,.1),DARKWOOD,WOOD)
    for y in (2.55,4.15): m.box((.2,y,-6.4),(3.17,.09,.08),GOLDC,GOLD)
    for x in (-1.36,1.76): m.box((x,3.35,-6.4),(.09,1.6,.08),GOLDC,GOLD)
    return m.data()

def _plane(a,b):
    x0,y,z0=a;x1,_,z1=b
    p=[(x0,y,z0),(x0,y,z1),(x1,y,z1),(x0,y,z0),(x1,y,z1),(x1,y,z0)]
    return p,[(0,1,0)]*6

def hall_env():
    L=[((.1,4.8,-2.9),(17,14,10),(0,-.95,-.21),.945),
       ((-3.4,5.0,-4.2),(3.4,2.3,1.4),(0,-1,0),-2),((3.4,5.0,-4.2),(3.4,2.3,1.4),(0,-1,0),-2),
       ((0,5.6,0),(4,2.9,1.9),(0,-1,0),-2),((0,5.2,6.5),(4,2.9,1.9),(0,-1,0),-2),
       ((-5.5,3,-7.2),(1.1,1.5,3.2),(0,-1,0),-2),((5.5,3,-7.2),(3.0,1.1,2.0),(0,-1,0),-2),
       ((0,2.4,-7.4),(1.8,1.3,.8),(0,-1,0),-2)]
    return dict(static='hall',lights=L,sunDir=(-.45,1.0,.62),sunCol=(1.45,1.28,1.05),sky=(.56,.52,.60),gnd=(.34,.22,.19),
                fog=(.16,.11,.16),fogK=.022,center=(0,0,-1.5),half=8.0,reflect=True,exposure=.78)

# ---------------------------------------------------------------- examination room (offset x=40)
def exam():
    m=Mesh(); X=40
    m.box((X,-.1,0),(10,.2,8),0x8a4a28,WOOD)
    m.box((X,.004,-.3),(5.6,.008,4.4),0x8c2a3a,CARPET)
    for r in (2.6,2.3): 
        for s in (-1,1):
            m.box((X,.012,-.3+s*r*.72),(r*2,.006,.05),GOLDC,GOLD); m.box((X+s*r,.012,-.3),(.05,.006,r*1.44),GOLDC,GOLD)
    m.box((X,2.6,-3.6),(10,5.4,.2),0x2c6450,WALL)
    for s in (-1,1): m.box((X+s*4.6,2.6,0),(.2,5.4,7.4),0x2c6450,WALL)
    m.box((X,.55,-3.46),(10,1.1,.1),MAHOG,WOOD)
    for y in (1.12,4.6): m.box((X,y,-3.42),(10,.09,.08),GOLDC,GOLD)
    for i in range(-9,10):
        m.box((X+i*.5,.55,-3.39),(.34,.78,.03),DARKWOOD,WOOD)
    # bookcases
    rng=np.random.default_rng(5)
    for cx in (X-3.3,X+3.5):
        m.box((cx,1.9,-3.38),(1.7,3.8,.12),DARKWOOD,WOOD)
        for s in (-.87,.87): m.box((cx+s,1.9,-3.15),(.08,3.8,.5),MAHOG,WOOD)
        for k in range(6):
            y=.12+k*.68
            m.box((cx,y,-3.15),(1.76,.06,.52),MAHOG,WOOD)
            x=cx-.78
            while x<cx+.74 and k<5:
                w=.05+rng.random()*.07;h=.34+rng.random()*.22
                col=[0x9e2b2b,0x25557a,0x2f7a4d,0xc98a2b,0x6b3a82,0xd8c59a][int(rng.integers(6))]
                m.box((x+w/2,y+.03+h/2,-3.08),(w,h,.3),col,SATIN)
                for dy in (.28,.72): m.box((x+w/2,y+.03+h*dy,-2.92),(w*1.01,.018,.012),GOLDC,GOLD)
                x+=w+.006
        m.box((cx,3.85,-3.15),(1.9,.14,.6),GOLDC,GOLD)
    # window with sunset
    wx=X+1.55
    for dx in (-.62,0,.62): m.box((wx+dx,2.55,-3.36),(.07,1.9,.08),GOLDC,GOLD)
    for y in (1.6,2.55,3.5): m.box((wx,y,-3.36),(1.34,.08,.09),GOLDC,GOLD)
    for s in (-1,1):
        for i in range(4): m.cyl((wx+s*(.76+i*.09),1.2,-3.3+.05*(i%2)),.07,2.55,0x8e1826,VELVET,seg=8)
    m.beam((wx-1.2,3.77,-3.26),(wx+1.2,3.77,-3.26),.035,GOLDC,GOLD)
    # desk
    m.box((X,.95,-.1),(3.1,.1,1.55),DARKWOOD,WOOD)
    m.box((X,1.002,-.05),(2.3,.008,1.15),0x1f5a44,VELVET)
    for s in (-1,1):
        m.box((X+s*1.15,.46,-.15),(.66,.9,1.25),MAHOG,WOOD)
        for y in (.2,.48,.76):
            m.box((X+s*1.15,y,.485),(.54,.24,.02),DARKWOOD,WOOD); m.ball((X+s*1.15,y,.51),.035,GOLDC,GOLD)
    m.box((X,.55,-.62),(1.66,.7,.06),MAHOG,WOOD)
    for dz in (-.64,.54): m.box((X,.96,-.1+dz*1.2),(3.14,.035,.03),GOLDC,GOLD)
    # banker's lamp
    lx,lz=X-1.12,-.4
    m.cyl((lx,1.0,lz),.14,.035,GOLDC,GOLD); m.beam((lx,1.02,lz),(lx,1.4,lz),.018,GOLDC,GOLD)
    m.beam((lx,1.4,lz),(lx+.14,1.47,lz+.04),.014,GOLDC,GOLD)
    m.lathe((lx+.16,1.4,lz+.05),[(.2,0),(.17,.07),(.08,.13),(0,.15)],0x1f8a5a,GLOSS)
    m.ball((lx+.16,1.41,lz+.05),.07,0xffe3a8,glow(4),scale=(1,.5,1))
    # desk clutter
    for i,(c,h) in enumerate(((0x9e2b2b,.07),(0x25557a,.06),(0xc98a2b,.05))):
        m.box((X+1.2,1.04+i*.065,-.35),(.5-.05*i,h,.34),c,SATIN,rot=R('y',.2*i-.2))
    m.lathe((X+1.2,1.0,.3),[(0,0),(.08,0),(.09,.11),(.05,.14),(.055,.17)],0x2a3a6a,GLOSS)
    m.beam((X+1.2,1.14,.3),(X+1.36,1.45,.22),.008,0xf4ead2,SATIN)
    for k,(dx,dz) in enumerate(((-.95,.25),(-.82,.36),(-1.05,.4))): m.cyl((X+dx,1.0,dz),.055,.012+.004*k,GOLDC,GOLD)
    # safe and globe
    m.box((X-2.55,.6,-2.5),(.9,1.2,.7),0x36404e,(.3,1,0,0),bevel=.05)
    m.ring((X-2.55,.68,-2.13),.18,.025,GOLDC); m.ball((X-2.55,.68,-2.13),.05,GOLDC,GOLD)
    m.lathe((X+2.6,0,-2.4),[(.28,0),(.05,.1),(.04,.8),(.1,.86)],GOLDC,GOLD)
    m.ball((X+2.6,1.18,-2.4),.33,0x2f7fb0,GLOSS,seg=20); m.ring((X+2.6,1.18,-2.4),.37,.014,GOLDC)
    plant(m,X-3.8,-1.2)
    return m.data()

def exam_env():
    X=40
    L=[((X-.95,1.55,-.3),(1.5,1.1,.6),(0,-1,0),-2),
       ((X,3.6,.6),(3.4,2.9,2.3),(0,-.97,-.24),.8),
       ((X+1.55,2.6,-2.8),(3.2,1.6,.8),(0,-1,0),-2),
       ((X-3,3,0),(1.2,1.5,2.6),(0,-1,0),-2),((X+3,2.5,1.5),(2.0,1.4,1.1),(0,-1,0),-2),
       ((X,3.5,-2.4),(2.0,1.6,1.1),(0,-1,0),-2)]
    return dict(static='exam',lights=L,sunDir=(-.4,.9,.7),sunCol=(1.05,.9,.72),sky=(.50,.46,.52),gnd=(.30,.20,.16),
                fog=(.07,.09,.08),fogK=.02,center=(X,0,-.8),half=5.0,reflect=False,exposure=.6)
