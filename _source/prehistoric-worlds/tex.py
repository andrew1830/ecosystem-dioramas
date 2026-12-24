"""Tiling close-up maps: 'detail' for soil, rock and bark, 'scales' for reptile skin. Red and green tilt the surface, blue is height."""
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
@njit(fastmath=True)
def cells(x,y,per,sd):
    i=int(np.floor(x));j=int(np.floor(y));a=9.;b=9.;h=0.
    for u in range(-1,2):
        for v in range(-1,2):
            q=P[P[((i+u)%per+sd)&255]+((j+v)%per)];dx=i+u+.5+((q*37%256)/256-.5)*.72-x;dy=j+v+.5+((q*91%256)/256-.5)*.72-y;d=dx*dx+dy*dy
            if d<a:b=a;a=d;h=(q*151%256)/256
            elif d<b:b=d
    return np.sqrt(a),np.sqrt(b),h
@njit(parallel=True,fastmath=True)
def scales(n):
    o=np.empty((n,n))
    for i in prange(n):
        for j in range(n):
            x=i/n;y=j/n;wx=.020*gn(x*6,y*6,1.5,6);wy=.020*gn(x*6,y*6,7.5,6)
            a,b,h=cells((x+wx)*24,(y+wy)*24,24,3);e=min(max((b-a)/.34,0.),1.);e=e*e*(3-2*e);big=e*(.62+.38*h)*(1-.30*a)
            c,d,g=cells((x+wx)*62,(y+wy)*62,62,9);f=min(max((d-c)/.36,0.),1.);f=f*f*(3-2*f)
            m=min(max((gn(x*4,y*4,3.5,4)+.12)*2.6,0.),1.) # patches of larger scales among fine ones
            w=abs(gn(x*5,y*11,5.5,1) if False else gn(x*7,y*7,9.5,7)) # soft folds
            o[i,j]=(big*m+f*.55*(1-m*.75))*.85+.05*f+.42*min(w*2.4,.5)+.10*fbm(x*9,y*9,4.5,3,9)
    return o
def save(h,name,n,q,st):
    h=(h-h.min())/(h.max()-h.min());gx=(np.roll(h,-1,1)-np.roll(h,1,1))*n*st;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*n*st;l=np.sqrt(gx*gx+gy*gy+1);hh=np.clip((h-h.mean())/h.std()*.19+.5,0,1)
    cv2.imwrite(name,np.uint8(np.stack([hh,-gy/l*.5+.5,-gx/l*.5+.5],2)*255),[cv2.IMWRITE_JPEG_QUALITY,q])
save(soil(768),'detail.jpg',768,78,.022);save(cv2.GaussianBlur(scales(1024),(0,0),.8),'scales.jpg',1024,70,.010)
