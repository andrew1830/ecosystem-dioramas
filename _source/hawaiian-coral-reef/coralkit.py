"""Tools for building corals: melted capsules with a bumpy skin, meshed, thinned and shaded in Blender."""
from common import *
@njit(parallel=True,fastmath=True)
def caps(C,k,amp,frq,fine,xs,ys,zs):
    """many tapered, optionally flattened capsules, melted together, with a bumpy skin"""
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for m in range(len(zs)):
                x=xs[i];y=ys[j];z=zs[m];d=9.
                for c in range(len(C)):
                    q=C[c];s=((x-q[0])*q[8]+(y-q[1])*q[9]+(z-q[2])*q[10])*(q[11]-1.)
                    e=rc(x+q[8]*s,y+q[9]*s,z+q[10]*s,q[0],q[1],q[2],q[3],q[4],q[5],q[6],q[7]);d=smin(d,e,k)
                if d<.12:
                    if amp>0:d-=amp*max(0.,.62-worley(x*frq,y*frq,z*frq))-amp*.12
                    if fine>0:d-=fine*fbm(x*9.,y*9.,z*9.,3)
                o[i,j,m]=d
    return o
def cap(a,b,ra,rb,n=(0,0,1),sq=1.):return [*a,*b,ra,rb,*unit(n),sq]
def bake(name,C,k,amp,frq,fine,v,tris,col,rng,aod=.45,floor=True):
    C=np.array(C,float);P=np.concatenate([C[:,:3],C[:,3:6]]);r=C[:,6:8].max()+.06
    lo=P.min(0)-r;hi=P.max(0)+r;lo[1]=max(lo[1],-.10);V,F=mc(lambda a,b,c:caps(C,k,amp,frq,fine,a,b,c),(),tuple(zip(lo,hi)),v)
    o=add(name,V,F);n=len(F);decimate(o,min(1,tris/n))
    if floor:g=add('g',[[-3,0,-3],[3,0,-3],[3,0,3],[-3,0,3]],[[0,2,1],[0,3,2]])
    ao=bakeAO(o,aod,64)
    if floor:drop(g)
    V,N,F=read(o);drop(o);c,tip=col(V,N,ao);pack(name,V,N,np.clip(c,0,1),F,np.stack([tip,rng.random(len(V))*0,tip*0,np.clip(ao*1.05,0,1)],1))
def ball(n,cap_=1.6):
    i=np.arange(n)+.5;p=np.arccos(1-i/n*(1-math.cos(cap_)));t=math.pi*(1+5**.5)*i;return np.stack([np.sin(p)*np.cos(t),np.cos(p),np.sin(p)*np.sin(t)],1)
def cauli_caps(seed,n=19):
    r=np.random.default_rng(seed);C=[cap((0,-.06,0),(0,.16,0),.26,.24)]
    for d in ball(n,1.50):
        d=unit(d+r.normal(size=3)*.10);d[1]=max(d[1],.10);d=unit(d);L=r.uniform(.80,.98)*(1-.10*d[1]);w=unit(np.cross(d,r.normal(size=3)));nn=np.cross(d,w)
        m=d*L*.52;C.append(cap(d*.12,m,.12,.115,nn,1.25));k=3 if r.random()<.6 else 2
        for q in range(k):
            a=(q-(k-1)/2)*r.uniform(.44,.60);e=unit(d*math.cos(a)+w*math.sin(a)+nn*r.normal()*.10);tip=m+e*L*.44;C.append(cap(m,tip,.108,.112,nn,1.45))
            if r.random()<.45:s=unit(e+w*r.choice([-1,1])*.9);C.append(cap(tip-e*.05,tip+s*.10,.095,.090,nn,1.4))
    return C
