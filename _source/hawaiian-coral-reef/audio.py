"""Four sound effects timed to the animation, mixed under the narration, and a seamless reef ambience."""
import numpy as np, soundfile as sf, subprocess, json
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
sr=44100;rng=np.random.default_rng(12);tau=2*np.pi
T=lambda s:np.arange(int(s*sr))/sr
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=sr,output='sos'),x)
def lp(x,a,o=2):return sosfilt(butter(o,a,'low',fs=sr,output='sos'),x)
def hp(x,a,o=2):return sosfilt(butter(o,a,'high',fs=sr,output='sos'),x)
def noise(n):return rng.normal(size=n)
def slow(n,f):k=int(n/sr*f)+3;return np.interp(np.arange(n)/sr*f,np.arange(k),rng.uniform(size=k))
# water carries sound with a dark, close tail
ir=np.stack([noise(int(1.7*sr)) for _ in(0,1)],1)*np.exp(-T(1.7)*3.8)[:,None];ir=np.stack([bp(ir[:,c],140,2600) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
def verb(x,w):return x+w*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
def pan(x,p):return np.stack([x*np.sqrt((1-p)/2),x*np.sqrt((1+p)/2)],1)
def put(b,x,t,p=0,g=1):
    i=int(t*sr);x=x[:max(0,len(b)-i)];b[i:i+len(x)]+=pan(x*g,p)
def env(n,pts):t=np.arange(n)/sr;return np.interp(t,*zip(*pts))
def ring(d,parts,j=.05):x=T(d);return sum(a*np.sin(tau*f*rng.uniform(1-j,1+j)*x+rng.uniform(0,6))*np.exp(-x*k) for f,k,a in parts)
def sweep(d,f0,f1,f2,q=1.0,pk=.4):
    """a rush of water whose pitch rises then falls"""
    n=int(d*sr);u=np.arange(n)/n;f=np.interp(u,[0,pk,1],[f0,f1,f2]);w=noise(n);y=np.zeros(n);bl=2048;h=np.hanning(bl)
    for i in range(0,n-bl,bl//4):
        c=f[i+bl//2];y[i:i+bl]+=bp(w[i:i+bl],max(40,c*(1-.42*q)),c*(1+.6*q))*h*.5
    return y*np.interp(u,[0,pk,1],[0,1,0])**1.2
V0=2.6;C={k:[V0+x for x in v] for k,v in json.load(open('script.json'))['cues'].items()}
def thump(f0,f1,d,k):x=T(d);return np.sin(tau*(f1*x+(f0-f1)/k*(1-np.exp(-k*x))))*np.exp(-x*k*.55)*np.minimum(x*400,1)
def humu(D):
    o=np.zeros((int(D*sr),2))
    # the grunt that gives triggerfish away: the swim bladder drummed in quick bursts
    for t,m,g in((.18,7,.9),(.56,9,1.),(6.55,5,.35)):
        for i in range(m):x=T(.07);f=rng.uniform(205,235);put(o,(np.sin(tau*f*x)*np.exp(-x*48)+.55*np.sin(tau*f*2.1*x)*np.exp(-x*70)+.25*bp(noise(len(x)),300,1200)*np.exp(-x*90))*np.minimum(x*900,1),t+i*.034*rng.uniform(.93,1.07),-.15,g*(.55+.45*np.sin(np.pi*(i+.5)/m)))
    put(o,sweep(1.15,260,1500,380,1.,.45),.72,.0,1.5);put(o,sweep(.7,900,1700,600,.7,.3),1.25,-.3,.5)
    for t in(1.92,2.06,2.17):x=T(.12);put(o,bp(noise(len(x)),500,3200)*np.exp(-x*36)*(.5+.5*np.sin(tau*70*x)),t,-.2,.42)
    put(o,thump(150,70,.3,18),1.95,-.1,.8)
    a=C['humu'][2]-.95
    for i in range(6):put(o,ring(.06,[(1500,110,.6),(2900,170,.5),(4700,240,.25)]),a+.05+i*.050,-.12,.30+.07*i)      # the front spine ratchets up
    put(o,ring(.16,[(620,42,.9),(1450,60,.7),(2700,95,.4)])+.7*np.pad(thump(210,120,.12,34),(0,int(.16*sr)-int(.12*sr))),a+.36,-.12,1.25)
    b=C['humu'][2]+.72
    for i in range(3):put(o,ring(.05,[(2100,120,.6),(3900,190,.4)]),b+i*.07,-.08,.34)
    for d,g in((0,1.5),(.055,1.1)):put(o,ring(.20,[(880,36,.8),(1980,55,.9),(3350,80,.6),(5200,130,.3)],.02)+hp(noise(int(.20*sr)),2500)*np.exp(-T(.20)*420)*.4,b+.27+d,-.08,g)             # and the trigger locks it
    return o
def crunch(g=1.):
    n=int(.34*sr);x=np.arange(n)/sr;y=bp(noise(n),900,5200)*np.exp(-x*34)*.55*(.4+.6*slow(n,120))+thump(260,120,.34,26)[:n]*.9
    for _ in range(34):
        t=int(abs(rng.normal())*.045*sr);z=ring(.035,[(rng.uniform(900,2400),140,.8),(rng.uniform(2600,5200),220,.6)],.1);m=min(len(z),n-t);y[t:t+m]+=z[:m]*rng.uniform(.2,1.)
    return y*g
def uhu(D):
    n=int(D*sr);o=np.zeros((n,2));put(o,sweep(.8,220,700,300,1.,.5),.15,-.2,.7)
    for t,g in((1.02,1.),(1.58,.92),(2.12,1.05),(C['uhu'][1]-.42,1.25)):
        put(o,crunch(g),t-.01,.22,1.15)
        for _ in range(12):put(o,ring(.03,[(rng.uniform(1800,4200),200,.8)],.1),t+.08+rng.exponential(.22),rng.uniform(-.1,.6),rng.uniform(.03,.16))
    a=C['uhu'][1]+.6;m=int(2.6*sr);x=np.arange(m)/sr;put(o,bp(noise(m),260,1500)*(.5+.5*np.sin(tau*3.75*x))**2*(.4+.8*slow(m,60))*np.sin(np.pi*x/2.6),a,.15,.32)   # the throat mill at work
    b=C['uhu'][2]-1.75;m=int(3.3*sr);x=np.arange(m)/sr;e=np.interp(x,[0,.12,1.7,2.3,3.3],[0,1,.75,.22,0]);put(o,(bp(noise(m),1700,7200)*.55+bp(noise(m),300,900)*.45*np.exp(-x*1.6))*e*(.6+.6*slow(m,26)),b,-.35,1.15)      # sand
    for _ in range(170):t=rng.beta(1.3,2.4)*3.6;put(o,ring(.018,[(rng.uniform(2600,6200),320,1.)],.1),b+.1+t,rng.uniform(-.8,.1),rng.uniform(.03,.15))
    return o
def shark(D):
    n=int(D*sr);o=np.zeros((n,2));put(o,thump(78,36,2.2,2.6),.25,0,1.5);put(o,sweep(1.7,90,320,110,1.,.35),.25,.1,1.1)
    P=tau/2.35;k=0
    while True:  # one slow breath: in through the mouth, out through the gills
        t=P*.5+k*P
        if t>D-1.2:break
        a=1. if k==0 else .85;put(o,sweep(1.15,160,620,300,.9,.7),max(0,t-1.10),-.45,.85*a);put(o,sweep(1.45,560,420,130,.9,.22),t-.10,.40,1.05*a);put(o,thump(64,44,.9,5),t-.05,.1,.75*a)
        for _ in range(16):x=T(rng.uniform(.03,.07));f=rng.uniform(260,700);put(o,np.sin(tau*f*(x+3.*x*x))*np.exp(-x*60)*np.minimum(x*500,1),t+rng.uniform(0,.8),rng.uniform(.0,.7),rng.uniform(.02,.09)*a)
        k+=1
    for c in(0,1):o[:,c]+=bp(noise(n),45,150)*.20*(.6+.5*slow(n,.8))
    return o
def honu(D):
    n=int(D*sr);o=np.zeros((n,2));put(o,sweep(1.7,110,520,140,1.1,.42),.45,-.2,1.5);put(o,thump(95,52,.8,6),1.05,0,.5);put(o,sweep(1.4,120,300,110,1.,.5),3.6,.3,.45)
    t=1.35
    while t<D-.5: # small teeth on a hard shell
        k=rng.integers(1,4);p=rng.uniform(-.8,.8);g=rng.uniform(.35,1.)*(1. if t<V0 else .62)
        for i in range(k):y=ring(.040,[(rng.uniform(1500,2300),150,.7),(rng.uniform(3000,4600),210,.6),(rng.uniform(5200,7000),300,.3)],.05);y[:int(.004*sr)]+=hp(noise(int(.004*sr)),3000)*.35;put(o,y,t+i*rng.uniform(.045,.075),p,.62*g)
        if rng.random()<.28:x=T(.13);put(o,bp(noise(len(x)),1500,5200)*np.hanning(len(x))*(.4+.6*slow(len(x),90)),t+.05,p,.16*g)
        t+=rng.exponential(.17)+.05 if t<3.2 else rng.exponential(.30)+.08
    return o
def rmsdb(x):return 10*np.log10((x**2).mean()+1e-12)
def enc(name,x,br):sf.write(f'tts/{name}_mix.wav',x,sr);subprocess.run(['ffmpeg','-y','-v','error','-i',f'tts/{name}_mix.wav','-c:a','libmp3lame','-b:a',br,f'{name}.mp3'],check=True)
for f,lv,dk in((humu,.74,.68),(uhu,.78,.66),(shark,.72,.44),(honu,.72,.85)):
    v,s=sf.read(f'tts/{f.__name__}.wav');v=resample_poly(v,147,80);v=hp(v,75);act=np.abs(v)>.02;v*=.14/np.sqrt((v[act]**2).mean());v=np.tanh(v*1.25)/1.25
    D=V0+len(v)/sr+1.5;m=verb(f(D),.28);m=np.stack([lp(m[:,c],7600) for c in(0,1)],1);n=len(m);m*=lv/np.abs(m[:int(3*sr)]).max();duck=env(n,[(0,1),(V0-.15,1),(V0+.35,dk),(D-1.4,dk),(D-.6,.6),(D,0)])[:,None];m=np.tanh(m*1.2)/1.2*duck
    vs=np.zeros((n,2));i=int(V0*sr);vs[i:i+len(v)]=v[:,None]*.95;mix=m*.8+verb(vs,.05);pk=np.abs(mix).max();mix=np.tanh(mix*(1.25/pk))*.93;enc(f.__name__,mix,'96k');q=slice(i,i+len(v));print(f'{f.__name__:6s} dur {D:.2f}  voice {rmsdb(vs[q]):.1f} dB  bed under it {rmsdb((m*.8)[q]):.1f}  effect before it {rmsdb((m*.8)[int(.2*sr):i]):.1f}')
# ---------- ambience: snapping shrimp, the wash of swell overhead, a humpback far away ----------
N=24*sr;fq=np.fft.rfftfreq(N,1/sr);t=np.arange(N)/N*tau;o=np.zeros((N,2));far=np.zeros((N,2))
def wrap(b,x,s,p,g):ix=(int(s*sr)+np.arange(len(x)))%N;np.add.at(b,ix,pan(x*g,p))
for c in(0,1):
    def band(a,b,s):sp=(rng.normal(size=len(fq))+1j*rng.normal(size=len(fq)))*np.exp(-((fq-a)/b)**2);y=np.fft.irfft(sp,N);return y/np.sqrt((y**2).mean())*s
    o[:,c]=band(85,55,.050)*(1+.45*np.sin(t*3+c*.6))+band(330,190,.020)*(1+.75*np.sin(t*3+.9+c*.5)+.3*np.sin(t*5+1))+band(1300,800,.0045)*(1+.8*np.sin(t*3+1.3))
for _ in range(1250): # the crackle that never stops on a Hawaiian reef
    d=rng.uniform(.0025,.006);x=T(d);y=(np.sin(tau*rng.uniform(2300,6800)*x)+.6*noise(len(x)))*np.exp(-x*rng.uniform(700,1500));wrap(o,y,rng.uniform(0,24),rng.uniform(-.95,.95),.016*rng.lognormal(0,.85))
for s,d,pts,g in((2.2,2.0,[(0,310),(.35,420),(1,255)],.9),(4.7,1.5,[(0,240),(.6,205),(1,330)],.7),(6.6,1.1,[(0,520),(.5,690),(1,430)],.5),(13.1,2.3,[(0,190),(.5,265),(1,175)],.9),(15.9,1.6,[(0,360),(.3,470),(1,300)],.6),(18.0,.8,[(0,610),(1,820)],.35)):
    x=T(d);u=x/d;f=np.interp(u,*zip(*pts));ph=tau*np.cumsum(f*(1+.010*np.sin(tau*5.2*x)))/sr;wrap(far,(np.sin(ph)+.35*np.sin(2*ph)+.12*np.sin(3*ph))*np.sin(np.pi*u)**1.3,s,.35,.020*g)
long=np.stack([noise(int(4.*sr)) for _ in(0,1)],1)*np.exp(-T(4.)*1.15)[:,None];long=np.stack([bp(long[:,c],120,900) for c in(0,1)],1);long/=np.sqrt((long**2).sum(0))
cv=lambda b,h:np.stack([np.fft.irfft(np.fft.rfft(b[:,c],N)*np.fft.rfft(h[:,c],N),N) for c in(0,1)],1)
o=o+cv(o,ir)*.22+far*.25+cv(far,long)*1.0;y=np.concatenate([o,o[:sr]]);y*=.080/np.sqrt((y**2).mean());enc('amb',np.tanh(y),'64k');print('amb',round(len(y)/sr,1),'peak',round(float(np.abs(y).max()),2))
