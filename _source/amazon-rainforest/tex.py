"""Tiling bark/mud/water detail map (normal + height) and the kapok floss sprite."""
import numpy as np, cv2, math
from numba import njit, prange
from noise import *
@njit(parallel=True,fastmath=True)
def H(n):
    o=np.empty((n,n))
    for i in prange(n):
        for j in range(n):
            x=i/n;y=j/n;w=worley(x*11,y*11,.5,11);w2=worley(x*30,y*30,3.5,30)
            o[i,j]=.24*(1-w)+.20*(1-w2)+.8*fbm(x*5,y*5,2.5,6,5)+.30*abs(gn(x*18,y*18,1.5,18))+.16*abs(gn(x*52,y*52,4.5,52))-.45*max(0.,.32-worley(x*21,y*21,11.5,21))
    return o
n=1024;h=H(n);h=(h-h.min())/(h.max()-h.min());gx=(np.roll(h,-1,1)-np.roll(h,1,1))*n*.022;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*n*.022
l=np.sqrt(gx*gx+gy*gy+1);hh=np.clip((h-h.mean())/h.std()*.19+.5,0,1);im=np.stack([hh,-gy/l*.5+.5,-gx/l*.5+.5],2)
cv2.imwrite('detail.jpg',np.uint8(im*255),[cv2.IMWRITE_JPEG_QUALITY,82,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
r=np.random.default_rng(4);S=256;a=np.zeros((S,S),np.float32)
for _ in range(420):
    an=r.uniform(0,6.28);b=an+r.normal()*1.1;L=r.uniform(40,112);c=np.array([S/2,S/2])+r.normal(size=2)*7;t=np.linspace(0,1,14)[:,None];p=c+np.array([math.cos(an),math.sin(an)])*L*t*.7+np.array([math.cos(b),math.sin(b)])*L*.5*t**2;q=np.zeros((S,S),np.uint8);cv2.polylines(q,[np.int32(p*16)],False,255,1,cv2.LINE_AA,4);a+=q/255*.30
yy,xx=np.mgrid[:S,:S];d=np.hypot(xx-S/2,yy-S/2)/(S/2);a+=np.exp(-(d/.20)**2)*.7;a=np.clip(a*np.clip((1-d)*5,0,1),0,1);v=np.full((S,S),255,np.uint8);s=np.zeros((S,S),np.uint8);cv2.ellipse(s,(S//2+6,S//2+8),(13,9),30,0,360,255,-1,cv2.LINE_AA);v=np.uint8(v*(1-s/255*.9));a=np.maximum(a,s/255)
cv2.imwrite('fluff.webp',np.dstack([v,v,v,np.uint8(a*255)]),[cv2.IMWRITE_WEBP_QUALITY,85])
