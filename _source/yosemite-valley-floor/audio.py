"""One sound effect per subject, timed to its animation and mixed under the narration, and a seamless valley ambience."""
import numpy as np, soundfile as sf, subprocess, json
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
sr=44100;rng=np.random.default_rng(12);tau=2*np.pi
T=lambda s:np.arange(int(s*sr))/sr
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=sr,output='sos'),x)
def lp(x,a,o=2):return sosfilt(butter(o,a,'low',fs=sr,output='sos'),x)
def hp(x,a,o=2):return sosfilt(butter(o,a,'high',fs=sr,output='sos'),x)
def noise(n):return rng.normal(size=n)
def slow(n,f):k=int(n/sr*f)+3;return np.interp(np.arange(n)/sr*f,np.arange(k),rng.uniform(size=k))
# a wide valley: a short bloom, then a faint return off the granite
ir=np.stack([noise(int(1.9*sr)) for _ in(0,1)],1)*np.exp(-T(1.9)*3.4)[:,None];ir=np.stack([bp(ir[:,c],220,5200) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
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
def swell(d,fs,up=.5):
    """a soft chord that breathes in and out"""
    x=T(d);e=np.interp(x/d,[0,up,1],[0,1,0])**1.5;return sum(a*np.sin(tau*f*x*(1+.0015*np.sin(tau*.7*x+i))+i*1.3) for i,(f,a) in enumerate(fs))*e
def tone(d,fs,ks,at=.02):
    x=T(d);return sum(a*np.sin(tau*f*x+rng.uniform(0,6)) for f,a in fs)*np.minimum(x/at,1)*np.exp(-x*ks)
def fm(d,pts,harm=((1,1.),),vib=(0,0),at=.008,rel=.03):
    """a voice that slides: pts are (0..1, Hz)"""
    x=T(d);u=x/d;f=np.interp(u,*zip(*pts))*(1+vib[1]*np.sin(tau*vib[0]*x));ph=tau*np.cumsum(f)/sr;return sum(a*np.sin(h*ph+h) for h,a in harm)*np.minimum(1,x/at)*np.minimum(1,(d-x)/rel)
def splash(g=1.,d=.9):
    x=T(d);n=len(x);y=bp(noise(n),380,2600)*np.exp(-x*7)*.9+bp(noise(n),2200,8200)*np.exp(-x*11)*(.4+.8*slow(n,60))*.8+np.pad(thump(150,60,.3,16),(0,n-int(.3*sr)))*.7
    for _ in range(26):t=int((.05+rng.exponential(.20))*sr);z=blip(rng.uniform(500,2300),rng.uniform(.03,.07));m=min(len(z),n-t);y[t:t+max(0,m)]+=z[:max(0,m)]*rng.uniform(.05,.3)
    return y*g*np.minimum(1,x*160)
def blip(f,d):x=T(d);return np.sin(tau*f*(x+4*x*x))*np.exp(-x*60)*np.minimum(x*700,1)
def rustle(d,a=1800,b=7000,r=26):n=int(d*sr);return bp(noise(n),a,b)*slow(n,r)**2*np.sin(np.pi*np.arange(n)/n)**.6
def tock(f=900,g=1.):return ring(.09,[(f,62,.9),(f*2.3,95,.6),(f*4.1,150,.35)],.03)+.5*np.pad(thump(260,150,.06,40),(0,int(.09*sr)-int(.06*sr)))+hp(noise(int(.09*sr)),2500)*np.exp(-T(.09)*420)*.25
def huff(d,f=520,g=1.):n=int(d*sr);u=np.arange(n)/n;return (bp(noise(n),f*.5,f*1.5)+.6*bp(noise(n),f*2.2,f*3.6)+.25*bp(noise(n),3000,6500))*np.sin(np.pi*u**.6)**1.5*g
def bear(D):
    o=np.zeros((int(D*sr),2));c=C['bear']
    put(o,huff(.42,430),.15,-.1,.9);put(o,rustle(1.7,900,5200,16),.45,0,.9);put(o,thump(70,38,.8,7),1.95,0,.5)
    n=int(1.2*sr);x=np.arange(n)/sr;put(o,np.tanh(3*sum(np.sin(tau*np.cumsum(np.interp(x,[0,.4,1.2],[66,82,58]))/sr*h+h)*(1/h**.7) for h in(1,2,3,4,5,7))*(.6+.4*np.sin(tau*27*x)))*np.sin(np.pi*x/1.2)**1.4*.30,.95,0,.9)   # a low grumble as he rises
    for t in(2.15,2.42,2.66,4.75,5.05,7.6,7.9,11.5):put(o,huff(.17,rng.uniform(600,820)),t,.1,.42)
    for t,f in((c[1]-.15,(196.,294.)),(c[2]-.15,(247.,370.)),(c[2]+1.3,(294.,440.))):put(o,swell(2.2,[(f[0],.8),(f[1],.5),(f[0]*3,.12)],.3),t,0,.26)
    return o
def deer(D):
    o=np.zeros((int(D*sr),2));c=C['deer']
    for t in(.25,.62):put(o,thump(120,60,.22,22)+rustle(.22,900,5200,40)*.5,t,.1,.8)
    put(o,huff(.30,900),1.05,.05,.8);st=c[0]+2.4;en=c[2]+2.3
    # velvet and bone: a slow creak that climbs while the antlers grow
    m=int((en-st)*sr);x=np.arange(m)/sr;u=x/x[-1];f=np.interp(u,[0,1],[130,262]);ph=tau*np.cumsum(f)/sr;put(o,(np.sin(ph)+.45*np.sin(ph*1.5+1)+.25*np.sin(ph*2.01))*np.sin(np.pi*u)**.6,st,0,.20);t=st
    while t<en:put(o,ring(.05,[(rng.uniform(300,900),90,.8),(rng.uniform(1200,2600),160,.4)],.1),t,rng.uniform(-.3,.3),rng.uniform(.08,.26));t+=rng.exponential(.11)
    for i,q in enumerate((.18,.42,.62,.82,.98)):put(o,tone(1.6,[(262*[1,1.25,1.5,1.875,2][i],1.),(524*[1,1.25,1.5,1.875,2][i],.3)],2.6,.02),st+(en-st)*q,.2*(i%2*2-1),.16)
    for t in(3.1,6.0,9.2):put(o,rustle(.13,1500,6000,60),t,rng.uniform(-.3,.3),.35)
    return o
def wood(D):
    o=np.zeros((int(D*sr),2));c=C['wood']
    for t,g in((.10,.9),(.43,1.),(.72,.8)): # waka-waka
        put(o,fm(.13,[(0,1180),(.4,1650),(1,1420)],((1,.5),(2,1.),(3,.7),(4,.35),(5,.2)),(38,.03)),t,-.25,.40*g);put(o,fm(.11,[(0,1350),(.5,1080),(1,900)],((1,.5),(2,1.),(3,.6),(4,.3)),(38,.03)),t+.15,-.25,.34*g)
    for i,t in enumerate((1.25,1.50,1.72,1.92,2.10,2.26)):put(o,tock(760+45*i),t,.05,1.15+.12*i)
    for i,t in enumerate((.5,.72,.92,1.10,1.26,1.42)):put(o,tock(900+20*i),c[1]+t,.05,.75)
    a=c[2]+.1
    for i in range(120):q=i/120;put(o,ring(.05,[(700+1500*q,95,.8),(1900+2600*q,150,.4)],.08),a+4.6*q+rng.normal()*.03,rng.uniform(-.6,.6),.10+.16*rng.random())
    put(o,swell(5.0,[(196.,.6),(294.,.5),(392.,.4),(588.,.22)],.6),a,0,.26);return o
def scream(d,g=1.):
    x=T(d);u=x/d;f=np.interp(u,[0,.06,.18,.6,1],[2500,3250,3150,2750,2150]);j=1+.012*lp(noise(len(x)),120)*6;ph=tau*np.cumsum(f*j)/sr;y=np.sin(ph)+.38*np.sin(2*ph+.4)+.16*np.sin(3*ph);y=y*(1+.28*np.sin(tau*92*x))+.75*bp(noise(len(x)),2100,4200)*.5;return y*np.interp(u,[0,.04,.55,1],[0,1,.8,0])*g
def rasp(d=.17,g=1.):
    x=T(d);f=np.interp(x/d,[0,.3,1],[620,760,600]);ph=tau*np.cumsum(f)/sr;y=sum(np.sin(h*ph+h*h)*a for h,a in((1,.2),(2,.4),(3,.7),(4,1.),(5,1.),(6,.8),(7,.6),(8,.4)))*(.55+.45*np.sin(tau*118*x))+1.4*bp(noise(len(x)),2200,5200);return np.tanh(y*.7)*np.sin(np.pi*x/d)**.5*g
def jay(D):
    o=np.zeros((int(D*sr),2));c=C['jay'];put(o,scream(1.45),.92,-.1,1.);q=c[1]-.30
    for d in(0,.20,.40):put(o,rasp(),q-.60+d,.05,.85)
    put(o,scream(1.35,.8),c[2]+.22,.0,.75);put(o,rustle(.4,1500,7000,40),.3,.1,.4)
    for t in np.arange(c[2]+2.4,c[2]+4.4,.42):put(o,rasp(.12),t+rng.normal()*.03,rng.uniform(-.5,-.2),.16)
    for i in range(5):f=rng.uniform(2800,4200);put(o,fm(.10,[(0,f),(1,f*.8)]),c[2]+1.9+i*.13+rng.random()*.05,.8,.10*(1-i*.15)) # small birds leave
    return o
def dipper(D):
    n=int(D*sr);o=np.zeros((n,2));c=C['dipper'];t=.12
    for k in range(7): # a scrap of its bright, repeated song
        f=rng.choice([2900,3400,3900,4500]);[put(o,fm(.055,[(0,f),(.5,f*1.22),(1,f*.95)],((1,1.),(2,.2)),at=.005,rel=.02),t+i*.075,-.3,.42) for i in range(2)];t+=.17
    put(o,splash(1.,.8),1.82,.0,1.15);a,b=1.95,13.4;m=int((b-a)*sr);x=np.arange(m)/sr
    for s in(0,1):k=int(a*sr);e=min(m,n-k);o[k:k+e,s]+=((bp(noise(m),70,330)*.55*(.5+.8*slow(m,3)))*np.minimum(1,x*3)*np.minimum(1,(b-a-x)*3))[:e] # inside the current
    t=2.0
    while t<b:put(o,blip(rng.uniform(260,900)*(1.6 if rng.random()<.3 else 1),rng.uniform(.05,.11)),t,rng.uniform(-.5,.5),rng.uniform(.10,.42)*(1 if t<3 else .6));t+=rng.exponential(.10)
    for t in np.arange(2.9,8.6,1.15):put(o,ring(.05,[(1400,120,.8),(2900,190,.4)],.12),t,rng.uniform(-.1,.3),.30);put(o,ring(.05,[(1700,120,.8),(3300,190,.4)],.12),t+.09,.1,.22)
    for i in range(3):put(o,tone(1.3,[(784*(1+.25*i),1.),(1568*(1+.25*i),.2)],3.4,.03),c[2]+.15+i*.95,0,.16)
    return o
def trout(D):
    o=np.zeros((int(D*sr),2));c=C['trout']
    for j in(1.30,c[1]-.35):put(o,sweep(.7,180,900,400,1.,.7),j-.6,.2,.8);put(o,splash(.9,.8),j+.10,.15,1.);put(o,splash(1.25,1.1),j+.86,-.15,1.25);put(o,sweep(.6,900,1500,700,.6,.4),j+.25,0,.18)
    t=.1
    while t<D-.5:put(o,blip(rng.uniform(420,1500),rng.uniform(.04,.08)),t,rng.uniform(-.8,.8),rng.uniform(.03,.14));t+=rng.exponential(.09)
    return o
def rib(g=1.):
    """two notes, the second higher: a run of quick pulses through a small, taut throat"""
    y=np.zeros(int(.42*sr))
    for t0,d,r,f in((0,.135,98,1.),(.185,.175,92,1.13)):
        for i in range(int(d*r)):
            t=t0+i/r;q=i/(d*r);x=T(.022);ff=f*(1+.10*q);z=(np.sin(tau*1180*ff*x)*np.exp(-x*210)+.95*np.sin(tau*2420*ff*x+.5)*np.exp(-x*260)+.30*np.sin(tau*3600*ff*x)*np.exp(-x*340))*np.minimum(1,x*2500);k=int(t*sr);e=min(len(z),len(y)-k);y[k:k+e]+=z[:e]*np.sin(np.pi*(q*.8+.18))**.7
    return y*g
def frog(D):
    o=np.zeros((int(D*sr),2));c2=C['frog'][2]
    for t,g in((.55,1.),(1.30,1.05),(2.05,1.),(c2+2.41,.9),(c2+3.01,.9)):put(o,rib(),t,0,g)
    for s in range(9): # others answer from the wet meadow
        p=rng.uniform(-.95,.95);r=rng.uniform(.62,.95);t=rng.uniform(.6,2.2) if s<4 else rng.uniform(2.8,5.5);g=rng.uniform(.04,.11)
        while t<D-.6:put(o,lp(rib(),3000),t,p,g);t+=r*rng.uniform(.95,1.06)*(1 if rng.random()<.85 else 3)
    return o
def oak(D):
    n=int(D*sr);o=np.zeros((n,2));c=C['oak'];a,b=c[1],c[2];put(o,sweep(1.4,1600,500,160,.9,.3),.4,0,.7)
    def leaves(t,d,g):[put(o,rustle(d,1500,7500,18),t+.05*s,p,g) for s,p in enumerate((-.6,.6))]
    leaves(1.6,3.2,.55);leaves(a+.4,2.1,.95);x=T(2.6);w=sum(bp(noise(len(x)),f*.93,f*1.07)*k for f,k in((420,1.),(610,.7),(880,.4)))*np.sin(np.pi*x/2.6)**1.3;put(o,w,a+.75,-.2,.75);put(o,w[::-1],a+.95,.3,.5) # the wind in bare twigs
    for i,f in enumerate((392.,494.,587.,784.)):put(o,tone(1.5,[(f,1.),(f*2,.25)],2.8,.02),a+2.15+i*.26,.2*(i%2*2-1),.15)
    leaves(a+3.4,D-a-4.2,.60)
    for t,g in((b+.60,1.),(b+1.85,.9)):put(o,tock(620)*.8+np.pad(thump(190,90,.08,28),(0,int(.09*sr)-int(.08*sr))),t,0,g);put(o,tock(900),t+.16,.1,.35*g);put(o,tock(1000),t+.25,.15,.15*g)
    return o
def pine(D):
    n=int(D*sr);o=np.zeros((n,2));fr=C['pine'][2];T0=[.75,1.15,1.6,2.05,3.2,3.9,4.5,5.4]
    def chip(t,g):put(o,ring(.06,[(rng.uniform(900,1700),95,.9),(rng.uniform(2300,4200),160,.6)],.06)+hp(noise(int(.06*sr)),2200)*np.exp(-T(.06)*260)*.4,t,rng.uniform(-.2,.3),g);put(o,tock(rng.uniform(420,700)),t+rng.uniform(.42,.62),rng.uniform(-.2,.3),.42*g)
    for t in T0:chip(t,.95)
    a=fr-.1;m=int((D-a)*sr);x=np.arange(m)/sr;e=np.interp(x,[0,1.3,5.2,D-a],[0,1,1,.25]);put(o,sweep(1.5,90,420,180,1.1,.6),a-.3,0,1.3)
    for s in(0,1):o[int(a*sr):int(a*sr)+m,s]+=((bp(noise(m),60,260)*.75*(.5+.9*slow(m,7))+bp(noise(m),400,1900)*.22*(.3+1.1*slow(m,14)))*e)[:n-int(a*sr)]
    t=a
    while t<D-.2:g=np.interp(t-a,[0,1.3,5.2,8],[.2,1,1,.3]);z=T(.02);put(o,(hp(noise(len(z)),1500)*np.exp(-z*380)+.5*np.sin(tau*rng.uniform(700,2600)*z)*np.exp(-z*260))*rng.lognormal(0,.7),t,rng.uniform(-.8,.8),.22*g);t+=rng.exponential(.028)
    for i in range(22):chip(fr+1.55+i/22*3.2,.55*rng.uniform(.6,1.1))
    return o
def snow(D):
    o=np.zeros((int(D*sr),2));c=C['snow'];t=.65
    while t<4.4:put(o,ring(.04,[(rng.uniform(300,900),110,.7),(rng.uniform(1500,3600),200,.4)],.15),t,rng.uniform(-.4,.4),rng.uniform(.06,.32)*np.interp(t,[.65,1.5,4.4],[1,1,.2]));t+=rng.exponential(.035)
    for t,d,f in((.75,1.5,150),(1.25,1.6,190),(1.7,1.6,226)):put(o,fm(d,[(0,f),(1,f*1.9)],((1,1.),(2,.35),(3,.15)),(6,.01),.3,.5),t,0,.24)
    a=c[2]-.3;put(o,swell(5.6,[(110.,.8),(164.8,.6),(220.,.4),(277.2,.28)],.5),a,0,.34);t=a+.3;S=[440.,554.4,659.3,831.,880.,1108.7]
    while t<D-1.:q=(t-a)%2.4/2.4;put(o,tone(1.,[(S[rng.integers(6)],1.),(S[rng.integers(6)]*2,.2)],4.4,.01),t,-.8+1.4*q,rng.uniform(.05,.14));t+=rng.exponential(.14)
    return o
def dog(D):
    o=np.zeros((int(D*sr),2));c=C['dog']
    for i in range(6):put(o,rustle(.8,1200,5600,14),.75+i*.36,rng.uniform(-.5,.5),.65);put(o,tone(1.4,[([392,440,523,587,659,784][i],1.),([392,440,523,587,659,784][i]*2,.2)],3.,.03),.95+i*.36,.3*(i%2*2-1),.16)
    m=int(3.4*sr);x=np.arange(m)/sr;f=225+14*np.sin(tau*.5*x)+6*np.sin(tau*2.1*x);ph=tau*np.cumsum(f)/sr;y=sum(np.sin(h*ph+h)/h**.8 for h in range(1,9))*np.sin(np.pi*x/3.4)**2;p=np.interp(x,[0,3.4],[-.9,.9]);k=int(.35*sr);e=min(m,len(o)-k);o[k:k+e]+=(np.stack([y*np.sqrt((1-p)/2),y*np.sqrt((1+p)/2)],1)*.11)[:e] # a bee goes by
    put(o,swell(2.8,[(174.6,.7),(261.6,.5),(349.2,.35)],.35),c[1]-.6,0,.32);a=c[2]+.2
    for i in range(38):f=[1046.5,1174.7,1318.5,1568.,1760.,2093.][rng.integers(6)];put(o,tone(.7,[(f,1.),(f*2.76,.18)],8.,.004),a+4.*i/38+rng.normal()*.03,rng.uniform(-.7,.7),rng.uniform(.06,.15))
    return o
def dome(D):
    n=int(D*sr);o=np.zeros((n,2));c=C['dome'];put(o,swell(4.4,[(98.,.9),(146.8,.6),(196.,.45),(293.7,.3),(587.3,.10)],.4),.4,0,.55);put(o,sweep(1.8,400,1700,700,.5,.6),.7,0,.35);a=c[2]+.35
    m=int(4.4*sr);x=np.arange(m)/sr;e=np.interp(x,[0,.3,2.6,4.4],[.2,1,.7,0])
    for s in(0,1):k=int(a*sr);q=min(m,n-k);o[k:k+q,s]+=((bp(noise(m),24,110)*2.1*(.4+.9*slow(m,4))+bp(noise(m),140,900)*.55*(.2+1.2*slow(m,11)))*e)[:q]
    for i in range(5):
        t=a+i*.59;put(o,crack(1.),t-.05,rng.uniform(-.5,.5),1.25);put(o,thump(66,28,1.2,4.5),t+1.15,rng.uniform(-.3,.3),1.3)
        for _ in range(22):put(o,ring(.05,[(rng.uniform(500,1700),90,.8),(rng.uniform(1900,4200),170,.4)],.1),t+1.05+rng.exponential(.5),rng.uniform(-.8,.8),rng.uniform(.05,.24))
    return o
def crack(g):x=T(.5);n=len(x);return (bp(noise(n),300,5200)*np.exp(-x*26)*(.3+slow(n,150))*1.4+ring(.5,[(210,14,.8),(470,22,.6),(1130,40,.4)],.04))*np.minimum(1,x*900)*g
def falls(D):
    n=int(D*sr);o=np.zeros((n,2));c=C['falls'];x=np.arange(n)/sr;a=c[2]-.9;e=np.interp(x,[0,.7,1.4,a,a+2.2,D],[.45,1,1,.95,.02,.015])
    for s in(0,1):o[:,s]+=(bp(noise(n),45,240)*1.0*(.7+.5*slow(n,3))+bp(noise(n),240,1500)*.62*(.75+.4*slow(n,9))+bp(noise(n),1500,8500)*.20*(.7+.5*slow(n,18)))*e
    t=a+1.3
    while t<D-.2:put(o,blip(rng.uniform(700,2100),rng.uniform(.04,.08)),t,rng.uniform(-.5,.5),rng.uniform(.10,.34));t+=rng.exponential(.16)
    return o
def rmsdb(x):return 10*np.log10((x**2).mean()+1e-12)
def enc(name,x,br):sf.write(f'tts/{name}_mix.wav',x,sr);subprocess.run(['ffmpeg','-y','-v','error','-i',f'tts/{name}_mix.wav','-ar','32000','-c:a','libmp3lame','-b:a',br,f'{name}.mp3'],check=True)
import sys
for f,lv,dk in((bear,.70,.45),(deer,.66,.42),(wood,.72,.34),(jay,.74,.40),(dipper,.70,.38),(trout,.76,.36),(frog,.72,.42),(oak,.70,.40),(pine,.74,.34),(snow,.66,.36),(dog,.62,.34),(dome,.80,.34),(falls,.70,.22)):
    if sys.argv[1:] and f.__name__ not in sys.argv[1:]:continue
    v,s=sf.read(f'tts/{f.__name__}.wav');v=resample_poly(v,147,80);v=hp(v,75);act=np.abs(v)>.02;v*=.14/np.sqrt((v[act]**2).mean());v=np.tanh(v*1.25)/1.25
    D=min(14.86,V0+len(v)/sr+1.4);m=verb(f(D),.16);m=np.stack([lp(m[:,c],10500) for c in(0,1)],1);n=len(m);m*=lv/np.abs(m[:int(3*sr)]).max();m=np.tanh(m*1.2)/1.2;end=V0+len(v)/sr;duck=env(n,[(0,1),(V0-.15,1),(V0+.35,dk),(end-.1,dk),(min(D-.35,end+.35),.8),(D-.25,.7),(D,0)])[:,None];m=m*duck
    vs=np.zeros((n,2));i=int(V0*sr);e=min(len(v),n-i);vs[i:i+e]=v[:e,None]*.95;mix=m*.8+verb(vs,.03);pk=np.abs(mix).max();mix=np.tanh(mix*(1.25/pk))*.93;enc(f.__name__,mix,'72k');q=slice(i,i+e);print(f'{f.__name__:6s} dur {D:.2f}  voice {rmsdb(vs[q]):.1f} dB  bed under it {rmsdb((m*.8)[q]):.1f}  effect before it {rmsdb((m*.8)[int(.2*sr):i]):.1f}')
if sys.argv[1:] and 'amb' not in sys.argv[1:]:sys.exit()
# ---------- ambience: the river, the falls far off, wind in the pines, and birds ----------
N=24*sr;fq=np.fft.rfftfreq(N,1/sr);t=np.arange(N)/N*tau;o=np.zeros((N,2));far=np.zeros((N,2))
def wrap(b,x,s,p,g):ix=(int(s*sr)+np.arange(len(x)))%N;np.add.at(b,ix,pan(x*g,p))
for c in(0,1):
    def band(a,b,s):sp=(rng.normal(size=len(fq))+1j*rng.normal(size=len(fq)))*np.exp(-((fq-a)/b)**2);y=np.fft.irfft(sp,N);return y/np.sqrt((y**2).mean())*s
    o[:,c]=band(110,80,.030)*(1+.3*np.sin(t*2+c*.6))+band(420,260,.017)*(1+.25*np.sin(t*5+c))+band(1500,900,.0070)*(1+.35*np.sin(t*7+.4))+band(3300,1500,.0042)*(1+.8*np.sin(t*2+1.3)+.3*np.sin(t*3))
for _ in range(900):f=rng.uniform(420,1700);wrap(o,blip(f,rng.uniform(.04,.09)),rng.uniform(0,24),rng.uniform(-.8,.8),.012*rng.lognormal(0,.7)) # water over stones
for s0 in(1.4,9.2,17.6): # hermit thrush: one long note, then a spiral
    p=rng.uniform(-.8,.8);b=rng.choice([2300,2700,3100]);wrap(far,fm(.42,[(0,b),(1,b)],((1,1.),),(0,0),.05,.08),s0,p,.040);[wrap(far,fm(.075,[(0,b*r),(1,b*r*1.08)],((1,1.),(1.5,.4))),s0+.47+i*.085,p,.034*(1-i*.08)) for i,r in enumerate((1.5,1.25,1.67,1.35,1.8,1.5,1.9))]
for s0 in(5.6,13.4,21.3): # chickadee
    p=rng.uniform(-.8,.8);[wrap(far,fm(d,[(0,f),(1,f*.97)],((1,1.),),(0,0),.02,.05),s0+q,p,.022) for f,q,d in((3750,0,.24),(3150,.32,.20),(3150,.60,.24))]
for k in range(11):wrap(far,lp(tock(800),2600),11.6+k*.062,.5,.05*(1-k*.05)) # a woodpecker, a long way off
long=np.stack([noise(int(2.6*sr)) for _ in(0,1)],1)*np.exp(-T(2.6)*1.9)[:,None];long=np.stack([bp(long[:,c],500,5200) for c in(0,1)],1);long/=np.sqrt((long**2).sum(0))
cv=lambda b,h:np.stack([np.fft.irfft(np.fft.rfft(b[:,c],N)*np.fft.rfft(h[:,c],N),N) for c in(0,1)],1)
o=o+far*.6+cv(far,long)*.55;y=np.concatenate([o,o[:sr]]);y*=.070/np.sqrt((y**2).mean());enc('amb',np.tanh(y),'64k');print('amb',round(len(y)/sr,1),'peak',round(float(np.abs(y).max()),2))
