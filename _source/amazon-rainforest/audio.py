import numpy as np, soundfile as sf, subprocess
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
sr=44100;rng=np.random.default_rng(3);tau=2*np.pi
T=lambda s:np.arange(int(s*sr))/sr
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=sr,output='sos'),x)
def lp(x,a,o=2):return sosfilt(butter(o,a,'low',fs=sr,output='sos'),x)
def hp(x,a,o=2):return sosfilt(butter(o,a,'high',fs=sr,output='sos'),x)
def noise(n):return rng.normal(size=n)
def slow(n,f):k=int(n/sr*f)+3;return np.interp(np.arange(n)/sr*f,np.arange(k),rng.uniform(size=k))
ir=noise(int(1.8*sr))[:,None]*np.ones((1,2));ir[:,1]=noise(len(ir));ir*=np.exp(-T(1.8)*3.6)[:,None];ir=np.stack([bp(ir[:,c],250,4200) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
def verb(x,w):return x+w*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
def pan(x,p):return np.stack([x*np.sqrt((1-p)/2),x*np.sqrt((1+p)/2)],1)
def put(b,x,t,p=0,g=1):i=int(t*sr);x=x[:max(0,len(b)-i)];b[i:i+len(x)]+=pan(x*g,p)
def env(n,pts):t=np.arange(n)/sr;return np.interp(t,*zip(*pts))
def shape(x,a,r):return np.minimum(x/a,1)*np.clip((x[-1]-x)/r,0,1)
V0=2.6
def rustle(o,t0,t1,g):
    n=len(o)
    for c in(0,1):o[:,c]+=bp(noise(n),1500,7000)*slow(n,11)**2.5*env(n,[(0,0),(t0,0),((t0+t1)/2,1),(t1,0),(n/sr,0)])*g
def jaguar(D):
    o=np.zeros((int(D*sr),2))
    # the 'sawing' call: rasping pushes of breath, in and out
    for i,(t,g) in enumerate(((.45,.7),(.86,1.),(1.28,1.05),(1.70,1.),(2.12,.75))):
        d=.34 if i%2 else .30;x=T(d);f=(34 if i%2 else 41)*(1-.18*x/d);ph=np.cumsum(f)/sr;pul=np.exp(-((ph%1))*5.5);q=noise(len(x))
        y=(bp(q,90,330)*2.6+bp(q,420,1000)*1.25+bp(q,1500,3000)*.28)*pul+lp(q,120)*2.2*pul+np.sin(tau*62*x)*pul*.5;put(o,y*shape(x,.05,.14),t,.12,g)
    rustle(o,.2,2.6,.10);n=len(o);br=bp(noise(n),200,900)*(.5+.5*np.sin(tau*.42*np.arange(n)/sr))**3*env(n,[(0,0),(3.5,0),(4.5,.10),(D-1,.10),(D,0)]);return o+pan(br,.1)
def toucan(D):
    o=np.zeros((int(D*sr),2))
    for i in range(4):
        x=T(.33);u=x/.33;f=np.interp(u,[0,.16,.45,1],[820,1290,1180,760])*(1+.02*np.sin(tau*31*x));ph=tau*np.cumsum(f)/sr
        y=(np.sin(ph)+.55*np.sin(2*ph+.4)+.30*np.sin(3*ph)+.12*np.sin(4*ph))*(.88+.12*np.sin(tau*46*x))+bp(noise(len(x)),900,3500)*.16;put(o,y*shape(x,.022,.13),.97+.45*i,-.15,.42*(1,.95,1,.8)[i])
    for t in(.35,.52):x=T(.05);put(o,(np.sin(tau*900*x)*np.exp(-x*160)+hp(noise(len(x)),2500)*np.exp(-x*300)*.5),t,-.1,.30)
    rustle(o,.1,1.2,.05);return o
def macaw(D):
    o=np.zeros((int(D*sr),2))
    for i in(0,1):
        d=.66;x=T(d);u=x/d;f=np.interp(u,[0,.15,.6,1],[430,560,500,330])*(1+.03*np.sin(tau*24*x));ph=np.cumsum(f)/sr;saw=2*(ph%1)-1;r=.55+.45*np.sin(tau*np.cumsum(72+20*u)/sr);q=noise(len(x))
        y=bp(saw*r,900,2100)*1.5+bp(saw*r,2400,3900)*1.2+bp(q*r,1000,4200)*.42+bp(saw,350,800)*.35;put(o,y*shape(x,.04,.22),.80+.82*i,.15,.62)
    rustle(o,2.4,5.0,.05);x=T(.9);put(o,bp(noise(len(x)),700,3200)*(np.abs(np.sin(tau*7*x))**3)*np.hanning(len(x)),2.9,.1,.16);return o
def lily(D):
    n=int(D*sr);o=np.zeros((n,2))
    for t,p,g in((.25,-.4,.8),(1.1,.5,.45),(6.1,-.2,.5),(9.2,.4,.35)):
        x=T(.28);put(o,np.sin(tau*(420*x+1500*x*x))*np.exp(-x*22)*np.minimum(x*300,1),t,p,g*.45)
    for i in range(26):  # petals easing apart
        t=.95+rng.beta(1.5,2)*2.3;x=T(.16);put(o,bp(noise(len(x)),900,3800)*np.hanning(len(x))**2,t,rng.uniform(-.5,.5),rng.uniform(.05,.17))
    for i,t0 in enumerate((1.6,2.0,2.45)): # beetles arriving, later leaving
        for st,up in((t0,1),(10.2+i*.3,-1)):
            d=1.9;x=T(d);f=(118+9*i)*(1+.04*np.sin(tau*1.7*x+i))*(1+.05*up*x);ph=np.cumsum(f)/sr;y=bp(2*(ph%1)-1,180,1600)*(.75+.25*slow(len(x),14));e=(x/d)**1.5*np.clip((d-x)/.12,0,1) if up>0 else (1-x/d)**1.4*np.minimum(x/.08,1);put(o,y*e,st,-.6+.5*i,.20)
    for k in range(18): # night frogs
        t=.3+k*(D-1.2)/18+rng.uniform(-.1,.1);f=rng.choice([1450,1620,2050]);p=rng.uniform(-.9,.9)
        for j in range(3):x=T(.045);put(o,np.sin(tau*f*x)*np.hanning(len(x)),t+j*.075,p,.06)
    return o
def kapok(D):
    n=int(D*sr);o=np.zeros((n,2))
    for t in(.62,.70,.93,1.02,1.08,1.30):
        x=T(.09);y=sum(a*np.sin(tau*f*rng.uniform(.9,1.1)*x)*np.exp(-x*d) for f,d,a in((520,55,.8),(1350,90,.7),(2900,160,.5)))+hp(noise(len(x)),1800)*np.exp(-x*260);put(o,y,t,rng.uniform(-.4,.2),rng.uniform(.35,.8))
    e=env(n,[(0,.03),(1.0,.10),(2.0,1),(2.7,.85),(4.2,.45),(D-2,.30),(D,0)])
    for c in(0,1):o[:,c]+=(bp(noise(n),180,900)*.55*(.5+.7*slow(n,2.5))+bp(noise(n),1800,6500)*.22*slow(n,9)**2+bp(noise(n),520,680)*.5*slow(n,1.3)**2)*e
    return o
def rmsdb(x):return 10*np.log10((x**2).mean()+1e-12)
def enc(name,x,br):sf.write(f'tts/{name}_mix.wav',x,sr);subprocess.run(['ffmpeg','-y','-v','error','-i',f'tts/{name}_mix.wav','-c:a','libmp3lame','-b:a',br,f'{name}.mp3'],check=True)
for f,lv in((jaguar,.75),(toucan,.55),(macaw,.55),(lily,.55),(kapok,.60)):
    v,s=sf.read(f'tts/{f.__name__}.wav');v=resample_poly(v,147,80);v=hp(v,75);act=np.abs(v)>.02;v*=.14/np.sqrt((v[act]**2).mean());v=np.tanh(v*1.25)/1.25
    D=V0+len(v)/sr+1.5;m=verb(f(D),.30);n=len(m);m*=lv/np.abs(m[:int(3*sr)]).max();duck=env(n,[(0,1),(V0-.15,1),(V0+.35,.42),(D-1.4,.42),(D-.6,.6),(D,0)])[:,None];m=np.tanh(m*1.2)/1.2*duck
    vs=np.zeros((n,2));i=int(V0*sr);vs[i:i+len(v)]=v[:,None]*.95;mix=m*.8+verb(vs,.05);pk=np.abs(mix).max();mix=np.tanh(mix*(1.25/pk))*.93;enc(f.__name__,mix,'112k');q=slice(i,i+len(v));print(f.__name__,'dur',round(D,2),'voice/bed dB',round(rmsdb(vs[q]),1),round(rmsdb((m*.8)[q]),1),'sfx',round(rmsdb((m*.8)[int(.4*sr):i]),1))
# seamless ambience: insects, distant birds, frogs, drips
N=16*sr;fq=np.fft.rfftfreq(N,1/sr);t=np.arange(N)/N*tau;o=np.zeros((N,2))
for c in(0,1):
    def band(a,b,s):sp=(rng.normal(size=len(fq))+1j*rng.normal(size=len(fq)))*np.exp(-((fq-a)/b)**2);y=np.fft.irfft(sp,N);return y/np.sqrt((y**2).mean())*s
    o[:,c]=band(4300,240,.030)*(.6+.4*np.sin(t*16*11+c))*(1+.35*np.sin(t*2+c))+band(5600,160,.014)*(.5+.5*np.sign(np.sin(t*16*7)))*(1+.5*np.sin(t*3+1))+band(500,350,.012)+band(90,60,.020)
def wrap(x,s,p,g):
    ix=(int(s*sr)+np.arange(len(x)))%N;o[ix]+=pan(x*g,p)
for s,p,f0,f1,d,r in((1.2,-.8,2300,1700,.35,2),(4.6,.7,1500,1900,.5,1),(7.9,-.5,2700,2100,.22,4),(11.3,.8,1250,980,.6,1),(13.8,-.3,2000,2600,.28,3)):
    for k in range(r):x=T(d);u=x/d;wrap(np.sin(tau*np.cumsum(f0+(f1-f0)*u+60*np.sin(tau*9*x))/sr)*np.hanning(len(x)),s+k*d*1.35,p,.030)
for s in np.arange(.4,16,1.9):
    for j in range(4):x=T(.05);wrap(np.sin(tau*780*x)*np.hanning(len(x)),s+j*.09,.4,.022)
for s in(2.7,6.3,9.6,14.9):x=T(.2);wrap(np.sin(tau*(600*x+1900*x*x))*np.exp(-x*28)*np.minimum(x*400,1),s,rng.uniform(-.6,.6),.06)
o=np.stack([np.convolve(o[:,c],[1],'same') for c in(0,1)],1);y=np.concatenate([o[-sr//2:],o,o[:sr//2]]);y=verb(np.concatenate([o,o]),.25)[N-sr//2:N+N];y=np.concatenate([y,y[sr//2:sr]]);y*=.085/np.sqrt((y**2).mean());enc('amb',np.tanh(y),'64k');print('amb',len(y)/sr)
