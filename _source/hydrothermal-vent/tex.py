import numpy as np, cv2, math
from numba import njit, prange
from noise import *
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
n=1024;h=H(n);h=(h-h.min())/(h.max()-h.min())
gx=(np.roll(h,-1,1)-np.roll(h,1,1))*n*.022;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*n*.022
l=np.sqrt(gx*gx+gy*gy+1);nx,ny=-gx/l,-gy/l
hh=np.clip((h-h.mean())/h.std()*.19+.5,0,1)
im=np.stack([hh,ny*.5+.5,nx*.5+.5],2)
cv2.imwrite('detail.jpg',np.uint8(im*255),[cv2.IMWRITE_JPEG_QUALITY,84,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
@njit(parallel=True,fastmath=True)
def puff(n,sd):
    o=np.zeros((n,n,4));S=48
    for i in prange(n):
        for j in range(n):
            x=(j+.5)/n*2-1;y=1-(i+.5)/n*2;T=1.;zf=0.;ws=0.;sh=0.
            for k in range(S):
                z=1-(k+.5)/S*2;r=math.sqrt(x*x+y*y+z*z)
                q=1-r*1.22+.75*fbm(x*1.7+sd*9,y*1.7,z*1.7,5)+.20*(.5-worley(x*3+sd*5,y*3,z*3))
                if r>.97:q=0.
                d=min(max(q*2.2,0.),1.)*9./S*1.6
                if d>0:
                    a=1-math.exp(-d*1.5);zf+=z*a*T;ws+=a*T;T*=1-a
            o[i,j,3]=1-T;o[i,j,0]=zf/ws if ws>1e-3 else -.2;
    return o
A=np.zeros((512,512,4),np.uint8)
for q in range(4):
    p=puff(256,q+1);z=cv2.GaussianBlur(p[:,:,0],(0,0),2.2);gx=np.gradient(z,axis=1)*128;gy=-np.gradient(z,axis=0)*128
    l=np.sqrt(gx**2+gy**2+1);c=np.stack([np.clip(z*.5+.5,0,1),-gy/l*.5+.5,-gx/l*.5+.5,p[:,:,3]],2)
    A[(q//2)*256:(q//2)*256+256,(q%2)*256:(q%2)*256+256]=np.uint8(np.clip(c,0,1)*255)
cv2.imwrite('puff.webp',A,[cv2.IMWRITE_WEBP_QUALITY,88])
