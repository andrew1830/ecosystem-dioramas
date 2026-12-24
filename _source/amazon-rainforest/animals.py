from common import *
from scipy.spatial import cKDTree
import cv2
rng=np.random.default_rng(5)
# ================= jaguar: x forward, y up, resting on a bough along x =================
@njit(fastmath=True)
def jag(x,y,z):
    az=abs(z)
    d=rc(x,y,z,-.42,.150,0.,-.10,.140,0.,.150,.140)
    d=smin(d,rc(x,y,z,-.10,.140,0.,.22,.165,0.,.140,.152),.10)
    d=smin(d,el(x-.205,y-.195,az-.088,.115,.125,.072),.07)
    d=smin(d,el(x+.40,y-.135,az-.110,.145,.140,.085),.07)
    # near foreleg (z<0) hangs, far one lies along the bough
    l=rc(x,y,z,.21,.12,-.135,.285,-.045,-.170,.070,.052)
    l=smin(l,rc(x,y,z,.285,-.045,-.170,.300,-.225,-.158,.050,.036),.03)
    l=smin(l,el(x-.322,y+.268,z+.155,.056,.034,.044),.035)
    for i in range(4): l=smin(l,el(x-.362+.006*abs(i-1.5),y+.279,z+.155-(i-1.5)*.0215,.022,.020,.0125),.010)
    d=smin(d,l,.05)
    l=rc(x,y,z,.21,.11,.120,.36,.045,.112,.068,.050)
    l=smin(l,rc(x,y,z,.36,.045,.112,.515,.030,.072,.048,.038),.03)
    l=smin(l,el(x-.560,y-.022,z-.062,.056,.034,.044),.03)
    for i in range(4): l=smin(l,el(x-.600+.006*abs(i-1.5),y-.014,z-.062-(i-1.5)*.0215,.022,.020,.0125),.010)
    d=smin(d,l,.05)
    # hind legs
    l=rc(x,y,z,-.37,.09,-.150,-.265,-.085,-.195,.088,.060)
    l=smin(l,rc(x,y,z,-.265,-.085,-.195,-.365,-.255,-.180,.052,.034),.03)
    l=smin(l,rc(x,y,z,-.365,-.255,-.180,-.315,-.325,-.176,.034,.030),.02)
    l=smin(l,el(x+.285,y+.338,z+.174,.056,.028,.040),.03)
    for i in range(4): l=smin(l,el(x+.246+.006*abs(i-1.5),y+.344,z+.174-(i-1.5)*.020,.021,.018,.0115),.009)
    d=smin(d,l,.05)
    l=rc(x,y,z,-.37,.09,.150,-.25,-.07,.190,.088,.060)
    l=smin(l,rc(x,y,z,-.25,-.07,.190,-.33,-.24,.178,.052,.034),.03)
    l=smin(l,el(x+.285,y+.285,z-.174,.058,.030,.042),.03)
    d=smin(d,l,.05)
    # tail
    t=rc(x,y,z,-.55,.165,0.,-.650,.085,-.045,.050,.036)
    t=smin(t,rc(x,y,z,-.650,.085,-.045,-.690,-.13,-.085,.036,.032),.02)
    t=smin(t,rc(x,y,z,-.690,-.13,-.085,-.672,-.36,-.095,.032,.030),.02)
    t=smin(t,rc(x,y,z,-.672,-.36,-.095,-.600,-.52,-.080,.030,.026),.02)
    d=smin(d,t,.05)
    # neck and head: broad skull, heavy brow, deep square muzzle
    d=smin(d,rc(x,y,z,.25,.215,0.,.440,.300,0.,.140,.118),.07)
    h=el(x-.530,y-.352,z,.118,.092,.112)
    h=smin(h,el(x-.560,y-.312,az-.066,.078,.062,.050),.045)
    h=smin(h,rc(x,y,z*.86,.590,.378,0.,.705,.342,0.,.046,.034),.040)
    h=smin(h,el(x-.665,y-.312,z,.072,.050,.056),.035)
    h=smin(h,el(x-.705,y-.312,az-.028,.038,.034,.034),.016)
    h=smin(h,el(x-.678,y-.270,z,.050,.024,.037),.018)
    h=smin(h,rc(x,y,az,.628,.402,.030,.612,.396,.072,.0165,.013),.022)
    q=el(x-.650,y-.3700,az-.050,.022,.0115,.0195)
    k=.012;b=max(k-abs(h+q),0.)/k;h=max(h,-q)+b*b*k*.25
    h=smin(h,el(x-.738,y-.340,z,.0125,.0115,.0205),.014)
    h+=.0045*math.exp(-((y-.2905+.10*max(0.,x-.69)-.12*max(0.,.67-x))/.0045)**2)*min(max((x-.625)/.03,0.),1.)
    h+=.0035*math.exp(-(z/.0035)**2)*math.exp(-((y-.316)/.016)**2)*min(max((x-.71)/.02,0.),1.)
    e=el(x-.488,y-.430,az-.090,.024,.034,.030)
    e=max(e,-el(x-.508,y-.436,az-.095,.020,.028,.021))
    h=smin(h,e,.020)
    d=smin(d,h,.055)
    # muscle and coat undulation
    d-=.006*fbm(x*7,y*7,z*7,3)
    return d
@njit(parallel=True,fastmath=True)
def jgrid(xs,ys,zs):
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for k in range(len(zs)):o[i,j,k]=jag(xs[i],ys[j],zs[k])
    return o
V,F=mc(jgrid,(),((-.78,.76),(-.58,.54),(-.28,.28)),.0058);print('jaguar raw',len(F))
o=add('jag',V,F)
# keep the head dense: decimate through a vertex group
g=o.vertex_groups.new(name='h');head=np.where((V[:,0]>.44)&(V[:,1]>.2))[0];g.add([int(i) for i in np.where(~((V[:,0]>.44)&(V[:,1]>.2)))[0]],1.0,'REPLACE');g.add([int(i) for i in head],.12,'REPLACE')
active(o);q=o.modifiers.new('d','DECIMATE');q.ratio=.17;q.vertex_group='h';bpy.ops.object.modifier_apply(modifier='d')
bough=add('b',*[sweep([[-1,-.1,0],[-.3,-.1,0],[.3,-.1,0],[1,-.1,0]],[.1]*4,16)[i] for i in(0,2)])
ao=bakeAO(o,.35,64);drop(bough)
active(o);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.004);bpy.ops.object.mode_set(mode='OBJECT')
V,N,F=read(o);m=o.data;L=np.empty(len(m.loop_triangles)*3,np.int32);m.loop_triangles.foreach_get('loops',L);uv=np.empty(len(m.loops)*2,np.float32);m.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2)[L]
key=np.concatenate([F.reshape(-1,1).astype(float),np.round(uv,5)],1);_,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
vi=F.reshape(-1)[ix];UV=uv[ix].astype(float);JV,JN,JA=V[vi],N[vi],ao[vi];JF=inv.reshape(-1,3);print('jaguar',len(JV),len(JF))
@njit(parallel=False,fastmath=True)
def raster(S,UV,V,N,F):
    P=np.zeros((S,S,3),np.float32);Q=np.zeros((S,S,3),np.float32);M=np.zeros((S,S),np.uint8)
    for f in range(len(F)):
        a=UV[F[f,0]]*S;b=UV[F[f,1]]*S;c=UV[F[f,2]]*S
        det=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(det)<1e-9:continue
        for i in range(max(0,int(min(a[1],b[1],c[1])-2)),min(S,int(max(a[1],b[1],c[1])+3))):
            for j in range(max(0,int(min(a[0],b[0],c[0])-2)),min(S,int(max(a[0],b[0],c[0])+3))):
                x=j+.5-a[0];y=i+.5-a[1];u=(x*(c[1]-a[1])-(c[0]-a[0])*y)/det;w=((b[0]-a[0])*y-x*(b[1]-a[1]))/det
                t=1-u-w;m=min(u,w,t);tol=-1.6/math.sqrt(abs(det))
                if m<tol or (M[i,j]==2) or (m<0 and M[i,j]==1):continue
                M[i,j]=2 if m>=0 else 1
                for k in range(3):
                    P[i,j,k]=t*V[F[f,0],k]+u*V[F[f,1],k]+w*V[F[f,2],k];Q[i,j,k]=t*N[F[f,0],k]+u*N[F[f,1],k]+w*N[F[f,2],k]
    return P,Q,M
S=2048;P,Q,Mk=raster(S,UV,JV,JN,JF);ok=Mk>0;p=P[ok].astype(float);n=unit(Q[ok]);x,y,z=p.T;az=abs(z)
@njit(parallel=True)
def nz(V,s,o,sd):
    r=np.empty(len(V))
    for i in prange(len(V)):r[i]=fbm(V[i,0]*s+sd,V[i,1]*s,V[i,2]*s,o)
    return r
isH=(x>.44)&(y>.2)
# rosette centres: dart throwing on the surface with region-dependent spacing
def spacing(q):
    X,Y,Z=q.T;s=np.full(len(q),.080);s=np.where(Y<.05,.050,s);s=np.where(Y<-.10,.038,s);s=np.where((X>.30)&(Y>.15),.050,s);s=np.where((X>.45)&(Y>.2),.0215,s);s=np.where(X<-.56,.060,s);s=np.where((X>.3)&(Y<.1),.036,s);s=np.where((np.abs(Z)<.035)&(Y>.2)&(X<.4),.050,s);return s
tri=JV[JF];ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1);T_=rng.choice(len(JF),60000,p=ar/ar.sum());a,b=rng.random((2,60000));fl=a+b>1;a[fl]=1-a[fl];b[fl]=1-b[fl];cand=tri[T_,0]+a[:,None]*(tri[T_,1]-tri[T_,0])+b[:,None]*(tri[T_,2]-tri[T_,0]);sp=spacing(cand)
seeds=[];ss_=[];cell={}
for q,s in zip(cand,sp):
    k=tuple((q//.08).astype(int));bad=False
    for i in range(-1,2):
        for j in range(-1,2):
            for l in range(-1,2):
                for r in cell.get((k[0]+i,k[1]+j,k[2]+l),()):
                    if np.linalg.norm(q-seeds[r])<.5*(s+ss_[r]):bad=True;break
    if not bad:cell.setdefault(k,[]).append(len(seeds));seeds.append(q);ss_.append(s)
seeds=np.array(seeds);ss_=np.array(ss_);print('rosettes',len(seeds))
w=np.stack([nz(p,16,3,11.),nz(p,16,3,41.),nz(p,16,3,71.)],1);pw=p+w*.012
dd,ii=cKDTree(seeds).query(pw,k=4);nd=dd/ss_[ii];best=np.argmin(nd,1);r_=np.arange(len(p));d=nd[r_,best];si=ii[r_,best];sz=ss_[si]
rel=pw-seeds[si];t1=unit(np.cross(n,[.3,.9,.2]));t2=np.cross(n,t1);th=np.arctan2((rel*t1).sum(1),(rel*t2).sum(1));rs=np.random.default_rng(3).random((len(seeds),4))[si]
big=sz>.045
R0=.315+.05*rs[:,0];gap=.5+.5*np.sin(th*np.floor(3+rs[:,1]*2.6)+rs[:,2]*6.28)+.55*w[:,0]
ring=sm(.135,.090,np.abs(d-R0)+.12*(1-np.clip(gap*1.9,0,1)));dot=sm(.10,.06,d)*(rs[:,3]>.55)*(sz>.065)
solid=sm(.33,.25,d*(1+.35*np.sin(th*2+rs[:,2]*6)))
base=mix(np.tile(hexc('#bb8440'),(len(p),1)),hexc('#955f28'),sm(.05,.45,n[:,1])*.6*(~isH))
base=mix(base,hexc('#c99a5c'),sm(.0,.35,nz(p,5,3,3.))*.5)
under=np.clip(sm(-.05,-.75,n[:,1])*(y>-.02)+sm(.05,-.12,y)*sm(.2,.9,-np.sign(z)*n[:,2]*-1)*0,0,1)
base=mix(base,hexc('#f1e7d6'),under)
inner=sm(.1,.8,-np.sign(z)*n[:,2])*(y<.06)*(x>-.5);base=mix(base,hexc('#eadcc2'),inner*.85)
C=mix(base,base*np.array([.80,.70,.60]),np.where(big,sm(.30,.22,d),0)*(~isH)*(1-under))
ink=np.where(big,np.maximum(ring,dot),solid);C=mix(C,hexc('#17100b'),ink*np.where(isH,0,.97))
tl=(x<-.60)&(y<-.05);bandy=.5+.5*np.sin((y+.02*w[:,0]*4)*62);C=mix(C,hexc('#17100b'),tl*sm(.45,.65,bandy)*sm(-.12,-.3,y));C=mix(C,hexc('#120d0a'),tl*sm(-.49,-.515,y))
# face
f=isH
def on(c):return np.where(f,np.clip(c,0,1),0)
ed=np.sqrt(((x-.648)/1.05)**2+((y-.3715)/.62)**2+((az-.050)/1.0)**2)
wh=np.maximum.reduce([sm(.292,.280,y)*(x>.53),sm(.052,.034,np.sqrt((x-.708)**2+(y-.302)**2*1.5+(az-.030)**2*.8)),sm(.022,.010,np.sqrt((x-.640)**2+((y-.399)*1.3)**2+(az-.048)**2))*.30,sm(.030,.012,np.sqrt((x-.632)**2+(y-.342)**2*1.5+(az-.062)**2))*.75])
C=mix(C,hexc('#f0e6d6'),on(wh))
C=mix(C,hexc('#a9682c'),on(sm(.034,.014,az)*sm(.352,.372,y)*sm(.61,.65,x)*.65))
hd=np.minimum(d*(1+.30*np.sin(th*2+rs[:,2]*6)),9);hs=sm(.36,.27,hd)*(x<.640)*(ed>.034)*(1-wh*.6);C=mix(C,hexc('#17100b'),on(hs*.96))
C=mix(C,hexc('#0a0705'),on(sm(.0335,.0290,ed)))
C=mix(C,hexc('#0a0705'),on(sm(.0060,.0030,np.abs((y-.357)+(x-.664)*.62))*sm(.660,.667,x)*sm(.700,.688,x)*(az>.024)*(az<.047)))
C=mix(C,hexc('#0f0a07'),on(sm(.0050,.0025,np.abs(y-.3725+.10*(.625-x)))*sm(.598,.606,x)*sm(.632,.624,x)*(az>.058)*.85))
nr=np.sqrt((x-.743)**2*.9+((y-.342)*1.1)**2+(z*.80)**2);C=mix(C,hexc('#1b100c'),on(sm(.0245,.0205,nr)));C=mix(C,hexc('#74443a'),on(sm(.0205,.0170,nr)));nost=sm(.0070,.0045,np.sqrt((x-.750)**2*.35+(y-.3365)**2*1.5+(az-.0125)**2));C=mix(C,hexc('#0c0605'),on(nost))
C=mix(C,hexc('#120a08'),on(sm(.0050,.0026,np.abs(y-.2905+.10*np.clip(x-.69,0,1)-.12*np.clip(.67-x,0,1)))*sm(.620,.645,x)));C=mix(C,hexc('#1a0f0c'),on(sm(.0028,.0013,az)*sm(.296,.302,y)*sm(.330,.324,y)*(x>.72)))
for ro in range(4):
    for co in range(5):
        cx=.722-co*.0135-ro*.002;cy=.317-ro*.0072+co*.0012;dq=np.sqrt((x-cx)**2+(y-cy)**2);C=mix(C,hexc('#20130d'),on((az>.020)*sm(.0030,.0016,dq)*.9))
ear=(y>.418)&(az>.056)&(x<.535)&(x>.45);back=sm(.494,.482,x);C=mix(C,hexc('#15100d'),on(ear*back*sm(.424,.436,y)));C=mix(C,hexc('#efe3d2'),on(ear*back*sm(.012,.005,np.sqrt((y-.446)**2+(az-.094)**2))));C=mix(C,hexc('#cdb294'),on(ear*(1-back)*.8));C=mix(C,hexc('#15100d'),on(ear*(1-back)*sm(.452,.460,y)*.8))
# coat streaks along the lie of the hair
fr=np.array([1.,.25,0.]);st=nz(p*np.array([26,120,120])/40.,40,3,5.)*.5+nz(p*np.array([60,60,60])/40.,40,2,9.)*.35
C=np.clip(C*(1+.42*st[:,None]),0,1)
im=np.zeros((S,S,3),np.uint8);im[ok]=np.uint8(C*255)
bl=np.uint8(~ok)*255;im8=im.copy()
for _ in range(6):
    dl=cv2.dilate(im8,np.ones((3,3),np.uint8));im8[~ok]=dl[~ok]
cv2.imwrite('jaguar.webp',im8[::-1,:,::-1],[cv2.IMWRITE_WEBP_QUALITY,80])
pack('jaguar',JV,JN,np.ones((len(JV),3)),JF,np.stack([JA*0,JA*0,JA*0,JA],1),uv=UV);drop(o)
# ================= birds: x forward, y up, feet on a perch at the origin =================
def lens(u):return np.clip(.50+.95*u,0,1)*np.sqrt(np.clip(1.02-np.clip(u,0,1)**5,0,1))
def feather(mb,p,n,d,L,W,col,lift=.004,rise=.012,rnd=0,ao=1,tip=None,rows=6,cam=.30,curl=0,prof=lens):
    d=unit(d-n*np.dot(d,n));s=np.cross(n,d);u=np.linspace(0,1,rows);v=np.array([-1,0,1.]);UU,VV=np.meshgrid(u,v,indexing='ij');w=prof(u)[:,None]*W
    P=p+n*((lift+rise*UU-cam*W*VV**2*prof(u)[:,None]+curl*L*UU**2)[...,None])+d*(L*UU)[...,None]+s*(w*VV)[...,None]
    N=unit(n+s*(VV*.55)[...,None]-d*(.10))
    c=np.asarray(col,float);c=np.broadcast_to(c,(rows,3)) if c.ndim==1 else c;c=np.repeat(c,3,0)
    if tip is not None:c=mix(c,np.asarray(tip),np.repeat(sm(.55,1.,u),3))
    mb.add(P.reshape(-1,3),N.reshape(-1,3),np.clip(c,0,1),gridF(rows,3),np.stack([UU.ravel(),VV.ravel()*.5+.5,np.full(rows*3,rnd),np.full(rows*3,ao)*(.62+.38*UU.ravel())],1))
def groom(mb,V,N,F,count,lenf,colf,dirf,mask,spf=.235,wr=.40,**k):
    t=V[F];ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);I=rng.choice(len(F),count*14,p=ar/ar.sum());a,b=rng.random((2,len(I)));fl=a+b>1;a[fl]=1-a[fl];b[fl]=1-b[fl]
    P=t[I,0]+a[:,None]*(t[I,1]-t[I,0])+b[:,None]*(t[I,2]-t[I,0]);nn=N[F[I]];NN=unit(nn[:,0]+a[:,None]*(nn[:,1]-nn[:,0])+b[:,None]*(nn[:,2]-nn[:,0]))
    m=mask(P,NN);P,NN=P[m],NN[m];L=lenf(P);keep=[];cell={};c=.03
    for i,q in enumerate(P):
        k0=tuple((q//c).astype(int));r=L[i]*spf;bad=False
        for dx in range(-1,2):
            for dy in range(-1,2):
                for dz in range(-1,2):
                    for j in cell.get((k0[0]+dx,k0[1]+dy,k0[2]+dz),()):
                        if ((q-P[j])**2).sum()<r*r:bad=True;break
                    if bad:break
                if bad:break
            if bad:break
        if not bad:cell.setdefault(k0,[]).append(i);keep.append(i)
        if len(keep)>=count:break
    Cc=colf(P[keep],NN[keep]);Dd=dirf(P[keep],NN[keep])
    for j,i in enumerate(keep):
        l=L[i]*rng.uniform(.88,1.14);feather(mb,P[i],NN[i],Dd[j]+rng.normal(size=3)*.05,l,l*wr,np.clip(Cc[j]*rng.uniform(.86,1.1),0,1),rise=l*.035,lift=.0012,rnd=rng.random(),**k)
    return len(keep)
@njit(fastmath=True)
def bird(k,x,y,z):
    az=abs(z)
    if k==0: # toucan
        d=rc(x,y,z,-.09,.17,0.,.055,.42,0.,.100,.118);d=smin(d,el(x-.045,y-.30,z,.115,.165,.115),.06)
        d=smin(d,rc(x,y,z,.065,.44,0.,.125,.62,0.,.104,.090),.07);d=smin(d,el(x-.145,y-.662,z,.100,.088,.080),.04)
        d=smin(d,rc(x,y,az,.02,.43,.095,-.16,.135,.075,.050,.030),.045);d=smin(d,rc(x,y,az,.00,.15,.062,.012,.045,.058,.050,.020),.04)
        d=smin(d,rc(x,y,z,.18,.655,0.,.235,.650,0.,.066,.058),.02)
        q=math.sqrt((x-.182)**2+(y-.690)**2+(az-.079)**2)-.013;d=max(d,-q)
    else:   # macaw
        d=rc(x,y,z,-.075,.17,0.,.045,.42,0.,.098,.122);d=smin(d,el(x-.045,y-.33,z,.115,.165,.115),.06)
        d=smin(d,rc(x,y,z,.055,.45,0.,.105,.60,0.,.112,.102),.07);d=smin(d,el(x-.125,y-.648,z,.112,.104,.090),.04)
        d=smin(d,rc(x,y,az,.02,.44,.100,-.13,.16,.080,.050,.032),.045);d=smin(d,rc(x,y,az,.00,.15,.062,.012,.045,.058,.052,.022),.04)
        d=smin(d,el(x-.165,y-.615,az-.045,.062,.062,.040),.025)
        q=math.sqrt((x-.168)**2+(y-.672)**2+(az-.083)**2)-.0125;d=max(d,-q)
    return d
@njit(parallel=True,fastmath=True)
def bgrid(k,xs,ys,zs):
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for m in range(len(zs)):o[i,j,m]=bird(k,xs[i],ys[j],zs[m])
    return o
def feet(mb,col):
    for s in(-1,1):
        z0=s*.058;P=np.array([[.012,.07,z0],[.008,.035,z0],[0,.012,z0]]);v,n,f=sweep(P,[.013,.011,.013],8);mb.add(v,n,col,f)
        for sg,dz in((1,-.017),(1,.013),(-1,-.012),(-1,.014)):
            a=np.linspace(.15,2.05,8);R=.034;P=np.stack([sg*np.sin(a)*R*1.08,-R*.95+np.cos(a)*R*1.08+.004,np.full(8,z0+dz)+dz*.5*a/2],1);v,n,f=sweep(P,np.array([.0085,.0095,.008,.009,.0075,.0085,.006,.0012]),7);mb.add(v,n,np.asarray(col)*(.8+.3*(np.arange(8)%2==0).repeat(7)[:,None]),f)
def bill(rings,sides,top,color,cap=True):
    """rings: list of (centre, up vector, half height, half width); half ellipse above (top) or below the gape"""
    a=np.linspace(0,np.pi,sides);V=[];U=[]
    for i,(c,u,h,w) in enumerate(rings):
        s=np.array([0,0,1.]);V.append(np.concatenate([c+np.outer(np.cos(a)*w,s)+np.outer(np.sin(a)**.85*h,u)*(1 if top else -1),c+np.outer(np.linspace(-.9,.9,5)*w,s)+u*(.10*h*(1 if top else -1))]));U.append(i/(len(rings)-1))
    k=sides+5;V=np.concatenate(V);F=tube(len(rings),k);N=normals(V,F);cen=np.repeat([r[0] for r in rings],k,0)
    if (N*(V-cen)).sum()<0:N=-N;F=F[:,::-1]
    t=np.repeat(U,k);ang=np.tile(np.concatenate([a,np.full(5,-1.)]),len(rings));return V,N,color(t,ang,V),F,np.stack([t,t*0,(ang>=0)*1.,np.where(ang<0,.25,1.)],1)
def body(k,rt=.30):
    V,F=mc(bgrid,(k,),((-.26,.29),(.0,.78),(-.19,.19)),.0062);o=add('b',V,F);decimate(o,rt);ao=bakeAO(o,.2,32);r=read(o);drop(o);return *r,ao
flow=lambda P,N:np.where((P[:,1]>.56)[:,None],unit(np.stack([-(.9+0*P[:,0]),-.55+1.6*np.clip(P[:,1]-.70,0,1)*-1,0*P[:,0]],1)),np.array([[-.52,-.86,0]]))
# ---- toucan ----
blk=hexc('#0b0b0e');V,N,F,ao=body(0)
def tcol(P,N):
    x,y,z=P.T;c=np.tile(blk,(len(P),1));bib=(x>.075+(.52-y)*.10)&(y<.655)&(y>.375)&(np.abs(z)<.115-.10*np.clip(y-.56,0,1))&~((y>.63)&(x<.13))
    c[bib]=hexc('#f4f0e6');yl=bib&(y<.45);c[yl]=mix(np.tile(hexc('#f4f0e6'),(yl.sum(),1)),hexc('#f2d873'),sm(.45,.385,y[yl]));red=(x>.085)&(y<=.392)&(y>.352)&(np.abs(z)<.10);c[red]=hexc('#c5160f');v=(y<.165)&(x<-.01)&(N[:,1]<.1)&(np.abs(z)<.06);c[v]=hexc('#c21c12');rp=(x<-.12)&(y<.27)&(y>.16)&(np.abs(z)<.05)&(N[:,0]<0);c[rp]=hexc('#e9d9a0');return c
eyed=np.sqrt((V[:,0]-.182)**2+(V[:,1]-.690)**2+(abs(V[:,2])-.079)**2)
c=tcol(V,N)*.8;c=mix(c,hexc('#3aa0d8'),sm(.045,.036,eyed));c=mix(c,hexc('#0a1420'),sm(.0175,.0145,eyed))
pack('tou_body',V,N,c,F,np.stack([ao*0,ao*0,ao*0,ao],1))
mb=MB();lenf=lambda P:np.interp(P[:,1],[.05,.2,.45,.56,.66,.76],[.050,.062,.056,.042,.030,.025])
print('toucan feathers',groom(mb,V,N,F,3000,lenf,tcol,flow,lambda P,N:(np.sqrt((P[:,0]-.182)**2+(P[:,1]-.690)**2+(abs(P[:,2])-.079)**2)>.040)&(P[:,0]<.222)&(P[:,1]>.05)))
def wingtail(mb,wc,tc,tl,tw,nt,tdir,sec=9,pri=8,wl=1.):
    for s in(-1,1):
        nr=unit(np.array([-.12,.18,s]))
        for r,(ln,cnt) in enumerate(((.085,8),(.115,9))):
            for i in range(cnt):
                t=(i+.5)/cnt;p=np.array([.045-.15*t,.44-.24*t-.012*r,s*(.140-.030*t)]);feather(mb,p,nr,np.array([-.50,-.86,-.10*s]),ln*wl,ln*.33,wc(r,t),lift=.010+.004*(1-r),rise=.004,rnd=rng.random())
        for i in range(sec):
            t=i/(sec-1);p=np.array([-.005-.115*t,.40-.20*t,s*(.142-.034*t)]);feather(mb,p,nr,np.array([-.52-.12*t,-.85,-.16*s]),(.205-.02*t)*wl,.026,wc(2,t),lift=.006-.0006*i,rise=.002,rnd=rng.random(),rows=7,cam=.12)
        for i in range(pri):
            t=i/(pri-1);p=np.array([-.02-.07*t,.33-.13*t,s*(.139-.024*t)]);feather(mb,p,nr,np.array([-.50,-.86,-.20*s]),(.30-.06*t)*wl,.020,wc(3,t),lift=.002-.0006*i,rise=-.004,rnd=rng.random(),rows=8,cam=.10)
    for i in range(nt):
        t=(i-(nt-1)/2)/((nt-1)/2+1e-9);n=unit(np.cross(np.array([0,0,1.]),tdir));n=n if n[0]<0 else -n;ln=tl*(1-.45*abs(t)**1.3*(tl>.5)-.06*abs(t));p=np.array([-.135,.155,t*.030])
        for sd in(1,-1):feather(mb,p+n*(.006*(1-abs(t))*1+(.002 if sd>0 else -.002)),n*sd,unit(tdir)+np.array([0,0,t*(.10 if tl>.5 else .22)]),ln,tw,tc(t,sd),lift=0,rise=0,rnd=rng.random(),rows=14,cam=.10)
wingtail(mb,lambda r,t:blk*1.25,lambda t,sd:blk,.40,.034,9,np.array([-.42,-.90,0]))
feet(mb,hexc('#5f7484'));pack('tou_feath',*mb.out())
def trings(top):
    R=[];BL=.52
    for s in np.linspace(0,1,34):
        cx=.226+BL*s;my=.640-.030*s-.085*s**2.6;hh=(.082 if top else .052)*(1-s**(2.8 if top else 2.2))**.62*(1-.16*s)+.0015;w=.046*(1-s**2.4)**.6*(1-.22*s)+.0012
        R.append((np.array([cx if top else cx-.012*s,my+(.0 if top else -.0012),0]),unit(np.array([.03+.18*s**2,1,0])),hh,w))
    return R
def tuc(t,a,V):
    c=np.tile(hexc('#100e0f'),(len(t),1));ry=sm(.62,.86,np.sin(np.clip(a,0,np.pi)))*(a>0);c=mix(c,hexc('#d9cf3e'),ry*sm(1.02,.80,t));c=mix(c,hexc('#d6c84a'),sm(.085,.065,t)*(1-ry*.0));c=mix(c,hexc('#58b2d6'),sm(.085,.065,t)*sm(.80,.55,np.sin(np.clip(a,0,np.pi))));c=mix(c,hexc('#0a0908'),sm(.018,.010,np.abs(t-.088)));c=mix(c,hexc('#8d2a18'),sm(.80,1.,t)*.35);c[a<0]=hexc('#4a1512');return c
def tlc(t,a,V):
    c=np.tile(hexc('#100e0f'),(len(t),1));c=mix(c,hexc('#4aa3d4'),sm(.135,.10,t));c=mix(c,hexc('#0a0908'),sm(.018,.010,np.abs(t-.130)));c[a<0]=hexc('#4a1512');return c
pack('tou_up',*[bill(trings(True),19,True,tuc)[i] for i in range(5)]);pack('tou_lo',*[bill(trings(False),15,False,tlc)[i] for i in range(5)])
# ---- macaw ----
blue,yel=hexc('#0a5fb4'),hexc('#f3a10b');V,N,F,ao=body(1)
def fd(P):return np.sqrt(((P[:,0]-.172)/1.0)**2+((P[:,1]-.632)/1.12)**2+((abs(P[:,2])-.074)/.9)**2)
def mcol(P,N):
    x,y,z=P.T;c=np.tile(blue,(len(P),1));fr=(x-(.045+.35*np.clip(y-.45,0,.2)-.05*sm(.30,.12,y)));yy=(fr>0)&(y<.585)&(np.abs(z)<.135)|((y<.16)&(x>-.05));c[yy]=yel;c=mix(c,hexc('#e88a06'),yy*sm(.40,.58,y)*.4)
    blk_=(x>.115)&(y<.585)&(y>.535);c[blk_]=hexc('#0d1410');cr=(y>.705)&(x>.115);c[cr]=hexc('#3f8f3a');c=np.where(((y>.69)&~cr)[:,None],mix(c,hexc('#1f8c8f'),sm(.05,.13,x)),c);return c
f_=fd(V);c=mcol(V,N)*.85;face=sm(.070,.062,f_)*(V[:,0]>.105);c=mix(c,hexc('#efe9e2'),face);eyed=np.sqrt((V[:,0]-.168)**2+(V[:,1]-.672)**2+(abs(V[:,2])-.083)**2);c=mix(c,hexc('#c9c2ba'),sm(.024,.019,eyed)*.6);c=mix(c,hexc('#17110d'),sm(.0165,.0138,eyed))
pack('mac_body',V,N,c,F,np.stack([ao*0,ao*0,face*sm(.018,.026,eyed),ao],1))
mb=MB();lenf=lambda P:np.interp(P[:,1],[.05,.2,.45,.56,.66,.76],[.050,.064,.058,.044,.032,.027])
print('macaw feathers',groom(mb,V,N,F,3000,lenf,mcol,flow,lambda P,N:((fd(P)>.066)|(P[:,0]<.10))&(P[:,0]<.212)&(P[:,1]>.05)))
# lines of tiny black feathers across the bare face
tr=cKDTree(V);
for s in(-1,1):
    for r in range(5):
        for t in np.linspace(0,1,13):
            q=np.array([.128+.080*t,.662-.022*r-.016*math.sin(t*2.2+.4)+.012*t,s*.13]);j=tr.query(np.array([[q[0],q[1],s*.095]]))[1][0]
            i2=np.where((abs(V[:,0]-q[0])<.012)&(abs(V[:,1]-q[1])<.012)&(V[:,2]*s>.03))[0]
            if len(i2)==0:continue
            j=i2[np.argmin((V[i2,0]-q[0])**2+(V[i2,1]-q[1])**2)]
            if fd(V[j:j+1])[0]>.060 or eyed[j]<.024:continue
            pp=np.array([q[0],q[1],V[j,2]]);feather(mb,pp,N[j],np.array([-.8,-.5,0]),.0105,.0017,hexc('#161412'),lift=.0012,rise=.0006,rows=3,cam=.1)
def mw(r,t):return [hexc('#1572c2'),hexc('#0b5cb0'),hexc('#0a55a8'),hexc('#083f8c')][r]*rng.uniform(.9,1.1)
wingtail(mb,mw,lambda t,sd:(hexc('#0a5fb8') if sd>0 else hexc('#c98a16'))*rng.uniform(.85,1.1),1.02,.030,9,np.array([-.20,-.98,0]))
feet(mb,hexc('#3b3836'));pack('mac_feath',*mb.out())
R=[]
for s in np.linspace(0,1,30):
    a=s*2.05;c0=np.array([.212,.578,0]);rad=.086*(1-.22*s);c=c0+np.array([math.sin(a)*rad*1.05-.004,math.cos(a)*rad-.004,0]);u=unit(np.array([math.sin(a),math.cos(a),0]));w=.037*(1-s**2.2)**.62+.0012;R.append((c-u*.026*(1-s)**.5,u,(.060*(1-s**1.9)**.60)+.0012,w))
mc_=lambda t,a,V:np.where((a<0)[:,None],hexc('#2a1512'),mix(np.tile(hexc('#121113'),(len(t),1)),hexc('#3a3838'),sm(.2,.0,t)*.5))
pack('mac_up',*[bill(R,17,True,mc_)[i] for i in range(5)])
R=[(np.array([.196+.064*s,.578-.030*s+.030*s**2,0]),unit(np.array([-.35+.2*s,1,0])),.036*(1-s**2.6)**.6+.001,.031*(1-s**2.4)**.6+.001) for s in np.linspace(0,1,16)]
pack('mac_lo',*[bill(R,13,False,mc_)[i] for i in range(5)])
