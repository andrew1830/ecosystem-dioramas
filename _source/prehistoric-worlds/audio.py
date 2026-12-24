"""One sound effect per subject, timed to its animation and mixed under the narration, and a seamless loop of air for each period.
Nobody knows what these animals sounded like. The calls are built from low, closed-mouth rumbles like those of crocodiles and large birds."""
import numpy as np, soundfile as sf, subprocess, json, sys
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
sr=44100;rng=np.random.default_rng(21);tau=2*np.pi
T=lambda s:np.arange(int(s*sr))/sr
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,min(b,sr*.48)],'band',fs=sr,output='sos'),x)
def lp(x,a,o=2):return sosfilt(butter(o,a,'low',fs=sr,output='sos'),x)
def hp(x,a,o=2):return sosfilt(butter(o,a,'high',fs=sr,output='sos'),x)
noise=lambda n:rng.normal(size=n)
def slow(n,f):k=int(n/sr*f)+3;return np.interp(np.arange(n)/sr*f,np.arange(k),rng.uniform(size=k))
def pan(x,p):return np.stack([x*np.sqrt((1-p)/2),x*np.sqrt((1+p)/2)],1)
def put(b,x,t,p=0,g=1):
    i=int(max(0,t)*sr);x=x[:max(0,len(b)-i)]
    if len(x):b[i:i+len(x)]+=pan(x*g,p)
ir=np.stack([noise(int(1.5*sr)) for _ in(0,1)],1)*np.exp(-T(1.5)*4.6)[:,None];ir=np.stack([bp(ir[:,c],180,4200) for c in(0,1)],1);ir[:int(.012*sr)]*=.2;ir/=np.sqrt((ir**2).sum(0))
def verb(x,w):return x+w*np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1)
def env(d,*pts):return np.interp(T(d)/d,*zip(*pts))
def ring(d,parts,j=.05):x=T(d);return sum(a*np.sin(tau*f*rng.uniform(1-j,1+j)*x+rng.uniform(0,6))*np.exp(-x*k) for f,k,a in parts)
def thump(f0,f1,d,k):x=T(d);return np.sin(tau*(f1*x+(f0-f1)/k*(1-np.exp(-k*x))))*np.exp(-x*k*.55)*np.minimum(x*400,1)
def rush(d,f0,f1,f2,q=1.,pk=.4):
    n=int(d*sr);u=np.arange(n)/n;f=np.interp(u,[0,pk,1],[f0,f1,f2]);w=noise(n);y=np.zeros(n);bl=min(2048,n//4*2);h=np.hanning(bl)
    for i in range(0,n-bl,bl//4):c=f[i+bl//2];y[i:i+bl]+=bp(w[i:i+bl],max(40,c*(1-.42*q)),c*(1+.6*q))*h*.5
    return y*np.interp(u,[0,pk,1],[0,1,0])**1.2
def call(d,f,forms,rough=.35,sub=.4,breath=.25,e=((0,0),(.08,1),(.7,.85),(1,0)),trem=0,tr=24):
    """a throat: a buzzing source, wandering in pitch, through a few resonances"""
    n=int(d*sr);u=np.arange(n)/n;f0=np.interp(u,*zip(*f))*(1+.03*(slow(n,7)-.5)*2+rough*.10*(slow(n,45)-.5)*2);ph=np.cumsum(f0)/sr;s=2*(ph%1)-1;s=s+sub*(2*((ph*.5)%1)-1)+breath*noise(n)*(.5+.5*np.abs(s));s*=1-rough*.7*slow(n,38);y=np.zeros(n)
    for c,w,a in forms:
        c=np.atleast_1d(c)
        if len(c)==1:y+=bp(s,c[0]*(1-w/2),c[0]*(1+w/2))*a
        else:
            bl=4096;h=np.hanning(bl);z=np.concatenate([s,np.zeros(bl)]);o=np.zeros(n+bl)
            for i in range(0,n,bl//4):q=np.interp(min(1,i/n),np.linspace(0,1,len(c)),c);o[i:i+bl]+=bp(z[i:i+bl],q*(1-w/2),q*(1+w/2))*h*.5
            y+=o[:n]*a
    if trem:y*=1-trem*(.5+.5*np.sin(tau*tr*np.arange(n)/sr))
    y*=np.interp(u,*zip(*e));return y/(np.abs(y).max()+1e-9)
def step_(g=1.,f=70):return (thump(f*1.6,f*.7,.28,20)+.30*np.pad(bp(noise(int(.09*sr)),300,2600)*np.exp(-T(.09)*48),(0,int(.28*sr)-int(.09*sr))))*g
def rustle(d,a=1800,b=8000,k=9):n=int(d*sr);return bp(noise(n),a,b)*slow(n,k)**2.2*np.hanning(n)**.5
def crunch(g=1.,lo=700):
    n=int(.40*sr);x=np.arange(n)/sr;y=bp(noise(n),lo,5200)*np.exp(-x*26)*.6*(.3+.7*slow(n,110))+np.pad(thump(230,90,.34,22),(0,n-int(.34*sr)))*.9
    for _ in range(26):
        t=int(abs(rng.normal())*.055*sr);z=ring(.04,[(rng.uniform(800,2100),120,.8),(rng.uniform(2300,4600),190,.6)],.1);m=min(len(z),n-t)
        if m>0:y[t:t+m]+=z[:m]*rng.uniform(.2,1.)
    return y*g
def snap(g=1.):return g*(ring(.10,[(780,60,.8),(1650,85,.8),(3100,130,.5)])+.8*np.pad(hp(noise(int(.02*sr)),1500)*np.exp(-T(.02)*260),(0,int(.10*sr)-int(.02*sr)))+.7*thump(190,90,.10,40))
def splash(d=.8,g=1.):n=int(d*sr);x=np.arange(n)/sr;y=bp(noise(n),500,6500)*np.exp(-x*6)*(.3+.9*slow(n,50))*np.minimum(x*70,1);h=thump(150,60,.25,18)[:n];y[:len(h)]+=.5*h;return g*y
def bub(g=1.):x=T(rng.uniform(.05,.12));f=rng.uniform(240,760);return g*np.sin(tau*f*(x+3.2*x*x))*np.exp(-x*38)*np.minimum(x*500,1)
def wind(n,a=220,b=900,k=.7):return bp(noise(n),a,b)*(.25+1.1*slow(n,k)**1.5)
V0=2.6;SC=json.load(open('script.json'));C={k:[V0+x for x in v] for k,v in SC['cues'].items()}
def buf(D):return np.zeros((int(D*sr),2))
def dime(D):
    o=buf(D);put(o,call(1.9,((0,62),(.3,88),(1,50)),((( 320,620,360),.7,1.),((1100,1500,1000),.5,.45),(2600,.6,.18)),.6,.5,.6),.85,.1,1.);put(o,bp(noise(int(1.6*sr)),900,4200)*env(1.6,(0,0),(.3,1),(1,0))*.5,1.15,.1,.5);put(o,snap(.35),3.05,.15)
    for t in(3.6,4.5,5.6,7.2):put(o,step_(.5,60),t,rng.uniform(-.3,.3))
    put(o,rustle(4.5,600,3000,3)*.35,4.2,-.2);return o
def eryops(D):
    o=buf(D);put(o,rush(.45,300,1500,500,1.,.7),.60,.1,1.);put(o,snap(1.),1.0,.15,1.1);put(o,splash(.8,.9),1.02,.2);G=C['eryops'][1]
    for t in np.arange(1.25,2.5,.16):put(o,splash(.12,.35),t+rng.uniform(-.03,.03),.2)
    for i,q in enumerate((G+.15,G+1.35,G+2.6)):put(o,call(.42,((0,95),(.4,70),(1,46)),(((420,300),.6,1.),(900,.5,.3)),.3,.3,.4),q-.12,.05,.95);put(o,thump(120,48,.4,14),q+.02,0,1.1);put(o,bub(.8),q+.16,.1)
    return o
def diplo(D):
    o=buf(D)
    for t in np.arange(.5,8.5,.44):put(o,rush(.62,170,rng.uniform(420,760),190,1.,.45),t,.5*np.sin(t*2),.9*np.interp(t,[.5,1.5,6,8.5],[.5,1,.8,.1]))
    for _ in range(75):put(o,bub(rng.uniform(.1,.6)),rng.uniform(.4,9),rng.uniform(-.7,.7))
    A=C['diplo'][2];put(o,call(1.3,((0,58),(.4,72),(1,46)),(((300,480,300),.7,1.),(1000,.5,.3)),.6,.5,.4),A+.2,-.7,.55);put(o,crunch(.7),A+1.7,-.6);put(o,crunch(.5),A+2.3,-.6);return o
def cala(D):
    o=buf(D);n=len(o)
    for c in(0,1):o[:,c]+=hp(wind(n,1500,7000,.8),1200)*1.6+wind(n,180,600,.6)*.8
    P=[196,220,261.6,293.7,349.2,392]
    for t in(.6,1.1,1.45,2.2,C['cala'][1]+.2,C['cala'][1]+.65,C['cala'][1]+1.05,C['cala'][1]+1.9,C['cala'][2]+.9):f=P[rng.integers(6)];put(o,ring(.6,[(f,9,1.),(f*2.76,17,.4),(f*5.4,30,.16)],.004)*np.minimum(T(.6)*900,1),t,rng.uniform(-.6,.6),rng.uniform(.9,1.5))
    return o
def chirp(f,d=.16,up=1.35):return call(d,((0,f),(.45,f*up),(1,f*.8)),(((f*2,f*2.6,f*1.8),.7,1.),(f*4.2,.5,.4)),.25,.1,.2,((0,0),(.12,1),(.6,.8),(1,0)))
def coelo(D):
    o=buf(D)
    for t,f,p,g in((.40,520,.4,1.),(.62,560,.4,.9),(.95,640,-.2,.7),(1.15,600,-.5,.7),(1.5,700,.3,1.),(1.62,610,.2,.6),(2.3,560,-.5,.5),(4.4,540,.5,.5),(6.9,520,-.4,.4)):put(o,chirp(f),t,p,g)
    for k in range(3):
        t=.9+k*.09
        while t<8.2:a=np.interp(t,[.9,1.6,5.2,8.2],[.3,1,.9,.15]);put(o,step_(.42*a,120),t,.8*np.sin(t*1.5+k*.7));put(o,rustle(.10,1500,6000,30)*.35*a,t+.02,.8*np.sin(t*1.5+k*.7));t+=np.interp(t,[.9,1.6,5.2,8.2],[.30,.185,.20,.34])*rng.uniform(.93,1.07)
    return o
def desma(D):
    o=buf(D)
    for t in np.arange(.5,3.1,.105):put(o,ring(.05,[(rng.uniform(700,1300),90,.7),(rng.uniform(1900,2900),140,.5)]),t+rng.uniform(-.02,.02),rng.uniform(-.4,.4),.45*np.sin(np.pi*(t-.5)/2.6)+.1)
    put(o,call(.8,((0,78),(.5,92),(1,60)),(((380,520,340),.7,1.),(1200,.5,.3)),.6,.4,.5),1.0,.2,.8)
    t=4.6
    while t<D-.6:put(o,bp(noise(int(.16*sr)),500,2600)*np.hanning(int(.16*sr)),t,.35,.8);put(o,rustle(.22,1200,6000,30)*.6,t+.06,.3);t+=rng.uniform(.26,.52)
    return o
def placer(D):
    o=buf(D);put(o,call(1.1,((0,52),(.4,66),(1,44)),(((260,380,250),.7,1.),(820,.5,.35)),.7,.6,.4),.35,.1,1.)
    A=C['placer'][1]-.6
    for s,e in((1.0,2.6),(A+.6,A+3.8)):
        t=s
        while t<e:put(o,step_(.8,64),t,.3);put(o,bp(noise(int(.35*sr)),350,3400)*env(.35,(0,0),(.2,1),(1,0))*slow(int(.35*sr),60),t+.05,.3,.9);put(o,ring(.06,[(1500,110,.5),(2600,150,.4)]),t+rng.uniform(.05,.2),.35,.35);t+=rng.uniform(.34,.5)
    return o
def arau(D):
    o=buf(D);n=len(o)
    for c in(0,1):o[:,c]+=wind(n,260,1100,.45)*1.5+hp(wind(n,2500,8000,.7),2000)*.7
    for t in(1.6,2.7,5.1):x=T(.9);put(o,call(.9,((0,46),(.5,58),(1,40)),((( 420,560,380),.3,1.),(980,.2,.5)),.9,.2,.1)*np.clip(slow(len(x),26)-.35,0,1)*1.5,t,rng.uniform(-.4,.4),.6)
    A=C['arau'][1];put(o,rush(2.8,90,420,120,1.2,.4),A-.3,-.2,1.6);put(o,thump(70,34,1.2,5),A+.4,0,1.2);P=[523.3,659.3,784,987.8,1174.7,1318.5,1568,1975.5]
    for _ in range(46):t=A+1.0+rng.beta(1.6,2.2)*3.4;put(o,ring(.9,[(P[rng.integers(8)]*2,7,.8),(P[rng.integers(8)]*4.02,13,.35)],.002)*np.minimum(T(.9)*500,1),t,rng.uniform(-.85,.85),rng.uniform(.05,.22))
    return o
def brach(D):
    o=buf(D);put(o,call(2.6,((0,38),(.35,56),(.7,50),(1,34)),(((190,320,210),.7,1.),((520,760,480),.5,.4),(1500,.5,.08)),.35,.7,.15,((0,0),(.18,1),(.75,.8),(1,0))),.35,.1,1.3)
    for t in(3.1,3.75,4.4,5.05,5.7,6.6,7.4):put(o,rustle(.34,900,7000,26)*1.1,t,.35);put(o,crunch(.20,1500),t+.12,.35)
    put(o,call(2.2,((0,36),(.4,48),(1,32)),(((180,280,190),.7,1.),(640,.5,.25)),.35,.7,.15,((0,0),(.2,1),(.7,.8),(1,0))),C['brach'][1]+1.,-.6,.55);return o
def swing(d=.55,g=1.):return g*rush(d,130,900,160,1.1,.62)
def stego(D):
    o=buf(D);put(o,call(.9,((0,58),(.3,74),(1,50)),(((300,460,280),.7,1.),(1000,.5,.35)),.6,.5,.4),.2,-.4,.9)
    for q in(1.15,2.0,C['stego'][2]+.9):put(o,swing(.62,1.6),q-.36,.5);put(o,ring(.12,[(520,40,.5),(1240,60,.4)]),q+.03,.55,.35)
    A=C['stego'][1];put(o,crunch(.9),A+2.25,.5);put(o,thump(110,46,.5,10),A+2.25,.4,1.1);put(o,crunch(.8),C['stego'][2]+.92,.5);return o
def roar(d,f,g=1.,big=1.,r=.7):return g*(call(d,((0,f*.8),(.22,f*1.45),(.6,f*1.25),(1,f*.6)),(((330*big,760*big,300*big),.75,1.),((950*big,1750*big,800*big),.5,.65),((2500*big,3300*big,2200*big),.4,.25)),r,.6,.55,((0,0),(.10,1),(.62,.9),(1,0)))+.45*call(d,((0,f*.4),(.3,f*.62),(1,f*.3)),(((110,170,100),.8,1.),),.4,.5,.2))
def allo(D):
    o=buf(D);put(o,roar(1.75,92,1.,1.12),.45,-.1,1.);H=(C['allo'][0]+3.4,C['allo'][0]+6.0)
    for q in H:put(o,call(1.0,((0,70),(.7,105),(1,120)),(((420,700,900),.6,1.),(2100,.5,.3)),.7,.4,.8),q-1.1,-.1,.55);put(o,swing(.30,1.5),q-.18,-.2);put(o,snap(1.2),q+.05,-.2);put(o,thump(150,60,.35,16),q+.05,-.1,.9)
    return o
def flora(D):
    o=buf(D);n=len(o)
    for c in(0,1):o[:,c]+=hp(wind(n,2200,9000,1.1),1800)*1.5
    for t in(.5,1.4,2.2,4.1,6.6,9.1):put(o,rustle(.8,1800,9000,14)*1.0,t,rng.uniform(-.7,.7))
    x=T(3.2);f=190+22*np.sin(tau*.8*x)+14*slow(len(x),4);bz=np.sign(np.sin(tau*np.cumsum(f)/sr))*.4+np.sin(tau*np.cumsum(f*2)/sr);y=bp(bz,300,2600)*env(3.2,(0,0),(.35,1),(.6,.7),(1,0));p=np.linspace(-.9,.9,len(x));k=int(.9*sr);o[k:k+len(x)]+=np.stack([y*np.sqrt((1-p)/2),y*np.sqrt((1+p)/2)],1)*.30
    t=.3
    while t<D-.4:put(o,np.sin(tau*4300*T(.03))*np.hanning(int(.03*sr)),t,-.7,.07);t+=.075 if rng.random()<.8 else rng.uniform(.5,1.1)
    return o
def spino(D):
    o=buf(D);put(o,call(1.3,((0,44),(.35,60),(1,36)),(((220,360,200),.7,1.),((700,950,650),.5,.35)),.75,.6,.35),.3,.2,1.1);put(o,splash(.9,.8),.55,0)
    t=1.0
    while t<D-1.:g=np.interp(t,[1.,2.,9.,13],[.5,1.,.85,.4]);put(o,rush(1.05,110,rng.uniform(380,620),130,1.1,.45),t,-.5,1.7*g);put(o,splash(.5,.30*g),t+.42,-.55);[put(o,bub(.25*g),t+rng.uniform(.2,.9),rng.uniform(-.8,.2)) for _ in range(3)];t+=np.interp(t,[1,2,9,13],[1.1,.92,.98,1.5])
    return o
def carch(D):
    o=buf(D);put(o,roar(2.0,78,1.,.95,.75),.4,.1,1.);put(o,call(3.0,((0,40),(.3,52),(1,36)),(((200,300,190),.7,1.),(760,.5,.3)),.85,.6,.3,((0,0),(.2,1),(.7,.7),(1,0)),.5,17),C['carch'][1]-.2,.1,.85);put(o,snap(.7),C['carch'][1]+4.4,.1);return o
def alan(D):
    o=buf(D)
    for t,f in((.50,300),(1.50,340),(8.2,280)):put(o,call(.62,((0,f),(.3,f*1.7),(1,f*1.05)),(((f*2.2,f*3.4,f*2.),.7,1.),(f*6,.5,.45)),.75,.25,.4),t,rng.uniform(-.4,.4),.8 if t<3 else .35)
    t=.35
    while t<5.2:put(o,rush(.62,90,420,110,1.2,.35),t,.4*np.sin(t),1.9*np.interp(t,[.3,3.5,5.2],[1,.9,.35]));put(o,thump(75,38,.25,16),t+.18,0,.6);t+=1.366/1.
    n=len(o)
    for c in(0,1):o[:,c]+=wind(n,350,1500,.6)*1.0
    return o
def weich(D):
    o=buf(D);n=len(o)
    for c in(0,1):o[:,c]+=hp(wind(n,1800,8000,.7),1400)*.9
    for t in np.arange(.3,D-1,1.35):put(o,rush(1.1,180,rng.uniform(420,700),220,1.,.5),t+rng.uniform(-.1,.1),rng.uniform(-.6,.6),.9)
    for _ in range(60):put(o,bub(rng.uniform(.08,.5)),rng.uniform(.2,D-1),rng.uniform(-.8,.8))
    for t in(1.3,1.62,1.94,5.4,5.7,9.0,9.3):put(o,call(.20,((0,150),(.5,175),(1,140)),((620,.5,1.),(1300,.4,.5)),.5,.2,.1,trem=.8,tr=46),t,-.7,.35)
    return o
def rex(D):
    o=buf(D);put(o,roar(2.3,58,1.,.82,.8),.30,.1,1.25);put(o,thump(58,26,1.6,3),.45,0,1.1);K=[C['rex'][1]+.5,C['rex'][1]+1.15,C['rex'][1]+1.8]
    for i,q in enumerate(K):put(o,crunch(1.3+.2*i,500),q-.02,.1);put(o,thump(130,48,.5,12),q,.1,1.3);put(o,ring(.10,[(620,50,.8),(1480,75,.6),(2600,110,.4)]),q,.1,.7)
    put(o,step_(1.2,46),2.75,-.1);put(o,call(1.6,((0,34),(.4,44),(1,30)),(((150,230,140),.7,1.),(560,.5,.3)),.85,.6,.3,trem=.5,tr=15),K[-1]+.6,.1,.6);return o
def trice(D):
    o=buf(D);put(o,call(1.35,((0,66),(.35,96),(1,54)),(((300,560,290),.7,1.),((900,1250,820),.5,.45)),.6,.5,.4),.35,-.1,1.)
    for t in np.arange(2.15,4.7,.967):put(o,bp(noise(int(.42*sr)),260,2600)*env(.42,(0,0),(.25,1),(1,0))*slow(int(.42*sr),70),t,-.2,1.2);put(o,step_(.7,62),t+.42,-.2)
    J=[C['trice'][1]+1.6,C['trice'][1]+3.3]
    for q in[1.0]+J:put(o,swing(.5,1.1),q-.1,-.3)
    for q in J:put(o,ring(.35,[(410,16,.9),(930,24,.7),(1720,36,.4)],.02),q+.12,-.4,1.0);put(o,thump(140,60,.35,16),q+.12,-.3,1.)
    return o
def anky(D):
    o=buf(D);W=[1.0,2.0,C['anky'][1]+1.5,C['anky'][1]+2.6]
    for i,q in enumerate(W):put(o,swing(.85,2.2),q-.56,.5 if i%2 else -.4);put(o,rustle(.4,900,5000,20)*.6,q-.1,.2)
    put(o,thump(90,34,.9,7),W[3]+.06,.3,1.8);put(o,crunch(1.1,500),W[3]+.06,.3);put(o,call(.8,((0,56),(.4,70),(1,46)),(((280,420,260),.7,1.),(900,.5,.3)),.65,.5,.4),2.55,-.3,.6);return o
def swell(d,fs,up=.5):x=T(d);e=np.interp(x/d,[0,up,1],[0,1,0])**1.5;return sum(a*np.sin(tau*f*x*(1+.0015*np.sin(tau*.7*x+i))+i*1.3) for i,(f,a) in enumerate(fs))*e
def magn(D):
    o=buf(D);n=len(o);put(o,swell(4.6,[(174.6,.7),(261.6,.6),(349.2,.5),(440.,.42),(523.3,.35),(784.,.18)],.45),.1,0,.42);P=[523.3,587.3,698.5,784,880,1046.5]
    for t in np.sort(rng.uniform(.4,3.4,22)):put(o,ring(1.1,[(P[rng.integers(6)],4.5,1.),(P[rng.integers(6)]*2,8,.3)],.002)*np.minimum(T(1.1)*90,1),t,rng.uniform(-.7,.7),rng.uniform(.05,.16))
    for _ in range(9):put(o,rustle(.35,2500,9000,20)*.5,rng.uniform(.3,3.2),rng.uniform(-.5,.5))
    x=T(3.0);f=118+16*slow(len(x),5);y=bp(2*((np.cumsum(f)/sr)%1)-1,180,1500)*env(3.0,(0,0),(.4,1),(.8,.8),(1,0));put(o,y,C['magn'][1]-.4,.2,.42)
    t=C['magn'][1]+2.8
    while t<D-.8:put(o,ring(.02,[(rng.uniform(2500,4500),260,1.)],.1),t,.2,.12);t+=rng.uniform(.05,.12)
    for c in(0,1):o[:,c]+=hp(wind(n,1800,7000,.7),1500)*.35
    return o
def rmsdb(x):return 10*np.log10((x**2).mean()+1e-12)
def enc(name,x,br):sf.write(f'tts/{name}_mix.wav',x,sr);subprocess.run(['ffmpeg','-y','-v','error','-i',f'tts/{name}_mix.wav','-ar','32000','-c:a','libmp3lame','-b:a',br,f'{name}.mp3'],check=True)
LV=dict(dime=.74,eryops=.76,diplo=.70,cala=.62,coelo=.66,desma=.66,placer=.76,arau=.66,brach=.78,stego=.78,allo=.82,flora=.58,spino=.76,carch=.82,alan=.72,weich=.62,rex=.90,trice=.80,anky=.80,magn=.62)
if len(sys.argv)<2 or sys.argv[1]!='amb':
  for k,lv in LV.items():
    if sys.argv[1:] and k not in sys.argv[1:]:continue
    v,s=sf.read(f'tts/{k}.wav');v=resample_poly(v,147,80);v=hp(v,75);a=np.abs(v)>.02;v*=.14/np.sqrt((v[a]**2).mean());v=np.tanh(v*1.25)/1.25;D=min(14.9,V0+len(v)/sr+1.1);m=verb(globals()[k](D),.30);n=len(m);m*=lv/np.abs(m[:int(2.9*sr)]).max();m=np.tanh(m*1.2)/1.2
    # keep the effect well under the voice, by the same margin for every subject
    i=int(V0*sr);q=slice(i,min(n,i+len(v)));under=rmsdb(m[q]);vv=np.zeros((n,2));w=v[:n-i];vv[i:i+len(w)]=w[:,None]*.95;tgt=rmsdb(vv[q])-13.5;dk=min(.95,10**((tgt-under)/20));t=np.arange(n)/sr;m*=np.interp(t,[0,V0-.15,V0+.30,D-1.1,D-.5,D],[1,1,dk,dk,dk*.8,0])[:,None]
    mix=m*.85+verb(vv,.04);mix=np.tanh(mix*(1.22/np.abs(mix).max()))*.93;enc(k,mix,'56k');print(f'{k:7s} {D:.2f}s  voice {rmsdb(vv[q]):.1f}  bed under it {rmsdb((m*.85)[q]):.1f}  effect before it {rmsdb((m*.85)[int(.2*sr):i]):.1f} dB')
# ---------- air: sixteen-second loops that join without a seam ----------
N=16*sr;fq=np.fft.rfftfreq(N,1/sr);tt=np.arange(N)/N*tau
def band(a,b,s):sp=(rng.normal(size=len(fq))+1j*rng.normal(size=len(fq)))*np.exp(-((fq-a)/b)**2);y=np.fft.irfft(sp,N);return y/np.sqrt((y**2).mean())*s
def wrap(b,x,s,p,g):ix=(int(s*sr)+np.arange(len(x)))%N;np.add.at(b,ix,pan(x*g,p))
def cv(b):h=np.zeros((N,2));h[:len(ir)]=ir;return np.stack([np.fft.irfft(np.fft.rfft(b[:,c])*np.fft.rfft(h[:,c]),N) for c in(0,1)],1)
def air(e):
    o=np.zeros((N,2));far=np.zeros((N,2))
    W=[(260,150,.050,2),(420,260,.030,2),(700,420,.034,2),(300,180,.022,2),(380,240,.026,2)][e];Lf=[(5200,2500,.004),(5600,2500,.009),(4800,2300,.013),(5600,2600,.008),(5200,2500,.008)][e]
    for c in(0,1):o[:,c]=band(W[0],W[1],W[2])*(1+.55*np.sin(tt*W[3]+c*.6+e)+.3*np.sin(tt*5+1))+band(*Lf)*(1+.7*np.sin(tt*2+.8+c*.5+e)+.3*np.sin(tt*7))
    def crick(f,p,g,per,k,s0):
        t=s0
        while t<16+s0-.3:
            for i in range(k):x=T(.022);wrap(o,np.sin(tau*f*x)*np.hanning(len(x)),t+i*.034,p,g*rng.uniform(.8,1.1))
            t+=16/round(16/per)
    if e==0:
        for _ in range(46):x=T(.02);wrap(o,hp(noise(len(x)),2500)*np.exp(-x*400),rng.uniform(0,16),rng.uniform(-.9,.9),.008*rng.uniform(.3,1.4))
        wrap(far,call(1.8,((0,46),(.4,60),(1,38)),(((240,380,220),.7,1.),),.6,.5,.3),6.,-.6,.045)
    if e==1:
        crick(4100,-.7,.014,1.0,5,.1);crick(3500,.6,.010,.8,4,.4)
        for t,f in((3.,520),(3.3,560),(10.6,480),(10.9,540),(11.15,500)):wrap(far,chirp(f,.2),t,.6,.030)
        wrap(far,call(1.6,((0,80),(.4,118),(1,70)),(((340,560,300),.7,1.),),.4,.4,.3),7.5,-.7,.040)
    if e==2:
        crick(4600,.7,.007,1.33,3,.2);wrap(far,call(3.2,((0,40),(.4,58),(1,36)),(((200,330,210),.7,1.),(620,.5,.3)),.3,.7,.12,((0,0),(.2,1),(.7,.8),(1,0))),4.2,-.5,.075);wrap(far,call(2.6,((0,48),(.4,66),(1,42)),(((230,380,240),.7,1.),),.3,.7,.12,((0,0),(.2,1),(.7,.8),(1,0))),11.4,.7,.045)
        for t in(2.2,8.9,14.):wrap(o,rustle(1.2,1500,8000,9),t,rng.uniform(-.7,.7),.020)
    if e==3:
        for t in np.arange(0,16,1.6):wrap(o,rush(1.4,160,rng.uniform(380,640),190,1.,.5),t+rng.uniform(-.15,.15),rng.uniform(-.7,.7),.085)
        for _ in range(70):wrap(o,bub(),rng.uniform(0,16),rng.uniform(-.9,.9),.012*rng.uniform(.2,1.2))
        crick(5200,-.6,.008,.67,4,.3);wrap(far,call(.7,((0,320),(.3,520),(1,330)),(((900,1300,800),.7,1.),),.7,.2,.4),9.2,.5,.026)
    if e==4:
        crick(3900,.65,.016,.8,6,.0);crick(4400,-.7,.012,1.0,5,.35);crick(3300,.1,.007,1.6,8,.7);wrap(far,band(48,26,1.)[:int(5*sr)]*np.hanning(int(5*sr)),6.,.2,.05)
        for t,f in((2.4,900),(2.62,1050),(2.8,980),(12.3,940),(12.5,1100)):wrap(far,chirp(f,.13,1.2),t,-.6,.020)
        wrap(far,call(2.2,((0,36),(.4,50),(1,32)),(((180,280,170),.7,1.),),.7,.6,.3),9.6,-.7,.055)
    o=o+cv(o)*.18+far*.3+cv(far)*1.;y=np.concatenate([o,o[:sr]]);y*=.060/np.sqrt((y**2).mean());enc(f'amb{e}',np.tanh(y),'48k');print('amb',e,round(len(y)/sr,1),'peak',round(float(np.abs(y).max()),2))
if not sys.argv[1:] or sys.argv[1]=='amb':
    for e in range(5):air(e)
