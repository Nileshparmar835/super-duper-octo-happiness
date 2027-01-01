"""Original winter score with earshot effects and ambience, ducked under Ryan."""
import json,subprocess
from pathlib import Path
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
HERE=Path(__file__).resolve().parent;SR=48000
TL=json.load(open(HERE/'timing.json'));D=TL['duration'];N=int(D*SR)
S={s['id']:s for s in TL['shots']}
for i,s in enumerate(TL['shots']): s['end']=TL['shots'][i+1]['start'] if i+1<len(TL['shots']) else D
at=lambda i,o=0:S[i]['start']+o
L=lambda i:S[i]['end']-S[i]['start']
def filt(x,f,kind='lowpass',order=2): return sosfilt(butter(order,f,kind,fs=SR,output='sos'),x)
def norm(x): return x/(np.abs(x).max()+1e-9)
def load(p):
    y=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-ac','1','-ar',str(SR),'-f','f32le','-']),'f4').astype(float)
    on=np.flatnonzero(np.abs(y)>np.abs(y).max()*.02);return y[max(0,on[0]-96):]
_c={}
def fx_(name,d=None):
    if name not in _c:_c[name]=norm(load(HERE/'sfx'/f'{name}.wav'))
    x=_c[name]
    if d:
        x=x[:int(d*SR)].copy();f=min(len(x),int(.15*SR));x[-f:]*=np.linspace(1,0,f)
    return x
def put(bus,t,x,g=1.0,pan=0.0):
    a=int(t*SR)
    if a>=N or a<0:return
    x=x[:N-a]*g;bus[a:a+len(x),0]+=x*(1-max(0,pan));bus[a:a+len(x),1]+=x*(1+min(0,pan))
def loop(x,n):
    f=int(.5*SR);y=x.copy()
    while len(y)<n:
        r=np.linspace(0,1,f);y=np.r_[y[:-f],y[-f:]*(1-r)+x[:f]*r,x[f:]]
    return y[:n]
hz=lambda m:440*2**((m-69)/12)
def T(d): return np.arange(int(d*SR))/SR
def chime(f,d=1.1):
    t=T(d);return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6))*np.exp(-t*4)*np.minimum(1,t*500)
def pluck(f,d=.5):
    t=T(d);return (np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*10)+.2*np.sin(6*np.pi*f*t)*np.exp(-t*18))*np.exp(-t*7)*np.minimum(1,t*400)
def music():
    """A minor music-box tune; a low ostinato for the storm; bright major for the morning."""
    bus=np.zeros((N,2));beat=60/104;t=0;bar=0
    storm=(at('night'),at('safe'));bright=at('safe')
    while t<D-1.5:
        calm=t<storm[0]-.3
        if storm[0]-.3<=t<storm[1]-.3:
            for b in range(16):
                tt=t+b*beat/4;level=min(1,.4+(tt-storm[0])/8)
                put(bus,tt,pluck(hz([33,33,40,33,34,33,40,41][b%8]),.25),.24*level)
                if b%8==0: put(bus,tt,pluck(hz(57),1.5),.1*level);put(bus,tt,pluck(hz(58),1.5),.07*level)
        else:
            ch=([(45,[69,72,76]),(41,[69,72,77]),(48,[67,72,76]),(43,[67,71,74])] if calm else [(48,[72,76,79]),(41,[72,77,81]),(43,[71,74,79]),(48,[72,76,84])])[bar%4]
            for b in range(8):
                tt=t+b*beat/2
                if b in (0,4): put(bus,tt,pluck(hz(ch[0]-(0 if b==0 else -7)),.8),.28)
                put(bus,tt,chime(hz(ch[1][[0,1,2,1,0,2,1,2][b]]+(12 if b==6 else 0)),.9),.06 if b%2 else .085,(-.35 if b%2 else .35))
        t+=beat*4;bar+=1
    for i,m in enumerate((72,76,79,84)): put(bus,D-1.4+i*.11,chime(hz(m),1.3),.17)
    return bus
def effects():
    fx=np.zeros((N,2));amb=np.zeros((N,2));t=np.arange(N)/SR
    storm=filt(((t>=at('night'))&(t<at('safe'))).astype(float),2,order=1)
    calm=loop(fx_('wind'),N);howl=loop(fx_('blizzard'),N);bed=calm*.35*(1-storm)+howl*.8*storm
    amb[:,0]=bed;amb[:,1]=np.r_[bed[2400:],bed[:2400]]
    put(fx,0,fx_('whoosh'),.35);put(fx,at('hook',.05),fx_('stone',.5),.4);put(fx,at('hook',.35),fx_('bell',.8),.16)
    for i in range(int(L('wall')/.33)): put(fx,at('wall',i*.33),fx_('stone',.3),.22,(-.3 if i%2 else .3))
    put(fx,at('nowhere'),fx_('whoosh'),.18)
    put(fx,at('nohouse',.1),fx_('pop'),.35);put(fx,at('nohouse',.9),fx_('pop'),.35)
    put(fx,at('crooked',.8),fx_('bell',.9),.14)
    put(fx,at('village',.2),fx_('laugh',1.9),.2)
    put(fx,at('reg',.05),fx_('whoosh'),.14);put(fx,at('mansion',.9),fx_('bell',1.0),.18)
    put(fx,at('tear',0),fx_('boom',1.0),.22);put(fx,at('tear',.35),fx_('pop'),.3)
    put(fx,at('points',.5),fx_('whistleup',.5),.07)
    put(fx,at('nobody',.3),fx_('laugh',1.0),.12);put(fx,at('nobody',.75),fx_('pop'),.22)
    for i in range(6): put(fx,at('crew',i*.3),fx_('thud',.18),.16,(-.3 if i%2 else .3))
    put(fx,at('knock',.5),fx_('stone',.6),.6);put(fx,at('knock',.62),fx_('crumble'),.5);put(fx,at('knock',1.4),fx_('pop'),.25)
    put(fx,at('gap',.8),fx_('bell',.8),.12)
    put(fx,at('night',.6),fx_('bell',1.2),.1)
    put(fx,at('rumble',.3),fx_('rumble'),.55);put(fx,at('rumble',.9),fx_('gasp'),.14)
    put(fx,at('rumble',.4),fx_('riser',L('rumble')),.16)
    put(fx,at('wave',0),fx_('boom'),.35)
    for i,(s,g) in enumerate((('wave',.42),('racing',.46),('thatwall',.4),('split',.5))): put(fx,at(s,.02),fx_('avalanche',L(s)+.5),g)
    put(fx,at('racing',.4),fx_('gasp'),.3);put(fx,at('split',0),fx_('boom'),.45)
    put(fx,at('safe',.25),fx_('pop'),.28);put(fx,at('safe',.6),fx_('pop'),.28);put(fx,at('safe',.95),fx_('pop'),.28)
    put(fx,at('single',0),fx_('cheer',L('single')+.4),.28)
    put(fx,at('except',.2),fx_('rumble',L('except')),.28);put(fx,at('except',1.0),fx_('gasp'),.25)
    put(fx,at('because',0),fx_('avalanche',L('because')+.3),.38);put(fx,at('because',1.5),fx_('thud'),.5)
    put(fx,at('morning',.45),fx_('whistleup',.4),.08)
    for o in (.15,.55): put(fx,at('taps',o),fx_('knock'),.45)
    put(fx,at('taps',.8),fx_('pop'),.25)
    put(fx,at('shovel',.5),fx_('whoosh'),.22);put(fx,at('shovel',1.1),fx_('shovel',.6),.3)
    put(fx,at('enjoy',.35),fx_('laugh',1.4),.24)
    for s in TL['shots'][1:]:
        if s['id'] in ('village','points','crew','night','thatwall','safe','morning'): put(fx,s['start']-.16,fx_('whoosh'),.08)
    return fx,amb
def main():
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(HERE/'out/Qwen3-Ryan.wav'),'-ar',str(SR),'-ac','1','/tmp/voice48.wav'],check=True)
    v,_=sf.read('/tmp/voice48.wav');v=np.pad(v,(0,max(0,N-len(v))))[:N]
    talk=np.clip(np.sqrt(np.maximum(0,filt(v*v,6,order=1)))/.03,0,1);talk=np.clip(np.maximum(talk,filt(talk,2.5,order=1)),0,1)
    mus=music()*(1-.62*talk)[:,None];fx,amb=effects();duck=(1-.4*talk)[:,None]
    bed=mus*.55+fx*.8*duck+amb*.05*duck
    mixed=np.tanh(bed+v[:,None]);mixed[-int(.15*SR):]*=np.linspace(1,0,int(.15*SR))[:,None]
    sf.write(HERE/'out/soundtrack-bed.wav',bed,SR);sf.write('/tmp/mix.wav',mixed,SR)
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar',str(SR),str(HERE/'out/final-mix.wav')],check=True)
    print('voice/bed dB while speaking',round(20*np.log10(np.sqrt(np.mean(v[talk>.8]**2))/np.sqrt(np.mean(bed[talk>.8]**2))),1))
if __name__=='__main__': main()
