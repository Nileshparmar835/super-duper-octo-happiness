"""Original synthesized score and effects, cued from the shot list, ducked under Ryan."""
import json,subprocess
from pathlib import Path
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
HERE=Path(__file__).resolve().parent;SR=48000
TL=json.load(open(HERE/'timing.json'));D=TL['duration'];N=int(D*SR)
S={s['id']:s for s in TL['shots']}
for i,s in enumerate(TL['shots']): s['end']=TL['shots'][i+1]['start'] if i+1<len(TL['shots']) else D
rng=np.random.default_rng(21)
def T(d): return np.arange(int(d*SR))/SR
def noise(d): return rng.standard_normal(int(d*SR))
def filt(x,f,kind='lowpass',order=2): return sosfilt(butter(order,f,kind,fs=SR,output='sos'),x)
def band(x,a,b): return filt(x,[a,b],'bandpass')
def put(bus,t,x,g=1.0,pan=0.0):
    a=int(t*SR)
    if a>=N:return
    x=x[:N-a]*g;bus[a:a+len(x),0]+=x*(1-max(0,pan));bus[a:a+len(x),1]+=x*(1+min(0,pan))
def norm(x): return x/(np.abs(x).max()+1e-9)
# ---- effects
def ha(f0,d=.13):
    t=T(d);f=f0*(1-.18*t/d);ph=2*np.pi*np.cumsum(f)/SR
    src=sum(np.sin(k*ph)/k for k in range(1,14))
    y=band(src,500,1000)*1.4+band(src,1000,1500)+band(src,2400,3000)*.4+band(noise(d),900,3000)*.18
    return y*np.sin(np.pi*np.minimum(1,t/d))**.7
def laugh(d=1.4,voices=9):
    y=np.zeros(int((d+.4)*SR))
    for v in range(voices):
        f0=rng.uniform(130,330);t=rng.uniform(0,.25);g=rng.uniform(.5,1)
        while t<d:
            h=ha(f0*rng.uniform(.94,1.06),rng.uniform(.09,.15));a=int(t*SR);h=h[:len(y)-a];y[a:a+len(h)]+=h*g*(1-.5*t/d)
            t+=rng.uniform(.15,.21)
    return norm(y)
def gasp(d=.8):
    t=T(d);e=np.sin(np.pi*np.minimum(1,t/d))**2*(t/d+.3)
    y=band(noise(d),600,2600)*e
    for f in (230,310,390):
        ph=2*np.pi*np.cumsum(f*(1+.35*t/d))/SR;y+=band(np.sin(ph)+np.sin(2*ph)*.6,300,1600)*e*.16
    return norm(y)
def crinkle(d,density=90,hp=900):
    y=np.zeros(int(d*SR))
    for _ in range(int(d*density)):
        a=rng.integers(0,len(y)-600);L=rng.integers(80,600);y[a:a+L]+=rng.standard_normal(L)*np.exp(-np.arange(L)/(L/4))*rng.random()**2
    return norm(band(y,hp,9000))
def whoosh(d=.35):
    t=T(d);return norm(band(noise(d),300,2500)*np.sin(np.pi*t/d)**3)
def bell(f,d=1.2):
    t=T(d);return norm(sum(np.sin(2*np.pi*f*m*t)*a*np.exp(-t*(3+2*m)) for m,a in ((1,1),(2.76,.5),(5.4,.25),(2,.3))))
def boom(d=1.6):
    t=T(d);ph=2*np.pi*np.cumsum(38+70*np.exp(-t*9))/SR
    return norm(np.sin(ph)*np.exp(-t*2.6)+filt(noise(d),400)*np.exp(-t*14)*.8)
def riser(d):
    t=T(d);ph=2*np.pi*np.cumsum(90+260*(t/d)**2)/SR
    return norm((np.sin(ph)+.5*np.sin(ph*1.5)+band(noise(d),1500,6000)*.5)*(t/d)**2.4)
def clack():
    t=T(.25);return norm(band(noise(.25),700,4000)*np.exp(-t*45)+np.sin(2*np.pi*520*t)*np.exp(-t*30))
def click(f=2200):
    t=T(.06);return np.sin(2*np.pi*f*t)*np.exp(-t*90)
def splash(d=.9):
    t=T(d);return norm(band(noise(d),350,6000)*np.exp(-t*5)*np.minimum(1,t*60)+filt(noise(d),500)*np.exp(-t*12))
def gull():
    t=T(.55);f=1150+500*np.sin(np.pi*t/.55)-350*t;ph=2*np.pi*np.cumsum(f)/SR
    return (np.sin(ph)+.5*np.sin(2*ph))*np.sin(np.pi*t/.55)**2*(.7+.3*np.sin(t*90))*.6
def coin_snd(): a=bell(2637,.9);b=np.pad(bell(3520,.8),(int(.07*SR),0));return norm(a+.8*np.pad(b,(0,max(0,len(a)-len(b))))[:len(a)])
def pop():
    t=T(.18);ph=2*np.pi*np.cumsum(220+900*t/.18)/SR;return np.sin(ph)*np.exp(-t*18)
def hammer():
    t=T(.2);return norm(np.sin(2*np.pi*320*t)*np.exp(-t*30)+band(noise(.2),900,5000)*np.exp(-t*60))
def slide(a,b,d):
    t=T(d);ph=2*np.pi*np.cumsum(a+(b-a)*t/d)/SR;return (np.sin(ph)+.3*np.sin(3*ph))*np.sin(np.pi*np.minimum(1,t/d))**.5
# ---- music: original island tune, plucked ukulele and soft bass in C major
hz=lambda m:440*2**((m-69)/12)
def pluck(f,d=.5):
    t=T(d);return (np.sin(2*np.pi*f*t)+.5*np.sin(4*np.pi*f*t)*np.exp(-t*10)+.3*np.sin(6*np.pi*f*t)*np.exp(-t*16))*np.exp(-t*7)*np.minimum(1,t*400)
def music():
    bus=np.zeros((N,2));beat=60/112;t=0;bar=0
    chords=[(36,[64,67,72]),(33,[64,69,72]),(29,[65,69,72]),(31,[62,67,71])]
    night=(S['moon']['start'],S['build']['start'])
    while t<D-1.6:
        root,ch=chords[bar%4];calm=night[0]-.5<t<night[1]-.5
        for b in range(8):
            tt=t+b*beat/2
            if calm:
                put(bus,tt,pluck(hz(ch[b%3]+12),.9),.09,(-.3 if b%2 else .3))
                if b==0: put(bus,tt,pluck(hz(root+12),1.4),.2)
                continue
            if b in (0,4): put(bus,tt,pluck(hz(root+(7 if b==4 else 0)+12),.7),.3)
            if b in (2,3,5,6,7):
                for k,m in enumerate(ch if b%2==0 else ch[::-1]): put(bus,tt+k*.014,pluck(hz(m),.35),.065,(k-1)*.3)
            if b%2: put(bus,tt,filt(noise(.06),6500,'highpass')*np.exp(-T(.06)*60),.03,-.3)
            if bar%4==3 and b>=4: put(bus,tt,pluck(hz(ch[(b)%3]+24),.3),.07)
        t+=beat*4;bar+=1
    for i,m in enumerate((72,76,79,84)): put(bus,D-1.35+i*.1,pluck(hz(m),1.2),.26)
    return bus
def effects():
    fx=np.zeros((N,2));amb=np.zeros((N,2))
    swell=.55+.45*np.sin(2*np.pi*np.arange(N)/SR/5.5)**2
    sea=norm(band(noise(D),150,1400))*swell
    amb[:,0]=sea;amb[:,1]=np.roll(sea,2400)
    at=lambda i,o=0:S[i]['start']+o
    L=lambda i:S[i]['end']-S[i]['start']
    put(fx,0,whoosh(.55),.4);put(fx,at('hook',.45),coin_snd(),.22);put(fx,at('hook',.1),gull(),.12,-.5)
    put(fx,at('gone',.15),riser(1.4),.2);put(fx,at('gone',.3),splash(1.6),.25)
    for i in range(3): put(fx,at('gone',.55+i*.25),splash(.6),.2)
    for k in (.2,.9,1.7): put(fx,at('swallow',k),splash(.5),.15)
    put(fx,at('buy',.45),slide(500,1100,.55),.07);put(fx,at('buy',1.05),coin_snd(),.25)
    put(fx,at('laugh',.1),laugh(2.0,2),.2)
    put(fx,at('enjoy',.2),splash(.7),.12);put(fx,at('enjoy',1.3),splash(.7),.12)
    put(fx,at('swim',.05),whoosh(.5),.25);put(fx,at('swim',.5),splash(.8),.35)
    put(fx,at('umbrella',.9),pop(),.45);put(fx,at('umbrella',1.0),gull(),.1,.5)
    for i in range(6): put(fx,at('tide',.1+i*.14),click(900+i*140),.1)
    put(fx,at('moon',.55),bell(1046,1.2),.09)
    put(fx,at('date',.7),crinkle(.8,300,2500),.2);put(fx,at('date',1.5),bell(1568,.9),.15)
    for i in range(int(L('build')/.3)): put(fx,at('build',i*.3),hammer(),.2,(-.4 if i%2 else .4))
    put(fx,at('build',L('build')*.65),bell(880,.9),.12)
    put(fx,at('bigday',0),slide(400,900,.5),.08);put(fx,at('bigday',.9),bell(1760,1.0),.18)
    put(fx,at('lowest',.2),slide(900,260,L('lowest')-.5),.07);put(fx,at('lowest',1.0),boom(1.2),.3)
    for i,o in enumerate((.2,.95,1.7)):
        d=.7;x=band(noise(d),200,2500)*np.sin(np.pi*T(d)/d)**1.5;put(fx,at('pull',o),norm(x),.22+.07*i)
    put(fx,at('tiny',.6),pop(),.3)
    put(fx,at('grow',0),riser(L('grow')+L('bay')+L('pier')),.17)
    put(fx,at('hotel',.6),boom(),.45);put(fx,at('hotel',.7),gasp(.6),.2)
    put(fx,at('deed',0),crinkle(.5,200,1500),.22);put(fx,at('sand',.2),slide(600,900,.4),.08);put(fx,at('sand',1.35),bell(1318,1.2),.18)
    put(fx,at('lobby',0),slide(300,520,.3),.08);put(fx,at('mine',1.2),bell(988,.9),.14)
    put(fx,at('worry',0),slide(420,330,.8),.06)
    put(fx,at('rent',.25),slide(900,300,.35),.09);put(fx,at('rent',.62),hammer(),.45)
    put(fx,at('dollar',0),coin_snd(),.28)
    put(fx,at('grain',0),crinkle(L('grain'),500,3000),.15);put(fx,at('grain',.55),slide(520,110,.5),.2);put(fx,at('grain',1.0),boom(.7),.35)
    for s in TL['shots'][1:]:
        if s['id'] in ('buy','enjoy','moon','build','across','pull','bay','mine'): put(fx,s['start']-.16,whoosh(),.08)
    return fx,amb
def main():
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(HERE/'out/Qwen3-Ryan.wav'),'-ar',str(SR),'-ac','1','/tmp/voice48.wav'],check=True)
    v,_=sf.read('/tmp/voice48.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N]
    env=np.sqrt(np.maximum(0,filt(v*v,6,order=1)));talking=np.clip(env/.03,0,1)
    talking=np.maximum(talking,filt(talking,2.5,order=1))
    duck_m=1-.62*np.clip(talking,0,1);duck_f=1-.4*np.clip(talking,0,1)
    mus=music()*duck_m[:,None];fx,amb=effects()
    bed=mus*.55+fx*.8*duck_f[:,None]+amb*.03*duck_f[:,None]
    mix=np.tanh((bed+v[:,None])*1.0)
    mix[-int(.15*SR):]*=np.linspace(1,0,int(.15*SR))[:,None]
    out=HERE/'out';sf.write(out/'soundtrack-bed.wav',bed,SR);sf.write('/tmp/mix.wav',mix,SR)
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar',str(SR),str(out/'final-mix.wav')],check=True)
    print('voice/bed RMS dB while speaking',round(20*np.log10(np.sqrt(np.mean(v[talking>.8]**2))/np.sqrt(np.mean(bed[talking>.8]**2))),1))
if __name__=='__main__': main()
