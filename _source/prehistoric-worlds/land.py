"""Five landscapes on one round base: heights, painted ground, and where every plant stands."""
import numpy as np, json, math, cv2, os
import common as K
from common import hexc, sm, mix, unit
from noise import fbm, gn
from numba import njit, prange
LAY=json.load(open('layout.json'));N=256;S=640;E=2.0;R=1.945
def field(n):a=(np.arange(n)+.5)/n*2*E-E;x,z=np.meshgrid(a,a);return x,z
def F(x,z,s,o=4,sd=0.):P=np.stack([x.ravel(),np.full(x.size,sd*1.37),z.ravel()],1);return K.nz(P,s,o,sd).reshape(x.shape)
def bump(x,z,cx,cz,rx,rz,a=0.,p=2):c,s=math.cos(a),math.sin(a);u=(x-cx)*c+(z-cz)*s;v=-(x-cx)*s+(z-cz)*c;return np.exp(-((np.abs(u/rx))**p+(np.abs(v/rz))**p))
def pond(h,x,z,cx,cz,rx,rz,lvl,dep,n,a=0.):
    c,s=math.cos(a),math.sin(a);u=(x-cx)*c+(z-cz)*s;v=-(x-cx)*s+(z-cz)*c;d=np.sqrt((u/rx)**2+(v/rz)**2)+n;t=sm(1.45,.70,d);return h*(1-t)+(lvl-dep*sm(1.03,.45,d)+.018*sm(.9,1.15,d))*t
def height(e,x,z):
    n1=F(x,z,.9,3,e*7+1);n2=F(x,z,3.2,4,e*7+2);n3=F(x,z,11,3,e*7+3);L=LAY['level'][e]
    if e==0:
        h=.105+.05*n1+.022*n2+.007*n3;m=bump(x,z,1.02,-1.18,.50,.40,.35,4)*.62+bump(x,z,.42,-1.55,.34,.28,0,4)*.42+bump(x,z,-1.45,-1.05,.30,.36,0,4)*.30;m=m*(1+.22*n2);st=.105;q=m/st;m=st*(np.floor(q)+sm(.45,.95,q-np.floor(q)));h=h+m*(m>.01)
        h=pond(h,x,z,.62,1.22,.92,.42,L,.13,.20*n1+.10*n2,-.10)
    elif e==1:
        h=.085+.045*n1+.020*n2+.006*n3;m=bump(x,z,-1.35,-1.02,.52,.44,.4,2.4)*.52+bump(x,z,1.50,-.72,.34,.42,0,2.4)*.34+bump(x,z,.30,-1.66,.55,.26,0,2.4)*.34;g=np.abs(F(x,z,4.2,3,31.));h=h+m*(1-.55*np.clip(g*1.8,0,.8));h=pond(h,x,z,.92,1.46,.80,.36,L,.12,.22*n1+.10*n2,-.42)
    elif e==2:
        h=.085+.06*n1+.022*n2+.006*n3+bump(x,z,-.2,-1.75,1.6,.55,0,2)*.20;h=pond(h,x,z,.12,1.66,.60,.26,L,.10,.20*n1+.12*n2,.05)
    elif e==3:
        b=z+.10*np.sin(x*2.1+.4)+.13*n1;t=sm(-.02,-.52,b);h=(L-.40)*(1-t)+(L+.105+.05*n1+.02*n2+.006*n3)*t;h=h+.09*sm(-.95,-1.7,z);h=h+bump(x,z,1.62,.18,.34,.50,.2,3)*.40;h=h+(1-t)*(.03*n2+.012*n3)
    else:
        h=.085+.05*n1+.024*n2+.008*n3+bump(x,z,.9,-1.62,1.0,.5,0,2)*.22+bump(x,z,-1.5,-1.0,.5,.5,0,2)*.12;h=pond(h,x,z,-.18,1.62,.92,.30,L,.11,.18*n1+.10*n2,.04)
    # level standing room under each animal
    for a in LAY['animals']:
        if a['era']!=e or a['id'] in('alan','spino','diplo'):continue
        px,pz=a['p'];c,s=math.cos(a['yaw']),-math.sin(a['yaw'])
        if 'loop' in a:
            r=np.hypot(x-px,z-pz);w=np.exp(-((r-a['loop']*.55)/(a['loop']*.62))**4);h=h*(1-w)+(.085+.012*n2)*w;continue
        w=bump(x,z,px+c*.05,pz+s*.05,.52*a['s']+.10,.30*a['s']+.10,math.atan2(s,c),4);h=h*(1-w)+(.092+.014*n2+.006*n3)*w
    return h
def paint(e,x,z,h):
    n1=F(x,z,1.6,4,e*9+50);n2=F(x,z,6.,4,e*9+51);n3=F(x,z,24.,3,e*9+52);g=np.hypot(*np.gradient(h,2*E/S));L=LAY['level'][e];wet=sm(.075,.008,h-L+n2*.03);up=h-L;C=lambda c:np.tile(hexc(c),x.shape+(1,))
    bl=cv2.GaussianBlur(h.astype(np.float32),(0,0),14);cav=np.clip((h-bl)*9,-.35,.25);crk=np.abs(F(x,z,7.5,2,e*9+53));crk2=np.abs(F(x,z,15.,2,e*9+54))
    if e==0:
        b=mix(mix(C('#a9552f'),C('#c4764a'),sm(-.3,.3,n1)),C('#86401f'),sm(.05,.35,n2)*.6);cr=sm(.030,.004,crk)*sm(.3,.0,g)*.75+sm(.022,.004,crk2)*sm(.3,.0,g)*.4;b=mix(b,C('#5b2815'),cr*(1-wet));bands=.5+.5*np.sin(h*60+n1*1.2);b=mix(b,mix(C('#8d3f22'),C('#d8a071'),bands),sm(.35,1.1,g)*.8);b=mix(b,C('#6d7337'),sm(.12,.42,n1+n2*.5)*sm(.5,.1,g)*.38);b=mix(b,C('#4c2415'),wet*.85)
    elif e==1:
        b=mix(mix(C('#8a7263'),C('#a58d76'),sm(-.3,.3,n1)),C('#6a5a50'),sm(.05,.35,n2)*.5);k=(h+.018*n1)*19;f=k-np.floor(k);i=np.floor(k).astype(int)%6;pal=np.array([hexc(q) for q in('#8b5a63','#c2b0a0','#6f6a7c','#a4574a','#d3c3ad','#7d6d78')]);bd=pal[i]*(1-sm(.75,1,f))[...,None]+pal[(i+1)%6]*sm(.75,1,f)[...,None];b=mix(b,bd,sm(.17,.27,h+n2*.02)*.95);b=mix(b,C('#66743a'),sm(-.10,.25,n1+n2*.6)*sm(.27,.15,h)*.72);b=mix(b,C('#46382f'),wet*.85)
    elif e==2:
        b=mix(mix(C('#8c7b4d'),C('#a8945c'),sm(-.3,.3,n1)),C('#6c5c39'),sm(.0,.35,n2)*.55);b=mix(b,C('#5f7a33'),sm(-.28,.12,n1+n2*.7)*.80);b=mix(b,C('#87963f'),sm(.10,.4,n2)*.4);b=mix(b,C('#4b3d28'),wet*.85)
    elif e==3:
        b=mix(mix(C('#b99e72'),C('#d0b98d'),sm(-.3,.3,n1)),C('#94784f'),sm(.05,.35,n2)*.45);b=mix(b,C('#5c7440'),sm(-.10,.25,n1+n2*.6)*sm(.06,.14,up)*.72);b=mix(b,C('#76644a'),wet*.80);b=mix(b,mix(C('#6b6a4a'),C('#8a8259'),sm(-.2,.3,n2)),sm(.02,-.12,up)*.75)
    else:
        b=mix(mix(C('#5d4a35'),C('#756045'),sm(-.3,.3,n1)),C('#43352a'),sm(.05,.35,n2)*.6);b=mix(b,C('#4e6a2e'),sm(-.18,.16,n1+n2*.7)*.72);b=mix(b,C('#8a6a3c'),sm(.62,.80,F(x,z,34.,2,77.)*1.7+.5)*.55);b=mix(b,C('#33281f'),wet*.85)
    b=b*(1+n2*.16+n3*.26+cav)[...,None];return np.clip(b,0,1),np.clip(wet,0,1)
B={ # plant: rows of x, z, size, turn
0:dict(cala1=[(-1.12,-.62,2.30,.3),(-.78,-1.10,2.62,1.7),(-1.52,-.28,1.90,2.9),(-1.30,-1.02,2.15,4.1),(-.28,-1.52,2.35,5.2),(-1.72,.30,1.35,.9)],walch=[(1.52,-.35,1.55,.4),(.78,-.98,1.95,2.2),(1.30,-.98,1.65,4.4),(.20,-1.28,1.75,1.1)]),
1:dict(arau1=[(1.66,-.38,2.15,.4),(-.98,-1.05,2.52,2.0),(.05,-1.38,2.66,3.3),(1.12,-1.18,2.36,4.7),(-1.58,-.50,2.05,5.6)],log1=[(-.02,-.70,1.05,.35)],tfern=[(-.45,-1.20,1.0,1.),(1.70,.22,.80,3.),(-1.72,.28,.80,2.)],cycad2=[(.80,.10,.62,.5),(1.62,.62,.52,2.),(-1.30,.40,.50,1.),(.50,-.98,.70,4.)],gink=[(-.62,-1.55,1.7,1.)]),
2:dict(con1=[(-1.38,-.92,2.45,.2),(.42,-1.52,2.35,2.),(1.52,-.62,2.32,4.)],con2=[(-.72,-1.45,2.70,1.),(1.02,-1.30,2.10,3.),(-1.72,-.35,1.9,5.)],tfern=[(1.74,.02,1.02,.5),(-1.68,.30,.95,2.)],gink=[(.66,-.92,1.55,1.)],cycad1=[(.24,.30,.74,.5),(1.42,1.16,.62,2.),(-1.52,.98,.50,4.),(-.98,-.02,.55,1.)],cycad2=[(-.28,1.36,.52,1.5),(.78,-.42,.6,3.)],fernh=[(.42,.62,.26,0),(.02,.62,.24,2.),(.48,1.16,.22,3.),(.10,1.20,.20,1.)]),
3:dict(weich=[(1.08,-.70,1.62,.4),(1.60,.16,1.18,2.),(-1.52,-.42,1.45,3.),(.42,-1.22,1.72,4.5),(-1.12,-1.20,1.55,1.2)],con2=[(-.35,-1.58,2.45,2.),(1.18,-1.36,2.05,.5)],horse1=[(-1.72,.02,.9,0),(.62,-.42,.75,1.),(.86,-.34,.62,2.),(-1.22,-.12,.8,3.)],tfern=[(-1.62,-.90,.95,1.)],fernh=[(.92,-.30,.24,1.),(1.42,-.30,.26,2.)]),
4:dict(redw=[(-1.22,-.98,2.62,.3),(-.52,-1.50,2.85,2.),(1.38,-1.02,2.50,4.),(.55,-1.62,2.2,1.)],magn=[(1.44,-.20,1.30,2.2),(-1.60,-.18,1.15,.4),(.34,-1.18,1.45,3.6)],palm1=[(.98,-.86,1.62,1.),(-1.72,.42,1.02,2.5),(-.98,-.72,1.45,4.)],fernh=[(1.10,.12,.22,1.),(-.42,.40,.22,3.)],shrub=[(1.76,.36,.62,1.),(-.30,-1.05,.80,3.)],pads1=[(-.35,1.58,1.,0),(.18,1.62,.8,2.)])}
SC={ # scattered ground cover: count, size range, closest and farthest above the water, spacing
0:[('seedf',70,.10,.24,.030,.5,.10),('horse2',22,.45,.85,-.015,.030,.06),('fern2',16,.13,.20,.030,.3,.12),('rock1',20,.35,1.1,-.02,.6,.10),('rock2',18,.3,.9,-.02,.6,.10)],
1:[('fern1',95,.10,.24,.030,.25,.09),('fern2',34,.13,.24,.030,.25,.11),('horse1',20,.5,.95,-.02,.030,.07),('rock1',16,.3,.9,-.02,.6,.10),('litter1',36,.8,1.2,.04,.3,.12)],
2:[('fern1',230,.10,.25,.022,.4,.068),('fern2',80,.12,.24,.022,.4,.09),('horse2',20,.5,.9,-.02,.030,.06),('rock2',14,.3,.9,-.02,.6,.12)],
3:[('fern2',60,.12,.24,.035,.4,.09),('horse1',16,.45,.8,-.04,.035,.09),('rock1',12,.3,.8,-.05,.6,.12),('fern1',50,.09,.18,.035,.4,.08)],
4:[('fern2',80,.12,.24,.026,.4,.088),('fern1',70,.09,.18,.026,.4,.075),('shrub',14,.20,.36,.04,.4,.16),('horse2',18,.45,.8,-.02,.03,.06),('litter1',90,.8,1.3,.03,.4,.09),('rock2',12,.3,.8,-.02,.6,.12)]}
SCALE=dict(litter1=1.) 
x,z=field(N);Hs=[];tex=[]
def samp(h,px,pz):u=(px+E)/(2*E)*N-.5;v=(pz+E)/(2*E)*N-.5;return float(cv2.remap(h.astype(np.float32),np.float32([[u]]),np.float32([[v]]),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0,0])
rng=np.random.default_rng(3)
CLEAR={0:[(-.58,.95,.55,1.,1.3,.24),(.65,.02,.50,1.,.9,.22),(.45,1.20,-.42,1.,.6,.4)],1:[(-.46,1.02,.55,1.,1.,.22),(-.48,.10,.62,1.,.9,.24)],2:[(-.40,.86,.42,1.,.8,.20),(.70,.62,-.45,1.,.9,.20)],3:[(.05,-.62,.62,1.,.6,.2)],4:[(.52,-.25,.75,1.,.6,.2),(.45,.80,-.62,1.,.9,.24),(-.62,1.0,.46,1.,.7,.24)]}
def feet(e,px,pz,pad):
    if pad>.03: # keep the camera's view of each animal open
        for tx,tz,dx,dz,ln,hw in CLEAR[e]:
            m=math.hypot(dx,dz);u=((px-tx)*dx+(pz-tz)*dz)/m;v=abs(-(px-tx)*dz+(pz-tz)*dx)/m
            if .0<u<ln and v<hw+.12*u:return True
    for a in LAY['animals']:
        if a['era']!=e or a['id']=='alan':continue
        ax,az=a['p']
        if 'loop' in a:
            r=math.hypot(px-ax,pz-az)
            if .30<r<a['loop']+.16:return True
            continue
        c,s=math.cos(a['yaw']),-math.sin(a['yaw']);u=(px-ax)*c+(pz-az)*s;v=-(px-ax)*s+(pz-az)*c
        if -.55*a['s']-pad<u<.72*a['s']+pad and abs(v)<.19*a['s']+pad:return True
    return False
for e in range(5):
    h=height(e,x,z);Hs.append(h);X,Z=field(S);hs=cv2.resize(h.astype(np.float32),(S,S),interpolation=cv2.INTER_CUBIC).astype(float);C,wet=paint(e,X,Z,hs);sh=np.zeros((S,S),np.float32);pts=[]
    dot=lambda px,pz,r,a:cv2.circle(sh,(int((px+E)/(2*E)*S*16),int((pz+E)/(2*E)*S*16)),max(1,int(r/(2*E)*S*16)),float(a),-1,cv2.LINE_AA,4)
    def put(name,px,pz,s,yaw,tint=1.,sink=0.,y=None):
        q=np.array([0,math.sin(yaw/2),0,math.cos(yaw/2)]);t=rng.uniform(.90,1.10,3)*tint;yy=samp(h,px,pz)-sink if y is None else y;K.INST.setdefault(f'{e}_{name}',[]).append([px,yy,pz,s,*q,*t,rng.random()]);pts.append((px,pz,s))
    for k,v in B[e].items():
        for px,pz,s,yaw in v:
            put(k,px,pz,s,yaw,1.,0. if k in('pads1',) else .02*s**.5,LAY['level'][e]+.003 if k=='pads1' else (samp(h,px,pz)+.0 if k!='log1' else samp(h,px,pz)-.005));big=k not in('pads1','log1','fernh')
            if big:dot(px,pz,.09*s**.6,.55);dot(px,pz,.22*s**.6,.25)
    keep=[(p[0],p[1],.10) for p in pts]
    for name,n,s0,s1,lo,hi,gap in SC[e]:
        got=0;own=[]
        for _ in range(n*60):
            if got>=n:break
            r=1.90*math.sqrt(rng.random());a=rng.uniform(0,6.283);px,pz=r*math.cos(a),r*math.sin(a);y=samp(h,px,pz)-LAY['level'][e]
            if not lo<y<hi or feet(e,px,pz,.02 if 'litter' in name else .055) or any((px-q[0])**2+(pz-q[1])**2<q[2]**2 for q in keep) or any((px-q[0])**2+(pz-q[1])**2<gap**2 for q in own):continue
            gs=(samp(h,px+.03,pz)-samp(h,px-.03,pz))/.06,(samp(h,px,pz+.03)-samp(h,px,pz-.03))/.06
            if math.hypot(*gs)>(1.6 if 'rock' in name else .55):continue
            s=rng.uniform(s0,s1);front=pz>1.2 and 'rock' not in name and 'litter' not in name;s*=.72 if front else 1.;put(name,px,pz,s,rng.uniform(0,6.283),rng.uniform(.88,1.10),.012*s if 'rock' not in name else .02*s,None if 'litter' not in name else samp(h,px,pz)+.002);own.append((px,pz));got+=1
            if 'litter' not in name:dot(px,pz,.55*s if 'fern' in name or name=='seedf' else .06*s+.02,.22)
        print(e,name,got)
    ao=1-np.clip(cv2.GaussianBlur(sh,(0,0),5)*.85+cv2.GaussianBlur(sh,(0,0),16)*.35,0,.62);C=C*ao[...,None];tex.append(np.uint8(np.clip(C[...,::-1],0,1)*255))
q=np.stack(Hs);lo,hi=q.min(),q.max();K.META['land']=dict(n=N,lo=float(lo),hi=float(hi),level=LAY['level']);K.META['animals']=LAY['animals']
np.save('parts/heights.npy',np.uint16(np.round((q-lo)/(hi-lo)*65535)));cv2.imwrite('ground.webp',np.vstack(tex),[cv2.IMWRITE_WEBP_QUALITY,80]);print('ground kB',os.path.getsize('ground.webp')//1024,'heights',lo,hi)
K.part('land');cv2.imwrite('/tmp/ground.jpg',np.hstack([cv2.resize(t,(360,360)) for t in tex]))
