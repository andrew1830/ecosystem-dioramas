"""The lava rock: a pinnacle with an arch, a mound with a crevice, and the sand between them."""
from common import *
import sys
# x y z rx ry rz
RK=np.array([
 [1.05,.60,-.58,.78,.58,.56],[.86,1.08,-.62,.54,.42,.44],[1.34,.92,-.42,.40,.40,.42],[.70,.93,-.10,.50,.17,.42],[1.64,.26,-.12,.24,.52,.34],[.20,.26,-.62,.32,.46,.36],[1.10,1.38,-.72,.34,.26,.32],
 [-1.02,.26,-.42,.74,.58,.56],[-.80,.66,-.58,.48,.40,.40],[-1.50,.28,-.10,.34,.44,.42],[-1.02,.90,.02,.56,.13,.42],[-1.02,.20,.22,.60,.24,.42],[-.52,.30,.02,.20,.44,.30],
 [-.12,.06,-1.12,.52,.36,.40],[-1.25,-.02,1.05,.27,.20,.22],[1.50,.0,.92,.24,.17,.22]])
@njit(fastmath=True,inline='always')
def smax(a,b,k):
    h=max(k-abs(a-b),0.)/k; return max(a,b)+h*h*k*.25
@njit(fastmath=True)
def sandh(x,z):
    y=.035+.045*gn(x*.8+3.1,0.,z*.8)+.075*min(max((-z-.1)/1.4,0.),1.)
    m=min(max((z+.7)/.9,0.),1.)
    return y+.0095*m*math.sin((x*.40+z*.92)*42.+3.2*gn(x*1.5,2.,z*1.5))+.006*gn(x*7.,5.,z*7.)
@njit(fastmath=True)
def body(x,y,z):
    """rock alone, before the sand"""
    wx=x+.10*gn(x*1.7,y*1.3,z*1.7);wy=y+.04*gn(x*2.1,y*2.1+9.,z*2.1);wz=z+.10*gn(x*1.7+40.,y*1.3,z*1.7);d=9.
    for i in range(RK.shape[0]):
        p=RK[i];d=smin(d,el(wx-p[0],wy-p[1],wz-p[2],p[3],p[4],p[5]),.13)
    if d<.35:
        d-=.085*fbm(x*2.1,y*1.9,z*2.1,3)
        d-=.060*(.5-worley(x*4.1+.3*gn(x*5.,y*5.,z*5.),y*3.8,z*4.1))*1.3
        d-=.024*(.5-worley(x*11.,y*10.,z*11.))+.014*fbm(x*12.,y*12.,z*12.,3)
    # the arch runs straight through; the crevice has a back wall
    a=math.sqrt(((wx-.93-.16*z)/.55)**2+((y-.20)/.41)**2);a=(a-1)*.42
    if z<-1.4:a=9.
    d=smax(d,-a-.012*fbm(x*7.,y*7.,z*7.,2),.07)
    c=el(x+1.00,y-.650,z-.44,.50,.155,.50)
    d=smax(d,-c-.010*fbm(x*9.,y*9.,z*9.,2),.045)
    return d
@njit(fastmath=True)
def rock(x,y,z):
    d=smin(body(x,y,z),(y-sandh(x,z))*.9,.035)
    r=math.hypot(x,z);cut=r-1.93+.006*fbm(x*6,y*6,z*6,2)
    return max(smax(d,cut,.035),-.62-y)
@njit(parallel=True,fastmath=True)
def grid(xs,ys,zs):
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for k in range(len(zs)):o[i,j,k]=rock(xs[i],ys[j],zs[k])
    return o
@njit(fastmath=True)
def _ray(ox,oy,oz,dx,dy,dz,n):
    t=0.
    for _ in range(n):
        s=rock(ox+dx*t,oy+dy*t,oz+dz*t)
        if s<.002:return t
        t+=max(.003,s*.45)
        if t>6:break
    return -1.
def ray(o,d):
    d=unit(d);t=_ray(*np.array(o,float),*d,900);return np.array(o,float)+d*max(t,0.),t>=0
def grad(p,e=.03):
    E=np.eye(3)*e;return unit(np.array([rock(*(p+E[i]))-rock(*(p-E[i])) for i in range(3)]))
def top(x,z,y0=2.4):return ray((x,y0,z),(0,-1,0))[0]
if __name__=='__main__':
    v=.0195
    V,F=mc(lambda a,b,c:grid(a,b,c),(),((-2.03,2.04),(-.68,1.95),(-2.03,2.04)),v);print('rock raw',len(F))
    o=add('rock',V,F);decimate(o,.34)
    # what stands on the rock also darkens it
    import os
    if os.path.exists('parts/corals.npz'):
        Z=np.load('parts/corals.npz');I=json.load(open('parts/corals.json'))['inst'];n=0
        for k,L in I.items():
            if f'{k}|V' not in Z.files:continue
            m=add('occ_'+k,Z[f'{k}|V'],Z[f'{k}|F']).data
            for q in L:
                e=bpy.data.objects.new('i',m);sc.collection.objects.link(e);e.location=q[:3];e.scale=(q[3],)*3;e.rotation_mode='QUATERNION';e.rotation_quaternion=(q[7],q[4],q[5],q[6]);n+=1
            bpy.data.objects['occ_'+k].location=(50,0,0)
        print('occluders',n)
    ao=bakeAO(o,.70,96);V,N,F=read(o);print('rock',len(V),len(F))
    x,y,z=V.T;R=np.hypot(x,z);n1,n2,n3,n4,n5=nz(V,1.7,4,0.),nz(V,4.2,4,30.),nz(V,3.1,4,60.),nz(V,11.,3,90.),nz(V,2.4,3,120.)
    sh=np.array([sandh(a,b) for a,b in zip(x,z)]);bd=np.array([body(*p) for p in V])
    sand=sm(.010,.040,bd+.02*n4)*(np.abs(y-sh)<.06)*sm(.1,.5,N[:,1]);dust=sm(.35,.85,N[:,1])*sm(.22,.0,y-sh)*(1-sand)
    t=lambda h:np.tile(hexc(h),(len(V),1))
    # crusts that grow over the rock: colour here, bare rock and the ragged edge between them in the shader
    crev=sm(.12,-.05,z-.10)*(np.abs(x+1.0)<.56)*(np.abs(y-.64)<.24);up=N[:,1]
    cr=[('#c76f93',sm(-.02,.30,n5+n4*.2-.10*up)*.95),('#8f4f8a',sm(.02,.34,n2-n5*.6)*sm(.6,-.4,up)*.95),('#8b8650',sm(-.02,.32,n2+.24*up-n5*.3)*.80),('#d8632a',sm(.16,.32,nz(V,5.3,3,210.))*sm(.45,-.3,up)),('#5f86c4',sm(.14,.30,nz(V,2.7,3,310.)+.10*up)*sm(-.05,.35,up)*(y>.45)*(1-crev)),('#b3ab58',sm(.10,.26,nz(V,2.9,3,410.))*sm(-.2,.3,up)*(y>.3)),('#9b6a8c',crev*.85),('#e9dcc0',dust*.9)]
    w=np.array([q for _,q in cr]);w=w*(1-.96*sm(.150,.085,np.hypot(np.maximum(np.abs(x+.985)-.185,0),z-.365))*(np.abs(y-.96)<.12)) # a bare shelf for the urchin to write on
    k=w**5+1e-9;C=np.einsum('ij,ik->jk',k/k.sum(0),np.array([hexc(h) for h,_ in cr]));cov=np.clip(w.max(0),0,1);C=C*(1+n4[:,None]*.25)
    C=mix(C,mix(t('#d8c9a8'),t('#eadcbe'),sm(-.2,.2,n4)),sand);cov=np.maximum(cov,sand)
    # cut face: sand over limestone over basalt
    face=sm(1.895,1.915,R)*(np.abs(N[:,1])<.62);st=y+.035*np.sin(np.arctan2(z,x)*3+1)+.07*n1
    S=mix(t('#d8c49c'),t('#efe2c4'),.5+.5*np.sin(st*90+n4*4));L=mix(t('#a99a80'),t('#d9cdb4'),sm(-.2,.25,n2+n4*.5));L=mix(L,t('#7d7263'),sm(.10,.30,nz(V,7.,3,510.))*.8)
    pil=wz(V*np.array([1,1.5,1]),4.2,7.);B=mix(t('#37302d'),t('#6d5a4c'),sm(.55,.15,pil));B=mix(B,t('#8a4b30'),sm(.10,.30,n3)*.55);B=mix(B,t('#1d1918'),sm(.62,.75,pil))
    K=mix(B,L,sm(-.33,-.29,st));K=mix(K,S,sm(-.105,-.085,st));hi=sh>.12;fc=face*(1-((y>sh-.02)&(bd<.02)));C=mix(C,K,fc);cov=np.maximum(cov,fc)
    pale=np.clip(.45+1.3*n3+.35*n1,0,1);pale*=1-.95*sm(.17,.08,np.hypot(np.maximum(np.abs(x+.985)-.185,0),z-.350))*(np.abs(y-.96)<.12);kind=np.clip(sand+fc*sm(-.10,-.085,st)*(bd>0),0,1)
    pack('rock',V,N,np.clip(C,0,1),F,np.stack([kind,pale,cov,ao],1))
    # heights under the shark, and where the crevice's floor and roof are
    gx=np.linspace(-.7,1.9,66);gz=np.linspace(-.6,1.8,61);H=[[round(float(sandh(a,b)),4) for a in gx] for b in gz]
    fx=np.linspace(-1.35,-.62,30);fl=[];rf=[]
    for a in fx:
        p,_=ray((a,.64,.34),(0,-1,0));q,_=ray((a,.64,.34),(0,1,0));fl.append(round(float(p[1]),4));rf.append(round(float(q[1]),4))
    b,ok=ray((-.5,1.02,.21),(1,-.02,0));bn=grad(b);print('bite',b,bn,ok);META['bite']=dict(p=np.round(b,4).tolist(),n=np.round(bn,3).tolist())
    META['sand']=dict(x0=-.7,x1=1.9,z0=-.6,z1=1.8,nx=66,nz=61,h=H);META['crev']=dict(x0=-1.35,x1=-.62,z=.34,fl=fl,rf=rf);print('crevice floor',fl[::4],'roof',rf[::4])
    part('reef')
