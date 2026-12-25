"""Steller's jay, acorn woodpecker and American dipper, feather by feather, and the buck's antlers.
Birds: x forward, y up. X = along the feather, across it, a number of its own, shading."""
from common import *
from scipy.spatial import cKDTree
import sys
rng=np.random.default_rng(5);UP=np.array([0,1.,0])
def lens(u):return np.clip(.50+.95*u,0,1)*np.sqrt(np.clip(1.02-np.clip(u,0,1)**5,0,1))
def feather(mb,p,n,d,L,W,col,lift=.004,rise=.012,rnd=0,ao=1,tip=None,rows=4,cam=.30,curl=0,prof=lens):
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
    if k==0: # jay, upright on a branch
        d=rc(x,y,z,-.115,.185,0.,.045,.355,0.,.080,.100);d=smin(d,el(x-.045,y-.300,z,.095,.120,.095),.05);d=smin(d,rc(x,y,z,.060,.390,0.,.120,.500,0.,.086,.074),.06);d=smin(d,el(x-.135,y-.515,z,.082,.070,.066),.03)
        d=smin(d,rc(x,y,az,-.01,.21,.045,.005,.075,.045,.042,.014),.03);d=smin(d,rc(x,y,z,.175,.505,0.,.215,.500,0.,.046,.030),.02)
        q=math.sqrt((x-.166)**2+(y-.532)**2+(az-.0585)**2)-.0135;d=max(d,-q)
    elif k==1: # woodpecker, hugging the trunk, which is a wall ahead of it
        d=rc(x,y,z,-.070,.115,0.,-.060,.350,0.,.070,.090);d=smin(d,el(x+.045,y-.270,z,.088,.135,.088),.05);d=smin(d,rc(x,y,z,-.060,.390,0.,-.038,.505,0.,.078,.070),.06);d=smin(d,el(x+.022,y-.528,z,.084,.070,.068),.03)
        d=smin(d,rc(x,y,az,-.03,.19,.050,.045,.165,.055,.040,.016),.03);d=smin(d,rc(x,y,z,.030,.518,0.,.070,.514,0.,.044,.028),.02)
        q=math.sqrt((x-.018)**2+(y-.545)**2+(az-.0600)**2)-.0135;d=max(d,-q)
    else: # dipper, round and low
        d=rc(x,y,z,-.085,.215,0.,.060,.235,0.,.088,.108);d=smin(d,el(x-.030,y-.205,z,.135,.098,.105),.05);d=smin(d,rc(x,y,z,.085,.265,0.,.130,.335,0.,.088,.070),.06);d=smin(d,el(x-.142,y-.345,z,.076,.062,.062),.03)
        d=smin(d,rc(x,y,az,-.01,.15,.042,.0,.070,.040,.040,.012),.03);d=smin(d,rc(x,y,z,.180,.338,0.,.215,.334,0.,.036,.019),.02)
        q=math.sqrt((x-.166)**2+(y-.360)**2+(az-.0530)**2)-.0130;d=max(d,-q)
    return d
@njit(parallel=True,fastmath=True)
def bgrid(k,xs,ys,zs):
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for m in range(len(zs)):o[i,j,m]=bird(k,xs[i],ys[j],zs[m])
    return o
def zs(k,x,y,s):
    """where the flank is, coming in from the side"""
    z=.3
    for _ in range(200):
        d=bird(k,x,y,z)
        if d<.0008:break
        z-=max(.0006,d*.6)
        if z<0:return 0.
    return z*s
def gradb(k,p,e=.004):
    E=np.eye(3)*e;return unit(np.array([bird(k,*(p+E[i]))-bird(k,*(p-E[i])) for i in range(3)]))
EYE=[(.166,.532,.0585),(.018,.545,.0600),(.166,.360,.0530)];BILL=[(.212,.506),(.066,.518),(.212,.338)]
AX=[unit(np.array([-.72,-.69,0])),unit(np.array([.02,-1.,0])),unit(np.array([-.97,-.10,0]))];DO=[np.cross(AX[i],[0,0,1.])*np.sign(np.cross(AX[i],[0,0,1.])@np.array([-1,.6,0.])) for i in range(3)]
def body(k,box,rt=.30):
    V,F=mc(bgrid,(k,),box,.0050);o=add('b',V,F);decimate(o,rt);ao=bakeAO(o,.2,32);r=read(o);drop(o);return *r,ao
def flowf(k):
    e=np.array([BILL[k][0]+.02,BILL[k][1],0]);hy=EYE[k][1]-.075
    def f(P,N):
        h=unit((P-e)*np.array([1,1,1.3]));b=np.tile(AX[k],(len(P),1));w=sm(hy-.03,hy+.03,P[:,1]+.5*np.maximum(0,P[:,0]-EYE[k][0]+.08))[:,None];return unit(h*w+b*(1-w))
    return f
def wing(mb,k,S,sc,rows,lens_=None):
    """rows: (along, from, to, count, length, width, colour(t, u), lift)"""
    ax,do=AX[k],DO[k];S=np.array([*S,0.])
    for s in(-1,1):
        for (a,b0,b1,n,L,W,cf,li,dv) in rows:
            for i in range(n):
                t=(i+.5)/n;q=S+ax*a*sc+do*(b0+(b1-b0)*t)*sc;z=zs(k,q[0],q[1],s)
                if abs(z)<.02:continue
                p=np.array([q[0],q[1],z]);nr=unit(gradb(k,p)*.75+np.array([0,0,s*.5]));d=unit(ax+do*dv*(t-.5)-np.array([0,0,s*.13]));nrw=12 if L>.07 else 6;u=np.linspace(0,1,nrw);feather(mb,p,nr,d,L*sc,W*sc,np.array([cf(t,x) for x in u]),lift=li+.0007*(n-i),rise=.002,rnd=rng.random(),rows=nrw,cam=.14)
def tail(mb,k,B,td,L,W,n,cf,fan=.22,rows=14):
    td=unit(np.array([*td,0.]));up=np.cross(td,[0,0,1.]);up=up if up@DO[k]>0 else -up
    for i in range(n):
        t=(i-(n-1)/2)/((n-1)/2);l=L*(1-.10*abs(t));p=np.array([*B,t*.022]);u=np.linspace(0,1,rows)
        for sd in(1,-1):feather(mb,p+up*(.005*(1-abs(t))+(.0015 if sd>0 else -.0015)),up*sd,td+np.array([0,0,t*fan]),l,W,np.array([cf(t,x,sd) for x in u]),lift=0,rise=0,rnd=rng.random(),rows=rows,cam=.10,prof=lambda u:np.clip(.55+.6*u,0,1)*np.sqrt(np.clip(1.03-u**7,0,1)))
def cone(P,R,sides,flat):
    """a bill: rings along P, taller than wide"""
    P=np.asarray(P,float);T=unit(np.gradient(P,axis=0));a=np.arange(sides)/sides*2*np.pi;V=[]
    for p,t,r in zip(P,T,R):u=unit(np.cross([0,0,1.],t));V.append(p+np.cos(a)[:,None]*u*r+np.sin(a)[:,None]*np.array([0,0,1.])*r*flat)
    V=np.concatenate(V);F=tube(len(P),sides);N=normals(V,F);c=np.repeat(P,sides,0)
    if (N*(V-c)).sum()<0:F=F[:,::-1];N=-N
    return V,N,F
def bill(name,k,L,h,w,cu,cl,hook=.006,lo=.90):
    b=np.array([*BILL[k],0.]);t=np.linspace(0,1,16);P=b+np.stack([-.022+(L+.022)*t,.0015-hook*t**3,0*t],1);R=h*np.clip(1-t**1.6,0,1)**.72+.0007;V,N,F=cone(P,R,12,w/h);V[:,1]=np.where(V[:,1]<np.repeat(P[:,1],12)-R.repeat(12)*.25,np.repeat(P[:,1],12)-R.repeat(12)*.25,V[:,1]);N=normals(V,F);N=N if (N*(V-np.repeat(P,12,0))).sum()>0 else -N
    pack(name+'_up',V,N,mix(np.tile(hexc(cu),(len(V),1)),hexc(cu)*1.7,np.repeat(sm(.3,.0,t),12)*.3),F,(0,0,0,1));P=b+np.stack([-.022+(L*lo+.022)*t,-.0045-h*.30+.0035*t,0*t],1);R=h*.62*np.clip(1-t**1.8,0,1)**.75+.0006;V,N,F=cone(P,R,12,w/h*1.25);pack(name+'_lo',V,N,hexc(cl),F,(0,0,0,1))
def toes(mb,A,base,up,fw,col,r=.0058,L=.034,back=1,wrap=0.):
    """a foot: three toes ahead, one behind, on a surface facing up"""
    sd=np.cross(fw,up)
    for i,a in enumerate((-.42,0,.42)+((math.pi,) if back==1 else (math.pi-.4,math.pi+.4))):
        d=fw*math.cos(a)+sd*math.sin(a);l=L*(1 if abs(a)<.1 or back>1 else .85);P=[base+up*.006,base+d*l*.45+up*.0065,base+d*l*.85+up*(.004-wrap*.4),base+d*l*1.0+up*(.002-wrap),base+d*(l*1.0+.008)-up*(.004+wrap*1.4)];v,n,f=sweep(P,[r,r*.9,r*.8,r*.62,r*.12],7);mb.add(v,n,np.repeat(np.array([col,col*1.15,col*.95,col*.6,col*.35]),7,0),f,(0,0,0,1))
def out(name,k,V,N,F,ao,col,feath,cnt,lenf,mask):
    ed=np.sqrt((V[:,0]-EYE[k][0])**2+(V[:,1]-EYE[k][1])**2+(abs(V[:,2])-EYE[k][2])**2);c=col(V,N)*.72;return ed,c
# ---------- Steller's jay ----------
def jay():
    k=0;V,N,F,ao=body(k,((-.24,.27),(.04,.62),(-.14,.14)));blk=hexc('#17171c');blu=hexc('#1b4f9e');lit=hexc('#2f7fd0')
    def col(P,N):
        x,y,z=P.T;c=np.tile(blu,(len(P),1));c=mix(c,hexc('#2b6cc0'),sm(-.2,.6,-N[:,0]*.7-N[:,1]*.7)*.35);h=sm(.335,.415,y+.42*x+.02*np.sin(z*60));c=mix(c,blk,h);c=mix(c,hexc('#2c2c33'),h*sm(.2,.9,N[:,1])*.5);st=(y>.525)&(x>.15)&(np.abs(np.abs(z)-.020)<.0055);c=mix(c,hexc('#7fb4e8'),st*.9);return c
    ed=np.sqrt((V[:,0]-EYE[k][0])**2+(V[:,1]-EYE[k][1])**2+(abs(V[:,2])-EYE[k][2])**2);c=mix(col(V,N)*.75,hexc('#08080a'),sm(.0185,.0150,ed));pack('jay_body',V,N,c,F,np.stack([ao*0,ao*0,ao*0,ao],1));mb=MB()
    lenf=lambda P:np.interp(P[:,1],[.05,.15,.32,.42,.50,.60],[.034,.048,.046,.036,.024,.020]);print('jay',groom(mb,V,N,F,3000,lenf,col,flowf(k),lambda P,N:(np.sqrt((P[:,0]-EYE[k][0])**2+(P[:,1]-EYE[k][1])**2+(abs(P[:,2])-EYE[k][2])**2)>.0205)&(P[:,0]<.212)&(P[:,1]>.055)))
    bar=lambda base,n,d=.55:(lambda t,u:base*(1-.80*(math.sin(u*n*6.283)>.35)*(u>.12))*(1-.10*t));dull=lambda t,u:blu*(.85+.25*u);prim=lambda t,u:mix(hexc('#16181f'),lit*.8,np.array(.75 if t<.55 else .35))
    wing(mb,k,(.012,.385),1.,[(-.005,.030,-.070,6,.052,.024,dull,.004,.2),(.030,.040,-.075,7,.058,.025,dull,.005,.2),(.070,.050,-.072,8,.080,.026,bar(lit,3),.0065,.25),(.105,.058,-.030,8,.150,.026,bar(lit,7),.005,.30),(.150,-.005,-.055,7,.185,.017,prim,.0035,.25)])
    tail(mb,k,(-.170,.150),(-.70,-.71),.265,.030,9,lambda t,u,sd:(hexc('#1d5cb4') if sd>0 else hexc('#1a2430'))*(1-.55*(math.sin(u*62)>.55)*(sd>0)));lg=hexc('#1c1a1b')
    for s in(-1,1):
        z=s*.045;b=np.array([.018,.004,z]);v,n,f=sweep([[-.002,.085,z],[-.012,.045,z],b+[0,.004,0]],[.0095,.0068,.0075],8);mb.add(v,n,lg,f,(0,0,0,1));toes(mb,None,b,UP,np.array([1.,0,0]),lg,wrap=.014)
    pack('jay_feath',*mb.out());mb=MB() # the crest, raised and lowered in the page. X.z: how far back it sits
    for i in range(64):
        q=rng.random();a=rng.uniform(-1,1);x=.185-.115*q;w=.036*(1-.35*abs(q-.45));p=np.array([x,.560+.028*math.sin(math.pi*(.15+.75*q)),a*w]);p[1]-=.022*a*a;n=unit(np.array([.25-.9*q*.4,1.,a*.7]));L=(.055+.105*math.sin(math.pi*min(1,.18+q*.62))**1.2)*(1-.25*abs(a));feather(mb,p,n,np.array([-.80,.62,a*.10]),L,L*.115+.004,mix(blk,hexc('#33343c'),np.array(.5*rng.random())),lift=0,rise=.004,rnd=q,rows=8,cam=.35,curl=.10)
    pack('jay_crest',*mb.out());bill('jay',k,.072,.0165,.0120,'#121114','#161417',.008)
# ---------- acorn woodpecker ----------
def wood():
    k=1;V,N,F,ao=body(k,((-.18,.12),(.0,.63),(-.14,.14)));blk=hexc('#14161b');wh=hexc('#f3efe4');red=hexc('#c01a16');cr=hexc('#f0e2a6')
    def col(P,N):
        x,y,z=P.T;az=np.abs(z);c=np.tile(blk,(len(P),1));c=mix(c,hexc('#22303a'),sm(.0,.9,-N[:,0])*.4);belly=sm(-.052,-.020,x+.0*y)*sm(.40,.345,y);str_=sm(.30,.40,y)*.5+.5*(np.sin(z*230+np.sin(y*90)*1.5)>.25)*sm(.20,.30,y);c=mix(c,wh,belly*(1-np.clip(str_,0,1)*sm(.18,.33,y)));rump=sm(-.075,-.10,x)*sm(.17,.13,y);c=mix(c,wh,rump)
        hd=y>.455;ex,ey=EYE[k][0],EYE[k][1];fore=hd*sm(.030,.040,x)*sm(.533,.541,y);chk=hd*sm(.045,.030,np.abs(x-(.028)-(.52-y)*.0))*sm(.505,.485,y)*sm(-.030,-.010,x);c=mix(c,cr,np.clip(chk+ (y>.43)*(y<=.47)*sm(-.020,.005,x)*sm(.43,.445,y),0,1)*.95);c=mix(c,wh,fore);c=mix(c,cr,hd*sm(.030,.040,x)*sm(.030,.040,az)*(y<.541)*(y>.492)*.9)
        chin=(x>.046)&(y<.533)&(y>.488)&(az<.037);c[chin]=blk;cap=hd*sm(.566,.574,y-.10*(x-.0))*sm(.036,.026,x)*sm(-.105,-.092,x)*sm(.056,.048,az);c=mix(c,red,cap);return c
    ed=np.sqrt((V[:,0]-EYE[k][0])**2+(V[:,1]-EYE[k][1])**2+(abs(V[:,2])-EYE[k][2])**2);c=mix(col(V,N)*.85,hexc('#0a0a0c'),sm(.0185,.0150,ed));pack('wood_body',V,N,c,F,np.stack([ao*0,ao*0,ao*0,ao],1));mb=MB()
    lenf=lambda P:np.interp(P[:,1],[.05,.15,.32,.42,.50,.60],[.036,.046,.044,.034,.022,.022]);print('woodpecker',groom(mb,V,N,F,3000,lenf,col,flowf(k),lambda P,N:(np.sqrt((P[:,0]-EYE[k][0])**2+(P[:,1]-EYE[k][1])**2+(abs(P[:,2])-EYE[k][2])**2)>.0205)&(P[:,0]<.066)&(P[:,1]>.03)))
    g=lambda t,u:mix(blk,hexc('#26323c'),np.array(.6*u));pr=lambda t,u:wh if .05<u<.22 and t<.9 else hexc('#101116')
    wing(mb,k,(-.080,.395),1.,[(-.005,.035,-.060,6,.052,.024,g,.004,.2),(.035,.040,-.065,7,.060,.025,g,.005,.2),(.075,.045,-.062,8,.085,.026,g,.0065,.2),(.110,.050,-.025,7,.150,.027,g,.005,.22),(.150,-.010,-.055,7,.185,.017,pr,.0035,.2)])
    tail(mb,k,(-.075,.085),(.52,-.86),.215,.026,8,lambda t,u,sd:hexc('#101115'),fan=.20);lg=hexc('#6f6d62')
    for s in(-1,1):
        z=s*.056;b=np.array([.118,.185+.022*s,z]);v,n,f=sweep([[.030,.165,z],[.070,.160,z],[.108,.178+.022*s,z]],[.012,.0085,.0075],8);mb.add(v,n,lg,f,(0,0,0,1));toes(mb,None,b,np.array([-1.,0,0]),np.array([0,1.,0]),lg,r=.0056,L=.036,back=2,wrap=.0)
    pack('wood_feath',*mb.out());bill('wood',k,.088,.0125,.0100,'#24262a','#2c2e32',.0,1.)
# ---------- American dipper ----------
def dipper():
    k=2;V,N,F,ao=body(k,((-.21,.26),(.04,.44),(-.14,.14)));gr=hexc('#5c6167');br=hexc('#6a5c52')
    def col(P,N):
        x,y,z=P.T;c=np.tile(gr,(len(P),1));c=mix(c,hexc('#474b51'),sm(.0,.8,N[:,1])*.7);c=mix(c,br,sm(.255,.325,y+.25*x));c=mix(c,hexc('#777c80'),sm(-.1,-.8,N[:,1])*.45);return c
    ed=np.sqrt((V[:,0]-EYE[k][0])**2+(V[:,1]-EYE[k][1])**2+(abs(V[:,2])-EYE[k][2])**2);c=mix(col(V,N)*.8,hexc('#151413'),sm(.0180,.0145,ed));pack('dip_body',V,N,c,F,np.stack([ao*0,ao*0,ao*0,ao],1));mb=MB()
    lenf=lambda P:np.interp(P[:,1],[.05,.12,.22,.30,.36,.42],[.028,.040,.042,.032,.022,.019]);print('dipper',groom(mb,V,N,F,2800,lenf,col,flowf(k),lambda P,N:(np.sqrt((P[:,0]-EYE[k][0])**2+(P[:,1]-EYE[k][1])**2+(abs(P[:,2])-EYE[k][2])**2)>.0195)&(P[:,0]<.212)&(P[:,1]>.055)))
    w=lambda t,u:mix(hexc('#42464b'),hexc('#5a5f64'),np.array(.5+.5*u-.4*t));edge=lambda t,u:mix(w(t,u),hexc('#8b9094'),np.array(.55*(u>.86)))
    wing(mb,k,(.060,.255),.86,[(-.005,.040,-.055,6,.048,.024,w,.004,.2),(.030,.048,-.060,7,.054,.024,edge,.005,.2),(.065,.052,-.055,8,.070,.025,edge,.0065,.2),(.095,.055,-.020,7,.105,.026,edge,.005,.2),(.120,-.005,-.045,6,.115,.017,w,.0035,.2)])
    # small white feathers above the eye
    for s in(-1,1):
        for i in range(9):a=.5+2.1*i/8;p=np.array([EYE[k][0]+math.cos(a)*.0175,EYE[k][1]+math.sin(a)*.0165,0]);p[2]=zs(k,p[0],p[1],s);feather(mb,p,gradb(k,p),np.array([-.9,.25,0]),.0085,.0036,hexc('#f2efe8'),lift=.0022,rise=.001,rows=4)
    tail(mb,k,(-.150,.230),(-.95,.16),.105,.024,7,lambda t,u,sd:hexc('#43474c'),fan=.20,rows=8);pack('dip_feath',*mb.out());bill('dip',k,.056,.0085,.0072,'#1d1b1a','#242120',.003);lg=hexc('#c9a98e')
    for s,nm in((-1,'dip_legR'),(1,'dip_legL')):
        mb=MB();z=s*.040;b=np.array([.012,.004,z]);v,n,f=sweep([[-.004,.100,z],[-.018,.050,z],[.004,.010,z],b],[.0085,.0062,.0062,.0070],8);mb.add(v,n,lg,f,(0,0,0,1));toes(mb,None,b,UP,np.array([1.,0,0]),lg,r=.0056,L=.036,wrap=.0);pack(nm,*mb.out())
# ---------- antlers in velvet: X = when each part grows, its thickness, 0, shading ----------
def antlers():
    ped=np.array(json.load(open('beasts/deer.json'))['meta']['ped'],float);velv=hexc('#8a6a4e');tip=hexc('#b89a7c')
    for side,p0 in zip((1,-1),ped):
        mb=MB();S=lambda *q:p0+np.array(q)*[1,1,side]
        main=[S(0,-.012,0),S(-.012,.030,.012),S(-.030,.075,.040),S(-.022,.125,.078)];A=[S(-.022,.125,.078),S(.010,.165,.098),S(.030,.215,.092)];A2=[S(.004,.158,.095),S(.050,.185,.118),S(.082,.232,.122)];B=[S(-.026,.112,.068),S(-.075,.150,.104),S(-.098,.205,.118)];B2=[S(-.066,.142,.098),S(-.122,.158,.134),S(-.156,.200,.148)];G=[S(-.006,.018,.006),S(.016,.034,.006),S(.026,.056,.003)]
        def sp(P,n):P=np.asarray(P,float);t=np.linspace(0,len(P)-1,n);i=np.clip(t.astype(int),0,len(P)-2);f=(t-i)[:,None];g=np.gradient(P,axis=0);a,b,ga,gb=P[i],P[i+1],g[i],g[i+1];return a*(2*f**3-3*f**2+1)+b*(3*f**2-2*f**3)+ga*(f**3-2*f**2+f)+gb*(f**3-f**2)
        for P,r0,r1,g0,g1 in((main,.0125,.0105,.0,.45),(A,.0105,.0050,.45,1.),(B,.0100,.0050,.42,.96),(A2,.0080,.0045,.62,.98),(B2,.0080,.0042,.62,.94),(G,.0060,.0034,.20,.34)):
            n=20;Q=sp(P,n);t=np.linspace(0,1,n);R=r0+(r1-r0)*t;R=R*np.where(t>.9,np.sqrt(np.clip(1-((t-.9)/.101)**2,0,1)),1)+.0004;R=R*(1+.05*np.sin(t*19+g0*30));v,nn,f=sweep(Q,R,12);g=np.repeat(g0+(g1-g0)*t,12);c=mix(np.tile(velv,(len(v),1)),tip,sm(g1-.22,g1,g)*.7)*(1+.10*np.array([fbm(*(q*90),2) for q in v]))[:,None];N=nn;tri=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f=f if (tri*N[f[:,0]]).sum()>0 else f[:,::-1];mb.add(v,N,c,f,np.stack([g,np.repeat(R,12)/.02,0*g,0*g+1],1))
        pack('antL' if side>0 else 'antR',*mb.out())
if __name__=='__main__':
    jay();wood();dipper();antlers();META['birds']=dict(eye=EYE,bill=BILL);part('birds')
