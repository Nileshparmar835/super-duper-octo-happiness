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
def gavel():
    t=T(.6);return norm((np.sin(2*np.pi*185*t)+.7*np.sin(2*np.pi*410*t)+.3*np.sin(2*np.pi*1130*t))*np.exp(-t*19)+filt(noise(.6),3500)*np.exp(-t*90)*1.4)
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
# ---- music: original D-minor caper, pizzicato + mallets + soft pad
def pluck(f,d=.5):
    t=T(d);return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*12)+.2*np.sin(6*np.pi*f*t)*np.exp(-t*20))*np.exp(-t*8)*np.minimum(1,t*300)
def pad(freqs,d):
    t=T(d);y=sum(np.sin(2*np.pi*f*t)+np.sin(2*np.pi*f*1.004*t) for f in freqs)
    return norm(y)*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.5)
hz=lambda m:440*2**((m-69)/12)
def music():
    bus=np.zeros((N,2));beat=60/100
    chords=[(38,[62,65,69]),(34,[62,65,70]),(31,[62,67,70]),(33,[61,64,69])]
    quiet_from,quiet_to=S['notinside']['start'],S['crown']['start']
    bright=S['years']['start'];end=S['gift']['start']
    t=0;bar=0
    while t<D-1.6:
        root,ch=chords[bar%4]
        if bright<=t<S['shock']['start']: root,ch=[(41,[65,69,72]),(36,[64,67,72]),(38,[62,65,69]),(34,[62,65,70])][bar%4]
        hush=quiet_from-1<t<quiet_to-.5
        put(bus,t,pad([hz(m-12) for m in ch],beat*4+.4),.07 if hush else .06)
        for b in range(8):
            tt=t+b*beat/2
            if hush:
                if b%2==0: put(bus,tt,pluck(hz(root+(0 if b%4 else 12)),.35),.16)
                if b in (3,7): put(bus,tt,click(3200),.05,.5)
                continue
            if b in (0,3,4,6): put(bus,tt,pluck(hz(root+(12 if b==3 else 7 if b==6 else 0)),.6),.3)
            if b in (1,2,5,7): put(bus,tt,pluck(hz(ch[(b+bar)%3]+12),.35),.12,(-.4 if b%2 else .4))
            if b%2: put(bus,tt,filt(noise(.05),7000,'highpass')*np.exp(-T(.05)*80),.035,.3)
        t+=beat*4;bar+=1
    # final flourish
    for i,m in enumerate((62,66,69,74)): put(bus,D-1.5+i*.11,pluck(hz(m),1.2),.3)
    return bus
def effects():
    fx=np.zeros((N,2));amb=np.zeros((N,2))
    murmur=band(noise(D),180,900)*(.6+.4*np.abs(filt(noise(D),3)*30).clip(0,1.5))
    room=filt(noise(D),220)
    a,b=S['glass']['start'],S['shock']['start']
    env=np.ones(N);env[int(a*SR):int(b*SR)]=.12;env=filt(env,6)
    bed=norm(murmur)*.5*env+norm(room)*.35
    amb[:,0]=bed;amb[:,1]=np.roll(bed,900)
    at=lambda i,o=0:S[i]['start']+o
    put(fx,at('hook',.2),gavel(),.85);put(fx,at('hook',.2),boom(1.0),.25);put(fx,at('hook',.45),gasp(.7),.22)
    for k,f in enumerate((880,1175,1568)): put(fx,at('hook',.24+k*.07),bell(f,.6),.1)
    put(fx,at('notrare',.85),clack(),.3)
    put(fx,at('laugh',.05),laugh(2.2,10),.26);put(fx,at('tag',0),crinkle(.35,120),.25);put(fx,at('tag',.05),bell(520,.8),.14)
    put(fx,at('trash',0),laugh(1.6,12),.28)
    put(fx,at('openit',0),whoosh(.3),.2)
    for o in (.25,.85,1.35): put(fx,at('open',o),crinkle(.45,170,500),.34)
    put(fx,at('empty',1.15),laugh(min(1.8,S['empty']['end']-at('empty',1.15)+.6),14),.34)
    put(fx,at('flap',.9),bell(2093,1.0),.1)
    put(fx,at('peel',.05),crinkle(S['peel']['end']-S['peel']['start'],260,2000),.2)
    for k in range(3):
        d=S['corner']['end']-S['corner']['start'];put(fx,at('corner',k*d/3.2),crinkle(d/4.5,320,2200),.28)
    put(fx,at('thereitis',-.9),riser(at('crown',1.5)-at('thereitis',-.9)),.2)
    put(fx,at('crown',1.5),boom(),.55);put(fx,at('crown',1.5),bell(1318,1.6),.16);put(fx,at('crown',1.6),gasp(.6),.14)
    for k in range(int((S['years']['end']-S['years']['start'])/.16)): put(fx,at('years',k*.16),click(1700 if k%2 else 1300),.09)
    put(fx,at('offer',.5),bell(1760,1.4),.22);put(fx,at('offer',.62),bell(2349,1.4),.18);put(fx,at('offer',1.1),crinkle(1.3,140,1500),.2)
    put(fx,at('shock',.55),gasp(.8),.24);put(fx,at('shock',1.45),clack(),.45)
    put(fx,at('sweet',.1),crinkle(.8,130,500),.25)
    for o in (1.1,1.5,1.9): put(fx,at('sweet',o),crinkle(.18,400,2500),.2)
    put(fx,at('sweet',2.2),bell(1568,.8),.1)
    put(fx,at('gift',.15),crinkle(.4,170,500),.25);put(fx,at('gift',min(1.9,S['gift']['end']-S['gift']['start']-.5)),laugh(1.0,12),.3)
    for s in TL['shots'][1:]:
        if s['id'] in ('notrare','laugh','bucks','goon','notinside','glass','sunset','shock','sweet','give'): put(fx,s['start']-.16,whoosh(),.09)
    return fx,amb
def main():
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(HERE/'out/Qwen3-Ryan.wav'),'-ar',str(SR),'-ac','1','/tmp/voice48.wav'],check=True)
    v,_=sf.read('/tmp/voice48.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N]
    env=np.sqrt(np.maximum(0,filt(v*v,6,order=1)));talking=np.clip(env/.03,0,1)
    talking=np.maximum(talking,filt(talking,2.5,order=1))
    duck_m=1-.62*np.clip(talking,0,1);duck_f=1-.4*np.clip(talking,0,1)
    mus=music()*duck_m[:,None];fx,amb=effects()
    bed=mus*.55+fx*.8*duck_f[:,None]+amb*.035*duck_f[:,None]
    mix=np.tanh((bed+v[:,None])*1.0)
    mix[-int(.15*SR):]*=np.linspace(1,0,int(.15*SR))[:,None]
    out=HERE/'out';sf.write(out/'soundtrack-bed.wav',bed,SR);sf.write('/tmp/mix.wav',mix,SR)
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar',str(SR),str(out/'final-mix.wav')],check=True)
    print('voice/bed RMS dB while speaking',round(20*np.log10(np.sqrt(np.mean(v[talking>.8]**2))/np.sqrt(np.mean(bed[talking>.8]**2))),1))
if __name__=='__main__': main()
