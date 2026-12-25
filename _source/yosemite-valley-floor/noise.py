import numpy as np
from numba import njit, prange
rng=np.random.default_rng(7); P=rng.permutation(256).astype(np.int64); P=np.concatenate([P,P])
G=rng.normal(size=(256,3)); G/=np.linalg.norm(G,axis=1)[:,None]
@njit(fastmath=True,inline='always')
def _h(i,j,k,per):
    if per>0: i%=per;j%=per;k%=per
    return P[P[P[i&255]+(j&255)]+(k&255)]
@njit(fastmath=True)
def gn(x,y,z,per=0):
    i=int(np.floor(x));j=int(np.floor(y));k=int(np.floor(z)); x-=i;y-=j;z-=k
    u=x*x*x*(x*(x*6-15)+10);v=y*y*y*(y*(y*6-15)+10);w=z*z*z*(z*(z*6-15)+10)
    s=0.0
    for a in range(2):
        for b in range(2):
            for c in range(2):
                g=G[_h(i+a,j+b,k+c,per)]
                s+=(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)*(g[0]*(x-a)+g[1]*(y-b)+g[2]*(z-c))
    return s*1.6
@njit(fastmath=True)
def fbm(x,y,z,o=4,per=0):
    s=0.0;a=.5
    for q in range(o):
        s+=a*gn(x+17.3*q*(per==0),y,z+9.1*q*(per==0),per); x*=2;y*=2;z*=2;per*=2;a*=.5
    return s
@njit(fastmath=True)
def billow(x,y,z,o=3):
    s=0.0;a=.5
    for q in range(o):
        s+=a*abs(gn(x+7*q,y+3*q,z)); x*=2.1;y*=2.1;z*=2.1;a*=.5
    return s
@njit(fastmath=True)
def worley(x,y,z,per=0):
    i=int(np.floor(x));j=int(np.floor(y));k=int(np.floor(z)); m=9.0
    for a in range(-1,2):
        for b in range(-1,2):
            for c in range(-1,2):
                h=_h(i+a,j+b,k+c,per)
                dx=i+a+(h*37%256)/256-x;dy=j+b+(h*91%256)/256-y;dz=k+c+(h*151%256)/256-z
                m=min(m,dx*dx+dy*dy+dz*dz)
    return np.sqrt(m)
