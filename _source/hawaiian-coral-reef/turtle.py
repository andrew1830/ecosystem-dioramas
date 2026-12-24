"""Honu, the green turtle, Chelonia mydas. Shell length 1, centred on the origin, facing +x, up +y."""
from common import *
import cv2
from scipy.interpolate import PchipInterpolator,splprep,splev
g=np.linspace(-.52,.52,521)
P_=lambda X,Q:PchipInterpolator(X,Q)(g)
OW=P_([-.52,-.505,-.47,-.40,-.28,-.12,.05,.20,.32,.41,.465,.495,.505,.52],[.0,.030,.095,.190,.300,.375,.405,.392,.345,.262,.170,.075,.0,.0]) # half width of the shell
OH=P_([-.52,-.48,-.40,-.25,-.05,.12,.28,.40,.48,.52],[.0,.030,.080,.145,.190,.205,.185,.135,.075,.0]) # height of the dome
def poly(P,n=40):
    P=np.array(P,float);t,_=splprep(np.vstack([P,P[:1]]).T,s=0,per=True,k=3);return np.array(splev(np.linspace(0,1,n,endpoint=False),t)).T
# flippers in their own plane: (x forward, r out from the shoulder)
FF=poly([(.085,-.05),(.105,.07),(.118,.19),(.100,.32),(.048,.45),(-.040,.575),(-.130,.680),(-.182,.712),(-.188,.672),(-.150,.580),(-.122,.480),(-.112,.360),(-.100,.230),(-.090,.100),(-.082,-.05)],54)
RF=poly([(.055,-.04),(.064,.06),(.050,.155),(.008,.235),(-.062,.280),(-.120,.262),(-.128,.195),(-.096,.115),(-.072,.035),(-.060,-.04)],34)
@njit(fastmath=True)
def pd(P,x,y):
    n=len(P);d=1e9;s=1.
    for i in range(n):
        j=(i-1)%n;ex=P[j,0]-P[i,0];ey=P[j,1]-P[i,1];wx=x-P[i,0];wy=y-P[i,1];t=min(max((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-12),0.),1.);bx=wx-ex*t;by=wy-ey*t;d=min(d,bx*bx+by*by)
        a=y>=P[i,1];b=y<P[j,1];c=ex*wy>ey*wx
        if (a and b and c) or (not a and not b and not c):s=-s
    return s*math.sqrt(d)
@njit(fastmath=True)
def blade(P,u,v,w,th):
    q=pd(P,u,v);t=th*min(1.,math.sqrt(max(-q,0.)/.050))+.002
    return max(q*.9,(abs(w)-t)*.85) if q<0 else math.sqrt(q*q+max(abs(w)-.002,0.)**2)
SF=(.285,-.015,.255);SR=(-.360,-.030,.150)
@njit(fastmath=True)
def turtle(x,y,z,OW,OH,FF,RF):
    az=abs(z);i=min(max((x+.52)*500.,0.),519.999);k=int(i);f=i-k;w=OW[k]*(1-f)+OW[k+1]*f;h=OH[k]*(1-f)+OH[k+1]*f
    if w<.004:sh=math.sqrt(max(abs(x)-.50,0.)**2+y*y+z*z)
    else:
        q=az/w;rim=.012+.0 ;r=max(0.,1-q*q)
        yt=rim+h*r**.62;yb=-.030-.082*max(0.,1-(q*1.08)**4)**.5*min(1.,h/.10)
        lat=(az-w)*.90;sh=max(max((y-yt)*.74,(yb-y)*.80),lat);kk=.035;b=max(kk-abs(max(y-yt,yb-y)*.75-lat),0.)/kk;sh=sh+b*b*kk*.25
    # neck and head
    d=sh;nk=rc(x,y,z*.95,.36,-.005,0.,.600,.045,0.,.105,.074);nk-=.007*fbm(x*22.,y*13.,z*13.,2);d=smin(d,nk,.035)
    hd=el(x-.700,y-.062,z,.112,.074,.072);hd=smin(hd,el(x-.765,y-.050,z,.056,.050,.044),.03);hd=smin(hd,el(x-.660,y-.030,z,.085,.050,.066),.03)
    hd=smin(hd,el(x-.735,y-.098,az-.040,.040,.012,.018),.014);e=math.sqrt(((x-.742)/1.05)**2+(y-.077)**2+(az-.0530)**2)-.0205;hd=-smin(-hd,e,.006)
    m=min(max((x-.700)/.02,0.),1.);hd+=.0030*m*math.exp(-((y-.034-.02*(x-.76))/.0030)**2);d=smin(d,hd,.030)
    # flippers
    if az>.12 and x>-.10:
        u=x-SF[0];r=az-SF[2];yy=y-SF[1]+.10*max(r,0.)**1.5-.03*max(r,0.);tw=.10;w_=yy*math.cos(tw)+u*math.sin(tw);u_=u*math.cos(tw)-yy*math.sin(tw);b=blade(FF,u_,r,w_,.038*(1-1.05*min(max(r,0.),.70)/.92)+.004)
        d=smin(d,smin(b,el(x-.275,y+.018,az-.235,.105,.058,.090),.03),.022)
    if x<-.20:
        ca=.62;dx=x-SR[0];dz=az-SR[2];r=dz*math.cos(ca)-dx*math.sin(ca);u=dx*math.cos(ca)+dz*math.sin(ca);b=blade(RF,u,r,y-SR[1]+.12*max(r,0.)**1.5,.026);d=smin(d,b,.020);d=smin(d,rc(x,y,z,-.44,-.030,0.,-.585,-.040,0.,.030,.008),.02)
    return d
@njit(parallel=True,fastmath=True)
def grid(OW,OH,FF,RF,xs,ys,zs):
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for k in range(len(zs)):o[i,j,k]=turtle(xs[i],ys[j],zs[k],OW,OH,FF,RF)
    return o
v=.0060;V,F=mc(grid,(OW,OH,FF,RF),((-.68,.84),(-.22,.24),(-1.0,1.0)),v);print('raw',len(F))
o=add('honu',V,F);w=o.vertex_groups.new(name='h');hd=V[:,0]>.56;w.add(np.where(~hd)[0].tolist(),1.0,'REPLACE');w.add(np.where(hd)[0].tolist(),.10,'REPLACE')
active(o);q=o.modifiers.new('sm','SMOOTH');q.factor=.5;q.iterations=2;bpy.ops.object.modifier_apply(modifier='sm');q=o.modifiers.new('d','DECIMATE');q.ratio=24000/len(F);q.vertex_group='h';bpy.ops.object.modifier_apply(modifier='d')
ao=bakeAO(o,.35,64);active(o);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.12,island_margin=.0035);bpy.ops.object.mode_set(mode='OBJECT')
V,N,F=read(o);m=o.data;L=np.empty(len(m.loop_triangles)*3,np.int32);m.loop_triangles.foreach_get('loops',L);uv=np.empty(len(m.loops)*2,np.float32);m.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2)[L]
key=np.concatenate([F.reshape(-1,1).astype(float),np.round(uv,5)],1);_,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);vi=F.reshape(-1)[ix];UV=uv[ix].astype(float);JV,JN,JA=V[vi],N[vi],ao[vi];JF=inv.reshape(-1,3);print('honu',len(JV),len(JF))
@njit(fastmath=True)
def raster(S,UV,V,N,F):
    P=np.zeros((S,S,3),np.float32);Q=np.zeros((S,S,3),np.float32);M=np.zeros((S,S),np.uint8)
    for f in range(len(F)):
        a=UV[F[f,0]]*S;b=UV[F[f,1]]*S;c=UV[F[f,2]]*S;det=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(det)<1e-9:continue
        for i in range(max(0,int(min(a[1],b[1],c[1])-3)),min(S,int(max(a[1],b[1],c[1])+4))):
            for j in range(max(0,int(min(a[0],b[0],c[0])-3)),min(S,int(max(a[0],b[0],c[0])+4))):
                x=j+.5-a[0];y=i+.5-a[1];u=(x*(c[1]-a[1])-(c[0]-a[0])*y)/det;w=((b[0]-a[0])*y-x*(b[1]-a[1]))/det;t=1-u-w;m=min(u,w,t);tol=-2.4/math.sqrt(abs(det))
                if m<tol or (M[i,j]==2) or (m<0 and M[i,j]==1):continue
                M[i,j]=2 if m>=0 else 1
                for k in range(3):
                    P[i,j,k]=t*V[F[f,0],k]+u*V[F[f,1],k]+w*V[F[f,2],k];Q[i,j,k]=t*N[F[f,0],k]+u*N[F[f,1],k]+w*N[F[f,2],k]
    return P,Q,M
S=1536;P,Q,Mk=raster(S,UV,JV,JN,JF);ok=Mk>0;p=P[ok].astype(float);n=unit(Q[ok]);x,y,z=p.T;az=np.abs(z);K=len(p);t=lambda h:np.tile(hexc(h),(K,1))
wx=np.interp(x,g,OW);hx=np.interp(x,g,OH);qz=az/(wx+1e-6);yt=.012+hx*np.clip(1-qz*qz,0,1)**.62;shell=(np.abs(y-yt)<.022)&(qz<1.08)&(np.abs(x)<.515)&(n[:,1]>-.35)&(wx>.02)
n1,n2,n3=nz(p,5.,4,1.),nz(p,14.,4,2.),nz(p,60.,3,3.)
# ---------- the shell: scutes laid out as on a real green turtle ----------
wz_=.010*np.stack([nz(p,9.,2,11.),nz(p,9.,2,12.)],1);X=x+wz_[:,0]*1.2;Zs=np.where(z>0,1,-1)*0+az+wz_[:,1]*1.2
rimq=np.clip(qz,0,1.2);ang=np.arctan2(az/(.41),x/.51)  # 0 at the front, pi at the back
marg=sm(.845,.850,rimq)+(x>.435)*(az<.12)+(x<-.462);marg=np.clip(marg,0,1)>.5
vx=np.array([.350,.185,.000,-.190,-.375]);cx=np.array([.300,.105,-.105,-.300]);cz=np.array([.215,.235,.225,.165])
seeds=np.array([[a,0.] for a in vx]+[[a,b] for a,b in zip(cx,cz)]);wt=np.array([.0]*5+[.012]*4)
dd=np.stack([np.hypot((X-a)*1.0,(Zs-b)*(1.18 if i<5 else 1.0))-w_ for i,((a,b),w_) in enumerate(zip(seeds,wt))],1);o1=np.argsort(dd,1);r_=np.arange(K);i1,i2=o1[:,0],o1[:,1];sep=(dd[r_,i2]-dd[r_,i1])
mk=np.floor(ang/np.pi*12.2+.02);mf=np.abs(ang/np.pi*12.2+.02-np.round(ang/np.pi*12.2+.02))*.10
seam=np.where(marg,np.minimum(mf*1.0,np.abs(rimq-.847)*.36),np.minimum(sep*.72,np.abs(.847-rimq)*wx*.95+(rimq<.5)*.2));seam=np.where((~marg)&(i1<5)&(i2<5)&(az<.03),np.minimum(seam,sep*.72),seam)
seam=np.where((az<.135)&(x>.40),np.minimum(seam,np.abs(x-.435)),seam);seam=np.where((az<.10)&(x<-.44),np.minimum(seam,np.abs(x+.462)),seam)
# each scute's rays spread from its upper rear corner
foc=np.where(marg[:,None],np.stack([X-.02,Zs*.90],1),np.stack([seeds[i1,0]-.065,seeds[i1,1]*np.where(i1<5,1,.62)],1));rel=np.stack([X,Zs],1)-foc;fa=np.arctan2(rel[:,1],rel[:,0]);fr=np.hypot(rel[:,0],rel[:,1]);sid=np.where(marg,40+mk,i1)
q3=np.stack([np.cos(fa)*3.6+sid*7.3,np.sin(fa)*3.6+sid*3.1,fr*2.2],1);ray=nz(q3,1.,3,0.);q4=np.stack([np.cos(fa)*9.+sid*5.3,np.sin(fa)*9.+sid*2.1,fr*4.],1);ray2=nz(q4,1.,3,0.)
C=mix(t('#5d3c1b'),t('#8d5e22'),sm(-.25,.25,n1));C=mix(C,t('#c98a35'),sm(.02,.24,ray+.35*ray2));C=mix(C,t('#e8bd68'),sm(.22,.40,ray+.45*ray2)*.8);C=mix(C,t('#2b180b'),sm(.02,.26,-ray-.40*ray2)*.88);C=mix(C,t('#6d6a2c'),sm(.0,.3,nz(p,3.2,3,33.))*.30)
C=mix(C,t('#2b180b'),sm(.020,.006,seam)*.45);C=mix(C,t('#e6cf98'),sm(.0048,.0022,seam)*.80);C=mix(C,C*1.0+.0,0*x);HT=np.where(shell,sm(.0,.018,seam)*.75+.10*ray2,0.)
# ---------- skin: dark plates with pale seams ----------
@njit(parallel=True,fastmath=True)
def cells(P,s,sd):
    o=np.empty((len(P),3))
    for i in prange(len(P)):
        x,y,z=P[i,0]*s[i]+sd,P[i,1]*s[i],P[i,2]*s[i];a=9.;b=9.;h=0;I,J,L=int(np.floor(x)),int(np.floor(y)),int(np.floor(z))
        for u in range(-1,2):
            for v in range(-1,2):
                for w in range(-1,2):
                    q=((I+u)*73856093)^((J+v)*19349663)^((L+w)*83492791);q=q&0x7fffffff;dx=I+u+.5+((q%1000)/1000.-.5)*.62-x;dy=J+v+.5+((q//1000%1000)/1000.-.5)*.62-y;dz=L+w+.5+((q//7919%1000)/1000.-.5)*.62-z;d=dx*dx+dy*dy+dz*dz
                    if d<a:b=a;a=d;h=q
                    elif d<b:b=d
        o[i,0]=math.sqrt(a);o[i,1]=math.sqrt(b)-math.sqrt(a);o[i,2]=(h%997)/997.
    return o
head=x>.575;neck=(x>.44)&~head&~shell;ff=(az>.255)&(x>-.12)&~shell;rf=(x<-.30)&~shell&~ff
fx=np.clip((az-.255)/.70,0,1);lead=x-(.285+np.interp(az-.255,FF[:,1][np.argsort(FF[:,1])],FF[:,0][np.argsort(FF[:,1])]))
sc=np.where(head,np.where(y>.085,19.,26.),np.where(neck,40.,np.where(ff,np.where(fx<.12,34.,23.-3*fx),30.)));sc=np.round(sc)
pp=p.copy();pp[:,1]*=np.where(ff|rf,.12,1.);cl=cells(pp,sc,4.7);gap=cl[:,1]/sc;tone=cl[:,2];sw=np.where(head,.0042,np.where(neck,.0036,.0040));plate=sm(sw*.45,sw*1.25,gap)
dark=mix(t('#2a1710'),t('#6b3a1e'),sm(.15,.95,tone+.5*n2));dark=mix(dark,t('#14100f'),sm(.25,.95,fx)*ff*.75);sk=mix(t('#dcc598'),dark,plate);sk=np.where(neck[:,None],mix(t('#c9ad7c'),mix(t('#5e4126'),t('#8f6a3e'),sm(.2,.8,tone)),plate*.75),sk)
belly=sm(.05,-.45,n[:,1])*np.where(head,sm(.045,.015,y),1);pale=mix(t('#efe0b2'),t('#f7edcb'),sm(-.2,.2,n2));pale=mix(pale,t('#6d5a48'),ff*sm(.55,.95,fx)*.75);sk=mix(sk,pale*(.90+.10*plate[:,None]),belly*np.where(head,.85,.94))
beak=head*sm(.775,.800,x)*(y<.085);sk=mix(sk,t('#8a6a3c'),beak*.75);sk=mix(sk,t('#2a1a12'),head*np.exp(-((y-.034-.02*(x-.76))/.0032)**2)*sm(.69,.71,x)*.9)
ed=np.sqrt(((x-.742)/1.05)**2+(y-.077)**2+(az-.053)**2);sk=mix(sk,t('#1a100b'),head*sm(.0285,.0235,ed)*.9);sk=mix(sk,t('#c7a56b'),head*sm(.0345,.0305,ed)*sm(.0275,.0300,ed)*.7)
HT=np.where(shell,HT,plate*np.where(neck,.35,.55)-.15);col=np.where(shell[:,None],C,sk)
plas=(~shell)&(~ff)&(~rf)&(~head)&(~neck);col=np.where(plas[:,None],mix(t('#eedfb0'),t('#c9ad72'),sm(.012,.004,np.minimum(np.abs(((x+.5)*5.2)%1-.5)*.19,np.abs(az-.002)))*.6),col)
col=np.clip(col*(1+.10*n2+.12*n3)[:,None],0,1)
I=np.zeros((S,S,4),np.float32);I[ok,:3]=col;I[ok,3]=.62+.38*np.clip(HT,-.3,1)
# bleed outward past the island edges
im=np.uint8(np.clip(I,0,1)*255);msk=ok.astype(np.uint8)
for _ in range(6):
    b=cv2.blur(im.astype(np.float32)*msk[...,None],(3,3));c=cv2.blur(msk.astype(np.float32),(3,3));new=(msk==0)&(c>0);im[new]=np.uint8(np.clip(b[new]/c[new][:,None],0,255));msk[new]=1
im[msk==0]=(90,70,45,150);__import__('PIL.Image',fromlist=['Image']).fromarray(im).save('honu.webp',quality=78,alpha_quality=45,method=6)
x,y,z=JV.T;az=np.abs(z);wf=np.clip((az-SF[2]+.02)/.72,0,1)*sm(-.14,-.06,x)*sm(.03,.0,(az<.24)*1.);wr=np.clip((np.hypot(np.minimum(x-SR[0],0),az-SR[2]*.8)-.02)/.30,0,1)*(x<-.30)*(az>.09);wq=np.interp(x,g,OW);sh=(np.abs(y-(.012+np.interp(x,g,OH)*np.clip(1-(az/(wq+1e-6))**2,0,1)**.62))<.03)&(az<wq*1.08)&(np.abs(x)<.515)
wf=np.where(sh,0,wf);wr=np.where(sh,0,wr);wh=sm(.46,.62,x)*(~sh)
pack('honu',JV,JN,[1,1,1],JF,np.stack([wf,wr,wh,JA],1),UV)
r=np.random.default_rng(3);sl=[];cand=np.where(sh&(JN[:,1]>.25)&(az<wq*.93))[0]
for i in r.permutation(cand):
    if all(np.linalg.norm(JV[i]-np.array(q[:3]))>.145 for q in sl):sl.append([*JV[i].round(4).tolist(),*unit(JN[i]).round(3).tolist()])
META['honu']=dict(slots=sl[:26],eye=[.742,.077,.0530]);print('slots',len(sl));part('turtle')
import os;print('honu.webp',os.path.getsize('honu.webp')//1024,'KB')
