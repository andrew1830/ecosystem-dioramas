"""Tools for building fish: painted skins, bodies from an outline, and rayed fins.
Fish face +x, up is +y, length 1 from snout to tail tip."""
from common import *
import cv2
from scipy.interpolate import PchipInterpolator, splprep, splev
from scipy.spatial import Delaunay
SS=2 # paint at twice the size, then shrink
def curve(P,n=90,closed=False):
    P=np.array(P,float)
    if closed:P=np.vstack([P,P[:1]])
    t,_=splprep(P.T,s=0,per=closed,k=min(3,len(P)-1));return np.array(splev(np.linspace(0,1,n),t)).T
class Paint:
    """a canvas addressed in fish units: u back from the snout, v up"""
    def __init__(s,rect,u0,u1,v0,v1,sheet):
        s.rect=rect;s.T=sheet;s.th,s.tw=sheet.shape[:2];s.b=(u0,u1,v0,v1);x,y,w,h=rect;s.w,s.h=w*SS,h*SS;s.C=np.zeros((s.h,s.w,3),np.float32);s.H=np.zeros((s.h,s.w),np.float32)
        s.U,s.V=np.meshgrid(u0+(np.arange(s.w)+.5)/s.w*(u1-u0),v1-(np.arange(s.h)+.5)/s.h*(v1-v0));s.k=s.w/(u1-u0)
    def px(s,P):u0,u1,v0,v1=s.b;P=np.asarray(P,float);return np.stack([(P[:,0]-u0)/(u1-u0)*s.w,(v1-P[:,1])/(v1-v0)*s.h],1)
    def mask(s,P,soft=0,smooth=True,closed=True):
        Q=curve(P,160,True) if smooth else np.asarray(P,float);m=np.zeros((s.h,s.w),np.uint8);cv2.fillPoly(m,[np.int32(np.round(s.px(Q)*16))],255,cv2.LINE_AA,4);return s.blur(m,soft)
    def line(s,P,wd,soft=0,smooth=True,taper=False):
        Q=curve(P,120) if smooth and len(P)>2 else np.asarray(P,float);q=s.px(Q);m=np.zeros((s.h,s.w),np.uint8)
        for i in range(len(q)-1):
            t=i/(len(q)-1);w=wd*(1-abs(2*t-1)**4*.7 if taper else 1);cv2.line(m,tuple(np.int32(q[i]*16)),tuple(np.int32(q[i+1]*16)),255,max(1,int(round(w*s.k))),cv2.LINE_AA,4)
        return s.blur(m,soft)
    def blur(s,m,soft):
        m=m.astype(np.float32)/255;return cv2.GaussianBlur(m,(0,0),soft*s.k) if soft>0 else m
    def put(s,col,m,op=1):
        c=hexc(col) if isinstance(col,str) else np.asarray(col);m=(np.clip(m,0,1)*op)[...,None];s.C=s.C*(1-m)+c*m
    def noise(s,f,o=3,sd=0.,fy=None):
        q=np.stack([s.U.ravel()*f+sd,s.V.ravel()*(fy or f),np.full(s.U.size,sd*.7)],1);return nz(q,1.,o,0.).reshape(s.U.shape).astype(np.float32)
    def done(s):
        x,y,w,h=s.rect;c=cv2.resize(np.clip(s.C,0,1),(w,h),interpolation=cv2.INTER_AREA);a=cv2.resize(s.H,(w,h),interpolation=cv2.INTER_AREA);s.T[y:y+h,x:x+w,:3]=c;s.T[y:y+h,x:x+w,3]=.75+.25*np.clip(a,-1,1)
    def uv(s,u,v):
        u0,u1,v0,v1=s.b;x,y,w,h=s.rect;return np.stack([(x+(u-u0)/(u1-u0)*w)/s.tw,(y+(v1-v)/(v1-v0)*h)/s.th],1)
def pick(P):
    P=np.array(P,float);P=P[np.argsort(P[:,0])];_,i=np.unique(P[:,0],return_index=True);return PchipInterpolator(P[i,0],P[i,1])
def ringbody(top,bot,wid,u,K,pw,bump=None):
    """a body from its outline, its half-width and how lens-like it is"""
    a=np.arange(K)/K*2*np.pi;V=[]
    for x in u:
        t,b,w=top(x),bot(x),wid(x);yc,h=(t+b)/2,(t-b)/2;s,c=np.sin(a),np.cos(a);V.append(np.stack([np.full(K,x),yc+h*np.sign(s)*np.abs(s)**.94,w*np.sign(c)*np.abs(c)**pw],1))
    V=np.concatenate(V)
    if bump:V=bump(V)
    n=len(u);F=tube(n,K);e0,e1=len(V),len(V)+1;V=np.vstack([V,V[:K].mean(0),V[-K:].mean(0)]);j=np.arange(K);k=(j+1)%K;F=np.concatenate([F,np.stack([np.full(K,e0),k,j],1),np.stack([np.full(K,e1),(n-1)*K+j,(n-1)*K+k],1)])
    N=normals(V,F);c=V-np.array([0,0,0])
    if (N*np.stack([V[:,0]*0,V[:,1]-(top(np.clip(V[:,0],u[0],u[-1]))+bot(np.clip(V[:,0],u[0],u[-1])))/2,V[:,2]],1)).sum()<0:F=F[:,::-1];N=-N
    return V,N,F
def flip(V,N,F):
    """paint space runs snout to tail; the model faces +x"""
    V=V*[-1,1,1];N=N*[-1,1,1];return V,N,F[:,::-1]
def fin(B,T_,n,m,col,op,typ,lift=None,both=False):
    """a membrane between a base curve and an edge curve. aX: along the base, out along the ray, kind, opacity"""
    B=curve(B,n);T_=curve(T_,n);V=[];X=[];C=[]
    for i in range(n):
        for j in range(m):
            t=j/(m-1);p=B[i]*(1-t)+T_[i]*t;V.append([p[0],p[1],0 if lift is None else lift(i/(n-1),t)]);X.append([i/(n-1),t,typ,op(i/(n-1),t)]);C.append(col(i/(n-1),t))
    V=np.array(V);F=gridF(n,m);return V,normals(V,F),np.array(C),F,np.array(X)
lerp=lambda a,b,t:np.asarray(a)*(1-t)+np.asarray(b)*t
ss1=lambda a,b,x:float(np.clip((x-a)/(b-a),0,1))**2*(3-2*float(np.clip((x-a)/(b-a),0,1)))
