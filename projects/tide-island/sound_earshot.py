"""Alternative soundtrack: same cues and score, effects and ambience from earshot plus three uisfx cues.
Writes out/final-mix-earshot.wav and leaves final-mix.wav alone."""
import subprocess
from pathlib import Path
import numpy as np,soundfile as sf
HERE=Path(__file__).resolve().parent
src=(HERE/'sound.py').read_text()
old="d=.7;x=band(noise(d),200,2500)*np.sin(np.pi*T(d)/d)**1.5;put(fx,at('pull',o),norm(x),.22+.07*i)"
assert old in src
src=src.replace(old,"x=sample('water')[:int(.7*SR)];x=x*np.sin(np.pi*np.arange(len(x))/len(x))**1.5;put(fx,at('pull',o),norm(x),.3+.08*i)")
src=src.replace("out/'final-mix.wav'","out/'final-mix-earshot.wav'").replace("out/'soundtrack-bed.wav'","out/'soundtrack-bed-earshot.wav'").replace('/tmp/mix.wav','/tmp/mix-e.wav')
m={'__name__':'alt','__file__':str(HERE/'sound.py')};exec(compile(src,'sound.py','exec'),m)
SR=m['SR'];norm=m['norm'];put=m['put']
def load(p):
    y=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-ac','1','-ar',str(SR),'-f','f32le','-']),'f4').astype(float)
    on=np.flatnonzero(np.abs(y)>np.abs(y).max()*.02)
    return y[max(0,on[0]-96):]
def sample(n): return norm(load(HERE/'sfx'/f'{n}.wav'))
def fit(x,d):   # stretch or squeeze to d seconds
    return np.interp(np.linspace(0,len(x)-1,int(d*SR)),np.arange(len(x)),x)
def cut(x,d):
    x=x[:int(d*SR)].copy();f=min(len(x),int(.05*SR));x[-f:]*=np.linspace(1,0,f);return x
def loop(x,n):  # crossfaded repeat
    f=int(.5*SR);y=x.copy()
    while len(y)<n:
        r=np.linspace(0,1,f);y=np.r_[y[:-f],y[-f:]*(1-r)+x[:f]*r,x[f:]]
    return y[:n]
m.update(
  sample=sample,
  splash=lambda d=.9: sample('bigsplash' if d>.75 else 'splash'),
  gull=lambda: cut(sample('gull'),1.2), coin_snd=lambda: sample('coin'), pop=lambda: sample('pop'),
  hammer=lambda: cut(sample('hammer'),.45), bell=lambda f,d=1.2: cut(sample('bell'),d),
  boom=lambda d=1.6: sample('boom'), riser=lambda d: fit(sample('riser'),d),
  gasp=lambda d=.8: sample('gasp'), whoosh=lambda d=.35: sample('whoosh'),
  laugh=lambda d=1.4,voices=9: cut(sample('laugh'),d),
  click=lambda f=2200: cut(sample('tick'),.12),
  slide=lambda a,b,d: cut(sample('whistleup')[::-1] if b>a else sample('whistle'),d),
  crinkle=lambda d,density=90,hp=900: cut(sample('sand' if hp>=3000 else 'scratch' if hp>=2500 else 'paper'),d))
base=m['effects']
def effects():
    fx,_=base();N=m['N'];S=m['S'];D=m['D']
    at=lambda i,o=0:S[i]['start']+o
    t=np.arange(N)/SR
    night=((t>=at('moon'))&(t<at('build'))).astype(float);night=m['filt'](night,2,order=1)
    sea=loop(sample('ocean'),N);wind=loop(sample('wind'),N);bugs=loop(sample('night'),N)
    bed=sea*.8+wind*.25*(1-night)+bugs*.45*night
    amb=np.stack([bed,np.r_[bed[2400:],bed[:2400]]],1)
    put(fx,at('grain',1.05),sample('thud'),.55)
    for shot,off,name,g in (('gone',.5,'notification',.22),('date',1.5,'success',.2),('lowest',1.0,'notification',.22),
                            ('sand',.1,'select',.2),('rent',.3,'select',.22),('grain',.2,'success',.2)):
        put(fx,at(shot,off),norm(load(HERE/'sfx/uisfx'/f'{name}.mp3')),g)
    return fx,amb
m['effects']=effects
m['main']()
