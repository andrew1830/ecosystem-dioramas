import numpy as np, soundfile as sf, subprocess
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
sr=44100;rng=np.random.default_rng(3)
T=lambda s:np.arange(int(s*sr))/sr
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=sr,output='sos'),x)
def lp(x,a,o=2):return sosfilt(butter(o,a,'low',fs=sr,output='sos'),x)
def hp(x,a,o=2):return sosfilt(butter(o,a,'high',fs=sr,output='sos'),x)
def noise(n):return rng.normal(size=n)
def slow(n,f):  # slow random 0..1
    k=int(n/sr*f)+3;return np.interp(np.arange(n)/sr*f,np.arange(k),rng.uniform(size=k))
ir=noise(int(1.5*sr))[:,None]*np.ones((1,2));ir[:,1]=noise(len(ir));ir*=np.exp(-T(1.5)*4.2)[:,None];ir=np.stack([bp(ir[:,c],180,3200) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
def verb(x,w):return x+w*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
def pan(x,p):return np.stack([x*np.sqrt((1-p)/2),x*np.sqrt((1+p)/2)],1)
def put(b,x,t,p=0,g=1):
    i=int(t*sr);x=x[:max(0,len(b)-i)];b[i:i+len(x)]+=pan(x*g,p)
def env(n,pts):t=np.arange(n)/sr;return np.interp(t,*zip(*pts))
V0=2.6
def smoker(D):
    n=int(D*sr);o=np.zeros((n,2));e=env(n,[(0,0),(.5,.35),(1.7,1),(2.5,.75),(3.1,.34),(D-2,.34),(D,0)])
    for c in(0,1):
        a=lp(noise(n),70,4)*9*(.7+.6*slow(n,7));b=bp(noise(n),110,520)*2.4*(.45+.9*slow(n,16));h=bp(noise(n),900,3800)*.42*(.2+1.0*slow(n,28)**2)
        o[:,c]=(a+b+h)*e
    for _ in range(210):
        t=rng.uniform(.4,D-1);L=rng.uniform(.012,.05);x=T(L);f=rng.uniform(260,1400);s=np.sin(2*np.pi*(f*x+f*7*x*x))*np.exp(-x*90)*np.minimum(x*900,1);put(o,s,t,rng.uniform(-.7,.7),rng.uniform(.05,.4)*e[int(t*sr)])
    return o*.62
def tubeworm(D):
    n=int(D*sr);o=np.zeros((n,2))
    for i in range(46):
        t=.95+abs(rng.normal())*.33+i*.006;x=T(.17);q=noise(len(x));f=np.exp(-x*22)
        y=bp(q,1400,4200)*np.exp(-x*55)*1.3+bp(q,350,1300)*np.exp(-((x-.045)/.03)**2)*2.4+np.sin(2*np.pi*(210*x-330*x*x))*np.exp(-x*38)*.5
        put(o,y*np.minimum(x*400,1),t,rng.uniform(-.8,.8),rng.uniform(.1,.42))
    x=T(.5);put(o,np.sin(2*np.pi*(95*x-50*x*x))*np.exp(-x*9)*np.minimum(x*80,1),.93,0,.8)
    for _ in range(60):
        t=rng.uniform(3.4,8);x=T(.5);y=bp(noise(len(x)),700,2300)*np.hanning(len(x));put(o,y,t,rng.uniform(-.8,.8),rng.uniform(.02,.10))
    return o
def tick(g=1,big=False):
    x=T(.12);y=0
    for f,d,a in([(620,38,.7),(1430,60,.8),(2650,90,.6),(4300,140,.4)] if big else [(980,70,.5),(2100,105,.8),(3700,150,.55),(5600,210,.3)]):
        y=y+a*np.sin(2*np.pi*f*rng.uniform(.92,1.08)*x+rng.uniform(0,6))*np.exp(-x*d)
    return (y+hp(noise(len(x)),2500)*np.exp(-x*420)*.5+np.sin(2*np.pi*150*x)*np.exp(-x*45)*.35)*g
def crab(D):
    n=int(D*sr);o=np.zeros((n,2));t=.55
    while t<2.75:
        for k in range(rng.integers(2,5)):put(o,tick(),t+k*rng.uniform(.018,.045),rng.uniform(-.6,.6),rng.uniform(.15,.42))
        t+=rng.uniform(.13,.20)
    for t in(1.9,2.32):put(o,tick(1,True),t,.35,.95);put(o,tick(1,True),t+.022,.35,.5)
    for t in np.sort(rng.uniform(4,D-1.4,13)):put(o,tick(),t,rng.uniform(-.7,.7),rng.uniform(.03,.09))
    return o
def pompeii(D):
    n=int(D*sr);o=np.zeros((n,2));e=env(n,[(0,0),(.35,.5),(1.3,1),(2.3,.8),(3.0,.16),(D-2,.12),(D,0)])
    for c in(0,1):
        g=slow(n,17)**2.2;o[:,c]=(bp(noise(n),500,2600)*1.0*g+bp(noise(n),160,520)*1.7*slow(n,9)**1.5)*e*.62
    for _ in range(95):
        t=rng.beta(1.6,2.2)*3.0+.2 if rng.uniform()<.8 else rng.uniform(3,D-1.5);x=T(rng.uniform(.03,.09));f=rng.uniform(240,820)
        s=np.sin(2*np.pi*f*(x+4.5*x*x))*np.exp(-x*42)*np.minimum(x*500,1);put(o,s,min(t,D-.2),rng.uniform(-.6,.6),rng.uniform(.08,.42)*max(.25,e[int(min(t,D-.2)*sr)]))
    return o
def rmsdb(x):return 10*np.log10((x**2).mean()+1e-12)
def enc(name,x,br):
    sf.write(f'tts/{name}_mix.wav',x,sr);subprocess.run(['ffmpeg','-y','-v','error','-i',f'tts/{name}_mix.wav','-c:a','libmp3lame','-b:a',br,f'{name}.mp3'],check=True)
for f in(smoker,tubeworm,crab,pompeii):
    v,s=sf.read(f'tts/{f.__name__}.wav');v=resample_poly(v,147,80);v=hp(v,75)
    act=np.abs(v)>.02;v*=.14/np.sqrt((v[act]**2).mean());v=np.tanh(v*1.25)/1.25
    D=V0+len(v)/sr+1.6;m=verb(f(D),.35);n=len(m);m=np.stack([lp(m[:,c],6500) for c in(0,1)],1)
    m*=.62/np.abs(m[:int(3*sr)]).max();duck=env(n,[(0,1),(V0-.15,1),(V0+.35,.42),(D-1.4,.42),(D-.6,.6),(D,0)])[:,None];m=np.tanh(m*1.3)/1.3*duck
    vs=np.zeros((n,2));i=int(V0*sr);vs[i:i+len(v)]=v[:,None]*.95
    mix=m*.8+verb(vs,.07);pk=np.abs(mix).max();mix=np.tanh(mix*(1.25/pk))*.93;enc(f.__name__,mix,'112k')
    q=slice(i,i+len(v));print(f.__name__,'dur',round(D,2),'peak',round(pk,2),'voice/bed dB',round(rmsdb(vs[q]),1),round(rmsdb((m*.8)[q]),1),'sfx',round(rmsdb((m*.8)[int(.8*sr):i]),1))
# periodic ambience
N=16*sr;fq=np.fft.rfftfreq(N,1/sr);out=[]
for c in(0,1):
    sp=rng.normal(size=len(fq))+1j*rng.normal(size=len(fq));w=1/(1+(fq/60)**2)*(fq>24)+.05*np.exp(-((fq-240)/160)**2);y=np.fft.irfft(sp*w,N);t=np.arange(N)/N*2*np.pi;y*=1+.35*np.sin(t*2+c)+.2*np.sin(t*5+c*2);out.append(y)
y=np.stack(out,1);y*=.16/np.sqrt((y**2).mean());y=np.concatenate([y[-sr//2:],y,y[:sr//2]]);enc('amb',np.tanh(y),'64k')
