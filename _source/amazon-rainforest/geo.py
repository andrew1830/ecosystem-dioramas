import sys
from common import *
import common, plants, animals
rng=np.random.default_rng(9)
# ================= trees and riverbed =================
BUT=np.array([[.35,.92],[1.45,.70],[2.45,.86],[3.55,.62],[4.55,.98],[5.5,.78]])
LIMB=np.array([ # ax ay az bx by bz ra rb k
[-.50,2.45,-.70,-1.05,2.95,-.35,.085,.050],[-1.05,2.95,-.35,-1.45,3.10,.05,.050,.026],[-.50,2.50,-.70,-.42,3.02,-.10,.085,.052],[-.42,3.02,-.10,-.30,3.10,.42,.052,.028],
[-.48,2.60,-.72,.18,3.12,-.50,.080,.045],[.18,3.12,-.50,.62,3.22,-.15,.045,.024],[-.50,2.70,-.75,-1.05,3.22,-1.10,.070,.032],[-.48,2.75,-.75,-.10,3.35,-1.20,.070,.030],[-.49,2.8,-.73,-.55,3.5,-.6,.09,.030],
[-.54,1.58,-.66,-.88,1.76,-.32,.058,.038],[-.88,1.76,-.32,-1.18,1.86,.06,.038,.026],[-1.18,1.86,.06,-1.42,1.98,.36,.026,.016],
[1.19,.86,-.50,1.02,1.00,-.10,.125,.100],[1.02,1.00,-.10,.72,1.045,.28,.100,.088],[.72,1.045,.28,.30,1.06,.52,.088,.076],[.30,1.06,.52,-.10,1.13,.60,.076,.056],[-.10,1.13,.60,-.42,1.27,.52,.056,.028],
[1.20,1.90,-.50,.98,2.08,-.16,.060,.044],[.98,2.08,-.16,.70,2.16,.14,.044,.032],[.70,2.16,.14,.44,2.28,.34,.032,.018],
[1.22,2.55,-.50,1.45,3.00,-.10,.060,.028],[1.22,2.60,-.50,.95,3.05,-.85,.055,.026]])
@njit(fastmath=True)
def trees(x,y,z):
    # kapok
    cx=-.55+.02*y;cz=-.74+.01*y;dx=x-cx;dz=z-cz;r=math.hypot(dx,dz)
    R=.205-.028*max(0.,y)+.05*math.exp(-max(y,0.)*2.2);d=max((r-R)*.95,y-2.95)
    for b in BUT:
        ca=math.cos(b[0]);sa=math.sin(b[0]);u=dx*ca+dz*sa;w=-dx*sa+dz*ca+.045*math.sin(u*7+b[0]*3)
        if u<0:continue
        top=1.42*max(0.,1-u/b[1])**1.75*(b[1]/.8)-.02
        q=max(abs(w)-(.026+.030*math.exp(-u*5)+.02*max(0.,-y)),(y-top)*.42,u-b[1]-.12*max(0.,-y))
        d=smin(d,q,.075)
    # second tree
    e=(math.hypot(x-(1.17+.035*y),z-(-.52+.02*math.sin(y*2)))-(.150-.024*y+.06*math.exp(-max(0.,y+.3)*3)))*.95;d2=max(e,y-2.75)
    for i in range(LIMB.shape[0]):
        l=LIMB[i];q=rc(x,y,z,l[0],l[1],l[2],l[3],l[4],l[5],l[6],l[7])
        if i<12:d=smin(d,q,.05)
        else:d2=smin(d2,q,.05)
    d=smin(d,d2,.03)
    d-=.012*fbm(x*6,y*2.2,z*6,3)+.007*fbm(x*17,y*6,z*17,2)
    d+=.005*max(0.,.32-worley(x*9,y*5,z*9))
    return d
@njit(fastmath=True)
def bed(x,y,z):
    d=y+.44-.09*fbm(x*1.6+5,.3,z*1.6,4)-.03*fbm(x*7,2.,z*7,3)
    d=smin(d,rc(x,y,z,.35,-.40,1.25,1.25,-.33,.75,.075,.055),.05);d=smin(d,rc(x,y,z,-1.55,-.42,.35,-.95,-.36,1.25,.06,.045),.05)
    r=math.hypot(x,z);cut=r-1.93+.006*fbm(x*8,y*8,z*8,2);k=.03;h=max(k-abs(d-cut),0.)/k;d=max(d,cut)+h*h*k*.25
    return max(d,-.62-y)
@njit(parallel=True,fastmath=True)
def tgrid(k,xs,ys,zs):
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for m in range(len(zs)):o[i,j,m]=trees(xs[i],ys[j],zs[m]) if k==0 else bed(xs[i],ys[j],zs[m])
    return o
TV,TF=mc(tgrid,(0,),((-1.75,1.75),(-.60,3.6),(-1.7,.95)),.0150);BV,BF=mc(tgrid,(1,),((-2.,2.),(-.66,-.1),(-2.,2.)),.026);print('trees raw',len(TF),'bed raw',len(BF))
def surf(o,d):
    o=np.array(o,float);d=unit(np.array(d,float))
    for _ in range(500):
        s=trees(*o)
        if s<.002:return o
        o=o+d*max(.002,s*.5)
        if abs(o).max()>4:return None
    return None
def grad(p,e=.012):
    g=np.array([trees(*(p+np.eye(3)[i]*e))-trees(*(p-np.eye(3)[i]*e)) for i in range(3)]);return unit(g)
# ---------- thin twigs, lianas, stalks ----------
tw=MB();UP=np.array([0,1.,0])
def twig(P,r0,r1,c,sides=6,sway=0.,ph=0):
    P=np.asarray(P);t=np.linspace(0,1,len(P));V,N,F=sweep(P,r0+(r1-r0)*t,sides);nn=np.array([fbm(*(q*26),2) for q in V])[:,None];tw.add(V,N,np.clip(c*(1+nn*.9),0,1),F,np.stack([np.repeat(t,sides)*sway,np.full(len(V),ph),0*V[:,0],0*V[:,0]+1],1))
def spline(P,n):
    P=np.asarray(P,float);t=np.linspace(0,len(P)-1,n);i=np.clip(t.astype(int),0,len(P)-2);f=(t-i)[:,None];g=np.gradient(P,axis=0);a,b,ga,gb=P[i],P[i+1],g[i],g[i+1];return a*(2*f**3-3*f**2+1)+b*(3*f**2-2*f**3)+ga*(f**3-2*f**2+f)+gb*(f**3-f**2)
bark=hexc('#6b6356')
def crown(tips,kind,nsub,nleaf,sz,flat):
    for tip,d0 in tips:
        for _ in range(nsub):
            d=unit(d0+rng.normal(size=3)*np.array([.75,.42,.75]));ln=rng.uniform(.22,.50);P=spline([tip-d0*.05,tip+d*ln*.5+[0,.03,0],tip+d*ln],7);twig(P,.013,.004,bark)
            for _ in range(nleaf):
                t=rng.uniform(.35,1.05);p=tip+d*ln*t+rng.normal(size=3)*np.array([.075,.045,.075]);f=unit(np.array([rng.normal(),rng.uniform(-.55,.15),rng.normal()])+d*.6);inst(kind,p,frame(f,UP+rng.normal(size=3)*.30),sz*rng.uniform(.75,1.2),rng.uniform(.72,1.12),rng.random())
K=[(LIMB[i,3:6],unit(LIMB[i,3:6]-LIMB[i,0:3])) for i in(1,3,5,6,7,8)]+[(np.array([-1.1,3.05,-.7]),unit(np.array([-1,.4,0.]))),(np.array([-.75,3.05,.2]),unit(np.array([-.3,.3,.8]))),(np.array([.25,3.2,-.75]),unit(np.array([.8,.4,-.2]))),(np.array([-.05,3.15,.0]),unit(np.array([.4,.35,.6])))]
crown(K,'palmate',12,15,.150,1)
R2=[(LIMB[i,3:6],unit(LIMB[i,3:6]-LIMB[i,0:3])) for i in(20,21)]+[(np.array([1.27,2.72,-.5]),np.array([.2,1,0])),(np.array([1.5,2.85,-.6]),unit(np.array([.8,.3,.1])))]
crown(R2,'leaf',13,15,.155,1)
crown([(LIMB[11,3:6],unit(np.array([-.8,.35,.1])))],'palmate',3,5,.10,1);crown([(LIMB[16,3:6],unit(np.array([-.8,.5,-.3]))),],'leaf',4,6,.125,1);crown([(LIMB[19,3:6]+np.array([0,-.01,0]),unit(np.array([-.7,-.25,.25])))],'leaf',2,5,.10,1)
for p in META['pods']:twig(spline([[p[0]*.8-.06,3.06,p[2]*.75],[p[0],3.0,p[2]],[p[0],p[1]+p[3]*.12,p[2]]],8),.011,.006,bark)
# lianas
for a,b,c in(((-1.45,3.05,-.2),(-1.62,1.5,-.25),(-1.50,-.35,-.10)),((.55,3.15,-.2),(.38,1.7,-.62),(.12,-.4,-.75)),((-.15,3.1,-1.0),(-.02,1.6,-1.02),(.10,-.4,-1.1)),((1.4,2.9,-.2),(1.52,1.4,-.12),(1.45,-.35,.05))):
    P=spline([a,b,c],46);t=np.linspace(0,1,46)
    for ph in(0,np.pi):twig(P+np.stack([np.cos(t*34+ph),0*t,np.sin(t*34+ph)],1)*.0135,.0125,.0125,hexc('#5b4a37'),7)
    for i in range(6,40,5):
        d=unit(np.array([rng.normal(),-.2,rng.normal()]));inst('leaf',P[i],frame(d,UP),rng.uniform(.09,.15),rng.uniform(.8,1.1),rng.random())
# climbing aroids on both trunks
for cx,cz,y0,y1,n in((-.55,-.74,.12,2.2,46),(1.2,-.52,.10,2.4,62)):
    for i in range(n):
        y=y0+(y1-y0)*rng.random();a=rng.uniform(-.7,3.6) if cx<0 else rng.uniform(0,3.5);d=np.array([math.cos(a),0,math.sin(a)]);p=surf([cx+d[0]*1.1,y,cz+d[2]*1.1],-d)
        if p is None:continue
        g=grad(p);f=unit(g*.75+np.array([rng.normal()*.4,-.75,rng.normal()*.4]));q=p+g*.05+f*0;twig(spline([p,p+g*.03+[0,.015,0],q],5),.004,.003,hexc('#5d7a3a'),5);inst('heart',q,frame(f,g+UP*.7),rng.uniform(.09,.19),rng.uniform(.75,1.1),rng.random())
# bromeliads and orchid-like tufts on the boughs
for x,y,z,s in((.98,1.25,-.06,.16),(-.72,1.80,-.50,.15),(1.02,2.20,-.20,.13),(-1.0,3.03,-.35,.14),(1.30,1.62,-.38,.13),(-.42,1.72,-.60,.15)):
    p=surf([x,y+.3,z],[0,-1,0])
    if p is not None:inst('brom',p-[0,.012,0],frame(np.array([rng.normal(),0,rng.normal()]),UP+rng.normal(size=3)*.12),s,rng.uniform(.9,1.1),rng.random())
# palms
for x,z,h,n,s in((-1.42,-.92,1.55,13,.62),(.42,-1.48,1.95,13,.60),(1.62,-.72,.95,10,.46)):
    P=spline([[x,-.45,z],[x+.05,h*.5,z+.03],[x+.02,h,z]],22);r=np.where(np.arange(22)%2==0,1.08,1.)*.036;V,N,F=sweep(P,r,10);tw.add(V,N,hexc('#7c7361')*(.75+.3*(np.arange(22)%2).repeat(10)[:,None]),F)
    for i in range(n):a=i*2.4;e=1.15-1.15*i/n;d=np.array([math.cos(a)*math.cos(e),math.sin(e),math.sin(a)*math.cos(e)]);inst('frond',P[-1]+d*.02,frame(d,UP+d*.2),s*rng.uniform(.85,1.1),rng.uniform(.8,1.1),rng.random())
# emergent aroids and heliconia
for x,z,n in((-1.62,-.28,9),(-1.55,.38,6),(1.66,.22,5)):
    for i in range(n):
        a=rng.uniform(0,6.28);r=rng.uniform(.02,.15);b=np.array([x+r*math.cos(a),-.4,z+r*math.sin(a)]);h=rng.uniform(.30,.72);t=b+np.array([math.cos(a)*.16,.4+h,math.sin(a)*.16])
        if math.hypot(t[0],t[2])>1.86:t[[0,2]]*=1.8/math.hypot(t[0],t[2])
        twig(spline([b,(b+t)/2+[0,.05,0],t],8),.010,.006,hexc('#5f7f3c'),6);f=unit(np.array([math.cos(a),-.35,math.sin(a)]));inst('heart',t,frame(f,UP),rng.uniform(.20,.32),rng.uniform(.85,1.1),rng.random())
for x,z,h in((1.42,.48,.95),(1.62,.02,.78),(-1.70,.06,.70)):
    b=np.array([x,-.4,z]);t=np.array([x*.99,h,z]);twig(spline([b,(b+t)/2,t],10),.018,.010,hexc('#6f8f45'),7)
    for i in range(6):
        a=i*2.6+x*9;f=unit(np.array([math.cos(a)*.75,.62-.18*i,math.sin(a)*.75]));p=b+(t-b)*(.55+.45*i/5);inst('leaf',p,frame(f,UP),rng.uniform(.38,.52),rng.uniform(.95,1.2),rng.random())
    e=np.array([x*.90,h+.10,z*.9+.10]);twig(spline([t,t+[0,.13,.0],e],7),.009,.006,hexc('#7f9a45'),6);inst('helic',e,np.eye(3),.34,1.,rng.random())
# leaf litter on the riverbed
for _ in range(150):
    r=1.8*math.sqrt(rng.random());a=rng.uniform(0,6.28);x,z=r*math.cos(a),r*math.sin(a);y=-.2
    for _ in range(80):
        s=bed(x,y,z)
        if s<.003:break
        y-=s*.7
    inst('litter',(x,y+.008,z),frame(np.array([rng.normal(),0,rng.normal()]),UP+rng.normal(size=3)*.25),rng.uniform(.07,.13),rng.uniform(.6,1.1),rng.random())
pack('twigs',*tw.out())
# ---------- bake ----------
o=add('t',TV,TF);decimate(o,.30);b=add('bed',BV,BF);decimate(b,.45)
rngc=np.random.default_rng(2);leafo=[]
for k,s in(('palmate',.8),('leaf',.45),('heart',.6)):
    for r in INST[k]:
        q=np.array(r[4:8]);x,y,z,w=q;R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);leafo.append(np.array(r[:3])+(np.array([[-s*.4,0,.1],[s*.4,0,.1],[0,-.1,1.]])*r[3])@R.T)
leafo=np.array(leafo);lo=add('lo',leafo.reshape(-1,3),np.arange(len(leafo)*3).reshape(-1,3))
aoT=bakeAO(o,.8,72);aoB=bakeAO(b,.7,48);V,N,F=read(o)
@njit(parallel=True)
def nz(V,s,o,sd,sy=1.):
    r=np.empty(len(V))
    for i in prange(len(V)):r[i]=fbm(V[i,0]*s+sd,V[i,1]*s*sy,V[i,2]*s,o)
    return r
x,y,z=V.T;kap=(x<.62)&~((y>.8)&(y<1.45)&(z>-.12)&(x>-.55))&~((y>1.9)&(y<2.45)&(x>.3));n1,n2,n3,n4=nz(V,2.2,4,0.),nz(V,6,4,30.),nz(V,4,4,60.,.35),nz(V,16,3,90.)
C=np.tile(hexc('#7f786a'),(len(V),1));C=mix(C,hexc('#a39c8b'),sm(0,.35,n1+.5*n4));C[~kap]=mix(np.tile(hexc('#5a4736'),((~kap).sum(),1)),hexc('#7d6650'),sm(-.05,.3,(n3+n4*.5)[~kap]))
C=mix(C,hexc('#c3bfae'),sm(.16,.34,n2+.3*n4)*.55*kap);C=mix(C,hexc('#3c3227'),sm(.10,.36,-n3-.3*n4)*.55)
wetl=sm(.34+.05*n1*2,.22,y);C=mix(C,hexc('#4a3b28'),wetl*.72);moss=np.clip(sm(.05,.75,N[:,1]+.55*n2)*sm(.28,.45,y)+sm(.05,.3,n1+n4*.4)*sm(1.6,.4,y)*sm(.3,.42,y)*.8,0,1);C=mix(C,hexc('#4f6b25'),moss*.80);C=mix(C,hexc('#7f963a'),moss*sm(.05,.3,n4)*.5);C=mix(C,hexc('#2b2417'),sm(.02,-.2,y)*.5)
pack('trees',V,N,np.clip(C,0,1),F,np.stack([moss,np.clip(.15+wetl*.7*(y<.12)+.2*wetl,0,1),kap*1.,aoT],1))
V,N,F=read(b);x,y,z=V.T;n1,n2=nz(V,2.4,4,0.),nz(V,9,3,30.);C=mix(np.tile(hexc('#4a3a28'),(len(V),1)),hexc('#75603f'),sm(-.1,.3,n1+n2*.5));cut=sm(1.90,1.92,np.hypot(x,z));st=.5+.5*np.sin((y+.03*n1)*70);C=mix(C,mix(np.tile(hexc('#3d3024'),(len(V),1)),hexc('#7a5f41'),st*.8),cut);pack('bed',V,N,np.clip(C*(1+n2[:,None]*.5),0,1),F,np.stack([0*x,.3+0*x,0*x,aoB],1))
write()
