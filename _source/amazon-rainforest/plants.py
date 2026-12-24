from common import *
rng=np.random.default_rng(21)
def leafgrid(L,W,n,prof,fold=.25,droop=.35,cols=5,wave=0,petiole=.0):
    """blade along +z, normal +y, unit-ish size"""
    u=np.linspace(0,1,n);v=np.linspace(-1,1,cols);U,VV=np.meshgrid(u,v,indexing='ij');w=prof(u)[:,None]*W
    P=np.stack([w*VV,-droop*L*U**2+fold*w*np.abs(VV)+wave*L*np.sin(U*17+VV*2)*np.abs(VV),petiole+L*U],-1);F=gridF(n,cols);V=P.reshape(-1,3);N=normals(V,F)
    if N[:,1].mean()<0:N=-N;F=F[:,::-1]
    return V,N,F,U.ravel(),VV.ravel()*.5+.5
def single(name,V,N,F,u,v,col,tip=None):
    c=np.tile(np.asarray(col),(len(V),1));c=mix(c,np.asarray(tip),u) if tip is not None else c;pack(name,V,N,c,F,np.stack([u,v,u*0,.55+.45*u],1))
ov=lambda u:np.sin(np.pi*np.clip(u,0,1)**.8)**.8*(1-.25*u)
V,N,F,u,v=leafgrid(1,.24,9,ov,.22,.28);single('leaf',V,N,F,u,v,hexc('#3f7a2c'),hexc('#5a9a38'))
heart=lambda u:(np.sin(np.pi*np.clip(u*.88+.12,0,1)**.62)**.7)*(1-.15*u)
V,N,F,u,v=leafgrid(1,.44,9,heart,.12,.30,7);single('heart',V,N,F,u,v,hexc('#2f6b2b'),hexc('#4c8f3a'))
# kapok palmate leaf
mb=MB();nl=5
for i in range(nl):
    a=(i-(nl-1)/2)*.80;l=1-.12*abs(i-2);V,N,F,u,v=leafgrid(l,.165,4,ov,.25,.30,3,petiole=.05);R=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]);mb.add(V@R.T,N@R.T,mix(np.tile(hexc('#4a7f33'),(len(V),1)),hexc('#6fa544'),u),F,np.stack([u,v,u*0,.55+.45*u],1))
pack('palmate',*mb.out())
# palm frond
mb=MB();t=np.linspace(0,1,12);Pm=np.stack([t*0,.34*t-.62*t**2.2,t],1);V,N,F=sweep(Pm,.012*(1.05-t),5);mb.add(V,N,hexc('#6f8a3d'),F,np.stack([np.repeat(t,5),V[:,0]*0+.5,V[:,0]*0,V[:,0]*0+1],1))
for i in range(30):
    tt=.12+.87*i/29
    for s in(-1,1):
        b=np.array([0,np.interp(tt,t,Pm[:,1]),tt]);ln=.40*math.sin(math.pi*min(1,tt*.82+.16))**.8;d=unit(np.array([s*.86,.12,.52]));uu=np.linspace(0,1,4);PP=b+d*(uu*ln)[:,None]+np.array([0,-.55,0])*(uu**2*ln)[:,None]*rng.uniform(.7,1.2);sd=unit(np.cross(d,[0,1,.0]));nn=np.tile(unit(np.cross(sd,d)),(4,1));nn=nn if nn[0,1]>0 else -nn
        mb.add(*strip(PP,.017*np.array([.55,1,.8,.05]),sd,nn,mix(np.tile(hexc('#3d6e2a'),(4,1)),hexc('#6b9a3c'),uu),np.stack([uu*.6+.4*tt,uu*0+.5,uu*0,.6+.4*uu],1)))
pack('frond',*mb.out())
# bromeliad
mb=MB()
for i in range(26):
    a=i*2.39996;k=i/25;ln=.55+.5*k;el_=1.25-1.0*k;uu=np.linspace(0,1,7);d=np.array([math.cos(a),0,math.sin(a)]);PP=np.stack([d[0]*(uu*ln*math.cos(el_)+.03),uu*ln*math.sin(el_)-.55*uu**2.4*ln*(.35+k*.5),d[2]*(uu*ln*math.cos(el_)+.03)],1);sd=np.array([-d[2],0,d[0]]);T=unit(np.gradient(PP,axis=0));nn=unit(np.cross(T,sd));nn=nn*np.sign(nn[:,1:2].mean()+1e-6)
    c=mix(np.tile(hexc('#a81f3a'),(7,1)),hexc('#4c8237'),sm(.0,.55,uu+ (k-.35)*1.2));mb.add(*strip(PP,.050*np.array([1,1.05,1,.9,.7,.42,.02]),sd,nn,c,np.stack([uu,uu*0+.5,uu*0,.35+.65*uu],1)))
pack('brom',*mb.out())
# heliconia: hanging red and yellow bracts
mb=MB();t=np.linspace(0,1,16);Pm=np.stack([.03*np.sin(t*20),-t,0*t],1);V,N,F=sweep(Pm,[.018]*16,6);mb.add(V,N,hexc('#b32018'),F,[.5,0,0,1])
for i in range(11):
    y=-(.06+.085*i);s=1 if i%2 else -1;ln=.30*(1-.055*i);uu=np.linspace(0,1,7);PP=np.stack([s*uu*ln,y-.05*uu+.16*uu**2*ln*3,0*uu],1);h=.050*(1-uu**2.2)**.6*(1-.05*i)+.002;V,N,F=sweep(PP,[1]*7,8);a=np.arange(8)/8*2*np.pi
    V=np.concatenate([PP[j]+np.stack([0*a,np.cos(a)*h[j]*1.1,np.sin(a)*h[j]*.55],1) for j in range(7)]);N=normals(V,F);ce=np.repeat(PP,8,0);N=N if (N*(V-ce)).sum()>0 else -N
    c=mix(np.tile(hexc('#d02a18'),(56,1)),hexc('#f2c21c'),np.repeat(sm(.55,1,uu),8));mb.add(V,N,c,F,[.5,0,0,1])
pack('helic',*mb.out())
# giant water lily pad, radius 1
nr,na=30,120;r=np.concatenate([np.linspace(.02,.955,nr-5),[.972,.982,.99,1.,1.004]]);h=np.concatenate([np.zeros(nr-5),[.012,.040,.075,.100,.104]]);a=np.arange(na)/na*2*np.pi;R,A=np.meshgrid(r,a,indexing='ij');Hh=np.repeat(h[:,None],na,1)
notch=np.exp(-((np.minimum(A,2*np.pi-A))/.055)**2)+np.exp(-((A-np.pi)/.055)**2);Hh=Hh*(1-.8*notch);R2=R*(1-.055*notch*(R>.8))*(1+.012*np.sin(A*5)+.008*np.sin(A*11));q=np.abs(np.sin(A*9));rib=np.exp(-(q/.10)**2)*(R<.95);cr=np.exp(-((np.sin(R*34)/.22)**2))*(R<.95)
Hh=Hh+.010*np.sin(A*3+R*4)*R+.007*(1-rib)*(1-cr)*(R<.95);V=np.stack([R2*np.cos(A),Hh,R2*np.sin(A)],-1).reshape(-1,3);F=tube(nr,na);N=normals(V,F);
if N[:na*(nr-6),1].mean()<0:N=-N;F=F[:,::-1]
c=mix(np.tile(hexc('#4f8a35'),(nr*na,1)),hexc('#86ad52'),np.clip(rib*.8+cr*.45,0,1).ravel());c=mix(c,hexc('#6f9a48'),np.clip(np.sin(A*2+R*3).ravel(),0,1)*.4);c=mix(c,hexc('#9a3a44'),(sm(.965,.985,R)*.85).ravel());nV=len(V)
pack('pad',V,N,c,F,np.stack([R.ravel()*0,A.ravel()/6.2832,sm(.965,.985,R).ravel(),R.ravel()*0+1],1))
# lily flower: petals stored flat, posed in the shader. x=across, y=along, z unused; aX=(along, whorl, azimuth, across)
mb=MB();W=[(9,0),(12,.18),(14,.36),(14,.54),(12,.72),(10,.9)];k=0
for cnt,w in W:
    for i in range(cnt):
        az=((i+.5*(k%2))/cnt+rng.normal()*.006)%1;u=np.linspace(0,1,12);v=np.linspace(-1,1,7);UU,VV=np.meshgrid(u,v,indexing='ij');V=np.stack([VV,UU,0*UU],-1).reshape(-1,3);mb.add(V,[0,0,1],[1,1,1],gridF(12,7),np.stack([UU.ravel(),np.full(84,w),np.full(84,az),VV.ravel()*.5+.5],1))
    k+=1
pack('flower',*mb.out())
# kapok pods: ripe, split open, spilling floss
mb=MB();fl=MB()
def husk(c,up,s,open_,seed):
    r=np.random.default_rng(seed);x=unit(np.cross(up,[.3,.2,1]));zc=np.cross(x,up)
    for k in range(5):
        a0=k/5*2*np.pi;u=np.linspace(0,1,14);v=np.linspace(-1,1,7);UU,VV=np.meshgrid(u,v,indexing='ij');w=np.sin(np.pi*np.clip(UU*.96+.02,0,1))**.62
        a=a0+VV*(np.pi/5)*(1-.10*open_);rad=.30*w;lean=open_*.55*UU**1.7
        L=np.stack([np.cos(a)*rad+np.cos(a0)*lean,-UU*1.25+open_*.30*UU**2.5,np.sin(a)*rad+np.sin(a0)*lean],-1).reshape(-1,3);L2=L*np.array([.90,1,.90])+np.array([0,.02,0])
        for q,sgn,cc in((L,1,('#6d5b33','#4d3d22')),(L2,-1,('#cdb98d','#a98f60'))):
            P=c+s*(q[:,:1]*x+q[:,1:2]*up+q[:,2:3]*zc);F=gridF(14,7);N=normals(P,F);out=c+up*(-.6*s);N=N if ((P-out)*N).sum()*sgn>0 else -N;nn=np.array([fbm(*(z*30),3) for z in P]);mb.add(P,N,mix(np.tile(hexc(cc[0]),(len(P),1)),hexc(cc[1]),np.clip(.5+nn*1.6,0,1)),F,[.4,0,0,1 if sgn>0 else .7])
    V,N,F=sweep([c+up*s*.35,c+up*s*.1,c-up*s*.02],[.03*s,.035*s,.07*s],7);mb.add(V,N,hexc('#6d5b3a'),F)
    if open_>.3:
        # lumpy white core plus loose fibres
        th,ph=np.meshgrid(np.linspace(0,np.pi,26),np.arange(34)/34*2*np.pi,indexing='ij');D=np.stack([np.sin(th)*np.cos(ph),np.cos(th),np.sin(th)*np.sin(ph)],-1).reshape(-1,3);rr=1+.75*np.array([fbm(*(d*2.6+seed),4) for d in D]);Q=D*rr[:,None]*np.array([.27,.55,.27])+[0,-.66,0];P=c+s*(Q[:,:1]*x+Q[:,1:2]*up+Q[:,2:3]*zc);F=tube(26,34);N=normals(P,F);N=N if ((P-P.mean(0))*N).sum()>0 else -N;fl.add(P,N,hexc('#efe8d8')*.9,F,[0,0,0,.75])
        for _ in range(2100):
            j=r.integers(len(P));n=N[j];dn=np.clip(-((P[j]-c)@up)/s,0,1.3)
            if dn<.42 and r.random()<.9:continue
            b=P[j]+r.normal(size=3)*s*.02;d=unit(n*.7+r.normal(size=3)*.85-up*.35);u=np.linspace(0,1,6);ln=s*r.uniform(.08,.14+.20*dn);cu=unit(r.normal(size=3))*ln*.9;c2=unit(r.normal(size=3))*ln*.30;PP=b+d*(u*ln)[:,None]+cu*(u**2)[:,None]+c2*np.sin(u*6.5)[:,None];sd=unit(np.cross(d,r.normal(size=3)));fl.add(*strip(PP,.0042*s*(1.15-u),sd,np.tile(unit(n+d*.4),(6,1)),np.tile(hexc('#fbf6ea'),(6,1))*(.72+.28*u[:,None]),np.stack([u*.5,u*0+r.random(),u*0,.7+.3*u],1)))
        for _ in range(7):
            j=r.integers(len(P));q=P[j]+N[j]*s*.03;V,Nn,F=sweep([q-up*s*.028,q-up*s*.018,q,q+up*s*.018,q+up*s*.028],np.array([.002,.022,.028,.022,.002])*s,8);fl.add(V,Nn,hexc('#1e1510'),F)
PODS=[((-.42,2.62,.50),(.05,1,.0),.235,1.,1),((-.12,2.70,.46),(-.10,1,.05),.215,.72,2),((-.66,2.72,.36),(.12,1,.1),.205,0.,3),((-.30,2.80,.30),(.0,1,-.1),.19,0.,4),((.10,2.80,.36),(-.05,1,.1),.19,.9,5)]
for c,u,s,op,sd in PODS:husk(np.array(c),unit(np.array(u,float)),s,op,sd)
pack('pods',*mb.out());pack('floss',*fl.out());META['pods']=[list(p[0])+[p[2],p[3]] for p in PODS]
# fish, side silhouette with a little body
u=np.linspace(0,1,14);hh=.17*np.sin(np.pi*u**.62)**.9+.012;hh[-1]=.012;a=np.arange(8)/8*2*np.pi;V=np.concatenate([[[.5-u[i],np.sin(q)*hh[i],np.cos(q)*hh[i]*.38] for q in a] for i in range(14)]);F=tube(14,8);N=normals(V,F);N=N if (N*(V*[0,1,1])).sum()>0 else -N;mb=MB();mb.add(V,N,mix(np.tile(hexc('#8d9a86'),(len(V),1)),hexc('#4b5a4a'),sm(-.05,.1,V[:,1])),F,np.stack([np.repeat(u,8),V[:,0]*0,V[:,0]*0,V[:,0]*0+1],1))
mb.add([[-.46,0,0],[-.72,.17,0],[-.64,0,0],[-.72,-.17,0]],[0,0,1],hexc('#a0593a'),[[0,1,2],[0,2,3]],[[.95,0,0,1],[1,0,0,1],[1,0,0,1],[1,0,0,1]]);mb.add([[.12,.16,0],[-.12,.28,0],[-.2,.13,0]],[0,0,1],hexc('#6e6a4a'),[[0,1,2]]);pack('fish',*mb.out())
