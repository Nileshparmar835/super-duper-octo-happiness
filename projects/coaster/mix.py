import sys,subprocess,numpy as np
from pathlib import Path
sr=48000
def read(path):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',path,'-ar',str(sr),'-ac','2','-f','f32le','-']),np.float32).reshape(-1,2)
music,fx=map(read,sys.argv[1:3])
mix=music[:sr*63]*.079/music.std()
def cue(at,start,end,level):
    j=round(at*sr)
    seg=fx[round(start*sr):round(end*sr)].copy()[:len(mix)-j]
    seg*=min(6,level/(seg.std()+1e-6))
    fade=min(len(seg)//4,3500)
    seg[:fade]*=np.linspace(0,1,fade)[:,None]
    seg[-fade:]*=np.linspace(1,0,fade)[:,None]
    mix[j:j+len(seg)]+=seg
for at in [2.18,6.4,9,13,20.32,26.82,30.42,34.38,38.45,39.94,44.73,46.62,52.47,56.75,58.73]:
    cue(at,1.01,1.93,.045)
for at in [.03,9.64,34.7,37.35,45.45,48.1,51.74,54.2,56.41,58.95]:cue(at,1.94,4.64,.062)
for at in [12.02,50.61]:cue(at,4.92,6.57,.09)
for at in [15.8,16.87,17.77,18.81,52.32]:cue(at,7.94,8.91,.107)
for at in [21.84,23.44,25.1,53.72]:cue(at,10,11.62,.053)
for at in [27.87,30.65]:cue(at,12.27,14.91,.047)
cue(42.57,15.02,17.94,.079)
cue(60.99,18.32,21.64,.14)
mix[-11000:]*=np.linspace(1,0,11000)[:,None]
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-af','loudnorm=I=-14:LRA=7:TP=-2','-ar','48000','out/mix.wav'],input=mix.astype('f').tobytes(),check=True)
