import numpy as np, json, gzip, math, cv2
from numba import njit, prange
from skimage.measure import marching_cubes
from noise import *
import bpy
rng=np.random.default_rng(11)
# ---------- rock sdf ----------
# chimney: bx,bz,H,lx,lz,rb,rt,hole
CH=np.array([[.30,-.42,3.05,.10,.10,.66,.17,.085],[-.42,-.86,2.15,-.16,.0,.44,.12,.055],[1.02,-.72,1.45,.12,-.05,.40,.11,.05],[.62,.10,.95,.10,.12,.27,.07,.0]])
PI=np.array([[1.02,.02,.98,.50,.34,.44],[-1.35,-.05,-.35,.45,.32,.5],[.15,-.12,1.35,.5,.27,.36],[-.45,-.1,1.45,.36,.24,.3],[1.55,-.08,.15,.36,.3,.45],[-.85,-.12,.62,.6,.3,.5],[.3,-.12,.72,.42,.26,.3]])
@njit(fastmath=True,inline='always')
def smin(a,b,k):
    h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25
@njit(fastmath=True)
def rock(x,y,z):
    wx=x+.10*gn(x*1.7,y*1.3,z*1.7);wz=z+.10*gn(x*1.7+40,y*1.3,z*1.7)
    d=y-.13*fbm(x*1.3,.5,z*1.3,3)
    for p in PI:
        q=math.sqrt(((wx-p[0])/p[3])**2+((y-p[1])/p[4])**2+((wz-p[2])/p[5])**2)
        d=smin(d,(q-1)*min(p[3],p[4],p[5]),.10)
    cd=9.
    for i in range(CH.shape[0]):
        c=CH[i];t=min(max(y/c[2],0.),1.)
        cx=c[0]+c[3]*t+.07*math.sin(y*2.3+i*2);cz=c[1]+c[4]*t+.05*math.sin(y*1.9+1+i)
        R=c[6]+(c[5]-c[6])*(1-t)**1.35
        an=math.atan2(wz-cz,wx-cx)
        for f in range(4):
            yf=c[2]*(.27+.19*f);a0=f*2.4+i*1.7+.9
            R+=(.16-.02*f)*(c[5]/.66)*math.exp(-((y-yf)/(.045 if y<yf else .10))**2)*max(0.,.35+.65*math.cos(an-a0))
        e=(math.hypot(wx-cx,wz-cz)-R)*.8
        e=max(e,y-c[2]-.05*gn(x*9,0,z*9))
        cd=smin(cd,e,.12)
    ch=min(max(1-cd*3,0.),1.)
    d=smin(d,cd,.22)
    d-=.10*fbm(x*2.3,y*1.7,z*2.3,3)
    d-=(.035+.055*ch)*(.5-worley(x*5.5+.3*gn(x*6,y*6,z*6),y*4.6,z*5.5))*1.3
    d-=(.012+.02*ch)*(.5-worley(x*15,y*13,z*15))+.018*fbm(x*13,y*13,z*13,3)
    for i in range(3):
        c=CH[i];y0=c[2]
        cx=c[0]+c[3]+.07*math.sin(y0*2.3+i*2);cz=c[1]+c[4]+.05*math.sin(y0*1.9+1+i)
        h=max(math.hypot(x-cx,z-cz)-c[7]*(1+.25*gn(x*8,y*8,z*8)),y0-.45-y)
        d=max(d,-h)
    r=math.hypot(x,z)
    cut=r-1.95+.012*fbm(x*6,y*6,z*6,3)
    k=.05;h=max(k-abs(d-cut),0.)/k; d=max(d,cut)+h*h*k*.25
    return max(d,-.62-y)
@njit(parallel=True,fastmath=True)
def grid(xs,ys,zs):
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for k in range(len(zs)): o[i,j,k]=rock(xs[i],ys[j],zs[k])
    return o
def top_y(x,z,y0=1.2):
    y=y0
    for _ in range(400):
        d=rock(x,y,z)
        if d<.002: break
        y-=max(.003,d*.5)
    return y
def ray(o,d):
    o=np.array(o,float);d=np.array(d,float);d/=np.linalg.norm(d)
    for _ in range(600):
        s=rock(*o)
        if s<.003: break
        o+=d*max(.003,s*.45)
    return o
def grad(p,e=.02):
    g=np.array([rock(*(p+np.eye(3)[i]*e))-rock(*(p-np.eye(3)[i]*e)) for i in range(3)]);return g/np.linalg.norm(g)
v=.0215
xs=np.arange(-2.05,2.06,v);ys=np.arange(-.68,3.3,v);zs=np.arange(-2.05,2.06,v)
V,F,_,_=marching_cubes(grid(xs,ys,zs),0,spacing=(v,v,v));V+=[xs[0],ys[0],zs[0]]
RV,RF=V.copy(),F.copy();print('rock',V.shape,F.shape)
# ---------- blender helpers ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
sc.world=bpy.data.worlds.new('w'); 
mat=bpy.data.materials.new('m'); 
def add(name,V,F):
    m=bpy.data.meshes.new(name);m.from_pydata(np.asarray(V).tolist(),[],np.asarray(F).tolist());m.update()
    o=bpy.data.objects.new(name,m);sc.collection.objects.link(o);m.materials.append(mat);return o
def decimate(o,ratio):
    bpy.context.view_layer.objects.active=o;o.select_set(True)
    q=o.modifiers.new('d','DECIMATE');q.ratio=ratio;bpy.ops.object.modifier_apply(modifier='d');o.select_set(False)
def read(o):
    m=o.data;m.calc_loop_triangles();n=len(m.vertices)
    V=np.empty(n*3,np.float32);m.vertices.foreach_get('co',V)
    N=np.empty(n*3,np.float32);m.vertices.foreach_get('normal',N)
    F=np.empty(len(m.loop_triangles)*3,np.int32);m.loop_triangles.foreach_get('vertices',F)
    return V.reshape(-1,3),N.reshape(-1,3),F.reshape(-1,3)
def bakeAO(o,dist,spp=48):
    sc.world.light_settings.distance=dist;sc.cycles.samples=spp
    a=o.data.color_attributes.new('ao','FLOAT_COLOR','POINT');o.data.color_attributes.active_color=a
    for q in sc.objects:q.select_set(False)
    o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    c=np.empty(len(o.data.vertices)*4,np.float32);a.data.foreach_get('color',c);return c.reshape(-1,4)[:,0]
def normals(V,F):
    n=np.zeros_like(V);t=V[F];f=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    for i in range(3):np.add.at(n,F[:,i],f)
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-9)
class MB:
    def __init__(s):s.V=[];s.N=[];s.C=[];s.F=[];s.n=0;s.X=[]
    def add(s,V,N,C,F,X=None):
        V=np.asarray(V,float).reshape(-1,3);C=np.broadcast_to(C,(len(V),3))
        s.V.append(V);s.N.append(np.asarray(N,float).reshape(-1,3));s.C.append(C);s.F.append(np.asarray(F).reshape(-1,3)+s.n);s.n+=len(V)
        s.X.append(np.zeros((len(V),4)) if X is None else np.broadcast_to(X,(len(V),4)))
    def out(s):return [np.concatenate(q) for q in (s.V,s.N,s.C,s.F,s.X)]
def sweep(P,R,sides,ring=None):
    P=np.asarray(P,float);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
    u=np.cross(T[0],[0,0,1.]);u=u if np.linalg.norm(u)>.1 else np.cross(T[0],[1.,0,0]);Vs=[];Ns=[]
    a=np.arange(sides)/sides*2*np.pi
    for i in range(len(P)):
        u=u-T[i]*u.dot(T[i]);u/=np.linalg.norm(u);w=np.cross(T[i],u)
        n=np.cos(a)[:,None]*u+np.sin(a)[:,None]*w;Vs.append(P[i]+n*np.reshape(R[i],(-1,1)));Ns.append(n)
    F=[]
    for i in range(len(P)-1):
        for j in range(sides):
            k=(j+1)%sides;A=i*sides+j;B=i*sides+k;C=A+sides;D=B+sides;F+=[[A,B,C],[B,D,C]]
    return np.concatenate(Vs),np.concatenate(Ns),np.array(F)
hexc=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
OUT={}
def pack(name,V,N,C,F,X):OUT[name]=dict(V=np.asarray(V,np.float32),N=N,C=C,F=F,X=X)
# ---------- tube worms ----------
tubes=MB();worms=[]
def worm(x,z,H,rad,lean,ph):
    y=top_y(x,z)-.06;n=15;t=np.linspace(0,1,n)
    P=np.stack([x+lean[0]*t**1.6+.02*np.sin(t*5+ph),y+H*t,z+lean[1]*t**1.6+.02*np.cos(t*4+ph)],1)
    R=rad*(.72+.28*t);R=R*(1+.05*np.sin(t*37+ph));R[-1]*=1.12
    # inner lip
    T=P[-1]-P[-2];T/=np.linalg.norm(T);P2=np.concatenate([P,[P[-1]-T*.004,P[-1]-T*.08]]);R2=np.concatenate([R,[R[-1]*.8,R[-1]*.7]])
    V,N,F=sweep(P,R,12)
    c0,c1=hexc('#7d6a50'),hexc('#d8cbb0');s=np.repeat(t,12)[:,None]
    ringn=.5+.5*np.sin(s*60+ph);C=(c0+(c1-c0)*np.clip(s*1.3,0,1))*(.86+.14*ringn)
    C*=.35+.65*np.clip(s*3.2,0,1)
    X=np.concatenate([s**1.6,np.full_like(s,ph%6.283/6.283),s*0,s*0+1],1)
    tubes.add(V,N,C,F,X)
    a=np.arange(12)/12*2*np.pi;l=V[-12:];cc=P[-1]
    i1=cc+(l-cc)*.78;i2=cc+(l-cc)*.7-T*.12
    VV=np.concatenate([l,i1,i2]);FF=[]
    for q in(0,12):
        for j in range(12):
            k=(j+1)%12;FF+=[[q+j,q+k,q+12+j],[q+k,q+12+k,q+12+j]]
    NN=np.concatenate([np.tile(T,(24,1)),-N[-12:]])
    CC=np.concatenate([np.tile(c1,(12,1)),np.tile(c1*.75,(12,1)),np.tile(c1*.08,(12,1))])
    tubes.add(VV,NN,CC,FF,[1,ph%6.283/6.283,0,1])
    worms.append(dict(p=P[-1].round(4).tolist(),d=T.round(4).tolist(),s=round(rad/.042,3),ph=round(ph%6.283/6.283,4)))
pts=[]
cx,cz=-.93,.52
for _ in range(9000):
    if len(pts)>=44:break
    a=rng.uniform(0,6.283);r=.60*math.sqrt(rng.uniform());x=cx+r*math.cos(a);z=cz+r*.8*math.sin(a)
    if math.hypot(x,z)>1.72 or any(math.hypot(x-p[0],z-p[1])<.088 for p in pts):continue
    pts.append((x,z))
for x,z in pts:
    dx,dz=x-cx,z-cz;q=math.hypot(dx,dz)/.6
    H=1.42-.75*q**1.3+rng.uniform(-.2,.16);H-=.25*max(0,dz)
    worm(x,z,max(.38,H),rng.uniform(.034,.047),(dx*.62+rng.normal()*.05,dz*.62+rng.normal()*.05+.03),rng.uniform(0,6.283))
for _ in range(9):
    x=1.42+rng.normal()*.13;z=-.02+rng.normal()*.15
    if math.hypot(x,z)<1.75 and rock(x,.62,z)>0.02: worm(x,z,rng.uniform(.35,.7),rng.uniform(.026,.034),(rng.normal()*.08+.08,rng.normal()*.08+.05),rng.uniform(0,6.283))
print('worms',len(worms))
# plume (unit: base at 0, up y, tube radius .042)
pl=MB()
def prof(t):return .030+.047*np.sin(np.pi*np.clip(t,0,1)**.70)**.85+.010*t
L=.36;n=9;t=np.linspace(0,1,n)
P=np.stack([t*0,t*L*.86,t*0],1);R=prof(t)*.66;R[-1]=.006
V,N,F=sweep(P,R,14);s=np.repeat(t,14)[:,None];pl.add(V,N,hexc('#4a0508')*(1-s)+hexc('#8f1210')*s,F,np.concatenate([s,s*0,s*0,s*0+.6],1))
V,N,F=sweep(np.stack([t*0,t*L*.99,t*0],1),.015*np.sqrt(np.clip(1.01-t**10,0,1)),8);pl.add(V,N,hexc('#f3c9b8'),F,[.9,0,0,1])
def strip(P,W,side,nrm,cols,X):
    P=np.asarray(P);W=np.asarray(W)[:,None];V=np.empty((len(P)*2,3));V[0::2]=P-side*W;V[1::2]=P+side*W
    N=np.repeat(nrm,2,0);C=np.repeat(cols,2,0);F=[]
    for i in range(len(P)-1):a=2*i;F+=[[a,a+1,a+2],[a+1,a+3,a+2]]
    return V,N,C,F,np.repeat(X,2,0)
ns=7;t=np.linspace(0,1,ns)
for i in range(230):
    a=i*2.39996;k=rng.uniform(.62,1.10);tw=rng.normal()*.35;tt=t*k
    r=prof(tt)*(.95+.18*(i%3)/2+rng.normal()*.05);aa=a+tw*t
    P=np.stack([np.cos(aa)*r,tt*L*(1+.03*rng.normal())+.0,np.sin(aa)*r],1)
    P+= np.stack([np.cos(aa),0*aa,np.sin(aa)],1)*(.034*t**3*rng.uniform(-.1,1.3))[...,None]
    o=np.stack([np.cos(aa),.35*(t-.4),np.sin(aa)],1);o/=np.linalg.norm(o,axis=1)[:,None]
    sd=np.stack([-np.sin(aa),0*aa,np.cos(aa)],1)
    c=hexc('#6d0a0c')*(1-t[:,None])+hexc('#e3301f')*t[:,None];c=c*rng.uniform(.75,1.15)
    pl.add(*[q for q in strip(P,.0041*np.sin(np.pi*(t*.86+.1)),sd,o,np.clip(c,0,1),np.stack([tt,t*0+rng.uniform(),t*0,.55+.45*t],1))])
pack('plume',*pl.out())
# ---------- pompeii worm ----------
def flank(y,az,c=CH[0]):
    ax=np.array([c[0]+c[3]*y/c[2],y,c[1]+c[4]*y/c[2]]);d=np.array([math.sin(az),0,math.cos(az)])
    p=ray(ax+d*1.4,-d);return p,d
ptubes=MB();heroT=None
specs=[(1.64,.12,.40,.068)]+[(1.62+.13*math.sin(i*2.1)+.05*(i%3)-.04,.12+(-1)**i*(.20+.085*i),rng.uniform(.13,.27),rng.uniform(.036,.055)) for i in range(1,9)]+[(1.40,.02,.17,.045),(1.38,.32,.2,.05),(1.86,.22,.15,.04),(1.84,-.12,.18,.045)]
for i,(y,az,Ln,rad) in enumerate(specs):
    p,d=flank(y,az);d=d+np.array([rng.normal()*.15,.12 if i==0 else rng.normal()*.35,0]);d/=np.linalg.norm(d)
    nn=30;KS=44;t=np.linspace(-.35 if i else -.1,1,nn);P=p+d*(t*Ln)[:,None]+np.array([0,-.05 if i==0 else .06,0])*(np.clip(t,0,1)**2)[:,None]
    a=np.arange(KS)/KS*2*np.pi
    R=np.stack([rad*(1+.07*np.sin(a*3+tt*9+i)+.035*np.sin(a*7+tt*21)+.022*np.sin(a*13-tt*34+i)+.05*np.sin(tt*17+i)+.028*np.sin(tt*58+np.sin(a*2)*2)+(.16*np.sin(a*4+i)+.08*np.sin(a*9))*max(0,tt-.85)/.15+(.3*max(0,tt-.75)/.25)) for q,tt in enumerate(t)])
    V,N,F=sweep(P,R,KS);s=np.repeat(t,KS)[:,None];N=normals(V,F);
    if (N*(V-np.repeat(P,KS,0))).sum()<0:N=-N;F=F[:,::-1]
    fl=np.array([fbm(*(q*[30,30,30]),4) for q in V])[:,None]
    C=(hexc('#8a7d6c')*(1-np.clip(s,0,1))+hexc('#d9cfbd')*np.clip(s,0,1))*(1+fl*1.1);C*=.45+.55*np.clip(s*2.2,0,1)
    ptubes.add(V,N,np.clip(C,0,1),F,[0,0,0,1])
    l=V[-KS:];cc=P[-1];T=P[-1]-P[-2];T/=np.linalg.norm(T);VV=np.concatenate([l,cc+(l-cc)*.9,P[-6]+(V[-6*KS:-5*KS]-P[-6])*.86]);FF=[]
    for q in(0,KS):
        for j in range(KS):
            k=(j+1)%KS;FF+=[[q+j,q+k,q+KS+j],[q+k,q+KS+k,q+KS+j]]
    c1=hexc('#d9cfbd');ptubes.add(VV,np.concatenate([np.tile(T,(2*KS,1)),-N[-KS:]]),np.concatenate([np.tile(c1,(KS,1)),np.tile(c1*.6,(KS,1)),np.tile(c1*.05,(KS,1))]),FF,[0,0,0,1])
    if i==0:heroT=dict(p=cc.round(4).tolist(),d=T.round(4).tolist())
    elif i in(2,5,9,10): worms and None
otherT=[]
pack('ptubes',*ptubes.out())
# hero body along +z, up y, length 1 => .72
pw=MB();LL=.74;n=92;t=np.linspace(0,1,n)
segs=34;rb=.040*(np.clip(t*7,0,1)**.5)*(1-.30*np.clip((t-.72)/.28,0,1)**2);rb=np.maximum(rb,.003)
seg=np.abs(np.sin(np.pi*segs*t))
P=np.stack([t*0,t*0,t*LL],1);a=np.arange(18)/18*2*np.pi
V=[];C=[]
for i in range(n):
    r=rb[i]*(.88+.14*seg[i]**.6);x=np.cos(a)*r*1.08;y=np.sin(a)*r*.9
    V.append(np.stack([x,y,np.full(18,P[i,2])],1))
    base=hexc('#b98f86')*(1-.25*t[i])+hexc('#9b4f49')*.25*t[i];C.append(np.outer(.72+.28*seg[i]*np.ones(18),base)*(1-.12*np.clip(np.sin(a),0,1))[:,None])
V=np.concatenate(V);C=np.concatenate(C);F=[]
for i in range(n-1):
    for j in range(18):
        k=(j+1)%18;A=i*18+j;B=i*18+k;F+=[[A,B,A+18],[B,B+18,A+18]]
F=np.array(F);N=normals(V,F);pw.add(V,N,np.clip(C,0,1),F,[0,0,0,1])
# head cap
V,N,F=sweep([[0,0,LL],[0,0,LL+.012],[0,0,LL+.022],[0,0,LL+.026]],[rb[-1]*.95,rb[-1]*.85,rb[-1]*.5,.001],14);pw.add(V,N,hexc('#a4524a'),F,[0,0,0,1])
# parapodia
for i in range(4,segs):
    tt=(i+.5)/segs;r=np.interp(tt,t,rb)
    for sg in(-1,1):
        for q in range(4):
            d=np.array([sg*1.,-.25+.22*q,.25]);d/=np.linalg.norm(d);b=np.array([sg*r*.9,-r*.1,tt*LL]);u=np.linspace(0,1,3)
            PP=b+d*(u*.026)[:,None];pw.add(*strip(PP,.0016*(1.1-u),np.array([0,0,1.]),np.tile(d,(3,1)),np.tile(hexc('#e8c9a0'),(3,1)),np.stack([u,u*0,u*0,u*0+1],1)))
# fleece
for i in range(2300):
    tt=rng.uniform(.10,.86);r=np.interp(tt,t,rb);an=np.pi/2+rng.normal()*.62
    if abs(an-np.pi/2)>1.35:continue
    o=np.array([math.cos(an),math.sin(an),0]);b=np.array([o[0]*r*1.0,o[1]*r*.86,tt*LL]);ln=rng.uniform(.018,.050)*(1-.5*abs(an-np.pi/2)/1.35)
    fl=np.array([rng.normal()*.45,.1*rng.normal(),-1.0+rng.normal()*.35]);u=np.linspace(0,1,4)
    PP=b+o*(ln*(u-.45*u**2))[:,None]+fl*(ln*.75*u**1.7)[:,None]
    sd=np.cross(o,fl);sd/=np.linalg.norm(sd);nn=o+.5*rng.normal(size=3)*.4;nn/=np.linalg.norm(nn)
    g=rng.uniform(.62,1.05);c=np.outer(.45+.55*u,hexc('#dcd6c8')*g)
    pw.add(*strip(PP,.00135*(1.15-u),sd,np.tile(nn,(4,1)),np.clip(c,0,1),np.stack([u,u*0+rng.uniform(),u*0,.5+.5*u],1)))
# branchiae: 4 feathers
for k in range(4):
    sx=(-1.5+k);b=np.array([sx*.012,.016+.004*(k%2),LL-.004]);d=np.array([sx*.42,.75-.12*abs(sx),.55]);d/=np.linalg.norm(d);u=np.linspace(0,1,10);ln=.15
    PP=b+d*(u*ln)[:,None]+np.array([0,-.018,.034])*(u**2)[:,None]
    V,N,F=sweep(PP,.0036*(1.1-u),6);pw.add(V,N,hexc('#b8231c'),F,np.concatenate([np.repeat(u,6)[:,None],np.zeros((60,2)),np.ones((60,1))],1))
    s1=np.cross(d,[0,0,1.]);s1/=np.linalg.norm(s1);s2=np.cross(d,s1)
    for q in range(150):
        uu=rng.uniform(.06,1);p0=b+d*uu*ln+np.array([0,-.018,.034])*uu**2;an=q*2.4;o=s1*math.cos(an)+s2*math.sin(an)+d*.55;o/=np.linalg.norm(o);w=np.linspace(0,1,4)
        l2=.036*math.sin(math.pi*(uu*.8+.15))+.006;pp=p0+o*(w*l2)[:,None]+d*(w**2*l2*.35)[:,None];sd=np.cross(o,d);sd/=np.linalg.norm(sd)
        c=(hexc('#8c1212')*(1-w[:,None])+hexc('#ff5a3c')*w[:,None]);pw.add(*strip(pp,.0014*(1.1-w),sd,np.tile(o,(4,1)),c,np.stack([w*0+uu,w*0,w*0,w*0+1],1)))
pack('pompeii',*pw.out())
# ---------- crab parts ----------
@njit(fastmath=True)
def rc(px,py,pz,ax,ay,az,bx,by,bz,ra,rb):
    vx=bx-ax;vy=by-ay;vz=bz-az;t=((px-ax)*vx+(py-ay)*vy+(pz-az)*vz)/(vx*vx+vy*vy+vz*vz);t=min(max(t,0.),1.)
    return math.sqrt((px-ax-vx*t)**2+(py-ay-vy*t)**2+(pz-az-vz*t)**2)-(ra+(rb-ra)*t)
@njit(fastmath=True)
def el(x,y,z,a,b,c):
    q=math.sqrt((x/a)**2+(y/b)**2+(z/c)**2);return (q-1)*min(a,b,c)
@njit(fastmath=True)
def part(k,x,y,z):
    if k==0:
        zz=z+.10*abs(x)**1.5
        yy=y if y<0 else y*1.12
        q=(abs(x)**2.5+abs(zz/.74)**2.5+abs(yy/.42)**2.1)**(1/2.4);d=(q-1)*.42
        d=smin(d,el(x,y+.16,z+.02,.74,.30,.56),.12)
        for s in(-1,1):
            for t in range(4):
                a=.55+.30*t;d=smin(d,el(x-s*math.sin(a)*.985,y+.0,z-math.cos(a)*.69+.09*abs(math.sin(a)),.075,.05,.075),.05)
        if y>0:
            g=math.exp(-((abs(x)-.36-.18*z)/.045)**2)*math.exp(-((z+.05)/.38)**2)+math.exp(-((z+.10+.25*x*x)/.05)**2)*math.exp(-(x/.45)**2)
            d+=.030*g
            d-=.018*fbm(x*5,y*5,z*5,3)+.012*max(0.,.42-worley(x*11,y*11,z*11))
        for s in(-1,1):
            d=smin(d,el(x-s*.125,y+.17,z-.625,.118,.12,.07),.012)
        d-=.006*fbm(x*14,y*14,z*14,2)
        for s in(-1,1): d=max(d,-(math.sqrt((x-s*.33)**2+(y-.06)**2+(z-.70)**2)-.10))
        return d
    if k==1: # merus
        d=rc(x,y*1.0,z*1.5,0.,0.,0.,1.,0.,0.,.105,.095);d=min(d,d-.045*math.sin(math.pi*min(max(x,0.),1.)))
        return d-.006*fbm(x*9,y*9,z*9,2)
    if k==2:
        d=smin(rc(x,y,z*1.4,0.,0.,0.,.52,.025,0.,.10,.072),rc(x,y,z*1.3,.56,.025,0.,1.,-.03,0.,.066,.010),.02)
        return d-.005*fbm(x*9,y*9,z*9,2)
    if k==3: # palm
        d=smin(el(x-.52,y,z,.56,.33,.215),rc(x,y,z*1.25,.80,-.14,0.,1.42,.00,0.,.135,.028),.12)
        for t in range(4): d=smin(d,el(x-1.02-.09*t,y+.02-.005*t,z,.045,.035,.05),.03)
        return d-.010*fbm(x*6,y*6,z*6,3)
    d=min(rc(x,y,z*1.25,0.,0.,0.,.36,.075,0.,.105,.085),rc(x,y,z*1.25,.36,.075,0.,.70,-.045,0.,.085,.024))
    for t in range(3): d=smin(d,el(x-.26-.1*t,y+.03+.01*t,z,.04,.035,.045),.03)
    return d-.006*fbm(x*8,y*8,z*8,2)
@njit(parallel=True,fastmath=True)
def pgrid(k,xs,ys,zs):
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for m in range(len(zs)):o[i,j,m]=part(k,xs[i],ys[j],zs[m])
    return o
B={0:((-1.15,1.15),(-.6,.55),(-.95,.9),.022,.45),1:((-.2,1.2),(-.25,.25),(-.25,.25),.018,.35),2:((-.2,1.1),(-.2,.2),(-.2,.2),.014,.3),3:((-.15,1.55),(-.45,.45),(-.35,.35),.020,.45),4:((-.2,.8),(-.2,.3),(-.2,.2),.016,.4)}
NM=['carapace','merus','tibia','palm','dactyl']
for k,(bx,by,bz,vv,rt) in B.items():
    a,b,c=[np.arange(*q,vv) for q in(bx,by,bz)];Vv,Ff,_,_=marching_cubes(pgrid(k,a,b,c),0,spacing=(vv,)*3);Vv+=[a[0],b[0],c[0]]
    o=add(NM[k],Vv,Ff);decimate(o,rt);ao=bakeAO(o,.35,32);Vv,Nn,Ff=read(o);bpy.data.objects.remove(o)
    base=np.tile(hexc('#efe6d6'),(len(Vv),1));nz=np.array([fbm(*(q*4+k*9),3) for q in Vv])[:,None]
    base=base*(1+nz*.22);x=Vv[:,:1]
    if k==0: base=base*(1-np.clip(-Vv[:,1:2]*.6,0,.25));tint=np.clip((np.abs(x)+np.abs(Vv[:,2:]))*.9-.75,0,.45);base=base*(1-tint)+hexc('#dba077')*tint
    if k in(1,2): tint=np.exp(-(x/.10)**2)*.6+np.exp(-((x-1)/.08)**2)*(.6 if k==1 else .3);base=base*(1-tint)+hexc('#c9814f')*tint
    if k==3: q=np.clip((x-1.02)/.18,0,1);base=base*(1-q)+hexc('#2a1d18')*q
    if k==4: q=np.clip((x-.24)/.18,0,1);base=base*(1-q)+hexc('#2a1d18')*q
    pack(NM[k],Vv,Nn,np.clip(base,0,1),Ff,np.stack([ao*0,ao*0,ao*0,ao],1));print(NM[k],len(Vv),len(Ff))
# ---------- mussels ----------
def mussel():
    nu,nv=18,14;V=[]
    for i in range(nu+1):
        u=i/nu;w=math.sin(math.pi*u**.75)**.62
        for j in range(nv):
            a=j/nv*2*math.pi;h=.27*w*(1+.18*u);V.append([(u-.5)*1.0+.05*math.cos(a)*w,h*math.cos(a)+.10*math.sin(math.pi*u),.205*w*np.sign(math.sin(a))*abs(math.sin(a))**.75])
    F=[]
    for i in range(nu):
        for j in range(nv):k=(j+1)%nv;A=i*nv+j;C=i*nv+k;F+=[[A,A+nv,C],[C,A+nv,C+nv]]
    V=np.array(V);F=np.array(F);N=normals(V,F)
    if (N*V).sum()<0:N=-N;F=F[:,::-1]
    r=np.linalg.norm((V-[-.5,0,0])*[1,1.6,1],axis=1)[:,None];g=.5+.5*np.sin(r*46+3*np.sin(r*11))
    C=hexc('#6a4a22')*(1-g)+hexc('#b58a48')*g;C=C*(1-.55*np.exp(-(V[:,2:]/.03)**2));e=np.clip(1-r*3,0,1);C=C*(1-e)+hexc('#e6dcc6')*e
    return V,N,np.clip(C,0,1),F,np.tile([0,0,0,1.],(len(V),1))
M=mussel();pack('mussel',*M)
mus=[];occV=[];occF=[];off=0
def rotm(up,ang):
    up=up/np.linalg.norm(up);a=np.cross(up,[.3,.1,1.]);a/=np.linalg.norm(a);b=np.cross(up,a);f=a*math.cos(ang)+b*math.sin(ang);s=np.cross(f,up);return np.stack([f,up,s],1)
cl=[(-.38,1.02,.26,20),(-1.45,.15,.22,12),(.45,1.05,.22,15),(1.5,.55,.17,9),(-.1,.62,.2,10),(.95,.42,.2,8),(-.9,1.2,.22,12)]
for x0,z0,sp,k in cl:
    c=0;tr=0
    while c<k and tr<400:
        tr+=1;x=x0+rng.normal()*sp*.6;z=z0+rng.normal()*sp*.6
        if math.hypot(x,z)>1.82 or math.hypot(x-1.02,z-.98)<.42:continue
        y=top_y(x,z);p=np.array([x,y,z]);g=grad(p)
        if g[1]<.45 or any(np.linalg.norm(p-np.array(m['p']))<.068 for m in mus):continue
        s=rng.uniform(.10,.165);R=rotm(g+rng.normal(size=3)*.35,rng.uniform(0,6.28));tl=rng.uniform(-.2,.9)
        rx=np.array([[1,0,0],[0,math.cos(tl),-math.sin(tl)],[0,math.sin(tl),math.cos(tl)]]);R=R@rx;p=p+g*s*.13
        mus.append(dict(p=p.round(4).tolist(),m=(R*s).round(4).T.ravel().tolist(),c=round(rng.uniform(.7,1.1),2)));c+=1
        occV.append(M[0]@(R*s).T+p);occF.append(M[3]+off);off+=len(M[0])
print('mussels',len(mus))
# ---------- rock finalize ----------

T=tubes.out();PT=ptubes.out()
o=add('rock',RV,RF);decimate(o,.42)
add('occ1',T[0],T[3]);add('occ2',PT[0],PT[3]);add('occ3',np.concatenate(occV),np.concatenate(occF))
ao=bakeAO(o,.75,96);aof=bakeAO.__call__ and ao
V,N,F=read(o);print('rock final',len(V),len(F))
bpy.ops.wm.save_as_mainfile(filepath=__import__('os').path.abspath('vent.blend'))
@njit(parallel=True)
def nz(V,s,o,sd):
    r=np.empty(len(V))
    for i in prange(len(V)):r[i]=fbm(V[i,0]*s+sd,V[i,1]*s,V[i,2]*s,o)
    return r
V=V.astype(np.float64)
x,y,z=V.T;R=np.hypot(x,z);sm=lambda a,b,q:np.clip((q-a)/(b-a),0,1)**2*(3-2*np.clip((q-a)/(b-a),0,1))
def mix(a,b,t):return a*(1-t[:,None])+b*t[:,None]
n1,n2,n3,n4=nz(V,1.6,4,0.),nz(V,4.5,4,30.),nz(V,3.0,4,60.),nz(V,11.,3,90.)
cd=np.full(len(V),9.)
top=np.zeros(len(V))
for c in CH:
    t=np.clip(y/c[2],0,1);d=np.hypot(x-c[0]-c[3]*t,z-c[1]-c[4]*t)-(c[6]+(c[5]-c[6])*(1-t)**1.35);cd=np.minimum(cd,d);top=np.maximum(top,np.exp(-((y-c[2])/.28)**2)*(d<.2))
ch=(1-sm(.02,.28,cd))*sm(-.02,.25,y)
C=np.tile(hexc('#3a3634'),(len(V),1));C=mix(C,hexc('#5b5148'),sm(-.15,.35,n1+n4*.5))
K=np.tile(hexc('#4a403a'),(len(V),1));K=mix(K,hexc('#8c4a22'),sm(-.02,.28,n2+.12*N[:,1]));K=mix(K,hexc('#c98a3a'),sm(.16,.38,n3+n4*.35)*.85);K=mix(K,hexc('#221d1c'),sm(.05,.35,-n1-n2*.4)*.8);K=mix(K,hexc('#b9ab93'),sm(.16,.44,n4+.35*n2+.10*N[:,1])*.55)
C=mix(C,K,ch);C=mix(C,hexc('#e4d9c4'),top*sm(-.25,.2,n2)*.75);C=mix(C,hexc('#d9b24a'),top*sm(.08,.3,n3)*.6)
matm=sm(.45,.85,N[:,1])*sm(.02,.22,n3+.4*n4)*(1-ch*.6)*(y>-.3);C=mix(C,hexc('#d8d6c6'),matm*.62)
cut=sm(1.905,1.93,R)*(y<.35)*(np.abs(N[:,1])<.6)
st=y+.05*np.sin(np.arctan2(z,x)*3)+.10*n1;band=.5+.5*np.sin(st*38);S=mix(np.tile(hexc('#2f2b2a'),(len(V),1)),hexc('#5e5650'),band*.7);S=mix(S,hexc('#7b4a2c'),sm(.55,.95,.5+.5*np.sin(st*13+1.3))*.6)
C=mix(C,S,cut)
# glowing veins on the cut face
an=np.arctan2(x,z);e=np.zeros(len(V))
for a0,w,k in((.25,.05,1.),(-.62,.03,2.),(1.05,.032,3.),(2.6,.05,4.),(-2.2,.04,5.)):
    c=a0+.16*np.sin(y*9+k*2)+.10*np.sin(y*21+k);e=np.maximum(e,np.exp(-((an-c)/(w*(.35+1.1*sm(.15,-.6,y))))**2)*sm(.10,-.42,y))
e*=cut
for c,i in zip(CH[:3],range(3)):
    cx=c[0]+c[3]+.07*math.sin(c[2]*2.3+i*2);cz=c[1]+c[4]+.05*math.sin(c[2]*1.9+1+i);e=np.maximum(e,.55*(np.hypot(x-cx,z-cz)<c[7]*1.3)*sm(c[2]-.02,c[2]-.4,y)*(y>c[2]-.6))
wet=np.clip(.45+.5*n2-.35*matm+.2*(1-ch),0,1)
pack('rock',V,N,np.clip(C*(1+n4[:,None]*.35),0,1),F,np.stack([e,wet,matm,ao],1))
pack('tubes',*T)
# crab ground patch
gx=np.linspace(.42,1.62,49);gz=np.linspace(.38,1.58,49);H=[[round(float(top_y(a,b)),4) for a in gx] for b in gz]
ori=[]
for i,c in enumerate(CH[:3]):ori.append([round(float(c[0]+c[3]+.07*math.sin(c[2]*2.3+i*2)),4),float(c[2]),round(float(c[1]+c[4]+.05*math.sin(c[2]*1.9+1+i)),4),float(c[7])])
# ---------- write ----------
blob=bytearray();hd={}
def put(a):
    while len(blob)%4:blob.append(0)
    o=len(blob);blob.extend(a.tobytes());return o
for k,m in OUT.items():
    Vv=m['V'];lo=Vv.min(0);hi=Vv.max(0);q=np.round((Vv-lo)/(hi-lo+1e-9)*65535).astype(np.uint16)
    lin=np.clip(m['C'],0,1)
    hd[k]=dict(n=len(Vv),f=len(m['F'])*3,lo=lo.tolist(),hi=hi.tolist(),p=put(q),nr=put(np.round(np.clip(m['N'],-1,1)*127).astype(np.int8)),c=put(np.round(lin*255).astype(np.uint8)),x=put(np.round(np.clip(m['X'],0,1)*255).astype(np.uint8)),i=put(np.asarray(m['F']).astype(np.uint32)))
    print(k,len(Vv),len(m['F']))
hd['meta']=dict(worms=worms,mus=mus,hero=heroT,ground=dict(x0=.42,x1=1.62,z0=.38,z1=1.58,n=49,h=H),ori=ori)
open('scene.json','w').write(json.dumps(hd,separators=(',',':')));z_=gzip.compress(bytes(blob),9);open('scene.bin.gz','wb').write(z_);print('MB',len(z_)/1e6,heroT,ori)
