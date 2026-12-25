"""Everything that grows, and the granary snag. Hero plants are built once in place; the rest are small meshes planted many times.
X = sway, phase, leafiness (light shines through), shading, unless a line says otherwise."""
from plants import *
import land, json, os
from land import gh, path, RIV, CRK, top, ray, grad, cliffs, rocks
from common import OUT, INST, META, pack, inst, frame, part
rng=np.random.default_rng(41);UP=np.array([0,1.,0])
PINE=np.array([-1.30,-.02]);OAK=np.array([1.38,-.42]);SNAG=np.array([1.58,.46]);DOG=np.array([1.06,1.10]);SNOW=np.array([-1.00,1.00])
def spline(P,n):
    P=np.asarray(P,float);t=np.linspace(0,len(P)-1,n);i=np.clip(t.astype(int),0,len(P)-2);f=(t-i)[:,None];g=np.gradient(P,axis=0);a,b,ga,gb=P[i],P[i+1],g[i],g[i+1];return a*(2*f**3-3*f**2+1)+b*(3*f**2-2*f**3)+ga*(f**3-2*f**2+f)+gb*(f**3-f**2)
def lathe(prof,sides,col,X=(0,0,0,1)):
    """prof: rows of radius, y"""
    P=np.array(prof,float);a=np.arange(sides)/sides*2*np.pi;V=np.concatenate([np.stack([r*np.cos(a),0*a+y,r*np.sin(a)],1) for r,y in P]);F=tube_(len(P),sides);N=normals(V,F)
    if (N*V*[1,0,1]).sum()<0:F=F[:,::-1];N=-N
    C=np.concatenate([np.tile(H(c) if isinstance(c,str) else c,(sides,1)) for c in (col if isinstance(col,list) else [col]*len(P))]);return V,N,C,F,np.tile(np.array(X,float),(len(V),1))
tube_=K.tube
# ---------- small conifers for the far slopes ----------
def fir(seed,tiers,h0,spread,droop,rise,col,tip,barkc,tr,power=.85,per=5,tw=.46):
    s=Plant(seed);r=s.r;b=H(barkc);T=np.linspace(0,.99,9);s.tube([[0,t,0] for t in T],[tr*((1-t)**.8*.93+.07)*(1+.3*math.exp(-t*20)) for t in T],b,6,(0,.3),(.62,.85));c0=H(col);c1=H(tip)
    for i in range(tiers):
        u=i/(tiers-1);t=h0+(.97-h0)*u;L=spread*((1-u)**power+.09)*min(1,.6+u*4);o=r.uniform(0,6)
        for k in range(per):
            th=o+k/per*6.283+r.uniform(-.2,.2);d=unit(np.array([math.cos(th),rise+.5*u+r.uniform(-.08,.08),math.sin(th)]));L1=L*r.uniform(.8,1.15);p=np.array([0,t+r.uniform(-.02,.02),0]);e=unit(d+np.array([0,-droop,0]));m=p+d*L1*.45;q=m+e*L1*.55;sd=unit(np.cross(d,UP));nn=unit(np.cross(sd,e));nn=nn if nn[1]>0 else -nn;ph=r.random();g=r.uniform(.8,1.15)
            for v in(.22,.45,.68,.88):
                c=p+(m-p)*v/.45 if v<.45 else m+(q-m)*(v-.45)/.55;l=L1*tw*1.15*(1.15-v*.70)
                for z in(1,-1):s.leaf(c,unit(sd*z+e*.75-UP*.12),nn,l*r.uniform(.85,1.15),l*.42,c0*g,c1*g,.35+v*.5,ph,.40+.60*v,(.45,1,0),.25,.12)
            s.leaf(m,e,nn,L1*.68,L1*.13,c0*g,c1*g,.9,ph,1.,(.5,1,0),.1,.1)
    return s.out()
for k,a in dict(firA=(61,15,.09,.225,.22,.10,'#2f4a30','#587640','#5d4a3a',.017),firB=(62,13,.17,.215,.12,.34,'#3a5533','#6d8746','#7a573c',.019),firC=(63,16,.06,.250,.30,.02,'#33502f','#6a8544','#7b4a33',.020)).items():pack(k,*fir(*a))
def clear(x,z,r):return all(math.hypot(x-p[0],z-p[1])>r+q for p,q in((PINE,.16),(OAK,.12),(SNAG,.12)))
n=0
for _ in range(6000): # on ledges, on talus, along the foot of the walls
    x=rng.uniform(-1.8,1.8);z=rng.uniform(-1.75,-.42)
    if math.hypot(x,z)>1.84:continue
    p=top(x,z);y=p[1];w=path(CRK,x,z)[0]
    if w<.07 or abs(x+.72)<.17 and z>-1.30:continue
    g=grad(p,.03);dome_=x>.15 and y>1.05
    if g[1]<.62 or dome_ or (y>.55 and rng.random()<.35):continue
    if y<.5 and (.18<x<1.1) and z>-.60:continue # keep the deer in the clear
    s=rng.uniform(.34,.72)*(.72 if abs(x+.72)<.40 else 1) if y<.55 else rng.uniform(.14,.27)
    if x>1.0 and z>-.75 and y<.5:continue
    if any(math.hypot(x-q[0],z-q[2])<.155*(s+q[3]) and abs(y-q[1])<.3 for k in('firA','firB','firC') for q in INST.get(k,[])):continue
    inst(['firA','firB','firC'][rng.integers(3)],p-[0,.012,0],frame([math.cos(a:=rng.uniform(0,6.28)),0,math.sin(a)],UP),s,(rng.uniform(.75,1.1),)*3,rng.random());n+=1
    if n>86:break
print('small conifers',n)
# ---------- the ponderosa: plated trunk, high crown of long needles ----------
Yb=float(gh(*PINE));HT=2.92;lean=lambda y:np.array([PINE[0]-.05*(y/HT)**2,y+Yb-.02,PINE[1]+.03*(y/HT)**2]);rad=lambda y:.122*(1-y/HT)**.62*.86+.012+.050*np.exp(-y*9)
from land import vor
def bark(nu,ys,mode):
    a=np.arange(nu)/nu*2*np.pi;V=[];C=[];X=[]
    for y in ys:
        c=lean(y);r0=float(rad(y))
        for t in a:
            ct,st=math.cos(t),math.sin(t);q=(ct*r0*1.0,y,st*r0*1.0)
            if mode=='pine':
                k=min(1,.35+.65*y);e,h=vor(q[0]*15+.6*gn(q[0]*20,y*9,q[2]*20),y*6.2+.5*gn(q[0]*14,y*8,q[2]*14+5),q[2]*15);e2,h2=vor(q[0]*42,y*26,q[2]*42);pl=min(1,max(0,e/.20));pl=pl*pl*(3-2*pl)
                d=(.0135*pl*(.75+.5*h)+.0022*(h2-.5)*pl)*(r0/.11);up=ss(1.5,2.4,y);or_=mix(H('#b9713f'),H('#d79a5c'),np.array(h2))*(.80+.40*h);or_=mix(or_,H('#8a5a42'),np.array(max(0,.5-h)*1.2*(1-up)));cc=mix(H('#2b1a13'),or_,np.array(pl))*(1+.10*gn(q[0]*60,y*40,q[2]*60));X.append([pl,h,0,.35+.65*pl])
            else:
                g=abs(gn(q[0]*26,y*3.1,q[2]*26));g2=gn(q[0]*60,y*9,q[2]*60);cr=math.exp(-(gn(q[0]*15+4,y*1.2,q[2]*15)/.06)**2);d=.010*g+.003*g2-.016*cr;cc=mix(H('#8d8378'),H('#c0b5a4'),np.array(min(1,g*2.2+.2)))*(1-.5*cr);cc=mix(cc,H('#8e6a4c'),np.array(max(0,min(1,gn(q[0]*7,y*2.5,q[2]*7+8)*2.2))));X.append([0,0,0,1-.5*cr])
            V.append(c+[ct*(r0+d),0,st*(r0+d)]);C.append(cc)
    V=np.array(V);F=K.tube(len(ys),nu);N=normals(V,F)
    if (N[:,0]*np.tile(np.cos(a),len(ys))+N[:,2]*np.tile(np.sin(a),len(ys))).sum()<0:F=F[:,::-1];N=-N
    return V,N,np.clip(np.array(C),0,1),F,np.array(X)
ss=lambda a,b,x:float(np.clip((x-a)/(b-a),0,1))**2*(3-2*float(np.clip((x-a)/(b-a),0,1)))
gn=K.gn;mix=lambda a,b,t:np.asarray(a)*(1-np.asarray(t)[...,None])+np.asarray(b)*np.asarray(t)[...,None]
def thin(V,N,C,F,X,t):
    """fewer triangles, keeping the paint"""
    from scipy.spatial import cKDTree
    o=K.add('t',V,F);K.decimate(o,min(1,t/len(F)));v,n,f=K.read(o);K.drop(o);i=cKDTree(V).query(v)[1];n=normals(v,f);n=np.where(((n*N[i]).sum(1)<0)[:,None],-n,n);return v,n,C[i],f,X[i]
low=thin(*bark(170,np.linspace(-.05,1.15,230),'pine'),30000);hi=thin(*bark(46,np.linspace(1.14,HT,70),'pine'),4200);m=MB();m.add(*[low[i] for i in(0,1,2,3,4)]);m.add(*hi);pack('ptrunk',*m.out())
pl=Plant(70);b=H('#7b5a45');TUF=[]
def tuft_at(p,d,s,ph):inst('tuft',p,frame(d,UP+rng.normal(size=3)*.4),s,(rng.uniform(.82,1.12),)*3,ph)
for i in range(46):
    u=(i+.5)/46;y=1.30+1.60*u**1.05;L=(.50*(1-u)**.62+.10)*rng.uniform(.75,1.12)*(.72+.28*min(1,u*5));th=i*2.399+rng.uniform(-.3,.3);d=unit(np.array([math.cos(th),-.12+.75*u+rng.uniform(-.1,.1),math.sin(th)]));Q=[lean(y)]
    for a in range(6):d=unit(d+np.array([0,.09,0])+rng.normal(size=3)*.07);Q.append(Q[-1]+d*L/6)
    Q=np.array(Q);ph=rng.random();pl.tube(Q,np.linspace(.0125,.0035,7)*(L/.4)**.5,b,5,(.05,.45),(.55,.85),ph=ph);k=int(5+15*L)
    for a in range(k):
        t=.34+.66*(a+.7)/k;x=t*6;j=min(int(x),5);c=Q[j]+(Q[j+1]-Q[j])*(x-j);v=unit(d*.55+np.cross(d,unit(rng.normal(size=3)))*.95+[0,.28,0]);l=L*rng.uniform(.10,.24);e=c+v*l;pl.tube([c,(c+e)/2+[0,-.004,0],e],[.0035,.003,.002],b*.9,3,(.4,.6),(.7,.9),ph=ph);tuft_at(e,v,rng.uniform(.80,1.15),ph)
    tuft_at(Q[-1],d,1.15,ph)
for y,th,L in((.86,2.1,.13),(1.02,-.4,.16),(1.20,3.6,.20),(1.27,.9,.18)): # dead stubs below the crown
    d=unit(np.array([math.cos(th),.12,math.sin(th)]));p=lean(y)+d*float(rad(y))*.8;pl.tube([p,p+d*L*.5+[0,.008,0],p+d*L+[0,.0,0]],[.011,.008,.004],H('#8b7a6b'),6,(0,0),(.7,1))
JB=[[-1.36,1.02,.06],[-1.50,1.075,.17],[-1.64,1.105,.29],[-1.74,1.150,.37]];pl.tube(spline(JB,14),np.linspace(.019,.007,14),H('#86776a'),8,(0,0),(.7,1),ribs=1,ribd=.05);pl.tube(spline([[-1.60,1.10,.26],[-1.60,1.17,.34],[-1.57,1.21,.42]],7),np.linspace(.008,.002,7),H('#86776a'),5,(0,0),(.9,1));META['jayb']=JB
pack('plimb',*pl.out())
# a tuft of long needles, in threes
s=Plant(71);r=s.r
for i in range(34):
    a=i*2.399;e=.25+1.05*(i/34)**.7;d=np.array([math.cos(a)*math.sin(e),math.sin(a)*math.sin(e),math.cos(e)]);L=.112*r.uniform(.8,1.1)
    for q in range(2):dd=unit(d+r.normal(size=3)*.09);s.leaf(np.zeros(3),dd,unit(np.cross(dd,r.normal(size=3))),L,.0034,H('#4d6a34'),H('#93a457'),.6,r.random(),.8,(1,.8,0),.10,0,.6,up=.3)
pack('tuft',*s.out())
# loose plates of bark with jigsaw edges, sitting on the trunk where the camera looks
def flake(seed):
    r=np.random.default_rng(seed);n=26;a=np.arange(n)/n*2*np.pi;R=1+.10*np.sin(a*3+r.uniform(0,6))+.09*np.sin(a*5+r.uniform(0,6))+.06*np.sin(a*8+r.uniform(0,6));P=np.stack([np.cos(a)*R*.62,np.sin(a)*R],1);V=[[0,0,.20]];C=[H('#c98a54')]
    for f,z,c in((.62,.17,'#c98a54'),(.93,.12,'#a9663a'),(1.,.03,'#7e4a2c'),(.94,-.05,'#5b3320')):
        for q in P:V.append([q[0]*f,q[1]*f,z+.03*r.normal()*(f<.9)]);C.append(H(c)*r.uniform(.88,1.12))
    V.append([0,0,-.05]);C.append(H('#8d5a38'));F=[[0,1+i,1+(i+1)%n] for i in range(n)]
    for k in range(3):
        for i in range(n):x=1+k*n+i;y=1+k*n+(i+1)%n;F+=[[x,x+n,y],[y,x+n,y+n]]
    e=1+3*n;F+=[[e+i,len(V)-1,e+(i+1)%n] for i in range(n)];V=np.array(V)*.0245;F=np.array(F);return V,normals(V,F),np.array(C),np.array(F),np.tile([0,0,0,1.],(len(V),1))
for q in range(3):pack(f'flake{q}',*flake(80+q))
got=[]
for _ in range(4000):
    y=rng.uniform(.14,.92);t=rng.uniform(.30,2.55);p=np.array([math.cos(t)*float(rad(y)),y,math.sin(t)*float(rad(y))])
    if len(got)>=30 or any(np.linalg.norm(p-g)<.052 for g in got):continue
    got.append(p);n_=np.array([math.cos(t),0,math.sin(t)]);c=lean(y)+n_*(float(rad(y))+.0118);R=np.stack([np.cross(UP,n_),UP,n_],1);inst(f'flake{len(got)%3}',c,R,rng.uniform(.82,1.2),(rng.uniform(.8,1.1),)*3,rng.random())
# ---------- the granary: a dead trunk drilled full ----------
HS=1.42;Ys=float(gh(*SNAG));srad=lambda y:.098*(1-.22*y/HS)+.035*np.exp(-y*10);sl=lambda y:np.array([SNAG[0]+.035*(y/HS),Ys+y-.03,SNAG[1]-.02*(y/HS)]);nu=190;ys=np.linspace(-.04,HS,300);a=np.arange(nu)/nu*2*np.pi;holes=[]
for _ in range(9000):
    y=rng.uniform(.16,1.24);t=rng.uniform(0,2*np.pi);p=np.array([math.cos(t)*srad(y),y,math.sin(t)*srad(y)])
    if len(holes)>=300:break
    if all(np.linalg.norm(p-h[0])>.0285 for h in holes) and gn(p[0]*9,y*3,p[2]*9)>-.32:holes.append((p,t,y))
hp=np.array([h[0] for h in holes]);V=[];C=[];X=[]
for y in ys:
    c=sl(y);r0=srad(y)
    for t in a:
        ct,st=math.cos(t),math.sin(t);jag=.10*gn(ct*2.2+3,1.,st*2.2)+.05*gn(ct*7,2.,st*7);yy=min(y,HS-.16+jag+.05);r1=r0*(1-.75*ss(HS-.02,HS,y));q=np.array([ct*r0,yy,st*r0]);g=abs(gn(q[0]*30,yy*3.2,q[2]*30));cr=math.exp(-(gn(q[0]*17+4,yy*1.3,q[2]*17)/.055)**2);d=.007*g-.012*cr;h=np.min(np.linalg.norm(hp-q,axis=1));w=ss(.0118,.0082,h);d=d*(1-w)-.020*w+.0016*math.exp(-((h-.0135)/.003)**2)
        cc=mix(H('#7f7468'),H('#b5a894'),np.array(min(1,g*2.4+.15)))*(1-.45*cr);cc=mix(cc,H('#8a6446'),np.array(max(0,min(1,gn(q[0]*6,yy*2.2,q[2]*6+8)*2.0))));cc=mix(cc,H('#c79a68'),np.array(math.exp(-((h-.0132)/.0028)**2)*.65));cc=mix(cc,H('#1d120c'),np.array(w));V.append([c[0]+ct*(r1+d),Ys+yy-.03,c[2]+st*(r1+d)]);C.append(cc);X.append([0,0,0,1-.8*w])
V=np.array(V);F=K.tube(len(ys),nu);N=normals(V,F)
if (N[:,0]*np.tile(np.cos(a),len(ys))+N[:,2]*np.tile(np.sin(a),len(ys))).sum()<0:F=F[:,::-1];N=-N
e=len(V);V=np.vstack([V,V[-nu:].mean(0)-[0,.05,0]]);N=np.vstack([N,[0,1,0]]);C.append(H('#5b4636'));X.append([0,0,0,.4]);j=np.arange(nu)+e-nu;F=np.concatenate([F,np.stack([j,np.full(nu,e),np.roll(j,-1)],1)]);pack('snag',*thin(V,N,np.clip(np.array(C),0,1),F,np.array(X),46000))
V,N,C,F,X=lathe([[0,.0062],[.0040,.0060],[.0072,.0036],[.0088,-.002],[.0084,-.010]],12,['#d8b27c','#c4935a','#a8713a','#8a5528','#5d3718']);pack('nut',V,N,C,F,X);hero=None
for (p,t,y) in holes:
    f=math.atan2(math.sin(t-2.02),math.cos(t-2.02))
    if abs(f)<.10 and abs(y-.800)<.05 and hero is None:hero=(p,t,y);continue
    if rng.random()<.13:continue
    n_=np.array([math.cos(t),0,math.sin(t)]);inst('nut',sl(y)+n_*(srad(y)-.0015),np.stack([np.cross(n_,[0,0,1.])/np.linalg.norm(np.cross(n_,[0,0,1.])) ,n_,np.cross(np.cross(n_,[0,0,1.])/np.linalg.norm(np.cross(n_,[0,0,1.])),n_)],1),rng.uniform(.9,1.12),(rng.uniform(.7,1.15),)*3,(y-.16)/1.08)
if hero is None:hero=min(holes,key=lambda h:abs(math.atan2(math.sin(h[1]-2.02),math.cos(h[1]-2.02)))+abs(h[2]-.80)*2)
p,t,y=hero;META['hole']=dict(p=np.round(sl(y)+np.array([math.cos(t),0,math.sin(t)])*srad(y),4).tolist(),a=round(t,4),c=np.round(sl(y),4).tolist());print('hero hole',META['hole'],'holes',len(holes))
# ---------- the black oak ----------
s=Plant(75);r=s.r;b=H('#5a4d42');ends=[];O0=np.array([OAK[0],float(gh(*OAK))-.03,OAK[1]])
def limb(p,d,L,R,g,ph):
    m=8 if g==0 else 6;Q=[np.array(p,float)]
    for a in range(m):d=unit(d+r.normal(size=3)*(.07 if g==0 else .15)+np.array([0,.05,0]));Q.append(Q[-1]+d*L/m)
    Rr=np.linspace(R,R*.55,m+1)*(1+(.55*np.exp(-np.linspace(0,1,m+1)*9) if g==0 else 0));s.tube(Q,Rr,np.array([b*r.uniform(.85,1.12) for _ in Q]),14 if g==0 else 8 if g==1 else 5,(.02+g*.12,.10+g*.16),(.6+.1*g,.75+.08*g),ribs=1 if g<2 else 0,ribd=.07,col2=b*.45 if g<2 else None,ph=ph)
    if g>=2:ends.append((np.array(Q),ph))
    if g<3:
        k=(7,5,3)[g];o=r.uniform(0,6)
        for q in range(k):
            t=(.52+.48*(q+.4)/k) if g==0 else .38+.62*(q+.5)/k;x=t*m;j=min(int(x),m-1);c=Q[j]+(Q[j+1]-Q[j])*(x-j);th=o+q*2.399;e=unit(np.cross(d,[.31,.2,1.]));f=np.cross(d,e);dd=unit(d*(.45 if g else .55)+(e*math.cos(th)+f*math.sin(th))*1.0+np.array([0,.14,0]));limb(c,dd,L*(.70 if g==0 else .56)*r.uniform(.85,1.12),R*.55,g+1,r.random())
limb(O0,np.array([-.05,1,.04]),.88,.070,0,0.)
ce=O0+np.array([0,1.08,0]);W=[]
for i in range(2900):
    Q,ph=ends[i%len(ends)];x=r.uniform(.2,1)*(len(Q)-1);j=min(int(x),len(Q)-2);p=Q[j]+(Q[j+1]-Q[j])*(x-j);v=unit(r.normal(size=3)+unit(p-ce)*.7+np.array([0,-.10,0]));p=p+v*.012
    ao=.62+.38*min(1,np.linalg.norm(p-ce)/.55);inst('oleaf',p,frame(v,UP+r.normal(size=3)*.6),rng.uniform(.95,1.4),(rng.uniform(.80,1.12)*ao,)*3,r.random())
print('oak crown',np.round(min(q[0][:,1].min() for q in ends),2),np.round(max(q[0][:,1].max() for q in ends),2),'front',np.round(max(q[0][:,2].max() for q in ends),2),'x',np.round([min(q[0][:,0].min() for q in ends),max(q[0][:,0].max() for q in ends)],2))
def oakleaf(L,W,col='#4f7a34',tip='#7fa348'):
    """deeply lobed, with pointed tips"""
    side=[(.03,.03),(.12,.13),(.60,.27),(.50,.335),(.17,.365),(1.,.55),(.82,.615),(.19,.635),(.74,.81),(.52,.865),(.15,.875),(.20,.935)];n=len(side);V=np.array([[0,0,0]]+[[0,0,y*L] for x,y in side]+[[0,0,L]]+[[x*W,0,y*L] for x,y in side]+[[-x*W,0,y*L] for x,y in side],float);u=V[:,2]/L;V[:,1]=.10*np.abs(V[:,0])-.16*L*u*u;F=[]
    for sg,o in((1,n+2),(-1,2*n+2)):
        q=[[0,1,o]]
        for i in range(n):
            a,b_,c=1+i,o+i,2+i;q+=[[a,c,b_]]+([[c,o+i+1,b_]] if i<n-1 else [])
        F+=[t if sg>0 else t[::-1] for t in q]
    F=np.array(F);N=normals(V,F)
    if N[:,1].mean()<0:F=F[:,::-1];N=-N
    C=mix(np.tile(H(col),(len(V),1)),H(tip),np.clip(np.abs(V[:,0])/W,0,1)*.7);C[:n+2]=mix(C[:n+2],H('#b7c07a'),np.array(.45));return V,unit(N*.6+np.array([0,.4,0])),C,F,np.stack([.6+.4*u,u*0+.5,u*0+.9,.75+.25*u],1)
pack('oleaf',*oakleaf(.066,.026))
# the twig that the camera visits, with two acorns
HT0=np.array([1.09,.86,.20]);pack('owood',*s.out());tw=Plant(76);E_=min((q[0][k] for q in ends for k in(3,4,5,6)),key=lambda p:np.linalg.norm(p-[1.20,1.08,-.02]));print('twig from',E_);A=spline([E_,(E_+np.array([1.15,1.02,.10]))/2+[0,.015,0],[1.10,.95,.17],[1.03,.90,.24]],12);tw.tube(A,np.linspace(.0085,.0045,12),H('#6b5a4a'),8,(.05,.25),(.8,1),ribs=1,ribd=.06);pack('otwig',*tw.out())
pack('hleaf',*oakleaf(.150,.058))
for t,d,sc_ in((.55,(-.9,-.25,.35),.92),(.70,(.75,-.05,.65),.95),(.86,(-.55,.35,.55),.88),(.97,(-.85,-.20,.70),1.0),(.99,(.35,.15,.95),.85),(.42,(.8,.3,.3),.8)):
    p=A[int(t*11)];inst('hleaf',p,frame(np.array(d,float),UP+np.array([0,0,.55])),sc_,(rng.uniform(.9,1.1),)*3,rng.random())
prof=[[0,-.0520],[.0016,-.0510],[.0030,-.0470],[.0095,-.0420],[.0148,-.0340],[.0170,-.0240],[.0172,-.0140],[.0160,-.0060]];V,N,C,F,X=lathe(prof,22,['#5a3a1c','#6b4522','#8a5a2a','#9a662f','#a46d33','#a77238','#b07e44','#b9894c']);m=MB();m.add(V,N,C,F,(0,0,0,1)) # nut, X.x=1 on the cup
cup=[[.0176,-.0150],[.0205,-.0130],[.0212,-.0060],[.0190,.0020],[.0120,.0070],[.0040,.0086],[.0,.0088]];V,N,C,F,X=lathe(cup,22,['#7a6242']*7);m.add(V,N,C*.8,F,(1,0,0,.9))
for i in range(150):
    t=i*2.399;q=(i+.5)/150;rr=np.interp(q,[0,.25,.6,.85,1],[.0205,.0212,.0185,.0115,.003]);yy=np.interp(q,[0,.25,.6,.85,1],[-.0135,-.006,.003,.0072,.0088]);n_=np.array([math.cos(t),.25+q*1.6,math.sin(t)]);p=np.array([math.cos(t)*rr,yy,math.sin(t)*rr]);s2=Plant(1);s2.leaf(p,unit(np.array([-math.cos(t)*.05,-1.+q*.6,-math.sin(t)*.05])+unit(n_)*.28),unit(n_),.0062,.0052,H('#94784f'),H('#c0a273'),0,0,1,(1,.9,0),0,.2,0,up=0);v,n,c,f,x=s2.out();m.add(v,n,c,f,(1,0,0,1))
pack('acorn',*m.out());ac=[(A[7]+np.array([-.010,-.018,.004]),(.12,1,.05)),(A[8]+np.array([.030,-.016,.012]),(-.28,1,-.10))]
META['acorns']=[[*np.round(p,4).tolist(),*np.round(unit(np.array(u)),3).tolist()] for p,u in ac]
# ---------- dogwood ----------
s=Plant(77);r=s.r;b=H('#7a6a5c');D0=np.array([DOG[0],float(gh(*DOG))-.02,DOG[1]]);tips=[]
for q,(dx,dz,h,L) in enumerate(((-.05,.02,.40,.30),(.10,-.06,.46,.26),(-.14,-.04,.34,.24),(.04,.12,.32,.24))):
    st=spline([D0+[dx*.2,0,dz*.2],D0+[dx*.8,h*.5,dz*.8],D0+[dx*1.8,h,dz*1.8]],10);s.tube(st,np.linspace(.017,.008,10),b,8,(0,.2),(.6,.9),ph=q*.2)
    for i in range(6):
        t=.45+.55*(i+.5)/6;p=st[int(t*9)];th=i*2.399+q;d=unit(np.array([math.cos(th),.35,math.sin(th)]));e=p+d*L*rng.uniform(.55,1.0)*(1.1-.3*t);bb=spline([p,(p+e)/2+[0,-.01,0],e+[0,.025,0]],6);s.tube(bb,np.linspace(.0065,.003,6),b,5,(.2,.5),(.8,1),ph=q*.2);tips.append((e+[0,.025,0],d))
def dleaf(L,W):
    nu_,nv=8,5;u=np.linspace(0,1,nu_);w=np.sin(np.pi*np.clip(u,0,1)**.85)**.85*W;V=np.array([[w[i]*v,-.22*L*u[i]**2+.20*abs(v)*w[i]+.010*L*math.sin(u[i]*22)*abs(v),u[i]*L] for i in range(nu_) for v in np.linspace(-1,1,nv)]);F=K.gridF(nu_,nv);N=normals(V,F)
    if N[:,1].mean()<0:F=F[:,::-1];N=-N
    v=np.tile(np.abs(np.linspace(-1,1,nv)),nu_);uu=np.repeat(u,nv);return V,N,np.tile(H('#5c8c3c'),(len(V),1))*(1-.10*v[:,None]),F,np.stack([.5+.5*uu,v,uu,.7+.3*uu],1) # X: sway, across, along, shade
pack('dleaf',*dleaf(.082,.023))
hb=D0+np.array([-.175,.445,.235]);pbr=spline([D0+[-.07,.27,.03],D0+[-.13,.37,.13],hb-[0,.012,.004]],8);s.tube(pbr,np.linspace(.008,.0036,8),b,6,(.1,.3),(.8,1));BLM=[(hb,unit(np.array([-.10,.55,.90])),1.0)]
for i,(p,d) in enumerate(tips):
    if np.linalg.norm(p-hb)>.12 and (i%5!=3):BLM.append((p+[0,.012,0],unit(np.array([d[0]*.35,1.,d[2]*.35+.35])),rng.uniform(.62,.80)))
    for k in range(4 if i%5 else 6):th=k*1.571+i;v=unit(np.array([math.cos(th),-.12+.2*(k%2),math.sin(th)]));inst('dleaf',p-d*.012*(k//2)*1.5,frame(v,UP+rng.normal(size=3)*.2),rng.uniform(.75,1.15),(rng.uniform(.85,1.12),)*3,rng.random())
for k in range(5):th=k*1.257+.4;v=unit(np.array([math.cos(th),-.42,math.sin(th)*.8-.10]));inst('dleaf',hb-[0,.016,.010],frame(v,np.array([-.1,.8,.6])),1.12,(1,1,1),rng.random())
pack('dtree',*s.out());print('blooms',len(BLM))
# one bract, stored flat: x across, y out from the middle; posed in the page. X: along, across, 0, shade
nu_,nv=13,9;V=[];C=[];X=[]
for i in range(nu_):
    u=i/(nu_-1);w=.46*math.sin(math.pi*min(1,u*.93+.045)**.80)**.72*(1-.10*u)
    for v in np.linspace(-1,1,nv):V.append([v*w,u-.06*v*v*u,.0]);vn=.5+.5*math.cos(v*15);c=mix(mix(H('#c3cb92'),H('#f1ecdc'),np.array(ss(.02,.38,u))),H('#cfc6a4'),np.array(vn**3*.55));c=mix(c,H('#c98f8a'),np.array(ss(.94,1.,u)*max(0,1-abs(v)*2.2)*.7));C.append(c);X.append([u,v*.5+.5,0,.72+.28*u])
F=K.gridF(nu_,nv);V=np.array(V);pack('bract',V,np.tile([0,0,1.],(len(V),1)),np.array(C),F,np.array(X))
for p,d,sz in BLM:
    for i in range(6):inst('bract',p,frame(np.cross(d,unit(np.cross(d,[.2,.1,1.]))),d),.080*sz,(rng.uniform(.95,1.03),)*3,(i+rng.uniform(-.08,.08))/6 if i<6 else 0)
# the button: tiny real flowers. each has four petals; X.x=how far it opens
m=MB();q=Plant(3)
V,N,C,F,X=lathe([[.001,-.012],[.0095,-.010],[.0125,-.004],[.0105,.0030],[.0,.0060]],14,'#7f9440');m.add(V,N,C,F,(0,0,0,.7))
for i in range(38):
    t=i*2.399;e=math.acos(1-(i+.5)/38*.86);n_=np.array([math.sin(e)*math.cos(t),math.cos(e),math.sin(e)*math.sin(t)]);p=n_*np.array([.0112,.0085,.0112])+[0,-.003,0];e1=unit(np.cross(n_,[.3,.2,1.]));e2=np.cross(n_,e1);ph=i/38
    v,n,f=sweep([p,p+n_*.0022,p+n_*.0040],[.0014,.0017,.0011],6);m.add(v,n,H('#a9b552'),f,(0,ph,0,.85))
    for k in range(4):a=k*1.571+i;d=e1*math.cos(a)+e2*math.sin(a);q=Plant(1);q.leaf(p+n_*.0036,unit(d+n_*.45),n_,.0032,.0019,H('#d8dd86'),H('#eef0b4'),0,ph,1,(.6,1,0),.3,0,0,up=0);v,n,c,f,x=q.out();m.add(v,n,c,f,(1,ph,0,1))
    v,n,f=sweep([p+n_*.004,p+n_*.0066],[.00035,.0007],4);m.add(v,n,H('#f3e9a8'),f,(1,ph,0,1))
pack('button',*m.out())
for p,d,sz in BLM:e=unit(np.cross(d,[.3,.2,1.]));inst('button',p+d*.004,np.stack([e,d,np.cross(e,d)],1),1.15*sz,(1,1,1),rng.random())
META['bloom']=np.round(hb,4).tolist();META['bloomd']=np.round(BLM[0][1],4).tolist()
# ---------- snow plant: fleshy red stalks, curling bracts, hanging bells. X: along the stalk, phase, translucence, shade ----------
def stalk(seed,h,R,nb):
    r=np.random.default_rng(seed);m=MB();red=H('#c4141a');lt=H('#ee4a3c');dk=H('#a8121a');ax=lambda t:np.array([.05*h*math.sin(t*1.6+seed),h*t,.04*h*math.sin(t*1.3+seed*2)]);T=np.linspace(0,1,14);rr=lambda t:R*(1-.35*t)*(1 if t<.9 else 1-ss(.9,1.02,t)*.8);v,n,f=sweep([ax(t) for t in T],[rr(t) for t in T],12);m.add(v,n,mix(np.tile(red,(len(v),1)),lt,np.repeat(T,12)*.4),f,np.stack([np.repeat(T,12),0*v[:,0],0*v[:,0]+.5,.45+.4*np.repeat(T,12)],1))
    q=Plant(2)
    for i in range(26): # overlapping scales near the ground
        t=.02+.36*i/26;th=i*2.399;d=np.array([math.cos(th),0,math.sin(th)]);p=ax(t)+d*rr(t)*.8;q.leaf(p,unit(d*.35+UP),d,R*1.7*(1+.4*t),R*1.25,mix(red,H('#e8877a'),np.array(.35)),H('#f0a08c'),t,r.random(),.75,(.8,1,.85,.55,0),-.18,.25,.6,up=0)
    for i in range(nb):
        g=(i+.5)/nb;t=.34+.62*g;th=i*2.399+.4;d=np.array([math.cos(th),0,math.sin(th)]);sz=R*(1.10-.42*g);p=ax(t)+d*rr(t)*.7;out=unit(d+UP*(.10+.9*g**3));k=p+out*sz*1.05+UP*sz*.25;ph=r.random()
        v,n,f=sweep(spline([p,p+out*sz*.6+UP*sz*.30,k],5),[sz*.20,sz*.17,sz*.15,sz*.15,sz*.17],6);m.add(v,n,red*.9,f,(t,ph,.4,.7))
        dn=unit(d*.62-UP*(.85-1.0*g**2));e1=unit(np.cross(dn,[.31,.2,1.]));e2=np.cross(dn,e1);na=15;pf=[(.12,.0),(.42,.10),(.60,.34),(.66,.62),(.60,.86),(.50,1.02),(.62,1.16)];V=[];A_=np.arange(na)/na*2*np.pi
        for x,y in pf:
            lob=1+(.16 if y>1.1 else .05)*np.cos(A_*5);V.append(k+dn*sz*y*1.15+sz*x*lob[:,None]*(np.cos(A_)[:,None]*e1+np.sin(A_)[:,None]*e2))
        V.append(k+dn*sz*.95+sz*.40*(np.cos(A_)[:,None]*e1+np.sin(A_)[:,None]*e2));V.append(np.tile(k+dn*sz*.55,(na,1))+1e-5*(np.cos(A_)[:,None]*e1+np.sin(A_)[:,None]*e2));V=np.concatenate(V);F=K.tube(9,na);N=normals(V,F);ce=np.repeat([k+dn*sz*y*1.15 for _,y in pf]+[k+dn*sz*.95,k+dn*sz*.5],na,0)
        if (N[:na*6]*(V-ce)[:na*6]).sum()<0:F=F[:,::-1];N=-N
        yy=np.repeat([y for _,y in pf]+[1.,.5],na);c=mix(np.tile(red,(len(V),1)),lt,np.clip(yy-.2,0,1)*.75);c=mix(c,dk,np.repeat([0]*7+[.7,1.],na));m.add(V,N,c*(.92+.16*r.random()),F,np.stack([np.full(len(V),t),np.full(len(V),ph),np.repeat([.6]*7+[.2,.1],na),np.repeat([.7,.8,.9,1,1,1,1,.5,.3],na)],1))
        # the long bract that curls between the bells
        bd=unit(d*.9+UP*.55);q.leaf(p+UP*sz*.1,bd,unit(UP*.8-d*.5),sz*2.7*(1.15-.35*g),sz*.62,red,H('#f5806a'),t,ph,.95,(.7,1,.8,.5,0),.55,.35,.8,up=0)
    v,n,c,f,x=q.out();x[:,0]=np.clip(x[:,0],0,1);m.add(v,n,c,f,x);return m.out()
ST=[(0,0,.300,.030,34,91),(.105,.045,.215,.026,26,92),(-.095,.060,.165,.024,20,93)]
for i,(dx,dz,h,R,nb,sd) in enumerate(ST):
    V,N,C,F,X=stalk(sd,h,R,nb);x,z=SNOW[0]+dx,SNOW[1]+dz;pack(f'snow{i}',V,N,C,F,X);inst(f'snow{i}',(x,float(gh(x,z))-.012,z),np.eye(3),1.,(1,1,1),.2*i)
for x,z,h in((-1.40,.72,.13),(-1.22,1.22,.10)):inst('snow2',(x,float(gh(x,z))-.01,z),frame([.4,0,.9],UP),h/.165,(1,1,1),.7)
# threads of fungus, from the pine's roots to the snow plant: X.x runs along
m=MB();p0=np.array([PINE[0]+.08,0,PINE[1]+.10]);p1=np.array([SNOW[0],0,SNOW[1]])
for i in range(26):
    r=np.random.default_rng(200+i);t=np.linspace(0,1,30);s0=r.normal(size=2)*.05;s1=r.normal(size=2)*.055;w=r.normal(size=(3,2))*np.array([[.13],[.07],[.035]]);P=[]
    for a in t:
        e=math.sin(math.pi*a);q=(p0[[0,2]]+s0)*(1-a)+(p1[[0,2]]+s1)*a+e*(w[0]*math.sin(a*3.1)+w[1]*math.sin(a*7+i)+w[2]*math.sin(a*15+i*2));P.append([q[0],float(gh(q[0],q[1]))+.006,q[1]])
    v,n,f=sweep(P,np.full(30,.0030)*r.uniform(.6,1.3),4);tt=np.repeat(t,4);m.add(v,n,H('#ffe9b8'),f,np.stack([tt,np.full(len(v),r.random()),0*tt,0*tt+1],1))
pack('thread',*m.out())
# ---------- meadow ----------
def tuftg(seed,n,h,w,c0,c1,spread=.03,lean=.5):
    s=Plant(seed);r=s.r
    for i in range(n):a=r.uniform(0,6.28);d=np.array([math.cos(a),0,math.sin(a)]);p=d*spread*math.sqrt(r.random());s.leaf(p,unit(UP+d*r.uniform(.05,lean)),d,h*r.uniform(.55,1.1),w,H(c0)*r.uniform(.85,1.1),H(c1)*r.uniform(.9,1.1),.9,r.random(),.85,(.8,1,.7,0),r.uniform(.05,.5),.12,.8,up=.55)
    return s.out()
pack('grassA',*tuftg(101,11,.072,.0052,'#4a6227','#93a850'));pack('grassB',*tuftg(102,9,.100,.0048,'#55692c','#b6b468',.026,.35));pack('sedge',*tuftg(103,14,.150,.0066,'#3f6329','#88a548',.035,.55))
def shoot(seed,col,k=3,h=.15):
    s=Plant(seed);r=s.r
    for i in range(7):a=i*.9;d=np.array([math.cos(a),0,math.sin(a)]);s.leaf([0,0,0],unit(d+UP*.5),UP,.060,.016,H('#4d7431'),H('#7f9c4b'),.4,.2,.8,(.4,.9,1,.6,0),.5,.2)
    for i in range(k):
        a=r.uniform(0,6.28);d=np.array([math.cos(a),0,math.sin(a)]);t=np.array(UP*h*r.uniform(.8,1.1)+d*.030);s.tube([[0,0,0],t*.6,t],[.0022,.0018,.0014],H('#8a6a4a'),4,(.1,.8),(.8,1))
        for q in range(4):b=a+q*1.6;e=np.array([math.cos(b),0,math.sin(b)]);c=t+e*.016+[0,-.002,0];[s.leaf(c,unit(UP*1.0+(e*math.cos(j*1.257)+np.cross(e,UP)*math.sin(j*1.257))*.55),e,.017,.0062,H(col),H('#f0b9d6') if j%2 else H(col),.9,.3,1,(.5,1,0),-.3,.1,.8,up=.2) for j in range(5)];s.leaf(c,unit(-UP+e*.4),e,.010,.004,H('#2c1220'),H('#e8c65a'),.9,.3,1,(1,.7,0),0,0,0,up=0)
    return s.out()
pack('shoot',*shoot(104,'#c83f8e'))
def lupine(seed):
    s=Plant(seed);r=s.r
    for i in range(6):
        a=i*1.05;d=np.array([math.cos(a),0,math.sin(a)]);c=d*.035+UP*.055;s.tube([[0,0,0],c],[.0018,.0014],H('#5f7f3f'),3,(.1,.5),(.7,.9));[s.leaf(c,unit(d*.2+(d*math.cos(j*.9)+np.cross(d,UP)*math.sin(j*.9))+UP*.25),UP,.030,.0075,H('#5c8347'),H('#8fae68'),.5,.2,.9,(.6,1,0),.1,.3) for j in range(7)]
    for i in range(2):
        a=r.uniform(0,6.28);t=np.array([math.cos(a)*.02,.15,math.sin(a)*.02])*r.uniform(.8,1.05);s.tube([[0,0,0],t],[.0024,.0014],H('#5f7f3f'),4,(.1,.8),(.8,1))
        for j in range(26):q=.42+.58*j/26;b=j*2.4;d=np.array([math.cos(b),.35,math.sin(b)]);s.leaf(t*q,unit(d),UP,.0125*(1.25-.7*(q-.4)),.0075,H('#5447b8'),H('#a99be8') if j%3 else H('#efe6f4'),.8,.3,.95,(.7,1,.3),-.4,.4,.7,up=.2)
    return s.out()
pack('lupine',*lupine(105));V,N,C,F,X=fern(106,7,'#55802f','#a3b553',.17,False,8,1.5,.9,.26,.34);pack('fern',V,N,C,F,X)
pack('litter',*(lambda q:q.out())((lambda s:[s.leaf([(a:=s.r.uniform(0,6.28)) and math.cos(a)*(d:=.075*math.sqrt(s.r.random())),.004+s.r.random()*.006,math.sin(a)*d],[math.cos(b:=s.r.uniform(0,6.28)),.06,math.sin(b)],UP,s.r.uniform(.05,.09),.0032,H('#a5673a')*s.r.uniform(.7,1.2),H('#c98d55'),0,0,.9,(1,.9,0),.1,0,.1) for _ in range(26)] and s)(Plant(107))))
m=MB();s=Plant(108) # a pine cone
for i in range(70):q=(i+.5)/70;t=i*2.399;rr=.021*math.sin(math.pi*(.10+.85*q))**.7;d=np.array([math.cos(t),0,math.sin(t)]);s.leaf(d*rr*.35+UP*(.004+.052*q),unit(d+UP*(.15+.8*q)),UP,rr*.95+.003,.0105,H('#6d4326'),H('#c48f58'),0,0,.6+.4*q,(.6,1,.85,0),-.35,.1,0,up=.1)
pack('cone',*s.out())
V,N,C,F,X=log(109,.74,.042);pack('log',V,N,C,F,X)
fl_=lambda x,z:float(gh(x,z));occ=lambda x,z:cliffs(x,.1,z) if z<-.3 else 9.
def dry(x,z,m=.03):return path(RIV,x,z)[0]>m and path(CRK,x,z)[0]>m*.6 and rocks(x,fl_(x,z),z)>.004 and occ(x,z)>.03
k=0
while k<1750:
    x,z=rng.uniform(-1.86,1.86,2)
    if math.hypot(x,z)>1.875 or not dry(x,z,.02):continue
    pn=math.hypot(x-PINE[0],z-PINE[1]);sn=math.hypot(x-SNOW[0],z-SNOW[1])
    if pn<.62 and rng.random()<.93-.6*max(0,pn-.35) or sn<.30 and rng.random()<.9 or z<-.55 and rng.random()<.6 or math.hypot(x-SNAG[0],z-SNAG[1])<.12:continue
    e=path(RIV,x,z)[0];q='sedge' if e<.075 and rng.random()<.45 else ('grassB' if K.fbm(x*2.2,3.,z*2.2,2)>.03 else 'grassA');s=rng.uniform(.7,1.25);g=rng.uniform(.82,1.12);y=rng.uniform(-.06,.10);inst(q,(x,fl_(x,z)-.004,z),frame([math.cos(a:=rng.uniform(0,6.28)),0,math.sin(a)],UP),s,(g*(1+y),g,g*(1-y)),rng.random());k+=1
def scatter(kind,n,ok,lo,hi,dy=-.003,g=(.85,1.1)):
    c=0;t=0
    while c<n and t<20000:
        t+=1;x,z=rng.uniform(-1.85,1.85,2)
        if math.hypot(x,z)>1.84 or not dry(x,z) or not ok(x,z):continue
        inst(kind,(x,fl_(x,z)+dy,z),frame([math.cos(a:=rng.uniform(0,6.28)),0,math.sin(a)],UP),rng.uniform(lo,hi),(rng.uniform(*g),)*3,rng.random());c+=1
D=lambda x,z,p:math.hypot(x-p[0],z-p[1])
scatter('shoot',34,lambda x,z:(.02<path(RIV,x,z)[0]<.34 or path(CRK,x,z)[0]<.2) and z>-.3 and D(x,z,PINE)>.7,.75,1.1);scatter('lupine',26,lambda x,z:(D(x,z,(-.55,.95))<.42 or D(x,z,(1.55,-.05))<.35 or D(x,z,(1.4,.95))<.3) and D(x,z,SNOW)>.3,.8,1.1)
scatter('fern',20,lambda x,z:D(x,z,DOG)<.42 or D(x,z,OAK)<.4 or z<-.5,.8,1.25);scatter('litter',60,lambda x,z:D(x,z,PINE)<.80 or D(x,z,SNOW)<.36,.8,1.2,.001);scatter('cone',11,lambda x,z:.2<D(x,z,PINE)<.7 or .16<D(x,z,SNOW)<.36,.8,1.1,.010)
lx,lz=-.42,1.13;R=frame([.30,0,.95],UP);inst('log',(lx-.55,fl_(lx-.55,lz-.55)-.010,lz-.55),frame([.55,0,-.9],UP),.9,(1,1,1),0) if 0 else None
json.dump({k:np.round(np.array(v,float),4).tolist() for k,v in INST.items() if k in('firA','firB','firC','oleaf')}|{k:[[0,0,0,1,0,0,0,1]] for k in('ptrunk','snag','dtree','plimb','owood')},open('parts/occ.json','w'));part('trees')
