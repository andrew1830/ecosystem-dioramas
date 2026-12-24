"""Close-up subjects: a slate pencil urchin that writes on lava, feathery tree worms in their tubes,
and a cauliflower coral with its polyps out. Run after corals.py and reef.py."""
from common import *
from coralkit import *
rng=np.random.default_rng(31)
R_=np.load('parts/reef.npz');RV,RF=R_['rock|V'].astype(float),R_['rock|F'].astype(np.int64);INS=json.load(open('parts/corals.json'))['inst'];Y=np.array([0,1.,0]);CLEAR=[]
@njit(fastmath=True)
def down(V,F,X,Z,ymax):
    """height and slope of the finished rock mesh under each x,z"""
    n=len(X);H=np.full(n,-9.);G=np.zeros((n,3))
    for f in range(len(F)):
        a,b,c=V[F[f,0]],V[F[f,1]],V[F[f,2]];x0=min(a[0],b[0],c[0]);x1=max(a[0],b[0],c[0]);z0=min(a[2],b[2],c[2]);z1=max(a[2],b[2],c[2])
        d=(b[0]-a[0])*(c[2]-a[2])-(c[0]-a[0])*(b[2]-a[2])
        if abs(d)<1e-12:continue
        for i in range(n):
            if X[i]<x0 or X[i]>x1 or Z[i]<z0 or Z[i]>z1:continue
            u=((X[i]-a[0])*(c[2]-a[2])-(c[0]-a[0])*(Z[i]-a[2]))/d;v=((b[0]-a[0])*(Z[i]-a[2])-(X[i]-a[0])*(b[2]-a[2]))/d
            if u<-1e-6 or v<-1e-6 or u+v>1+1e-6:continue
            y=a[1]+u*(b[1]-a[1])+v*(c[1]-a[1])
            if y>H[i] and y<ymax:
                H[i]=y;e=b-a;g=c-a;m=np.array([e[1]*g[2]-e[2]*g[1],e[2]*g[0]-e[0]*g[2],e[0]*g[1]-e[1]*g[0]]);m/=math.sqrt((m**2).sum())+1e-12
                if m[1]<0:m=-m
                G[i]=m
    return H,G
def turn(n,a):f=unit(np.cross(n,[math.sin(a),.13,math.cos(a)]));return frame(f,n)
def world(k,q,Z):
    x,w=np.array(q[4:7]),q[7];rot=lambda v:v+2*np.cross(x,np.cross(x,v)+w*v);return np.array(q[:3])+rot(Z[f'{k}|V'].astype(float))*q[3],rot(Z[f'{k}|N'].astype(float))
CZ=np.load('parts/corals.npz')
# ================= the urchin, Heterocentrotus mamillatus =================
SP=dict(t=np.array([0,.025,.05,.085,.16,.32,.52,.70,.84,.93,.975,1.]),r=np.array([.026,.036,.036,.030,.038,.049,.056,.057,.051,.041,.027,.004]))
def spine(M,b,d,L,k,ph,sides=8):
    P=b+d*(SP['t']*L)[:,None];a=np.arange(sides)/sides*2*np.pi;R=SP['r'][:,None]*k*(1+.055*np.cos(3*a+ph*6))[None];V,N,F=sweep(P,R,sides);s=np.repeat(SP['t'],sides);g=np.tile(np.cos(a*5+ph*9),len(P))
    c=mix(np.tile(hexc('#7d0d10'),(len(s),1)),hexc('#c41713'),sm(.05,.45,s));c=mix(c,hexc('#dc3a22'),sm(.62,1.,s)*.50);c=mix(c,hexc('#f3d9cf'),np.exp(-((s-.060)/.038)**2)*.92)
    for q,w in((.74,.45),(.83,.40),(.915,.35)):c=mix(c,hexc('#e88a6c'),np.exp(-((s-q)/.014)**2)*w)
    M.add(V,normals(V,F)*np.sign((normals(V,F)*N).sum()),c*(1+.05*g)[:,None],F,np.stack([s,s*0+ph,s*0,.34+.66*np.clip(s*2.4,0,1)],1))
def urchin():
    M=MB();V,N,F=sweep([[0,-.16,0],[0,-.11,0],[0,.0,0],[0,.09,0],[0,.150,0],[0,.168,0]],[.13,.225,.262,.215,.110,.005],24);n=normals(V,F);n*=np.sign((n*V).sum(1))[:,None];M.add(V,n,hexc('#5b1110'),F,[0,0,1,.5])
    for d in ball(47,2.02):
        d=unit(d+rng.normal(size=3)*.055)
        if d[2]>.80 and abs(d[0])<.30:continue   # room for the spine that writes
        spine(M,d*.205,d,rng.uniform(.56,.80)*(1-.25*max(0,d[1])),rng.uniform(.93,1.08),rng.random())
    for d in ball(112,2.1): # short flat spines that armour the body
        d=unit(d+rng.normal(size=3)*.07);V,N,F=sweep(d*.215+d*(np.array([0,.45,.85,1])*rng.uniform(.085,.120))[:,None],[.023,.031,.029,.006],5);M.add(V,N,hexc('#a3201a')*rng.uniform(.7,1.05),F,[0,0,1,.62])
    pack('urchinH',*M.out());M=MB();spine(M,np.zeros(3),Y,1.,1.05,.3,14);pack('spineW',*M.out())
urchin()
# where it walks and what it writes: a scribble along the bare shelf of the mound
n=220;u=np.linspace(0,1,n);X0=-1.105+.262*u;Z0=.372+.021*np.sin(u*2*np.pi*2.75+.4)+.003*np.sin(u*33);tx,tz=np.gradient(X0),np.gradient(Z0);l=np.hypot(tx,tz);sx,sz=-tz/l,tx/l;wd=.0052*(1+.25*np.sin(u*61)+.15*np.sin(u*143+1))*sm(0,.02,u)*sm(1.,.985,u)
cols=[-1,-.5,0,.5,1];PX=np.concatenate([X0+sx*wd*c for c in cols]);PZ=np.concatenate([Z0+sz*wd*c for c in cols]);H,G=down(RV,RF,PX,PZ,1.3);assert (H>.8).all(),H.min();H2=H.reshape(5,n);print('chalk line heights',H.min().round(3),H.max().round(3))
V=np.stack([PX,H,PZ],1)+G*.0016;V=V.reshape(5,n,3).transpose(1,0,2).reshape(-1,3);Gq=G.reshape(5,n,3).transpose(1,0,2).reshape(-1,3);uu=np.repeat(u,5);cc=np.tile((np.array(cols)+1)/2,n);F=gridF(n,5)
if (np.cross(V[F[0,1]]-V[F[0,0]],V[F[0,2]]-V[F[0,0]])*Gq[0]).sum()<0:F=F[:,::-1]
pack('chalk',V,Gq,hexc('#f0e6dd'),F,[0,0,0,1],np.stack([uu,cc],1))
k=np.linspace(0,n-1,64).astype(int);bx=X0[k]*1.0-.012;bz=np.full(64,.222)
def smooth(a):return np.convolve(np.pad(a,6,mode='edge'),np.ones(13)/13,'valid')
hb=np.max([down(RV,RF,bx+a,bz+b,1.3)[0] for a,b in((0,0),(.03,0),(-.03,0),(0,.03),(0,-.03))],0)
META['write']=dict(tip=np.round(np.stack([X0[k],H2[2][k],Z0[k]],1),4).tolist(),body=np.round(np.stack([bx,smooth(hb),bz],1),4).tolist(),s=.135);print('body path',np.round(smooth(hb)[::12],3))
CLEAR+=[['limu',-1.03,1.01,.24,.08],['limu',-.93,.97,.39,.08],['limu',-.85,.94,.48,.08],['urchin',.10,.588,-.319,.05]]
# the spot it leaves behind on the arch gets an ordinary one a little further back
# ================= tree worms, Spirobranchus corniculatus =================
def worm():
    M=MB();B=MB()
    for s in(-1,1):
        nr=150
        for i in range(nr):
            u=i/(nr-1);a=(u**.92)*5.6*2*np.pi*s+.6;R=(.335*(1-u)**.80+.030)*(1+.05*math.sin(i*2.4));y=.36+u*.86;rd=np.array([math.cos(a),0,math.sin(a)]);t=np.linspace(0,1,6);P=np.array([s*.27,y,0])+rd*(.018+R*t)[:,None]+Y*((.13*t**1.6-.06*np.sin(t*np.pi))*(1.15-u))[:,None]
            sd=np.array([-math.sin(a),0,math.cos(a)]);w=(.052*(1-u)**.35+.012)*np.array([.55,1.,1.,.92,.70,.30]);g=.52+.48*t;nn=unit(rd*-.35+Y+0*t[:,None]);V=np.empty((12,3));V[0::2]=P-sd*w[:,None];V[1::2]=P+sd*w[:,None];tip=sm(.70,1.,t)*.75+.35*(i%14<3);X=np.stack([t,t*0+u,np.clip(tip,0,1),.40+.60*t],1);M.add(V,np.tile(nn[0],(12,1)),np.repeat(np.tile(g[:,None],(1,3)),2,0),gridF(6,2),np.repeat(X,2,0));UVq.append(np.stack([np.repeat(t,2),np.tile([0.,1.],6)],1))
        V,N,F=sweep([[s*.27,.30,0],[s*.27,.38,0],[s*.27,.79,0],[s*.27,1.21,0],[s*.27,1.26,0]],[.050,.050,.032,.012,.002],8);M.add(V,N,[.80,.80,.80],F,[0,.5,.25,.7]);UVq.append(np.full((len(V),2),.5))
        V,N,F=sweep([[s*.02,.0,0],[s*.09,.07,0],[s*.18,.14,0],[s*.25,.23,0],[s*.27,.33,0],[s*.27,.40,0]],[.090,.086,.076,.066,.066,.046],12);B.add(V,N,hexc('#cfa07c'),F,[1,0,0,.6])
        for e in(-1,1): # simple orange eyes under the branches
            th=np.linspace(.02,np.pi-.02,8);V,N,F=sweep(np.stack([th*0,-np.cos(th),th*0],1)*.036,np.sin(th)*.036,14);o=np.array([s*.27+e*.040,.292,.062]);B.add(V+o,unit(V),hexc('#ff6a12'),F,[1,0,1,1])
    th=np.linspace(.02,np.pi-.02,12);V,N,F=sweep(np.stack([th*0,-np.cos(th),th*0],1)*.150,np.sin(th)*.150,20);B.add(V,unit(V),mix(np.tile(hexc('#a8714c'),(len(V),1)),hexc('#d6a27a'),sm(-.1,.14,V[:,1])),F,[1,0,0,.8]) # the body, filling the mouth of the tube
    # the lid it pulls shut behind it, with two small horns
    d=unit(np.array([0,.62,.78]));c=np.array([0,.20,.21]);T,U,W=frames([c-d*.02,c,c+d*.02]);V,N,F=sweep([[0,.05,.02],[0,.12,.11],c-d*.03],[.030,.028,.036],8);B.add(V,N,hexc('#d9b48c'),F,[1,0,0,.7]);V,N,F=sweep([c-d*.045,c-d*.02,c+d*.008,c+d*.016],[.035,.138,.143,.004],20);B.add(V,normals(V,F)*np.sign((normals(V,F)*N).sum()),hexc('#c98f86')*(1+.10*np.sin(np.arange(len(V))*1.7))[:,None],F,[1,1,0,.9])
    for s in(-1,1):V,N,F=sweep([c+U[1]*s*.04+d*.01,c+U[1]*s*.06+d*.07,c+U[1]*s*.11+d*.10],[.015,.011,.003],6);B.add(V,N,hexc('#fff0dc'),F,[1,1,0,1])
    # the tube: a limestone rim set in the coral, dark inside
    a=np.arange(28)/28*2*np.pi;ring=lambda r,h:np.stack([np.cos(a)*r,np.full(28,h),np.sin(a)*r],1)*[1,1,1];Q=[(.222,-.10),(.200,.030),(.186,.056),(.174,.062),(.160,.056),(.150,.044)];V=np.concatenate([ring(r,h) for r,h in Q]);F=tube(6,28);n_=normals(V,F);n_*=np.sign((n_[28*2:28*3]*Y).sum());F=F if (np.cross(V[F[0,1]]-V[F[0,0]],V[F[0,2]]-V[F[0,0]])*n_[F[0,0]]).sum()>0 else F[:,::-1]
    cq=np.concatenate([np.tile(hexc(h),(28,1)) for h in('#86934a','#98a05a','#aeb072','#b8b57c','#5a5034','#1a100a')])*(1+.08*np.sin(np.tile(a,6)*9))[:,None];T_=MB();T_.add(V,n_,cq,F,[0,0,0,.9]);V=np.vstack([ring(.156,.044),[[0,.044,0]]]);T_.add(V,Y,hexc('#080403'),np.stack([np.arange(28),(np.arange(28)+1)%28,np.full(28,28)],1)[:,::-1],[0,0,0,.2])
    V,N,F=sweep([[0,.028,0],[0,.044,0],[0,.058,0],[0,.062,0]],[.10,.158,.120,.004],20);g=normals(V,F);g*=np.sign((g*N).sum());rr=np.hypot(V[:,0],V[:,2])/.158;T_.add(V,g,mix(np.tile(hexc('#7d5a48'),(len(V),1)),hexc('#b88a70'),sm(.9,.2,rr))*(1+.10*np.sin(np.arctan2(V[:,2],V[:,0])*9))[:,None],F,[0,1,0,.85])
    for s in(-1,1):
        for q in(0,.55,-.55):V,N,F=sweep([[s*.030,.058,0],[s*.055,.105,q*.05],[s*(.095-.02*abs(q)),.135,q*.10]],[.012,.009,.003],5);T_.add(V,N,hexc('#ead6b8'),F,[0,1,0,1])
    pack('wormH',*M.out(),np.concatenate(UVq));pack('wormB',*B.out());pack('wormT',*T_.out())
UVq=[];worm()
q0=min(INS['lobe2'],key=lambda q:abs(q[0]-1.321)+abs(q[2]+.124));V,N=world('lobe2',q0,CZ);WC=['#2f6bff','#ffb21f','#e0357f'];W3=[];WN=[]
for i,(x,y,s) in enumerate(((1.300,1.226,.086),(1.374,1.170,.074),(1.226,1.182,.068))):
    f=(N[:,1]>.15)&(N[:,2]>.45);j=np.where(f)[0][np.argmin(((V[f]-[x,y,.02])**2*[1,1,.05]).sum(1))];p,n=V[j],unit(N[j]*.40+np.array([(x-1.30)*1.6,.86,.02]));W3.append(p);WN.append(turn(n,.35+i*.5).T@-N[j]);print('worm',np.round(p,3),np.round(N[j],2))
    R=turn(n,.35+i*.5);inst('wormH',p-N[j]*.002,R,s,hexc(WC[i]),(i+.5)/3);inst('wormB',p-N[j]*.002,R,s,[1,1,1],(i+.5)/3);inst('wormT',p-N[j]*.001,turn(unit(N[j]*.9+n*.1),.4),s,[1,1,1],(i+.5)/3)
META['worms']=[np.round(p,4).tolist() for p in W3];META['wormN']=[np.round(q,3).tolist() for q in WN];CLEAR+=[['xmas',float(q0[0]),float(q0[1]),float(q0[2]),.26]]
# ================= cauliflower coral with its polyps out =================
def coral():
    q=min(INS['cauli'],key=lambda q:abs(q[0]+1.22)+abs(q[2]-1.06));CLEAR.append(['cauli',*[float(v) for v in q[:3]],.02])
    def col(V,N,ao):
        d=np.linalg.norm(V,axis=1);t=sm(.55,1.02,d);b=wz(V,15.,0.);c=mix(np.tile(hexc('#8d3f55'),(len(V),1)),hexc('#e07f97'),t);c=mix(c,hexc('#f7c9d2'),sm(.80,1.10,d)*.60);c=mix(c,hexc('#fbdfe2'),sm(.40,.12,b)*.5*t);return c,t
    bake('cauliH',cauli_caps(1),.045,.066,15.,.010,.0112,17000,col,rng);INST['cauliH']=[list(q)]
    Z={'cauliH|V':OUT['cauliH']['V'],'cauliH|N':OUT['cauliH']['N']};V,N=world('cauliH',q,Z);F=OUT['cauliH']['F'];a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]];fn=np.cross(b-a,c-a);ar=np.linalg.norm(fn,axis=1);fn/=ar[:,None]+1e-12;ctr=(a+b+c)/3;eye=np.array([-1.14,.60,1.92]);vd=unit(eye-ctr)
    d=np.linalg.norm((ctr-np.array(q[:3]))/q[3],axis=1);w=ar*((fn*vd).sum(1)>-.05)*(d>.42)*(ctr[:,1]>.10);w/=w.sum();P=np.zeros((0,3));L=[]
    for f in rng.choice(len(F),26000,p=w):
        r1,r2=math.sqrt(rng.random()),rng.random();p=a[f]*(1-r1)+b[f]*r1*(1-r2)+c[f]*r1*r2
        if len(P) and ((P-p)**2).sum(1).min()<.0150**2:continue
        n=unit(N[F[f]].mean(0));P=np.vstack([P,p]);L.append((p,n))
        if len(P)>=1000:break
    for p,n in L:inst('polyp',p+n*.0002,turn(n,rng.uniform(0,6.283)),rng.uniform(.0072,.0094),[1,1,1],rng.random())
    print('polyps',len(L));META['coral']=dict(p=np.round(q[:4],4).tolist())
    M=MB();V,N,F=sweep([[0,-.15,0],[0,.30,0],[0,.36,0],[0,.30,0]],[.44,.46,.36,.04],6);M.add(V,normals(V,F)*np.sign((normals(V,F)*N).sum()),hexc('#c98f86'),F,np.stack([V[:,0]*0,V[:,0]*0,(np.arange(len(V))>=12)*1.,V[:,0]*0+.75],1))
    for i in range(10):
        an=i/10*2*np.pi;rd=np.array([math.cos(an),0,math.sin(an)]);t=np.linspace(0,1,4);l=.92+.16*(i%2);P=rd*(.36+.80*l*t*(1-.10*t))[:,None]+Y*(.32+.52*l*np.sin(t*1.75))[:,None];V,N,F=sweep(P,.098*np.array([1.,.82,.66,.66]),3);s=np.repeat(t,3);cc=mix(np.tile(hexc('#d99a86'),(len(s),1)),hexc('#f3d3c0'),s);cc=mix(cc,hexc('#ffffff'),sm(.78,1.,s));M.add(V,N,cc,F,np.stack([s,s*0+i/10,s*0,.6+.4*s],1))
    pack('polyp',*M.out())
coral()
META['clear']=CLEAR;part('macro')
