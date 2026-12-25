"""Animals from lofted spines: each limb, neck, tail, skull or jaw is a curve with its own height, depth and width along the way.
The curves are blended into one skin, meshed twice (body, and a finer head), weighted to bones, painted and given baked shading."""
import numpy as np, math, json, os, sys
from numba import njit, prange
from skimage.measure import marching_cubes
from scipy.interpolate import PchipInterpolator, CubicSpline
import common as K
from common import hexc, sm, mix, unit, nz, wz, MB, normals
from noise import fbm, gn, worley
@njit(fastmath=True,inline='always')
def smin(a,b,k):
    if k<=0:return min(a,b)
    h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25
@njit(fastmath=True,inline='always')
def smax(a,b,k):return -smin(-a,-b,k)
@njit(fastmath=True)
def seg(px,py,pz,A,B,e):
    """distance to one piece of a spine; also where along it, and how high on the section"""
    tx=B[0]-A[0];ty=B[1]-A[1];tz=B[2]-A[2];L=math.sqrt(tx*tx+ty*ty+tz*tz)+1e-9;tx/=L;ty/=L;tz/=L
    t=((px-A[0])*tx+(py-A[1])*ty+(pz-A[2])*tz)/L;c=min(max(t,0.),1.);a=(t-c)*L
    qx=px-A[0]-tx*c*L;qy=py-A[1]-ty*c*L;qz=pz-A[2]-tz*c*L
    lx=-tx*tz;ly=-ty*tz;lz=1-tz*tz;m=math.sqrt(lx*lx+ly*ly+lz*lz)+1e-9;lx/=m;ly/=m;lz/=m
    nx=ly*tz-lz*ty;ny=lz*tx-lx*tz;nn=lx*ty-ly*tx
    n=qx*nx+qy*ny+qz*nn;l=qx*lx+qy*ly+qz*lz
    up=A[3]+(B[3]-A[3])*c;dn=A[4]+(B[4]-A[4])*c;w=A[5]+(B[5]-A[5])*c;r=up if n>0 else dn;ra=min(r,w)
    if e<=2.01:
        k0=math.sqrt((n/r)**2+(l/w)**2+(a/ra)**2);k1=math.sqrt((n/r/r)**2+(l/w/w)**2+(a/ra/ra)**2)+1e-9
        d=k0*(k0-1)/k1 if k0>.25 else (k0-1)*ra
    else:
        k0=(abs(n/r)**e+abs(l/w)**e+abs(a/ra)**e)**(1/e);q=math.sqrt(n*n+l*l+a*a);d=(k0-1)/k0*q if k0>.35 else (k0-1)*ra
    return d,c,n/r,l
@njit(fastmath=True)
def field(x,y,z,S,off,sp,E,am,fr,sd):
    """S fine stations, off spine starts, sp per spine (k,e,grp,cx,cy,cz,R), E ellipsoids"""
    d0=9.;d1=9.
    for s in range(len(sp)):
        k=sp[s,0];g=sp[s,2];cur=d1 if g>0 else d0
        if math.sqrt((x-sp[s,3])**2+(y-sp[s,4])**2+(z-sp[s,5])**2)-sp[s,6]>min(cur,.08)+k:continue
        d=9.
        for i in range(off[s],off[s+1]-1):
            q,_,_,_=seg(x,y,z,S[i],S[i+1],sp[s,1]);d=min(d,q)
        if g>0:d1=smin(d1,d,k)
        else:d0=smin(d0,d,k)
    for i in range(len(E)):
        c=E[i];dx=x-c[0];dy=y-c[1];dz=z-c[2]
        X=dx*c[9]+dy*c[10]+dz*c[11];Y=dx*c[12]+dy*c[13]+dz*c[14];Z=dx*c[15]+dy*c[16]+dz*c[17]
        R=max(c[3],c[4],c[5]);k=c[6]
        if math.sqrt(X*X+Y*Y+Z*Z)-R>k+.03:continue
        k0=math.sqrt((X/c[3])**2+(Y/c[4])**2+(Z/c[5])**2);k1=math.sqrt((X/c[3]**2)**2+(Y/c[4]**2)**2+(Z/c[5]**2)**2)+1e-9
        d=k0*(k0-1)/k1 if k0>.25 else (k0-1)*min(c[3],c[4],c[5])
        if c[8]>0:
            if c[7]>0:d1=smin(d1,d,k)
            else:d1=smax(d1,-d,k)
        else:
            if c[7]>0:d0=smin(d0,d,k)
            else:d0=smax(d0,-d,k)
    d=min(d0,d1)
    if am>0 and abs(d)<.05:d-=am*fbm(x*fr+sd,y*fr,z*fr,3)
    return d
@njit(parallel=True,fastmath=True)
def grid(S,off,sp,E,am,fr,sd,xs,ys,zs):
    """block by block: blocks far from the skin are filled from one sample"""
    nx,ny,nz_=len(xs),len(ys),len(zs);o=np.empty((nx,ny,nz_),np.float32);B=6
    for bi in prange((nx+B-1)//B):
        for bj in range((ny+B-1)//B):
            for bk in range((nz_+B-1)//B):
                i0=bi*B;j0=bj*B;k0=bk*B;i1=min(nx,i0+B);j1=min(ny,j0+B);k1=min(nz_,k0+B)
                d=field((xs[i0]+xs[i1-1])/2,(ys[j0]+ys[j1-1])/2,(zs[k0]+zs[k1-1])/2,S,off,sp,E,0.,fr,sd)
                R=1.2*math.sqrt((xs[i1-1]-xs[i0])**2+(ys[j1-1]-ys[j0])**2+(zs[k1-1]-zs[k0])**2)+.014
                if abs(d)>R:o[i0:i1,j0:j1,k0:k1]=d;continue
                for i in range(i0,i1):
                    for j in range(j0,j1):
                        for k in range(k0,k1):o[i,j,k]=field(xs[i],ys[j],zs[k],S,off,sp,E,am,fr,sd)
    return o
@njit(parallel=True,fastmath=True)
def grad(V,S,off,sp,E,am,fr,sd,h):
    o=np.empty((len(V),3))
    for i in prange(len(V)):
        x,y,z=V[i]
        o[i,0]=field(x+h,y,z,S,off,sp,E,am,fr,sd)-field(x-h,y,z,S,off,sp,E,am,fr,sd);o[i,1]=field(x,y+h,z,S,off,sp,E,am,fr,sd)-field(x,y-h,z,S,off,sp,E,am,fr,sd);o[i,2]=field(x,y,z+h,S,off,sp,E,am,fr,sd)-field(x,y,z-h,S,off,sp,E,am,fr,sd)
    return o
@njit(parallel=True)
def near(V,S,a,b,e):
    """per vertex: distance to one spine, station number (fractional), height on the section, side"""
    o=np.empty((len(V),4))
    for i in prange(len(V)):
        m=9.;u=0.;h=0.;l=0.
        for s in range(a,b-1):
            d,c,n,q=seg(V[i,0],V[i,1],V[i,2],S[s],S[s+1],e)
            if d<m:m=d;u=s-a+c;h=n;l=q
        o[i,0]=m;o[i,1]=u;o[i,2]=h;o[i,3]=l
    return o
def rotm(ax=0,ay=0,az=0):
    c,s=math.cos,math.sin;X=np.array([[1,0,0],[0,c(ax),-s(ax)],[0,s(ax),c(ax)]]);Y=np.array([[c(ay),0,s(ay)],[0,1,0],[-s(ay),0,c(ay)]]);Z=np.array([[c(az),-s(az),0],[s(az),c(az),0],[0,0,1]]);return Z@Y@X
class Frame:
    """a local space, e.g. a skull: at p, pitched by a degrees, scaled"""
    def __init__(s,p=(0,0,0),pitch=0,scale=1.,yaw=0):s.p=np.array(p,float);s.R=rotm(0,math.radians(yaw),math.radians(pitch));s.k=scale
    def __call__(s,q):return (np.asarray(q,float)*s.k)@s.R.T+s.p
class Beast:
    def __init__(s,name,seed=0):s.name=name;s.sp=[];s.E=[];s.bones=[];s.piv=[];s.par=[];s.hard=[];s.am=.004;s.fr=9.;s.sd=seed*13.7;s.meta={};s.ribs=[]
    def bone(s,n,p,par=None):s.bones.append(n);s.piv.append([float(q) for q in p]);s.par.append(s.bones.index(par) if par else -1);return n
    def spine(s,st,k=.03,e=2.,grp=0,fr=None,sub=4,tag=''):
        """st: rows x,y,z,up,down,width,bone"""
        P=np.array([q[:6] for q in st],float);B=[q[6] for q in st]
        if fr is not None:P=np.concatenate([fr(P[:,:3]),P[:,3:]*fr.k],1)
        t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1)+1e-6)];n=(len(P)-1)*sub+1;u=np.interp(np.arange(n)/sub,np.arange(len(P)),t)
        F=np.concatenate([(CubicSpline(t,P[:,:3],bc_type='natural')(u) if len(P)>3 else PchipInterpolator(t,P[:,:3])(u)),np.maximum(PchipInterpolator(t,P[:,3:])(u),1e-4)],1)
        s.sp.append(dict(F=F,B=B,sub=sub,k=k,e=e,grp=grp,tag=tag));return len(s.sp)-1
    def el(s,p,r,k=.02,op=1,grp=0,rot=(0,0,0),bone='',fr=None,mirror=False):
        for sg in((1,-1) if mirror else (1,)):
            q=np.array(p,float);R=rotm(*[math.radians(a) for a in rot])
            if sg<0:q[2]*=-1;M=np.diag([1,1,-1.]);R=M@R@M
            rr=np.array(r,float)
            if fr is not None:q=fr(q);R=fr.R@R;rr=rr*fr.k
            s.E.append([*q,*rr,k*(fr.k if fr else 1),op,grp,*R.T.ravel()])
            if op>0 and bone:s.ribs.append((q,rr.mean(),bone))
    def arrays(s):
        S=np.concatenate([q['F'] for q in s.sp]);off=np.cumsum([0]+[len(q['F']) for q in s.sp]);sp=[]
        for q in s.sp:c=(q['F'][:,:3].min(0)+q['F'][:,:3].max(0))/2;sp.append([q['k'],q['e'],q['grp'],*c,(np.linalg.norm(q['F'][:,:3]-c,axis=1)+q['F'][:,3:].max(1)).max()])
        return S,off,np.array(sp,float),np.array(s.E,float).reshape(-1,18),s.am,s.fr,s.sd
    def cone(s,p,d,L,r,bone,col,tip=None,bend=(0,0,0),flat=1.,sides=6,n=4,gloss=.6,side=None,pw=1.):
        """claw, tooth, horn or spike: a tapering, bending cone"""
        d=unit(np.array(d,float));t=np.linspace(0,1,n+1)[:,None];P=np.array(p,float)+d*L*t+np.array(bend,float)*L*t*t
        R=r*np.clip(1-t[:,0]**pw,.03,1);T=unit(np.gradient(P,axis=0));u=np.array(side,float) if side is not None else np.array([0,0,1.]);u=u-T[0]*u.dot(T[0]);u=unit(u) if np.linalg.norm(u)>.05 else unit(np.cross(T[0],[1.,0,0]))
        V=[]
        for i in range(n+1):
            u=unit(u-T[i]*u.dot(T[i]));w=np.cross(T[i],u);a=np.arange(sides)/sides*2*np.pi;V.append(P[i]+R[i]*(np.cos(a)[:,None]*u*flat+np.sin(a)[:,None]*w))
        V=np.concatenate(V);F=K.tube(n+1,sides)[:,[0,2,1]];N=normals(V,F);c0=hexc(col) if isinstance(col,str) else col;c1=c0 if tip is None else hexc(tip)
        if (N*(V-np.repeat(P,sides,0))).sum()<0:F=F[:,::-1];N=-N
        s.hard.append((V,N,mix(np.tile(c0,(len(V),1)),c1,np.repeat(t[:,0],sides)**1.3),F,(0,gloss,0,1),bone))
    def mesh(s,V,F,col,bone,X=(0,.4,0,1),N=None):
        V=np.asarray(V,float);N=normals(V,F) if N is None else N;s.hard.append((V,N,np.broadcast_to(col,(len(V),3)),np.asarray(F),X,bone))
    def leg(s,side,hip,knee,ank,toe,rad,toes=3,hipbone='hip',names='',ttop=None,claw='#1d1a16',cl=.03,foot=(.03,.022,.028),spread=26,tl=.09,tr=.014,k=.05,midk=.012,yaw=0,clr=.4,digit=1,cw=.62):
        """hip-knee-ankle-ball, digitigrade or flat; radii rows (front,back,width) at hip, mid thigh, knee, mid shin, ankle, mid foot, ball"""
        z=side;n=names;b=[s.bone(n+'1',hip,hipbone),s.bone(n+'2',knee,n+'1'),s.bone(n+'3',ank,n+'2'),s.bone(n+'4',toe,n+'3')];L=lambda a,c,t:np.array(a)*(1-t)+np.array(c)*t;R=rad
        st=[(*hip,*R[0],b[0]),(*L(hip,knee,.45),*R[1],b[0]),(*L(hip,knee,.86),*(np.array(R[2])*1.02),b[0]),(*L(knee,ank,.10),*R[2],b[1]),(*L(knee,ank,.38),*R[3],b[1]),(*L(knee,ank,.86),*R[4],b[1]),(*L(ank,toe,.12),*R[4],b[2]),(*L(ank,toe,.5),*R[5],b[2]),(*L(ank,toe,.9),*R[6],b[2])]
        s.spine(st,k=k,tag=n);yw=math.radians(yaw)
        for i in range(toes):
            a=math.radians((i-(toes-1)/2)*spread)*z+yw*z;d=np.array([math.cos(a),0,math.sin(a)*1.]);l=tl*(1 if i==(toes-1)/2 else .84);o=np.array(toe)+np.array([0,0,0]);p0=o+d*foot[0]*.2;p0[1]=toe[1]
            m=o+d*l*.55;m[1]=tr*1.25;e=o+d*l;e[1]=tr*.80
            s.spine([(*p0,*foot,b[2] if digit else b[3]),(*m,tr*1.15,tr*1.2,tr*1.1,b[3]),(*e,tr*.85,tr*.8,tr*.8,b[3])],k=midk,tag=n)
            if cl:s.cone(e+d*tr*.35+np.array([0,tr*.18,0]),d+np.array([0,-.05,0]),cl,tr*cw,b[3],claw,bend=(0,-.35,0),side=(0,1,0),flat=1.1,sides=6,gloss=.55)
    def at(s,i,u):
        """point, radii, tangent and bone weights at station u of spine i"""
        q=s.sp[i];F=q['F'];t=np.clip(u*q['sub'],0,len(F)-1.001);j=int(t);f=t-j;P=F[j]*(1-f)+F[j+1]*f;T=unit(F[min(j+2,len(F)-1),:3]-F[max(j-1,0),:3]);w=np.zeros(64);k=min(int(u),len(q['B'])-2);g=u-k;g=g*g*(3-2*g);w[s.bones.index(q['B'][k])]+=1-g;w[s.bones.index(q['B'][k+1])]+=g;return P,T,w
    def skin(s,i,u,phi,out=0.):
        """a point on the section: phi 0 is the back, 90 the flank"""
        P,T,w=s.at(i,u);L=unit(np.array([0,0,1.])-T*T[2]);N=np.cross(L,T);a=math.radians(phi);r=P[3] if math.cos(a)>0 else P[4];p=P[:3]+N*r*math.cos(a)+L*P[5]*math.sin(a);n=unit(N*math.cos(a)/r+L*math.sin(a)/P[5]);return p+n*out,n,T,w
    def bw(s,w):return np.asarray(w)
    def scute(s,i,u,phi,ln,wd,h,col,edge=None,keel=1.,spike=0.,back=.25,nu=7,nv=5,bone=None):
        """an oval keeled plate of bone sitting in the skin"""
        p,n,T,w=s.skin(i,u,phi,-h*.18);t=unit(T-n*T.dot(n));l=np.cross(t,n);V=[];c=[];col=hexc(col) if isinstance(col,str) else col;edge=col*.6 if edge is None else hexc(edge)
        for a in np.linspace(-1,1,nu):
            for b in np.linspace(-1,1,nv):
                r=math.sqrt(max(0,1-a*a));y=(1-a*a)**.6*(1-abs(b)**1.6) if nv>2 else 0;kl=(1-abs(b))**1.0*(1-a*a)**.8*keel;sp=spike*(1-abs(b))**1.3*max(0,1-abs(a+.15))**1.5
                V.append(p-t*a*ln*(1)+l*b*wd*r+n*h*(.55*y+.45*kl)+(n*1.-t*back)*sp);c.append(edge*(1-min(1,y*1.1+kl*.3))+col*min(1,y*1.1+kl*.3))
        F=K.gridF(nu,nv);V=np.array(V);N=normals(V,F)
        if (N@n).mean()<0:F=F[:,::-1];N=-N
        s.hard.append((V,N,np.clip(np.array(c),0,1),F,(.35,.42,0,1),bone if bone else s.bw(w)))
    def sheet(s,P0,P1,thick,cols,W,X=(.3,.4,1,1)):
        """thin two-sided membrane from grid P0 (nu,nv,3) with thickness; W (nu,nv,bones)"""
        nu,nv=P0.shape[:2];F=K.gridF(nu,nv);N=normals(P0.reshape(-1,3),F).reshape(nu,nv,3);t=np.asarray(thick).reshape(nu,nv,1);A=(P0+N*t).reshape(-1,3);B=(P0-N*t).reshape(-1,3);k=nu*nv;g=np.arange(k).reshape(nu,nv);rim=np.concatenate([g[:,0],g[-1,1:],g[::-1,-1][1:],g[0,::-1][1:-1]])
        rf=np.concatenate([np.stack([rim,np.roll(rim,-1),rim+k],1),np.stack([np.roll(rim,-1),np.roll(rim,-1)+k,rim+k],1)]);V=np.concatenate([A,B]);Fa=np.concatenate([F,F[:,::-1]+k]);Nn=np.concatenate([normals(A,F),normals(B,F[:,::-1])])
        if (Nn[:k]*(A-B)).sum()<0:pass
        W=np.asarray(W).reshape(k,-1);X=np.broadcast_to(np.asarray(X,float),(nu,nv,4)).reshape(k,4);cols=np.asarray(cols).reshape(k,3)
        s.hard.append((V,Nn,np.clip(np.concatenate([cols,cols]),0,1),np.concatenate([Fa,rf]),np.concatenate([X,X]),np.concatenate([W,W])))
    def build(s,vox,box,hvox=None,hplane=None,tris=(16000,12000),paint=None,ao=.35,sig=.03,smooth=True):
        """hplane: (point, direction): everything ahead of it is meshed finely"""
        A=s.arrays()
        def axis(lo,hi,f):
            """steps are fine inside f, coarse outside, easing between"""
            if f is None:return np.arange(lo,hi,vox)
            x=[lo]
            while x[-1]<hi:d=max(0,f[0]-x[-1],x[-1]-f[1]);x.append(x[-1]+min(vox,hvox+d*.10))
            return np.array(x)
        fb=hplane or (None,None,None);ax=[axis(*box[i],fb[i]) for i in range(3)];g=grid(*A,*ax);V,F,_,_=marching_cubes(g,0);V=np.stack([np.interp(V[:,i],np.arange(len(ax[i])),ax[i]) for i in range(3)],1);print('  grid',g.shape,'tris',len(F));del g
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        c,l=connected_components(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(V),)*2),directed=False);cnt=np.bincount(l);good=cnt[l]>max(60,len(V)*.004);F=F[good[F].all(1)]
        def dec(V,F,t):
            o=K.add('t',V,F);K.decimate(o,min(1,t/max(1,len(F))));V,N,F=K.read(o);K.drop(o);u,i=np.unique(F,return_inverse=True);return V[u],i.reshape(-1,3)
        if hplane is not None: # keep the head dense: thin out body and head by different amounts, sharing the seam
            ce=np.array([(q[0]+q[1])/2 for q in fb]);ha=np.array([(q[1]-q[0])/2 for q in fb]);inh=(np.abs(V-ce)<ha).all(1);ft=inh[F].all(1);nh=ft.sum();o=K.add('t',V,F);vg=o.vertex_groups.new(name='h');vg.add([int(i) for i in np.where(~inh)[0]],1.,'REPLACE');vg.add([int(i) for i in np.where(inh)[0]],.0,'REPLACE')
            # body first with the head untouched, then everything a little
            K.active(o);q=o.modifiers.new('d','DECIMATE');q.ratio=min(1,(nh+tris[0])/len(F));q.vertex_group='h';q.vertex_group_factor=1000 if hasattr(q,'vertex_group_factor') else 1;K.bpy.ops.object.modifier_apply(modifier='d')
            V,N,F=K.read(o);inh=(np.abs(V-ce)<ha*1.0).all(1);o.vertex_groups.clear();vg=o.vertex_groups.new(name='b');vg.add([int(i) for i in np.where(inh)[0]],1.,'REPLACE');vg.add([int(i) for i in np.where(~inh)[0]],.0,'REPLACE');nb_=len(F)-inh[F].all(1).sum();q=o.modifiers.new('d','DECIMATE');q.ratio=min(1,(nb_+tris[1])/len(F));q.vertex_group='b';q.vertex_group_factor=1000;K.bpy.ops.object.modifier_apply(modifier='d');V,N,F=K.read(o);K.drop(o);u,i=np.unique(F,return_inverse=True);V=V[u];F=i.reshape(-1,3);inh=(np.abs(V-ce)<ha).all(1);print('  head tris',inh[F].all(1).sum(),'body',(~inh[F].all(1)).sum())
        else:V,F=dec(V,F,tris[0])
        N=unit(grad(V,*A,(hvox or vox)*.8))
        t=V[F];fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);flip=(fn*N[F[:,0]]).sum()<0;F=F[:,::-1] if flip else F
        # which spine is nearest, and so which bones
        nb=len(s.bones);W=np.zeros((len(V),nb));nr=[];S,off=A[0],A[1];best=np.full(len(V),9.)
        for i,q in enumerate(s.sp):r=near(V,S,off[i],off[i+1],q['e']);nr.append(r);best=np.minimum(best,np.maximum(r[:,0],0))
        jaw=None
        for i,q in enumerate(s.sp):
            r=nr[i];u=np.clip(r[:,1]/q['sub'],0,len(q['B'])-1-1e-6);j=u.astype(int);f=u-j;f=f*f*(3-2*f);bi=np.array([s.bones.index(b) for b in q['B']]);w=np.exp(-(np.maximum(r[:,0],0)-best)/sig*2.2);w[w<.02]=0
            if q['grp']>0:jaw=np.maximum(jaw,0) if jaw is not None else None
            np.add.at(W,(np.arange(len(V)),bi[j]),w*(1-f));np.add.at(W,(np.arange(len(V)),bi[np.minimum(j+1,len(bi)-1)]),w*f)
        for p,r,b in s.ribs:
            d=np.maximum(np.linalg.norm(V-p,axis=1)-r,0);w=np.exp(-(d-best)/sig*2.2)*(d<best+.02);W[:,s.bones.index(b)]+=np.clip(w,0,1.5)
        if 'jaw' in s.bones and any(q['grp'] for q in s.sp): # upper and lower jaw never share skin, except behind the hinge
            gj=[i for i,q in enumerate(s.sp) if q['grp']>0];gh=[i for i,q in enumerate(s.sp) if q['grp']==0 and 'head' in q['B']];dj=np.min([nr[i][:,0] for i in gj],0);dh=np.min([nr[i][:,0] for i in gh],0);J=s.bones.index('jaw');H=s.bones.index('head');mk=W[:,J]>0;tot=W[:,J]+W[:,H];isj=(np.abs(dj)<np.abs(dh));W[mk,J]=np.where(isj[mk],tot[mk],0);W[mk,H]=np.where(isj[mk],0,tot[mk]);s.isjaw=isj&mk
        W/=W.sum(1,keepdims=True)+1e-9
        s.V,s.N,s.F,s.W,s.nr=V,N,F,W,nr
        C,X=paint(s,V,N) if paint else (np.tile(hexc('#8a8070'),(len(V),1)),np.tile([1.,.3,0,1],(len(V),1)))
        m=MB();m.add(V,N,C,F,X);Ws=[W]
        for v,n_,c,f,x,b in s.hard:
            m.add(v,n_,c,f,x);w=np.zeros((len(v),nb))
            if isinstance(b,str):w[:,s.bones.index(b)]=1
            else:w[:]=np.asarray(b)[...,:nb]
            Ws.append(w)
        V,N,C,F,X=m.out();W=np.concatenate(Ws);X=X.copy()
        o=K.add('b',V,F);gnd=K.add('g',[[-4,-.004,-4],[4,-.004,-4],[4,-.004,4],[-4,-.004,4]],[[0,2,1],[0,3,2]]);a=K.bakeAO(o,ao,40);K.drop(gnd);K.drop(o);X[:,3]=np.clip(.12+.95*a,0,1)
        o4=np.argsort(-W,1)[:,:4];w4=np.take_along_axis(W,o4,1);w4/=w4.sum(1,keepdims=True);w4=np.round(w4*127);w4[:,0]+=127-w4.sum(1);o4=np.where(w4>0,o4,0)
        hs=[];q=s.sp[0];F_=q['F'];sb=q['sub'];nst=len(q['B'])
        for j in range(1,nst-1):
            f_=F_[j*sb];r=max(f_[3],f_[4],f_[5]);hs.append([*np.round(f_[:3],3).tolist(),round(float(max(r*1.12,.04)),3),s.bones.index(q['B'][j])])
        if 'head' in s.bones:hs.append([*np.round(np.asarray(s.meta['look'],float),3).tolist(),round(float(s.meta['hs']*.5),3),s.bones.index('head')])
        s.meta['hits']=hs
        s.out=dict(V=V,N=N,C=C,F=F,X=X,I=o4,W=w4);os.makedirs('beasts',exist_ok=True)
        np.savez(f'beasts/{s.name}.npz',**s.out);json.dump(dict(bones=s.bones,piv=np.round(s.piv,4).tolist(),par=s.par,meta=s.meta),open(f'beasts/{s.name}.json','w'),default=lambda a:np.round(np.asarray(a,float),5).tolist());print(s.name,'verts',len(V),'tris',len(F),'bones',nb,'box',np.round(V.min(0),2),np.round(V.max(0),2))
