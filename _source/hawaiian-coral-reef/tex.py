"""Shared surface textures: rock grain, coral polyps, sunlight caustics, soft sand puffs."""
import numpy as np, cv2, math
from numba import njit, prange
from noise import *
def save(name,h,s,q):
    n=len(h);gx=(np.roll(h,-1,1)-np.roll(h,1,1))*n*s;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*n*s;l=np.sqrt(gx*gx+gy*gy+1)
    hh=np.clip((h-h.mean())/h.std()*.19+.5,0,1);im=np.stack([hh,-gy/l*.5+.5,-gx/l*.5+.5],2)
    cv2.imwrite(name,np.uint8(im*255),[cv2.IMWRITE_JPEG_QUALITY,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
# ---------- reef rock: pitted, crusted ----------
@njit(parallel=True,fastmath=True)
def H(n):
    o=np.empty((n,n))
    for i in prange(n):
        for j in range(n):
            x=i/n;y=j/n
            w=worley(x*9,y*9,.5,9);w2=worley(x*26,y*26,3.5,26);w3=worley(x*70,y*70,7.5,70)
            f=fbm(x*6,y*6,2.5,5,6);pit=worley(x*17,y*17,11.5,17)
            o[i,j]=.30*(1-w)+.30*(1-w2)+.26*(1-w3)+.62*f+.22*abs(gn(x*40,y*40,1.5,40))-.7*max(0.,.36-pit)-.5*max(0.,.30-worley(x*44,y*44,21.5,44))
    return o
h=H(1024);h=(h-h.min())/(h.max()-h.min());save('detail.jpg',h,.022,78)
# ---------- coral polyps: a honeycomb of little cups, each with a ring of tentacles ----------
def polyps(n,k):
    r=np.random.default_rng(3);g=[]
    for i in range(k):
        for j in range(k):g.append(((i+.5*(j%2)+r.uniform(-.17,.17))/k,(j+.5+r.uniform(-.17,.17))/k))
    g=np.array(g)
    @njit(parallel=True,fastmath=True)
    def f(n,g,k):
        o=np.empty((n,n))
        for i in prange(n):
            for j in range(n):
                x=(i+.5)/n;y=(j+.5)/n;a=9.;b=9.;ax=0.;ay=0.
                for q in range(len(g)):
                    dx=x-g[q,0];dx-=round(dx);dy=y-g[q,1];dy-=round(dy);d=dx*dx+dy*dy
                    if d<a:b=a;a=d;ax=dx;ay=dy
                    elif d<b:b=d
                a=math.sqrt(a)*k;b=math.sqrt(b)*k;an=math.atan2(ay,ax)
                wall=min(1.,(b-a)*2.6);cup=math.exp(-(a/.17)**2);ring=math.exp(-((a-.27)/.075)**2)*(.55+.45*math.cos(an*8))
                o[i,j]=.55*wall*(1-.35*wall)-.62*cup+.42*ring
        return o
    return f(n,g,k)
h=polyps(512,14);h=cv2.GaussianBlur(np.tile(h,(3,3)),(0,0),1.1)[512:1024,512:1024];save('polyp.jpg',h,.030,80)
# ---------- caustics: light bent by a rippled surface, landed on a floor (two tiling layers) ----------
def caustic(n,seed,D):
    r=np.random.default_rng(seed);k=np.fft.fftfreq(n,1/n);kx,ky=np.meshgrid(k,k,indexing='ij');q=np.hypot(kx,ky)
    amp=np.exp(-((q-5.2)/2.3)**2)+.30*np.exp(-((q-11)/4.)**2);sp=(r.normal(size=(n,n))+1j*r.normal(size=(n,n)))*amp
    f=lambda m:np.real(np.fft.ifft2(sp*m));gx=f(1j*kx);gy=f(1j*ky);s=np.sqrt((gx**2+gy**2).mean());gx*=D/s;gy*=D/s
    S=4;g=cv2.resize(np.dstack([np.tile(gx,(1,1)),np.tile(gy,(1,1))]).astype(np.float32),(n*S,n*S),interpolation=cv2.INTER_CUBIC)
    I,J=np.mgrid[:n*S,:n*S];X=(I/S+g[...,0]*n)%n;Y=(J/S+g[...,1]*n)%n
    o=np.zeros((n,n));i=X.astype(int)%n;j=Y.astype(int)%n;fx=X%1;fy=Y%1
    for a in(0,1):
        for b in(0,1):np.add.at(o,((i+a)%n,(j+b)%n),(fx if a else 1-fx)*(fy if b else 1-fy))
    o/=S*S;o=cv2.GaussianBlur(np.tile(o,(3,3)).astype(np.float32),(0,0),.9)[n:2*n,n:2*n];return o
a,b=caustic(512,5,.030),caustic(512,9,.030)
enc=lambda o:np.uint8(np.clip((o/4.6)**.62,0,1)*255)
cv2.imwrite('caustic.webp',np.dstack([np.zeros((512,512),np.uint8),enc(b),enc(a)]),[cv2.IMWRITE_WEBP_QUALITY,76]);print('caustic mean/max',a.mean(),a.max(),np.percentile(a,[5,50,90,99]))
# ---------- soft lit puffs for clouds of sand ----------
@njit(parallel=True,fastmath=True)
def puff(n,sd):
    o=np.zeros((n,n,4));S=40
    for i in prange(n):
        for j in range(n):
            x=(j+.5)/n*2-1;y=1-(i+.5)/n*2;T=1.;zf=0.;ws=0.
            for k in range(S):
                z=1-(k+.5)/S*2;r=math.sqrt(x*x+y*y+z*z)
                q=1-r*1.22+.75*fbm(x*1.7+sd*9,y*1.7,z*1.7,5)+.20*(.5-worley(x*3+sd*5,y*3,z*3))
                if r>.97:q=0.
                d=min(max(q*2.2,0.),1.)*9./S*1.6
                if d>0:a=1-math.exp(-d*1.5);zf+=z*a*T;ws+=a*T;T*=1-a
            o[i,j,3]=1-T;o[i,j,0]=zf/ws if ws>1e-3 else -.2
    return o
A=np.zeros((384,384,4),np.uint8);m=192
for q in range(4):
    p=puff(m,q+1);z=cv2.GaussianBlur(p[:,:,0],(0,0),1.8);gx=np.gradient(z,axis=1)*96;gy=-np.gradient(z,axis=0)*96
    l=np.sqrt(gx**2+gy**2+1);c=np.stack([np.clip(z*.5+.5,0,1),-gy/l*.5+.5,-gx/l*.5+.5,p[:,:,3]],2);A[(q//2)*m:(q//2)*m+m,(q%2)*m:(q%2)*m+m]=np.uint8(np.clip(c,0,1)*255)
cv2.imwrite('puff.webp',A,[cv2.IMWRITE_WEBP_QUALITY,82])
