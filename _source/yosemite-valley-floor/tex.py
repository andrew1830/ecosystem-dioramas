"""Tiling close-up maps: 'detail' for soil, rock and bark. Red and green tilt the surface, blue is height."""
import numpy as np, cv2, math
from numba import njit, prange
from noise import *
@njit(parallel=True,fastmath=True)
def soil(n):
    o=np.empty((n,n))
    for i in prange(n):
        for j in range(n):
            x=i/n;y=j/n;w=worley(x*11,y*11,.5,11);w2=worley(x*30,y*30,3.5,30)
            o[i,j]=.24*(1-w)+.20*(1-w2)+.8*fbm(x*5,y*5,2.5,6,5)+.30*abs(gn(x*18,y*18,1.5,18))+.16*abs(gn(x*52,y*52,4.5,52))-.45*max(0.,.32-worley(x*21,y*21,11.5,21))
    return o
def save(h,name,n,q,st):
    h=(h-h.min())/(h.max()-h.min());gx=(np.roll(h,-1,1)-np.roll(h,1,1))*n*st;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*n*st;l=np.sqrt(gx*gx+gy*gy+1);hh=np.clip((h-h.mean())/h.std()*.19+.5,0,1)
    cv2.imwrite(name,np.uint8(np.stack([hh,-gy/l*.5+.5,-gx/l*.5+.5],2)*255),[cv2.IMWRITE_JPEG_QUALITY,q])
save(soil(768),'detail.jpg',768,78,.022)
# a soft round puff for mist and smoke
n=128;q=(np.arange(n)+.5)/n*2-1;X,Y=np.meshgrid(q,q);r=np.hypot(X,Y);f=np.array([[fbm(a*2.2+3,b*2.2,1.5,5) for a in q] for b in q]);d=np.clip(1-r-.55*np.maximum(0,-f)*1.2+.25*f,0,1)**1.6*(r<1);l=np.clip(.62-.30*Y+.55*f,0,1);cv2.imwrite('puff.webp',np.uint8(np.dstack([l,l,l,np.clip(d*1.25,0,1)])*255),[cv2.IMWRITE_WEBP_QUALITY,82])
