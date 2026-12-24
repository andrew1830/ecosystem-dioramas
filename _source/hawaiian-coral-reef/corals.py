"""Hawaiian corals, slate pencil urchins, tube worms and algae, and where each one grows."""
from common import *
import reef
rng=np.random.default_rng(21)
@njit(parallel=True,fastmath=True)
def caps(C,k,amp,frq,fine,xs,ys,zs):
    """many tapered, optionally flattened capsules, melted together, with a bumpy skin"""
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for m in range(len(zs)):
                x=xs[i];y=ys[j];z=zs[m];d=9.
                for c in range(len(C)):
                    q=C[c];s=((x-q[0])*q[8]+(y-q[1])*q[9]+(z-q[2])*q[10])*(q[11]-1.)
                    e=rc(x+q[8]*s,y+q[9]*s,z+q[10]*s,q[0],q[1],q[2],q[3],q[4],q[5],q[6],q[7]);d=smin(d,e,k)
                if d<.12:
                    if amp>0:d-=amp*max(0.,.62-worley(x*frq,y*frq,z*frq))-amp*.12
                    if fine>0:d-=fine*fbm(x*9.,y*9.,z*9.,3)
                o[i,j,m]=d
    return o
def cap(a,b,ra,rb,n=(0,0,1),sq=1.):return [*a,*b,ra,rb,*unit(n),sq]
def bake(name,C,k,amp,frq,fine,v,tris,col,b=None,aod=.45,floor=True):
    C=np.array(C,float);P=np.concatenate([C[:,:3],C[:,3:6]]);r=C[:,6:8].max()+.06
    lo=P.min(0)-r;hi=P.max(0)+r;lo[1]=max(lo[1],-.10);V,F=mc(lambda a,b,c:caps(C,k,amp,frq,fine,a,b,c),(),tuple(zip(lo,hi)),v)
    o=add(name,V,F);n=len(F);decimate(o,min(1,tris/n))
    if floor:g=add('g',[[-3,0,-3],[3,0,-3],[3,0,3],[-3,0,3]],[[0,2,1],[0,3,2]])
    ao=bakeAO(o,aod,64)
    if floor:drop(g)
    V,N,F=read(o);drop(o);c,tip=col(V,N,ao);pack(name,V,N,np.clip(c,0,1),F,np.stack([tip,rng.random(len(V))*0,tip*0,np.clip(ao*1.05,0,1)],1))
def ball(n,cap_=1.6):
    i=np.arange(n)+.5;p=np.arccos(1-i/n*(1-math.cos(cap_)));t=math.pi*(1+5**.5)*i;return np.stack([np.sin(p)*np.cos(t),np.cos(p),np.sin(p)*np.sin(t)],1)
# ---------- cauliflower coral, Pocillopora meandrina ----------
def cauli(name,seed,n=19):
    r=np.random.default_rng(seed);C=[cap((0,-.06,0),(0,.16,0),.26,.24)]
    for d in ball(n,1.50):
        d=unit(d+r.normal(size=3)*.10);d[1]=max(d[1],.10);d=unit(d);L=r.uniform(.80,.98)*(1-.10*d[1]);w=unit(np.cross(d,r.normal(size=3)));nn=np.cross(d,w)
        m=d*L*.52;C.append(cap(d*.12,m,.12,.115,nn,1.25));k=3 if r.random()<.6 else 2
        for q in range(k):
            a=(q-(k-1)/2)*r.uniform(.44,.60);e=unit(d*math.cos(a)+w*math.sin(a)+nn*r.normal()*.10);tip=m+e*L*.44;C.append(cap(m,tip,.108,.112,nn,1.45))
            if r.random()<.45:s=unit(e+w*r.choice([-1,1])*.9);C.append(cap(tip-e*.05,tip+s*.10,.095,.090,nn,1.4))
    def col(V,N,ao):
        q=np.linalg.norm(V,axis=1);t=sm(.55,1.02,q);b=wz(V,12.5,0.);c=mix(np.tile(hexc('#8d3f55'),(len(V),1)),hexc('#e07f97'),t);c=mix(c,hexc('#f7c9d2'),sm(.80,1.10,q)*.60);c=mix(c,hexc('#fbdfe2'),sm(.40,.15,b)*.35*t);return c,t
    bake(name,C,.045,.052,12.5,.010,.0165,7800,col)
cauli('cauli',1);cauli('cauli2',8,15)
# ---------- finger coral, Porites compressa ----------
def finger():
    r=np.random.default_rng(5);P=[];C=[cap((0,-.05,0),(0,.10,0),.55,.45)]
    for _ in range(4000):
        a=r.uniform(0,6.283);q=.86*math.sqrt(r.random());x,z=q*math.cos(a),q*math.sin(a)
        if all((x-p[0])**2+(z-p[1])**2>.175**2 for p in P):P.append((x,z))
        if len(P)>=46:break
    for x,z in P:
        q=math.hypot(x,z);H=(.98-.60*q**2)*r.uniform(.86,1.10);l=np.array([x*.34,0,z*.34])+r.normal(size=3)*[.05,0,.05];a=np.array([x*.82,.02,z*.82]);m=a+l*.5+[0,H*.55,0];e=a+l+[0,H,0];C+=[cap(a,m,.082,.076),cap(m,e,.074,.090)]
        if r.random()<.62:
            s=unit([r.normal(),1.1,r.normal()]);C.append(cap(m,m+s*H*.36,.070,.080))
    def col(V,N,ao):
        t=sm(.30,1.0,V[:,1]+.35*np.hypot(V[:,0],V[:,2]))*sm(-.3,.8,N[:,1]+.35);c=mix(np.tile(hexc('#6f6234'),(len(V),1)),hexc('#b9ab5a'),sm(.1,.8,V[:,1]));return mix(c,hexc('#efe6a4'),t*.75),t
    bake('finger',C,.035,0,1,.014,.0165,8200,col)
finger()
# ---------- lobe coral, Porites lobata ----------
def lobe(name,seed,n):
    r=np.random.default_rng(seed);C=[cap((0,-.10,0),(0,.12,0),.66,.60)]
    for d in ball(n,1.72):
        d=unit(d+r.normal(size=3)*.12);R=r.uniform(.60,.74);s=r.uniform(.15,.25);p=d*[R,R*.82,R];C.append(cap(p*.8,p,s,s*.96))
    def col(V,N,ao):
        q=np.linalg.norm(V*[1,1.2,1],axis=1);t=sm(.72,.96,q);c=mix(np.tile(hexc('#6e7034'),(len(V),1)),hexc('#b7b65c'),t);return mix(c,hexc('#e7e39a'),sm(.25,.95,N[:,1])*t*.55),t
    bake(name,C,.030,0,1,.012,.017,5200,col)
lobe('lobe',2,44);lobe('lobe2',9,30)
# ---------- rice coral shelves, Montipora capitata ----------
@njit(parallel=True,fastmath=True)
def shelves(T_,xs,ys,zs):
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for m in range(len(zs)):
                x=xs[i];y=ys[j];z=zs[m];d=el(x,y-.0,z,.34,.55,.34)
                for q in T_:
                    X=x-q[0];Z=z-q[1];r=math.hypot(X,Z);a=math.atan2(Z,X);R=q[3]*(1+.10*math.sin(a*3+q[4])+.06*math.sin(a*7+q[4]*2)+.025*math.sin(a*17+q[4]*5))
                    dl=abs((a-q[5]+math.pi)%(2*math.pi)-math.pi);R*=min(max((q[6]-dl)/.5,0.),1.)**.5
                    u=r/max(q[3],.01);yp=q[2]+.26*q[3]*u*u+.045*math.sin(a*6+q[4])*u*u+.02*math.sin(a*13+q[4]*3)*u*u*u
                    th=.026+.012*(1-u);e=max(abs(y-yp)-th,r-R)*.7;d=smin(d,e,.04)
                    if u<.75 and y>yp:d=smin(d,(el(x-q[0]-.4*q[3]*math.cos(q[4]*3),y-yp-.06,z-q[1]-.4*q[3]*math.sin(q[4]*3),.06,.16,.06)),.05)
                if d<.1:d-=.010*max(0.,.6-worley(x*17.,y*17.,z*17.))+.006*fbm(x*8.,y*8.,z*8.,2)
                o[i,j,m]=d
    return o
def rice():
    T_=np.array([[0,0,.10,.98,.3,1.2,2.5],[.06,-.05,.30,.84,1.7,1.9,2.3],[-.05,-.06,.50,.66,2.9,1.0,2.4],[.03,-.08,.68,.46,4.1,1.7,2.6]],float)
    V,F=mc(lambda a,b,c:shelves(T_,a,b,c),(),((-1.12,1.12),(-.12,1.02),(-1.12,1.12)),.0175);o=add('rice',V,F);decimate(o,min(1,11000/len(F)));ao=bakeAO(o,.40,64);V,N,F=read(o);drop(o)
    e=np.zeros(len(V));
    for q in T_:
        X=V[:,0]-q[0];Z=V[:,2]-q[1];r=np.hypot(X,Z);a=np.arctan2(Z,X);R=q[3]*(1+.10*np.sin(a*3+q[4])+.06*np.sin(a*7+q[4]*2)+.025*np.sin(a*17+q[4]*5));dl=np.abs((a-q[5]+np.pi)%(2*np.pi)-np.pi);R*=np.clip((q[6]-dl)/.5,0,1)**.5;yp=q[2]+.26*q[3]*(r/q[3])**2;e=np.maximum(e,sm(.085,.012,R-r)*(np.abs(V[:,1]-yp)<.13))
    c=mix(np.tile(hexc('#6a4124'),(len(V),1)),hexc('#a8703f'),sm(-.2,.8,N[:,1]));c=mix(c,hexc('#c79a68'),sm(.45,.15,wz(V,17.,0.))*.5);c=mix(c,hexc('#fbf0dd'),e*.95);pack('rice',V,N,c,F,np.stack([e,e*0,e*0,ao],1))
rice()
# ---------- antler coral, Pocillopora grandis ----------
def antler():
    r=np.random.default_rng(14);C=[cap((0,-.08,0),(0,.10,0),.20,.16)]
    def grow(p,d,L,w,lv):
        n=unit(np.cross(d,r.normal(size=3)));e=p+d*L;C.append(cap(p,e,w*1.02,w,n,1.0+.28*lv))
        if lv>=3:return
        k=2 if lv else 3
        side=unit(np.cross(n,d))
        for q in range(k):
            a=(q-(k-1)/2)*r.uniform(.62,.85);nd=unit(d*math.cos(a)+side*math.sin(a)+n*r.normal()*.22+np.array([0,.20,0]));grow(e,nd,L*r.uniform(.74,.92),w*.90,lv+1)
    for q in range(6):
        a=q*1.047+r.normal()*.2;grow(np.array([.07*math.cos(a),.05,.07*math.sin(a)]),unit([math.cos(a)*.62,1.,math.sin(a)*.62]),.30*r.uniform(.85,1.1),.078,0)
    def col(V,N,ao):
        t=sm(.35,1.02,V[:,1]+.25*np.hypot(V[:,0],V[:,2]));c=mix(np.tile(hexc('#7a4a2c'),(len(V),1)),hexc('#c98d5c'),t);return mix(c,hexc('#f8dcb4'),sm(.75,1.15,V[:,1]+.25*np.hypot(V[:,0],V[:,2]))*.7),t
    bake('antler',C,.038,.022,16.,.008,.0145,12500,col)
antler()
# ---------- orange cup coral, Tubastraea coccinea ----------
def cups():
    r=np.random.default_rng(6);M=MB();c0,c1,c2=hexc('#a8330c'),hexc('#f2701a'),hexc('#ffc02e')
    for i,d in enumerate(ball(13,1.35)):
        d=unit(d+r.normal(size=3)*.12);b=d*[.42,.10,.42];L=r.uniform(.24,.38);R=r.uniform(.105,.14);u=np.linspace(0,1,5);P=b+d*(u*L)[:,None];V,N,F=sweep(P,R*(.80+.24*u),12);s=np.repeat(u,12)[:,None];rib=.86+.14*np.cos(np.tile(np.arange(12),5)*math.pi)[:,None];M.add(V,N,(c0*(1-s)+c1*s)*rib,F,np.concatenate([s*0,s*0+r.random(),s*0,.45+.55*s],1))
        T,U,W=[q[-1] for q in frames(P)];e=P[-1];a=np.arange(12)/12*2*np.pi;ring=lambda k,h:e+np.outer(np.cos(a),U)*R*k+np.outer(np.sin(a),W)*R*k+T*h
        VV=np.concatenate([ring(1.04,0),ring(.80,.012),ring(.28,-.03)]);M.add(VV,np.tile(T,(36,1)),np.concatenate([np.tile(c1,(12,1)),np.tile(c1*.95,(12,1)),np.tile(c0*.55,(12,1))]),tube(3,12),[0,0,0,1])
        nt=17;ph=r.random()
        for q in range(nt):
            an=q/nt*2*np.pi;rd=math.cos(an)*U+math.sin(an)*W;l=.20*r.uniform(.75,1.1);t=np.linspace(0,1,4);PP=e+rd*R*.80+(T*.72+rd*.55)*(t*l)[:,None]+rd*(.05*t*t)[:,None]
            V,N,F=sweep(PP,.0165*(1.15-.75*t),5);tt=np.repeat(t,5)[:,None];M.add(V,N,c1*(1-tt)+c2*tt,F,np.concatenate([tt,tt*0+ph,tt*0+q/nt,tt*0+1],1))
    pack('cup',*M.out())
cups()
# ---------- red slate pencil urchin, Heterocentrotus mamillatus ----------
def urchin():
    r=np.random.default_rng(12);M=MB();V,N,F=sweep([[0,-.13,0],[0,-.08,0],[0,.02,0],[0,.10,0],[0,.155,0],[0,.17,0]],[.12,.22,.25,.21,.11,.005],18);M.add(V,normals(V,F)*np.sign((normals(V,F)*V).sum(1))[:,None],hexc('#5a1212'),F,[0,0,0,.6])
    for d in ball(46,1.95):
        d=unit(d+r.normal(size=3)*.06);L=r.uniform(.52,.80)*(1-.22*max(0,d[1]));t=np.array([0,.10,.35,.70,.93,1.]);R=np.array([.030,.044,.054,.058,.046,.012]);P=d*.21+d*(t*L)[:,None];V,N,F=sweep(P,R,7);s=np.repeat(t,7)[:,None]
        c=hexc('#a11712')*(1-s)+hexc('#e2341f')*s;c=mix(c,hexc('#f6b7a0'),(np.exp(-((s-.10)/.05)**2)*.8+np.exp(-((s-.80)/.045)**2)*.35)[:,0]);M.add(V,N,c,F,np.concatenate([s,s*0+r.random(),s*0,.35+.65*np.clip(s*2.2,0,1)],1))
    for d in ball(80,2.0):
        d=unit(d+r.normal(size=3)*.1);V,N,F=sweep(d*.22+d*(np.array([0,.6,1])*.10)[:,None],[.026,.030,.012],5);M.add(V,N,hexc('#7a1414'),F,[0,0,0,.6])
    pack('urchin',*M.out())
urchin()
# ---------- Christmas tree worm, Spirobranchus giganteus: two feathered spirals ----------
def xmas():
    M=MB()
    for s in(-1,1):
        for i in range(108):
            u=i/107;a=u*4.6*2*np.pi*s;R=.30*(1-u)**.75+.02;y=.10+u*.92;rd=np.array([math.cos(a),0,math.sin(a)]);c=np.array([s*.24,0,0]);t=np.linspace(0,1,3);P=c+np.array([0,y,0])+rd*(R*t)[:,None]+np.array([0,1.,0])*(.10*t*t*(1.1-u))[:,None]
            sd=np.array([-math.sin(a),0,math.cos(a)]);g=.55+.45*t[:,None];M.add(*strip(P,.028*(1.1-.7*t),sd,np.tile(unit(rd*.4+np.array([0,1.,0])),(3,1)),np.ones((3,3))*g,np.stack([t,t*0+u,t*0,.35+.65*t],1)))
        V,N,F=sweep([[s*.24,-.1,0],[s*.24,.5,0],[s*.24,1.03,0]],[.05,.04,.01],6);M.add(V,N,[.75,.75,.75],F,[0,0,0,.6])
    pack('xmas',*M.out())
xmas()
# ---------- a tuft of golden limu ----------
def limu():
    r=np.random.default_rng(4);M=MB()
    for i in range(26):
        a=r.uniform(0,6.283);b=np.array([math.cos(a),0,math.sin(a)])*r.uniform(0,.22);l=r.uniform(.55,1.);t=np.linspace(0,1,7);d=np.array([math.cos(a),0,math.sin(a)])*r.uniform(.05,.42);P=b+np.array([0,1.,0])*(t*l)[:,None]+d*(t**2)[:,None];tw=r.uniform(0,6.283);sd=np.array([math.cos(tw),0,math.sin(tw)]);c=hexc('#4a4a1c')*(1-t[:,None])+hexc('#a8903c')*t[:,None]
        w=.030*np.sin(np.pi*(t*.86+.08))*(1+.35*np.sin(t*22+i));M.add(*strip(P,w,sd,np.tile(unit(np.cross(sd,[0,1,0])+np.array([0,.5,0])),(7,1)),c*r.uniform(.8,1.2),np.stack([t,t*0+r.random(),t*0,.4+.6*t],1)))
    pack('limu',*M.out())
limu()
# ---------- rubble and shell bits on the sand ----------
def rubble():
    d=ball(42,3.14159);from scipy.spatial import ConvexHull;F=ConvexHull(d).simplices;V=d*(np.array([.5,.32,.42])*(1+.35*np.array([gn(*(q*2.1),0) for q in d]))[:,None]);n=normals(V,F)
    f=((np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])*V[F].mean(1)).sum(1)<0);F=F.copy();F[f]=F[f][:,::-1];pack('rubble',V,normals(V,F),hexc('#e9dcc4'),F,np.tile([0,0,0,1.],(len(V),1)))
rubble()
# ================= planting =================
Y=np.array([0,1.,0])
def turn(n,a):f=unit(np.cross(n,[math.sin(a),.13,math.cos(a)]));return frame(f,n)
KEEP=[]  # x y z r: spots that must stay clear
def plant(kind,x,z,s,tint,up=.5,sink=.06,y0=2.4,a=None,o=None,d=None):
    p,ok=(reef.ray((x,y0,z),(0,-1,0)) if o is None else reef.ray(o,d))
    if not ok:print('miss',kind,x,z);return
    n=reef.grad(p);n=unit(n*(1-up)+Y*up) if up else n;t=hexc(tint) if isinstance(tint,str) else np.array(tint);inst(kind,p-n*s*sink,turn(n,rng.uniform(0,6.283) if a is None else a),s,t,rng.random());return p
W=[1,1,1];PK,TAN,PUR,BRN,CRM=[1,1,1],[1.02,1.18,.62],[.66,.66,1.18],[.72,.86,.50],[1.0,1.28,.92]
YG,GRN,LAV,GLD=[1,1,1],[.74,.98,.86],[.66,.52,1.42],[1.15,.95,.60]
# the crown and shoulders of the pinnacle
plant('antler',1.12,-.66,.52,W,up=.8);plant('cauli',.72,-.52,.25,PK);plant('cauli2',1.50,-.44,.23,PUR);plant('lobe',.80,-.92,.30,LAV);plant('finger',1.36,-.98,.26,YG)
plant('cauli2',1.02,-.22,.19,CRM);plant('lobe2',1.32,-.12,.20,GRN);plant('finger',.60,-.22,.17,LAV);plant('cauli',1.62,-.12,.17,PK)
plant('lobe2',.62,.12,.155,YG,up=.7);plant('rice',1.70,.18,.25,W,up=.7);plant('cauli',.36,-.62,.18,TAN);plant('lobe',.18,-.78,.24,YG);plant('finger',.02,-1.05,.25,LAV);plant('cauli2',.52,-1.12,.20,PK)
plant('rice',-.28,-1.22,.32,W,up=.8);plant('cauli',-.02,-.55,.15,PUR);plant('lobe2',1.02,-1.32,.28,LAV)
# the mound with the crevice
plant('rice',-1.22,-.52,.40,W,up=.75,a=.4);plant('cauli',-.78,-.44,.24,PK);plant('finger',-1.58,-.22,.24,YG);plant('lobe',-.92,-1.02,.32,GRN);plant('cauli2',-1.32,-.02,.165,CRM,up=.6);plant('lobe2',-.98,.02,.15,LAV,up=.7);plant('cauli',-.62,.04,.155,PUR,up=.6)
plant('finger',-.52,-.86,.24,YG);plant('cauli2',-1.62,.34,.17,PK);plant('lobe2',-1.46,-.76,.24,YG);plant('cauli',-.44,-.32,.15,TAN)
plant('lobe2',-1.44,.62,.14,YG,up=.7,y0=.7);plant('finger',-.52,.44,.115,LAV,up=.7,y0=.7)
# bommies on the sand
plant('cauli',-1.22,1.06,.235,PK,up=.8);plant('finger',-1.42,.86,.18,YG,up=.8);plant('lobe2',-.98,1.28,.15,LAV,up=.8);plant('cauli2',1.52,.92,.215,CRM,up=.8);plant('lobe2',1.30,1.20,.145,YG,up=.8);plant('finger',1.66,.62,.17,LAV,up=.8)
plant('lobe2',-.36,-.12,.17,GRN,up=.8)
# urchins tucked against the rock
for x,z,s in((.52,1.62,.130),(-.33,.42,.135),(1.10,1.42,.145),(1.60,-.62,.14),(-1.72,-.14,.13),(.10,-.32,.14),(-.78,.86,.125)):plant('urchin',x,z,s,W,up=.85,sink=-.10)
# cup corals hang under the arch and the crevice roof
for o,d,s in(((.93,.30,.12),(-.35,1,.10),.125),((.93,.30,.05),(.25,1,.05),.150),((.93,.30,.0),(.95,.62,.10),.120),((.93,.32,.20),(-.95,.55,.0),.125),((1.0,.30,-.2),(.1,1,.0),.125),((.8,.3,.3),(-.1,1,.12),.105),((-1.26,.66,.30),(-.25,1,-.35),.066),((-.78,.66,.16),(.55,.8,-.3),.070)):
    p,ok=reef.ray(o,d)
    if ok:n=reef.grad(p);inst('cup',p-n*s*.03,turn(n,rng.uniform(0,6.283)),s,[1,1,1],rng.random())
# tree worms sit on the lobe corals
XC=['#4f8dff','#ffb13d','#ffffff','#ff5a6e','#8f6bff','#ffe04a'];k=0
occ=[(q,k_) for k_ in('lobe','lobe2') for q in INST[k_]]
for q,k_ in occ:
    m=OUT[k_];up=np.where((m['N'][:,1]>.25)&(m['V'][:,1]>.3))[0]
    for _ in range(2 if q[2]>-.3 else 1):
        i=rng.choice(up);w,xyz=q[7],np.array(q[4:7]);rot=lambda v:v+2*np.cross(xyz,np.cross(xyz,v)+w*v);p=np.array(q[:3])+rot(m['V'][i])*q[3];n=rot(m['N'][i]);inst('xmas',p-n*.004,turn(n,rng.uniform(0,6.283)),rng.uniform(.040,.056),hexc(XC[k%6]),rng.random());k+=1
for _ in range(400):
    if len(INST.get('limu',[]))>=20:break
    a=rng.uniform(0,6.283);r_=1.85*math.sqrt(rng.random());x,z=r_*math.cos(a),r_*math.sin(a);p=reef.top(x,z)
    if p[1]<.12 or reef.grad(p)[1]<.55 or any(np.linalg.norm(p-np.array(q[:3]))<q[3]*1.02 for L in('cauli','cauli2','finger','lobe','lobe2','rice','antler') for q in INST[L]):continue
    plant('limu',x,z,rng.uniform(.075,.125),[1.05,.92,.8] if rng.random()<.55 else [1.25,.50,.62],up=.7,sink=.02)
n=0
while n<70:
    a=rng.uniform(0,6.283);r_=1.86*math.sqrt(rng.random());x,z=r_*math.cos(a),r_*math.sin(a);p=reef.top(x,z)
    if p[1]>.10:continue
    s=rng.choice([.016,.022,.030,.046],p=[.4,.3,.2,.1]);inst('rubble',p,turn(Y,a*3),s,np.array([1,1,1])*rng.uniform(.62,1.05) if rng.random()<.8 else hexc('#c98f95'),rng.random());n+=1
part('corals')
