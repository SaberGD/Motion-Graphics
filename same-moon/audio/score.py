"""Lo-fi piano score (70 BPM, D-flat major) + ambience mix, exactly 39 s.
usage: score.py <dir with *v5.ogg/*v7.ogg from @audio-samples/piano-velocity5 and 7> <out.wav>"""
import sys, os, re, subprocess, glob, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; DUR=39.0; N=int(DUR*SR); BEAT=60/70; BAR=4*BEAT; rng=np.random.default_rng(7); HERE=os.path.dirname(os.path.abspath(__file__))
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).astype(float)
def filt(x,f,kind,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x,axis=0)
PC={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def midi(n):
    m=re.match(r'([A-G])(b|#|s)?(-?\d)',n); return 12*(int(m[3])+1)+PC[m[1]]+{'b':-1,'#':1,'s':1,None:0}[m[2]]
bank={5:{},7:{}}
for v in bank:
    for f in glob.glob(os.path.join(sys.argv[1],'**',f'*v{v}.ogg'),recursive=True): bank[v][midi(os.path.basename(f))]=f
cache={}
def sample(m,v):
    k=min(bank[v],key=lambda q:abs(q-m)); key=(k,v)
    if key not in cache:
        x=load(bank[v][k]); on=np.argmax(np.abs(x).max(1)>.02*np.abs(x).max()); cache[key]=x[max(0,on-90):]
    x=cache[key]; r=2**((m-k)/12); t=np.arange(0,len(x)-2,r); i=t.astype(int); f=(t-i)[:,None]; return x[i]*(1-f)+x[i+1]*f
piano=np.zeros((N+SR*8,2))
def note(n,bar,beat,length,vel):
    """bar from 1, beat from 0 (quarter notes); off-eighths swung a touch"""
    m=midi(n) if isinstance(n,str) else n
    sw=.055 if abs(beat%1-.5)<.01 else 0; t=(bar-1)*BAR+(beat+sw)*BEAT+rng.uniform(-.009,.012); t=max(t,.02)
    x=sample(m,7 if vel>.62 else 5); L=min(len(x),int((length*BEAT+.9)*SR)); x=x[:L].copy(); rel=int(.8*SR)
    if L>rel: x[-rel:]*=np.cos(np.linspace(0,np.pi/2,rel))[:,None]**2
    a=int(t*SR); piano[a:a+L]+=x*vel*rng.uniform(.93,1.05)
def chord(ns,bar,beat,length,vel,roll=.035):
    for i,n in enumerate(ns): note(n,bar,beat+i*roll,length,vel*(.86+.05*i))
# left hand: low root, then an open broken figure
LH={1:('Db2','Ab2','F3'),2:('C2','Ab2','Eb3'),3:('Bb1','F2','Db3'),4:('Gb1','Db2','Bb2'),5:('F2','Db3','Ab3'),6:('Gb1','Db2','Bb2'),7:('Ab1','Eb2','Db3'),8:('Bb1','F2','Db3'),9:('Gb1','Db2','Bb2'),10:('Db2','Ab2','F3')}
RH={1:('C4','Eb4','F4'),2:('Bb3','C4','Eb4'),3:('Ab3','C4','Eb4'),4:('Ab3','Bb3','F4'),5:('C4','Eb4','F4'),6:('Ab3','Bb3','F4'),7:('Bb3','Db4','Gb4'),8:('Ab3','C4','Eb4'),9:('Ab3','Bb3','Db4'),10:('Ab3','C4','Eb4')}
for b in range(1,11):
    full=.5 if b in(1,2) else .54 if b in(3,4,10) else .6; r,f,t=LH[b]
    note(r,b,0,4,full); note(f,b,1,3,full*.7); note(t,b,1.5,2.4,full*.64)
    if b>=5 and b<10: note(f,b,3,1,full*.55)
    chord(RH[b] if b!=9 else RH[9],b,0 if b in(1,3,10) else .5,3.2,full*.62)
    if 5<=b<=9: chord(RH[b][-2:],b,2.5,1.4,full*.48)
chord(('A3','Db4'),9,2,1.8,.32)                        # G-flat minor colour just before the skyline
G=[(1,1,'Ab4',1),(1,2,'C5',.5),(1,2.5,'Db5',1.5),(2,1,'C5',1),(2,2,'Ab4',2)]                    # her phrase
B=[(3,1,'F4',1),(3,2,'Ab4',.5),(3,2.5,'Bb4',1.5),(4,1,'Ab4',1),(4,2,'F4',.5),(4,2.5,'Eb4',1.5)]  # his answer
S_=[(5,1,'Ab4',1),(5,2,'C5',.5),(5,2.5,'Db5',1),(5,3.5,'Eb5',.5),(6,0,'F5',1.5),(6,2,'Eb5',.5),(6,2.5,'Db5',1.5),(7,1,'Eb5',1),(7,2,'Db5',.5),(7,2.5,'Bb4',1.5),
    (8,1,'Ab4',1),(8,2,'C5',.5),(8,2.5,'Db5',1.5),(9,1,'Db5',.5),(9,1.5,'C5',.5),(9,2,'Bb4',2),(10,1,'Ab4',1),(10,2,'C5',.5),(10,2.5,'Db5',1.5)]
D=[(5,1,'F4',1),(5,2,'Ab4',.5),(5,2.5,'Bb4',1.5),(6,0,'Db5',1.5),(8,1,'F4',1),(8,2,'Ab4',.5),(8,2.5,'Bb4',1.5)]  # his line underneath: together
for L,v in((G,.68),(B,.62),(S_,.74),(D,.42)):
    for b,q,n,l in L: note(n,b,q,l+.5,v)
chord(('Db2','Ab2','F3','Ab3','C4','Eb4','F4','Ab4'),11,0,5.4,.5,.075); note('Ab5',11,1.2,4,.34); note('Db5',11,2.2,3.4,.36)
# felt + tape
x=filt(piano[:N+SR],55,'high'); x=filt(x,3400,'low',1); x=filt(x,5200,'low',2)
t=np.arange(len(x))/SR; d=(.0011*np.sin(2*np.pi*.55*t)+.00022*np.sin(2*np.pi*4.3*t+1)+.002)*SR; p=np.clip(np.arange(len(x))-d,0,len(x)-2); i=p.astype(int); f=(p-i)[:,None]; x=x[i]*(1-f)+x[i+1]*f
x/=np.abs(x).max(); x=np.tanh(1.5*x)/np.tanh(1.5)
irt=np.arange(int(2.4*SR))/SR; ir=filt(rng.normal(size=(len(irt),2))*np.exp(-irt*2.9)[:,None],2600,'low'); ir[:int(.018*SR)]=0; ir/=np.sqrt((ir**2).sum(0))
x=x+.26*fftconvolve(x,ir,axes=0)[:len(x)]; x=x[:N]
sub=np.zeros(N) # warm sine bass from the split-screen on
for b in range(5,11):
    m=midi(LH[b][0]); m+=12 if m<32 else 0; a=int((b-1)*BAR*SR); n=int(BAR*SR); tt=np.arange(n)/SR; sub[a:a+n]+=np.sin(2*np.pi*440*2**((m-69)/12)*tt)*np.clip(tt/.06,0,1)*np.exp(-tt*.75)*np.clip((BAR-tt)/.25,0,1)
x+=.10*sub[:,None]
cr=np.zeros((N,2)); k=rng.integers(0,N,int(DUR*9)); cr[k,rng.integers(0,2,len(k))]=rng.normal(size=len(k))*rng.uniform(.2,1,len(k)); cr=filt(filt(cr,900,'high'),6500,'low')
x/=np.abs(x).max()
# ambience: levels set by RMS / peak in dBFS
def db(v): return 10**(v/20)
def bed(name,rms):
    s=load(os.path.join(HERE,'sfx',name)); s=filt(s[int(.3*SR):-int(.4*SR)],50,'high'); f=int(1.5*SR); out=np.zeros((N+len(s),2)); w=np.ones(len(s)); w[:f]=np.sin(np.linspace(0,np.pi/2,f)); w[-f:]=np.cos(np.linspace(0,np.pi/2,f)); a=0
    while a<N: out[a:a+len(s)]+=s*w[:,None]; a+=len(s)-f
    out=out[:N]; return out/np.sqrt((out**2).mean())*db(rms)
def env(pts): T,V=zip(*pts); return np.interp(np.arange(N)/SR,T,V)[:,None]
room=bed('room.mp3',-47)*env([(0,0),(.8,1),(30.3,1),(31.6,0)]); city=bed('city.mp3',-36)*env([(0,.12),(30,.14),(31.8,1),(38,1),(39,.0)])
fx=np.zeros((N,2))
def hit(name,t0,peak,pan,a=0,b=None):
    s=load(os.path.join(HERE,'sfx',name)); s=s[int(a*SR):None if b is None else int(b*SR)].copy(); s=filt(s,120,'high'); f=int(.15*SR); s[:f]*=np.linspace(0,1,f)[:,None]; s[-f:]*=np.linspace(1,0,f)[:,None]
    s*=db(peak)/np.percentile(np.abs(s),99.9); s*=[np.sqrt(1-pan),np.sqrt(1+pan)]; i=int(t0*SR); s=s[:N-i]; fx[i:i+len(s)]+=s
S3=4*BAR; hit('rust1.mp3',S3+3.1,-19,-.25); hit('rust2.mp3',S3+3.1+BAR/4,-20,.3); hit('rust2.mp3',S3+7.2,-26,-.2,0,2.2); hit('rust1.mp3',7*BAR-.6,-27,.0,1,3.4)
mix=x*db(-7)*env([(0,1),(37.6,1),(39,.0)])+cr*db(-24)*env([(0,.0),(.5,1),(37.5,1),(39,0)])+room+city+fx
raw=mix.astype(np.float32).tobytes()
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-17:TP=-1.5:LRA=11:linear=true','-ar',str(SR),sys.argv[2]],input=raw,check=True)
for n,s in(('music',x*db(-7)),('room',room),('city',city),('rustle',fx)): print(n,'rms dBFS %.1f'%(20*np.log10(np.sqrt((s[np.abs(s).max(1)>0]**2).mean())+1e-9)))
