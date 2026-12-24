"""Shared modelling helpers: Blender bake, meshes, strips, packing."""
import numpy as np, json, gzip, math, bpy
from numba import njit, prange
from skimage.measure import marching_cubes
from noise import *
hexc=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
sm=lambda a,b,q:np.clip((q-a)/(b-a),0,1)**2*(3-2*np.clip((q-a)/(b-a),0,1))
def mix(a,b,t):t=np.asarray(t);return a*(1-t[...,None])+b*t[...,None]
def unit(v):v=np.asarray(v,float);return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
@njit(fastmath=True,inline='always')
def smin(a,b,k):
    h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25
@njit(fastmath=True,inline='always')
def rc(px,py,pz,ax,ay,az,bx,by,bz,ra,rb):
    vx=bx-ax;vy=by-ay;vz=bz-az;t=((px-ax)*vx+(py-ay)*vy+(pz-az)*vz)/(vx*vx+vy*vy+vz*vz);t=min(max(t,0.),1.)
    return math.sqrt((px-ax-vx*t)**2+(py-ay-vy*t)**2+(pz-az-vz*t)**2)-(ra+(rb-ra)*t)
@njit(fastmath=True,inline='always')
def el(x,y,z,a,b,c):
    q=math.sqrt((x/a)**2+(y/b)**2+(z/c)**2);g=math.sqrt((x/a/a)**2+(y/b/b)**2+(z/c/c)**2)+1e-6;return q*(q-1)/g if q>.3 else (q-1)*min(a,b,c)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
sc.world=bpy.data.worlds.new('w'); mat=bpy.data.materials.new('m')
def add(name,V,F):
    m=bpy.data.meshes.new(name);m.from_pydata(np.asarray(V).tolist(),[],np.asarray(F).tolist());m.update()
    o=bpy.data.objects.new(name,m);sc.collection.objects.link(o);m.materials.append(mat);return o
def active(o):
    for q in sc.objects:q.select_set(False)
    o.select_set(True);bpy.context.view_layer.objects.active=o
def decimate(o,ratio):
    active(o);q=o.modifiers.new('d','DECIMATE');q.ratio=ratio;bpy.ops.object.modifier_apply(modifier='d')
def read(o):
    m=o.data;m.calc_loop_triangles();n=len(m.vertices)
    V=np.empty(n*3,np.float32);m.vertices.foreach_get('co',V)
    N=np.empty(n*3,np.float32);m.vertices.foreach_get('normal',N)
    F=np.empty(len(m.loop_triangles)*3,np.int32);m.loop_triangles.foreach_get('vertices',F)
    return V.reshape(-1,3).astype(float),N.reshape(-1,3).astype(float),F.reshape(-1,3)
def drop(o):bpy.data.objects.remove(o)
def bakeAO(o,dist,spp=48):
    sc.world.light_settings.distance=dist;sc.cycles.samples=spp
    a=o.data.color_attributes.new('ao','FLOAT_COLOR','POINT');o.data.color_attributes.active_color=a
    active(o);bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    c=np.empty(len(o.data.vertices)*4,np.float32);a.data.foreach_get('color',c);return c.reshape(-1,4)[:,0]
def normals(V,F):
    V=np.asarray(V,float);n=np.zeros_like(V);t=V[F];f=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    for i in range(3):np.add.at(n,F[:,i],f)
    return unit(n)
def mc(fn,args,b,v):
    a=[np.arange(q[0],q[1],v) for q in b];V,F,_,_=marching_cubes(fn(*args,*a),0,spacing=(v,)*3);return V+[q[0] for q in a],F
class MB:
    def __init__(s):s.V=[];s.N=[];s.C=[];s.F=[];s.n=0;s.X=[]
    def add(s,V,N,C,F,X=(0,0,0,1)):
        V=np.asarray(V,float).reshape(-1,3);k=len(V)
        s.V.append(V);s.N.append(np.broadcast_to(np.asarray(N,float),(k,3)));s.C.append(np.broadcast_to(C,(k,3)));s.F.append(np.asarray(F).reshape(-1,3)+s.n);s.n+=k
        s.X.append(np.broadcast_to(np.asarray(X,float),(k,4)))
    def out(s):return [np.concatenate(q) for q in (s.V,s.N,s.C,s.F,s.X)]
def frames(P):
    P=np.asarray(P,float);T=unit(np.gradient(P,axis=0));u=np.cross(T[0],[0,0,1.]);u=u if np.linalg.norm(u)>.1 else np.cross(T[0],[1.,0,0]);U=[]
    for t in T:u=u-t*u.dot(t);u/=np.linalg.norm(u);U.append(u)
    U=np.array(U);return T,U,np.cross(T,U)
def sweep(P,R,sides):
    P=np.asarray(P,float);T,U,W=frames(P);a=np.arange(sides)/sides*2*np.pi;Vs=[];Ns=[]
    for i in range(len(P)):
        n=np.cos(a)[:,None]*U[i]+np.sin(a)[:,None]*W[i];Vs.append(P[i]+n*np.reshape(R[i],(-1,1)));Ns.append(n)
    return np.concatenate(Vs),np.concatenate(Ns),tube(len(P),sides)
def tube(n,s):
    i,j=np.meshgrid(np.arange(n-1),np.arange(s),indexing='ij');A=(i*s+j).ravel();B=(i*s+(j+1)%s).ravel();return np.concatenate([np.stack([A,B,A+s],1),np.stack([B,B+s,A+s],1)])
def gridF(n,m):
    i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij');A=(i*m+j).ravel();return np.concatenate([np.stack([A,A+1,A+m],1),np.stack([A+1,A+m+1,A+m],1)])
def strip(P,W,side,nrm,cols,X):
    P=np.asarray(P);W=np.asarray(W)[:,None];V=np.empty((len(P)*2,3));V[0::2]=P-side*W;V[1::2]=P+side*W
    return V,np.repeat(nrm,2,0),np.repeat(cols,2,0),gridF(len(P),2),np.repeat(X,2,0)
def quat(R):
    m=R;t=np.trace(m)
    if t>0:s=math.sqrt(t+1)*2;return [(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4]
    i=int(np.argmax(np.diag(m)));j=(i+1)%3;k=(i+2)%3;s=math.sqrt(max(1e-9,1+m[i,i]-m[j,j]-m[k,k]))*2;q=[0,0,0,0];q[i]=s/4;q[j]=(m[j,i]+m[i,j])/s;q[k]=(m[k,i]+m[i,k])/s;q[3]=(m[k,j]-m[j,k])/s;return q
def frame(fwd,up):
    """columns: x=side, y=up(normal), z=fwd"""
    f=unit(fwd);s=unit(np.cross(up,f));return np.stack([s,np.cross(f,s),f],1)
OUT={};INST={};META={}
def pack(name,V,N,C,F,X,uv=None):OUT[name]=dict(V=np.asarray(V,np.float32),N=N,C=C,F=F,X=X,uv=uv)
def inst(name,p,R,s,tint,ph):INST.setdefault(name,[]).append([*p,s,*quat(R),tint,ph])
def write():
    blob=bytearray();hd={}
    def put(a):
        while len(blob)%4:blob.append(0)
        o=len(blob);blob.extend(a.tobytes());return o
    for k,m in OUT.items():
        V=m['V'];lo=V.min(0);hi=V.max(0);q=np.round((V-lo)/(hi-lo+1e-9)*65535).astype(np.uint16)
        d=dict(n=len(V),f=len(m['F'])*3,lo=lo.tolist(),hi=hi.tolist(),p=put(q),nr=put(np.round(np.clip(m['N'],-1,1)*127).astype(np.int8)),c=put(np.round(np.clip(m['C'],0,1)*255).astype(np.uint8)),x=put(np.round(np.clip(m['X'],0,1)*255).astype(np.uint8)),i=put(np.asarray(m['F']).astype(np.uint32)))
        if m['uv'] is not None:d['uv']=put(np.round(np.clip(m['uv'],0,1)*65535).astype(np.uint16))
        hd[k]=d;print(f"{k:12s} v{len(V):7d} t{len(m['F']):7d}")
    for k,v in INST.items():a=np.array(v,np.float32);a=np.round(a*4096)/4096;hd['i_'+k]=dict(n=len(a),o=put(a.astype(np.float32)));print(f'{k:12s} x{len(a)}')
    hd['meta']=META;open('scene.json','w').write(json.dumps(hd,separators=(',',':')));z=gzip.compress(bytes(blob),9);open('scene.bin.gz','wb').write(z);print('MB',round(len(z)/1e6,2))
