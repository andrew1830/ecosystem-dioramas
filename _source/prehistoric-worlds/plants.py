"""Plants of each period, built leaf by leaf. Every plant is one mesh, planted many times by land.py.
X = how far it sways, phase, leafiness (light shines through), shading."""
import numpy as np, math
import common as K
from common import hexc, sm, mix, unit, MB, normals, sweep, frames
def rot(v,ax,a):v=np.asarray(v,float);ax=unit(ax);return v*math.cos(a)+np.cross(ax,v)*math.sin(a)+ax*(v@ax)[...,None]*(1-math.cos(a)) if v.ndim>1 else v*math.cos(a)+np.cross(ax,v)*math.sin(a)+ax*(v@ax)*(1-math.cos(a))
H=hexc
class Plant:
    def __init__(s,seed):s.m=MB();s.r=np.random.default_rng(seed)
    def tube(s,P,R,col,sides=8,sway=(0,0),ao=(1,1),ribs=0,ribd=.1,col2=None,ph=0.):
        P=np.asarray(P,float);R=np.asarray(R,float);V,N,F=sweep(P,R,sides);n=len(P);t=np.repeat(np.linspace(0,1,n),sides);a=np.tile(np.arange(sides),n)
        if ribs:k=1+ribd*np.where(a%2,1,-1);c=np.repeat(P,sides,0);V=c+(V-c)*k[:,None]
        N=normals(V,F);N=np.where(((N*(V-np.repeat(P,sides,0))).sum(1)<0)[:,None],-N,N);fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);F=np.where(((fn*N[F[:,0]]).sum(1)<0)[:,None],F[:,::-1],F)
        C=np.asarray(col,float);C=np.tile(C,(len(V),1)) if C.ndim==1 else np.repeat(C,sides,0)
        if col2 is not None:C=mix(C,col2,(a%2)*.6)
        s.m.add(V,N,C,F,np.stack([sway[0]+(sway[1]-sway[0])*t**1.5,np.full(len(V),ph),np.zeros(len(V)),ao[0]+(ao[1]-ao[0])*t],1))
    def leaf(s,p,d,n,L,W,col,tip=None,sway=.5,ph=0.,ao=1.,shape=(0,.8,1,.55,0),bend=0.,fold=.18,leafy=1.,up=.35,seg=None):
        """a flat blade along d, facing n"""
        d=unit(d);n=np.asarray(n,float);n=unit(n-d*n.dot(d));l=np.cross(d,n);k=len(shape);V=[];C=[];tip=col if tip is None else tip;A=[]
        for i,w in enumerate(shape):
            t=i/(k-1);c=p+d*L*t-n*bend*L*t*t
            if w<=1e-6:V.append(c);C.append(col*(1-t)+tip*t);A.append(t)
            else:
                V+=[c-l*W*w*.5+n*W*w*fold,c+l*W*w*.5+n*W*w*fold];C+=[col*(1-t)+tip*t]*2;A+=[t]*2
        F=[];i=0
        for q in range(k-1):
            a,b=shape[q]>1e-6,shape[q+1]>1e-6
            if a and b:F+=[[i,i+1,i+2],[i+1,i+3,i+2]];i+=2
            elif b:F+=[[i,i+2,i+1]];i+=1
            elif a:F+=[[i,i+1,i+2]];i+=2
        V=np.array(V);N=unit(n*(1-up)+np.array([0,1.,0])*up);A=np.array(A);s.m.add(V,np.tile(N,(len(V),1)),np.array(C),F,np.stack([sway*(.75+.25*A),np.full(len(V),ph),np.full(len(V),leafy),np.full(len(V),ao)*(.72+.28*A)],1))
    def frond(s,p,d,L,W,pairs,col,tip,rach,droop=.9,sway=(.1,.8),ph=0.,ao=1.,rise=.0,pin=(0,1,.7,0),pw=.20,vee=.35,taper=.75,start=.10,rr=.010,twice=False,curl=0.,lean=.35,lite=False):
        """a pinnate leaf: a drooping midrib with leaflets on both sides"""
        n=6 if lite else 9;d=unit(np.asarray(d,float));P=[np.asarray(p,float)];q=d.copy();st=L/(n-1);side=unit(np.cross(d,[0,1,0])+np.array([1e-4,0,0]))
        for i in range(n-1):q=unit(q+np.array([0,-1,0])*droop*st/L*2.0*(i/(n-1)+.25)+np.array([0,1,0])*rise*(1-i/(n-1))*.2);P.append(P[-1]+q*st)
        P=np.array(P);s.tube(P,np.linspace(rr,rr*.22,n)*1.,rach,3 if lite else 4,sway,(ao*.8,ao),ph=ph);T=unit(np.gradient(P,axis=0))
        for i in range(pairs):
            t=start+(1-start)*(i+.5)/pairs;x=t*(n-1);j=min(int(x),n-2);f=x-j;c=P[j]*(1-f)+P[j+1]*f;tg=unit(T[j]*(1-f)+T[j+1]*f);nn=unit(np.cross(side,tg));nn=nn if nn[1]>0 or abs(nn[1])<.05 else -nn
            e=min(1,(t-start)/.22+.35)*(1-max(0,(t-.45)/.55)**1.6*taper);l=W*e;g=1+s.r.uniform(-.10,.10);cc=col*g;ct=tip*g;sw=sway[0]+(sway[1]-sway[0])*t
            for z in(1,-1):
                dd=unit(side*z+tg*lean+nn*vee)
                if not twice:s.leaf(c,dd,nn,l,l*pw+.002,cc,ct,sw,ph,ao*(.70+.30*t),pin,.25,.12)
                else:
                    m=max(3,int(7*e));s.leaf(c,dd,nn,l,l*.05+.0015,rach,cc,sw,ph,ao*.9,(1,.6,0),.2,0)
                    for a in range(m):
                        u=(a+.6)/m;pp=c+dd*l*u-nn*.2*l*u*u;ll=l*.34*(1-u*.75)
                        for y in(1,-1):s.leaf(pp,unit(tg*y*.9+dd*.55),nn,ll,ll*.42,cc,ct,sw,ph,ao*(.70+.30*t),(.4,1,0),.1,.05)
    def out(s):
        V,N,C,F,X=s.m.out();return V,N,np.clip(C,0,1),F,np.clip(X,0,1)
def ring(k,r,o=0):return [(math.cos(o+i/k*2*math.pi),math.sin(o+i/k*2*math.pi)) for i in range(k)]
def cala(seed,h=1.):
    s=Plant(seed);r=s.r;n=17;lean=r.uniform(-.03,.03,2);pos=lambda t:np.array([lean[0]*t*t,t,lean[1]*t*t]);rad=lambda t:.040*(1-t)**.75+.004;P=[];R=[];C=[]
    for i in range(n): # a jointed, ribbed trunk that pinches at every node
        t0=(i/n)**1.0*.97;t1=((i+1)/n)*.97;g=H('#6f7a45') if i>5 else mix(H('#7c6a48'),H('#6f7a45'),np.array(i/6))
        for t,k,c in((t0+.002,.90,.55),(t0+.008,1.03,1.),(t1-.008,1.0,.96),(t1-.001,.92,.6)):P.append(pos(t));R.append(rad(t)*k);C.append(g*c)
    s.tube(P,R,np.array(C),14,(0,.35),(.62,1),ribs=1,ribd=.05)
    for i in range(6,n):
        t=(i/n)*.97;g=(1-t);L=.075+.27*g**.9*(1 if i>7 else .75);k=9 if i<13 else 7;o=r.uniform(0,6)
        for j,(cx,cz) in enumerate(ring(k,1,o)):
            d=unit(np.array([cx,.62+.5*t,cz]));p=pos(t)+np.array([cx,0,cz])*rad(t)*.8;ph=r.random();m=7;Q=[p]
            for a in range(m):d=unit(d+np.array([0,-.15 if a<3 else .10,0]));Q.append(Q[-1]+d*L/m)
            Q=np.array(Q);s.tube(Q,np.linspace(.0042,.0012,m+1),H('#7d8a4c'),4,(.15+t*.3,.6+t*.35),(.6,1),ph=ph);w=6 if L>.12 else 4
            for a in range(w):
                u=(a+1.1)/(w+.1)*m;b=min(int(u),m-1);f=u-b;c=Q[b]*(1-f)+Q[b+1]*f;ax=unit(Q[b+1]-Q[b]);e1=unit(np.cross(ax,[.3,.2,1]));e2=np.cross(ax,e1);ll=.036*(1-.45*a/w)*(.75+.6*g)
                for q in range(9):th=q/9*6.283+a;v=e1*math.cos(th)+e2*math.sin(th);s.leaf(c,unit(v+ax*.55),ax,ll,ll*.17,H('#8fa544')*r.uniform(.85,1.12),H('#c3cc6c'),.45+t*.4,ph,.62+.38*a/w,(.5,1,.0),.2,0)
    return s.out()
def conif(seed,tiers=15,h0=.22,spread=.30,droop=.25,rise=.25,col='#4c6b34',tip='#87a04a',bark='#6b4f38',tr=.030,twig=.34,flat=.15,top=.98,per=6,power=.85,umb=0,dense=13,buttress=1.25,barks=11):
    s=Plant(seed);r=s.r;lean=r.uniform(-.025,.025,2);pos=lambda t:np.array([lean[0]*t*t,t,lean[1]*t*t]);rad=lambda t:tr*((1-t)**.8*.93+.07)*(1+(buttress-1)*math.exp(-t*22));T=np.linspace(0,top,22)
    s.tube([pos(t) for t in T],[rad(t)*r.uniform(.96,1.05) for t in T],H(bark),barks,(0,.3),(.62,.85),ribs=1,ribd=.045,col2=H(bark)*.55);c0=H(col);c1=H(tip)
    for i in range(tiers):
        u=i/(tiers-1);t=h0+(top-h0)*u;L=spread*((1-u)**power*(.9 if not umb else 1)+.10)*(min(1,.55+u*4) if not umb else 1);k=per;o=r.uniform(0,6)
        for cx,cz in ring(k,1,o):
            L1=L*r.uniform(.82,1.12);d=unit(np.array([cx,rise+.5*u+r.uniform(-.06,.06),cz]));p=pos(t+r.uniform(-.012,.012));ph=r.random();m=6;Q=[p]
            for a in range(m):d=unit(d+np.array([0,(-droop if a<3 else droop*.55)*.55,0]));Q.append(Q[-1]+d*L1/m)
            Q=np.array(Q);s.tube(Q,np.linspace(.0062,.0014,m+1)*(L1/.25)**.5,H(bark)*.8,4,(.1+u*.2,.6+u*.3),(.5,.9),ph=ph);side=unit(np.cross(d,[0,1,0]));nt=max(5,int(dense*L1/spread+2))
            for a in range(nt):
                v=(a+.7)/nt;x=(.10+.90*v)*m;b=min(int(x),m-1);f=x-b;c=Q[b]*(1-f)+Q[b+1]*f;ax=unit(Q[b+1]-Q[b]);nn=unit(np.cross(side,ax));nn=nn if nn[1]>0 else -nn;l=L1*twig*(1-v*.62)*r.uniform(.85,1.15)
                for z in(1,-1):g=r.uniform(.82,1.14);dd=unit(side*z+ax*.75+nn*r.uniform(-flat,flat)+np.array([0,-.10,0]));s.leaf(c,dd,nn,l,l*.26+.004,c0*g,c1*g,.35+v*.5,ph,(.42+.58*v),(.35,1,.9,.6,0),.25,.16)
            s.leaf(Q[-2],unit(Q[-1]-Q[-3]),nn,L1*.24,.016,c0,c1,.9,ph,1.,(.4,1,.7,0),.1,.1)
    return s.out()
def giant(seed,h=1.,crown=.72,rt=.052):
    """a tall conifer with a bare trunk and a high crown"""
    s=Plant(seed);r=s.r;lean=r.uniform(-.02,.02,2);pos=lambda t:np.array([lean[0]*t*t,t,lean[1]*t*t]);rad=lambda t:rt*(1-t*.60)*(1+.55*math.exp(-t*24));T=np.linspace(0,.97,34);b=H('#7a5a42')
    s.tube([pos(t) for t in T],[rad(t)*r.uniform(.965,1.04) for t in T],np.array([b*r.uniform(.85,1.08) for _ in T]),18,(0,.12),(.60,.75),ribs=1,ribd=.06,col2=b*.45)
    for a in range(6):
        th=a/6*6.283+r.uniform(-.2,.2);v=np.array([math.cos(th),0,math.sin(th)]);s.tube([v*.030+[0,.075,0],v*.052+[0,.030,0],v*.085+[0,.008,0],v*.125+[0,-.014,0]],[.020,.017,.012,.006],b*.85,7,(0,0),(.65,.6))
    c0=H('#3f5f38');c1=H('#86a152')
    for i in range(15):
        u=i/14;t=crown+(.975-crown)*u;L=.20*(1-u**1.6*.72);k=6;o=r.uniform(0,6)
        for cx,cz in ring(k,1,o):
            d=unit(np.array([cx,.10+.9*u,cz]));p=pos(t);ph=r.random();m=6;L1=L*r.uniform(.8,1.15);Q=[p]
            for a in range(m):d=unit(d+np.array([0,-.10 if a<3 else .20,0]));Q.append(Q[-1]+d*L1/m)
            Q=np.array(Q);s.tube(Q,np.linspace(.0075,.0018,m+1),b*.8,5,(.12,.5),(.5,.9),ph=ph)
            for a in range(26):
                v=.20+.80*a/25;x=v*m;j=min(int(x),m-1);f=min(1,x-j);c=Q[j]*(1-f)+Q[j+1]*f;ax=unit(Q[j+1]-Q[j]);th=a*2.4;e1=unit(np.cross(ax,[0,1,.1]));e2=np.cross(ax,e1);dd=unit(ax*.8+e1*math.cos(th)+e2*math.sin(th)*.75+np.array([0,.2,0]));g=r.uniform(.8,1.15);l=.070*(1.1-.35*v);s.leaf(c,dd,e2,l,l*.16,c0*g,c1*g,.35+.3*v,ph,.45+.55*v,(.7,1,0),.15,.1)
    return s.out()
def fern(seed,k=11,col='#4f7a2c',tip='#95ae45',L=1.,twice=False,pairs=13,rise=1.5,droop=1.0,W=.20,pw=.30,age=0,lite=True):
    s=Plant(seed);r=s.r;c0=H(col);c1=H(tip);o=r.uniform(0,6)
    for i in range(k):
        th=o+i*2.399;e=.55+.9*(i/k);d=np.array([math.cos(th)*e,rise*(1.15-.6*i/k),math.sin(th)*e]);g=r.uniform(.84,1.12);s.frond([0,.0,0],d,L*r.uniform(.8,1.08),W*L,pairs,c0*g,c1*g,H('#7a7038'),droop*r.uniform(.8,1.2),(.05,.9),r.random(),.8+.2*i/k,pw=pw,twice=twice,rr=.0085*L,lite=lite,pin=(0,1,0) if lite else (0,1,.7,0))
    return s.out()
def treefern(seed,h=.62,k=15,col='#3f6c2c',tip='#86a83f',L=.46,trunk='#4a3626',W=.155,stilts=0,tr=.030):
    s=Plant(seed);r=s.r;ln=r.uniform(-.07,.07,2);pos=lambda t:np.array([ln[0]*t*t,h*t,ln[1]*t*t]);T=np.linspace(0,1,14);b=H(trunk);s.tube([pos(t) for t in T],[tr*(1.25-.55*t+.5*math.exp(-t*9))*r.uniform(.93,1.07) for t in T],np.array([b*r.uniform(.8,1.15) for _ in T]),11,(0,.25),(.6,.75),ribs=1,ribd=.09,col2=b*.5)
    for i in range(46):t=r.uniform(.12,.97);th=r.uniform(0,6.28);v=np.array([math.cos(th),0,math.sin(th)]);s.leaf(pos(t)+v*tr*.8,unit(v+np.array([0,-.9,0])),v,.055,.010,b*1.1,b*.6,.1,0,.7,(.6,1,0),.1,.2,0)
    for i in range(stilts):th=i/stilts*6.283+r.uniform(-.25,.25);v=np.array([math.cos(th),0,math.sin(th)]);y=r.uniform(.12,.30);a=r.uniform(.11,.19);s.tube([v*tr*.6+[0,y,0],v*a*.55+[0,y*.82,0],v*a*.9+[0,y*.42,0],v*a+[0,-.03,0]],[.011,.010,.009,.0075],b*.95,6,(0,0),(.7,.6))
    c0=H(col);c1=H(tip);top=pos(1.)
    for i in range(k):
        th=i*2.399+r.uniform(-.1,.1);e=i/k;d=np.array([math.cos(th),1.15-1.0*e,math.sin(th)]);g=r.uniform(.84,1.1);s.frond(top,d,L*r.uniform(.88,1.08),W,15,c0*g,c1*g,H('#6a5a30'),1.0+.5*e,(.25,1.),r.random(),.72+.28*(1-e),pw=.30,twice=True,rr=.0075,start=.12)
    for i in range(5):th=i*2.4;s.tube([top,top+np.array([math.cos(th)*.02,.07,math.sin(th)*.02]),top+np.array([math.cos(th)*.035,.095,math.sin(th)*.035])],[.007,.006,.004],H('#8a7a3c'),5,(.3,.4),(.9,1))
    return s.out()
def cycad(seed,h=.20,k=26,L=.40,col='#3c6433',tip='#7f9b4b',tr=.075):
    s=Plant(seed);r=s.r;T=np.linspace(0,1,9);b=H('#5d4a36');s.tube([[0,h*t,0] for t in T],[tr*(1.02-.25*abs(t-.45)**1.5*2) for t in T],b*.55,16,(0,0),(.6,.7))
    for i in range(130):t=(i+.5)/130;th=i*2.399;v=np.array([math.cos(th),0,math.sin(th)]);s.leaf(np.array([0,h*t*.98+.004,0])+v*tr*(.98-.25*abs(t-.45)**1.5*2),unit(v+np.array([0,.55,0])),np.array([0,1.,0]),.030,.028,b*r.uniform(.75,1.25),b*1.5,0,0,.55+.4*t,(.9,1,.5),.0,.25,0,up=.1)
    c0=H(col);c1=H(tip)
    for i in range(k):th=i*2.399;e=i/k;d=np.array([math.cos(th),1.75-1.75*e,math.sin(th)]);g=r.uniform(.86,1.1);s.frond([0,h*.96,0],d,L*r.uniform(.9,1.06),.085,19,c0*g,c1*g,H('#7d8246'),.55+.35*e,(.05,.65),r.random(),.70+.3*(1-e),pin=(.6,1,.8,0),pw=.17,vee=.45,taper=.72,rr=.0068,lean=.55)
    n=12 # a seed cone at the heart
    s.tube([[0,h*.95+.13*q/(n-1),0] for q in range(n)],[.026*math.sin(math.pi*(.12+.86*q/(n-1)))**.6 for q in range(n)],H('#b07a3c'),12,(0,.05),(.7,1),ribs=1,ribd=.12,col2=H('#7a4f26'));return s.out()
def broad(seed,h=.8,kind='ginkgo',col='#7f9d3c',tip='#c6c65a',bark='#77654d',lv=.036,n=1300,sp=.42,spots=None):
    """a branching tree with real leaves: ginkgo fans or magnolia blades"""
    s=Plant(seed);r=s.r;b=H(bark);ends=[]
    def limb(p,d,L,R,g,ph):
        m=6;Q=[np.array(p,float)]
        for a in range(m):d=unit(d+r.normal(size=3)*.10+np.array([0,.05,0]));Q.append(Q[-1]+d*L/m)
        s.tube(Q,np.linspace(R,R*.55,m+1),b*r.uniform(.85,1.1),9 if g==0 else 6,(.05+g*.12,.12+g*.16),(.6+.1*g,.75+.08*g),ribs=1 if g<2 else 0,ribd=.05,col2=b*.6 if g<2 else None,ph=ph)
        if g>=2:ends.append((np.array(Q),ph))
        if g<3:
            k=(5,4,3)[g];o=r.uniform(0,6)
            for q in range(k):
                t=.42+.58*(q+.6)/k if g else .40+.60*(q+.5)/k;x=t*m;j=min(int(x),m-1);c=Q[j]+(Q[j+1]-Q[j])*(x-j);th=o+q*2.399;e=unit(np.cross(d,[.31,.2,1.]));f=np.cross(d,e);dd=unit(d*.55+(e*math.cos(th)+f*math.sin(th))*.95+np.array([0,.18,0]));limb(c,dd,L*(sp if g==0 else .56)*r.uniform(.85,1.1),R*.55,g+1,r.random())
    limb([0,-.01,0],np.array([.03,1,.0]),h*.62,.030*h/.8,0,0.);c0=H(col);c1=H(tip);ce=np.array([0,h*.72,0]);tot=len(ends)
    for i in range(n):
        Q,ph=ends[i%tot];x=r.uniform(.15,1)*(len(Q)-1);j=min(int(x),len(Q)-2);p=Q[j]+(Q[j+1]-Q[j])*(x-j);v=unit(r.normal(size=3)+unit(p-ce)*.6+np.array([0,.25,0]));g=r.uniform(.8,1.15);nn=unit(np.array([0,1.,0])+r.normal(size=3)*.45);ao=.50+.50*min(1,np.linalg.norm((p-ce)*[1,1.1,1])/(h*.34))
        if kind=='ginkgo':s.leaf(p+v*lv*.4,v,nn,lv,lv*1.35,c0*g,c1*g,.8,ph,ao,(.08,.45,1.,.72),.15,.05)
        else:s.leaf(p,v,nn,lv*1.7,lv*.78,c0*g,c1*g,.7,ph,ao,(.15,.85,1,.62,0),.25,.14)
    s.ends=ends;return s
def magnolia(seed,h=.8,n=1050):
    s=broad(seed,h,'mag','#2f5a2b','#6f9440','#6d6153',.034,n,.46);r=s.r;pts=[]
    for Q,ph in s.ends:
        if r.random()<.62:pts.append((Q[-1],unit(Q[-1]-Q[-2]),ph))
    for p,d,ph in pts[:40]:flower(s,p,unit(d+np.array([0,.9,0])),.050*r.uniform(.8,1.15),r.uniform(.45,1.),ph)
    return s.out()
def flower(s,p,d,R,op,ph,petals=(6,6),sway=.7,seg=5,big=False):
    e1=unit(np.cross(d,[.2,.1,1.]));e2=np.cross(d,e1);w=H('#fbeee4');pk=H('#e59aa8');n=0
    for q,k in enumerate(petals):
        for i in range(k):
            th=(i+q*.5)/k*6.283;v=e1*math.cos(th)+e2*math.sin(th);a=op*(1.12-.45*q);dd=unit(d*math.cos(a)+v*math.sin(a));s.leaf(p+v*R*.10,dd,unit(d*math.sin(a)-v*math.cos(a)),R*(1.05-.14*q),R*.62,pk,w,sway,ph,.80+.2*(1-q*.4),(.35,.75,1,.95,.55,0) if big else (.4,1,.9,0),-.28,-.16,.8,up=.25)
    s.tube([p,p+d*R*.18,p+d*R*.40],[R*.12,R*.15,R*.05],np.array([H('#c9b24a'),H('#d8b944'),H('#8fa648')]),7,(sway,sway),(.8,1),ph=ph)
def palm(seed,h=.42,k=17,L=.24,col='#4b7a3a',tip='#93ab4c'):
    s=Plant(seed);r=s.r;ln=r.uniform(-.08,.08,2);pos=lambda t:np.array([ln[0]*t*t,h*t,ln[1]*t*t]);T=np.linspace(0,1,12);b=H('#7a674c');s.tube([pos(t) for t in T],[.028*(1.1-.25*t+.5*math.exp(-t*10))*(1.06 if q%2 else .94) for q,t in enumerate(T)],np.array([b*(1.05 if q%2 else .75) for q in range(12)]),11,(0,.3),(.6,.75));c0=H(col);c1=H(tip)
    for i in range(k):
        th=i*2.399;e=i/k;d=unit(np.array([math.cos(th),1.5-1.65*e,math.sin(th)]));ph=r.random();p0=pos(1.);l=L*r.uniform(.6,.85);Q=np.array([p0,p0+d*l*.5,p0+d*l-np.array([0,.02,0])]);s.tube(Q,[.0055,.0045,.0035],H('#7c8a48'),5,(.3,.6),(.7,.9),ph=ph);f=unit(Q[2]-Q[1]);side=unit(np.cross(f,[0,1,0]));nn=unit(np.cross(side,f));g=r.uniform(.85,1.12)
        for a in np.linspace(-1.9,1.9,23):dd=unit(f*math.cos(a)+side*math.sin(a)+nn*(.16*abs(math.sin(a))));s.leaf(Q[2],dd,nn,L*(.62+.12*math.cos(a)),.017,c0*g,c1*g,.75,ph,.68+.32*(1-e),(.25,.8,1,.7,0),.28,.28)
    return s.out()
def horse(seed,k=17,h=.5,col='#5b7f3a',wh=True):
    s=Plant(seed);r=s.r;g=H(col)
    for i in range(k):
        a=r.uniform(0,6.28);d=r.uniform(0,.13)**1;p=np.array([math.cos(a)*d,-.01,math.sin(a)*d]);H1=h*r.uniform(.55,1.05);ln=r.normal(size=2)*.05;n=7;P=[];R=[];C=[];ph=r.random();rr=.0068*r.uniform(.8,1.2)
        for q in range(n):
            for t,kk,c in((q/n+.01,.86,.42),(q/n+.03,1.05,1.),((q+1)/n-.015,1.,1.05)):P.append(p+[ln[0]*t*t,H1*t,ln[1]*t*t]);R.append(rr*kk*(1-.45*t));C.append(g*c)
        s.tube(P,R,np.array(C),6,(0,.7),(.6,1),ph=ph)
        if wh:
            for q in range(2,n):
                c=p+[ln[0]*(q/n)**2,H1*q/n,ln[1]*(q/n)**2]
                for z in range(8):th=z/8*6.283+q;v=np.array([math.cos(th),.75,math.sin(th)]);s.leaf(c,unit(v),np.array([0,1.,0]),.075*h*(1.6-q/n),.0045,g*1.1,H('#aebb5f'),.4+.4*q/n,ph,.8,(1,.8,0),-.2,.1)
        else:s.tube([P[-1],P[-1]+np.array([0,.02,0]),P[-1]+np.array([0,.045,0])],[.004,.0085,.002],H('#a5834a'),6,(.7,.7),(1,1),ph=ph)
    return s.out()
def pads(seed,k=8):
    s=Plant(seed);r=s.r;pts=[]
    for i in range(k*6):
        if len(pts)>=k:break
        a=r.uniform(0,6.28);d=.30*math.sqrt(r.random());R=r.uniform(.045,.082);p=np.array([math.cos(a)*d,.004+.0012*len(pts),math.sin(a)*d])
        if all(np.linalg.norm(p-q[0])>(R+q[1])*.92 for q in pts):pts.append((p,R))
    for p,R in pts:
        n=22;o=r.uniform(0,6);V=[p+[0,-.0015,0]];C=[H('#8fa857')];g=r.uniform(.85,1.1)
        for m,(f,y) in enumerate(((.55,.0008),(.94,.0025),(1.,.0045))):
            for i in range(n):th=o+(.10+i/(n-1)*(6.283-.20));V.append(p+[math.cos(th)*R*f,y,math.sin(th)*R*f]);C.append((H('#5d8a3e')*(.92+.16*(i%2)) if m<2 else H('#a67a4a'))*g)
        F=[[0,2+i,1+i] for i in range(n-1)]
        for m in range(2):
            for i in range(n-1):a=1+m*n+i;F+=[[a,a+1,a+n],[a+1,a+n+1,a+n]]
        s.m.add(np.array(V),np.array([0,1.,0]),np.array(C),F,(.0,r.random(),.5,1))
    for q in range(2):p,R=pts[q];flower(s,p+np.array([R*1.0,.012,R*.3]),np.array([.1,1.,.1]),.040,.75,.3,(8,7),.02)
    return s.out()
def litter(seed,k=24,cols=('#7a5a34','#9a7a44','#5b4426')):
    s=Plant(seed);r=s.r
    for _ in range(k):a=r.uniform(0,6.28);d=.22*math.sqrt(r.random());p=np.array([math.cos(a)*d,.004,math.sin(a)*d]);v=r.uniform(0,6.28);c=H(cols[r.integers(len(cols))]);s.leaf(p,np.array([math.cos(v),.05,math.sin(v)]),np.array([0,1.,0])+r.normal(size=3)*.25,r.uniform(.03,.06),r.uniform(.006,.016),c,c*1.3,0,0,.9,(.3,1,.7,0),.1,.2,.2)
    return s.out()
def log(seed,L=1.,R=.075):
    s=Plant(seed);r=s.r;b=H('#6c4d38');T=np.linspace(-.5,.5,22);P=[[t*L,R*.72+.012*math.sin(t*5),.03*math.sin(t*3.1)] for t in T];s.tube(P,[R*(1.05-.16*(t+.5))*r.uniform(.96,1.05)*(1+.5*math.exp(-(t+.5)*22)) for t in T],np.array([b*r.uniform(.8,1.15) for _ in T]),20,(0,0),(.8,.8),ribs=1,ribd=.055,col2=b*.45)
    for e,q in((0,1),(-1,-1)): # sawn-looking ends with rings of growth
        c=np.array(P[e]);R1=R*(1.55 if e==0 else .88);n=24;V=[c];C=[H('#8d5a3a')];F=[]
        for m in range(1,7):
            for i in range(n):th=i/n*6.283;V.append(c+[-(1 if e==0 else -1)*.002,math.cos(th)*R1*m/6*.98,math.sin(th)*R1*m/6*.98]);C.append(mix(H('#c99a62'),H('#7e5233'),np.array((m%2)*.75))*r.uniform(.9,1.08))
        for i in range(n):F.append([0,1+i,1+(i+1)%n])
        for m in range(5):
            for i in range(n):a=1+m*n+i;d=1+m*n+(i+1)%n;F+=[[a,a+n,d],[d,a+n,d+n]]
        s.m.add(np.array(V),np.array([-1. if e==0 else 1.,0,0]),np.array(C),F,(0,0,0,.95))
    for _ in range(3):t=r.uniform(-.2,.4);th=r.uniform(-.6,.9);v=np.array([.4,math.cos(th),math.sin(th)]);p=np.array([t*L,R*.8,0])+v*R*.6;s.tube([p,p+v*R*.9,p+v*R*1.5],[R*.28,R*.22,R*.17],b*.8,8,(0,0),(.8,.9))
    return s.out()
def rock(seed,col='#7d6f60',col2='#a5947d'):
    from skimage.measure import marching_cubes
    from noise import fbm
    r=np.random.default_rng(seed);ax=np.linspace(-1.25,1.25,30);G=np.stack(np.meshgrid(ax,ax,ax,indexing='ij'),-1);o=r.uniform(-9,9,3);pl=[(unit(r.normal(size=3)),r.uniform(.62,.95)) for _ in range(13)];d=np.linalg.norm(G*[1,1.35,1.1],axis=-1)-1
    for n,h in pl:d=np.maximum(d,G@n-h)
    P=G.reshape(-1,3);nz=K.nz(P+o,1.7,4,1.).reshape(d.shape);d=d-.20*nz;V,F,_,_=marching_cubes(d,0,spacing=(ax[1]-ax[0],)*3);V-=1.25;ob=K.add('r',V,F);K.decimate(ob,min(1,900/len(F)));V,N,F=K.read(ob);K.drop(ob);n=normals(V,F)
    if (n*V).sum()<0:F=F[:,::-1];n=-n
    f=K.nz(V+o,3.1,3,4.);C=mix(np.tile(H(col),(len(V),1)),H(col2),sm(-.2,.3,f+n[:,1]*.25));return V*[.1,.1,.1],n,np.clip(C,0,1),F,np.stack([np.zeros(len(V)),np.zeros(len(V)),np.zeros(len(V)),np.clip(.55+.45*sm(-.7,.3,V[:,1]),0,1)],1)
PL=dict(cala1=lambda:cala(1),
 walch=lambda:conif(3,17,.16,.25,.30,.32,'#53703a','#93a757','#7a5b3f',.026),
 arau1=lambda:giant(4),
 con1=lambda:conif(6,16,.34,.27,.22,.12,'#3b5d33','#7e9d4a','#6a4a34',.030,.36,.2),con2=lambda:conif(7,13,.44,.23,.10,.30,'#46683a','#8ba552','#72513a',.027,.38,.25,power=.6),
 redw=lambda:conif(8,20,.20,.20,.28,.10,'#4a7a33','#93b050','#8a5236',.036,.30,.12,power=1.0,buttress=1.7),
 fern1=lambda:fern(9,9,pairs=10,pw=.36),fern2=lambda:fern(10,8,'#5d8433','#a9b850',1.,False,12,1.2,1.1,.30,.24),fernh=lambda:fern(27,11,'#4f7f2f','#9dbb4a',1.,True,11,1.35,1.05,.26,lite=False),seedf=lambda:fern(11,7,'#6b7f35','#b3ad55',1.,False,8,1.6,.8,.24,.55),
 tfern=lambda:treefern(12),weich=lambda:treefern(13,.60,17,'#4d7338','#9aa94c',.44,'#5b4532',.165,9,.034),
 cycad1=lambda:cycad(14),cycad2=lambda:cycad(15,.12,22,.44,'#476c3a','#8fa552',.085),
 gink=lambda:broad(16,1.,'ginkgo',n=1500).out(),magn=lambda:magnolia(17,1.,1250),shrub=lambda:broad(18,1.,'leaf','#3d6a30','#86a044','#6a5844',.050,800,.55).out(),
 palm1=lambda:palm(19),horse1=lambda:horse(20),horse2=lambda:horse(21,20,.5,'#6a8a44',False),pads1=lambda:pads(22),litter1=lambda:litter(23),log1=lambda:log(24),rock1=lambda:rock(25),rock2=lambda:rock(26))
def bloom():
    s=Plant(30);p=np.array([0,0,0.]);s.tube([[0,-.5,.05],[0,-.2,.01],[0,-.02,0]],[.035,.03,.04],H('#6d6153'),8,(0,0),(.7,.9))
    for i in range(9):th=i*2.399;v=np.array([math.cos(th),-.05-.08*(i%3),math.sin(th)]);c=H('#2f5a2b')*(.9+.2*(i%2));s.leaf(np.array([0,-.06-.05*i,0]),v,np.array([0,1.,0]),1.55,.62,c,H('#5f8a3c'),.0,.0,.55+.1*(i%4),(.08,.34,.62,.82,.95,1,.99,.93,.82,.66,.46,.24,0),.20,.10,1.,up=.1)
    return s.out()
if __name__=='__main__':
    for k,f in PL.items():V,N,C,F,X=f();print(k,len(V),len(F),np.round(V.min(0),2),np.round(V.max(0),2));K.pack(k,V,N,C,F,X)
    V,N,C,F,X=bloom();K.pack('blooml',V,N,C,F,X)
    # one petal of the close-up flower, opened in the page: x across, y along
    nu,nv=15,25;g=[(a/(nu-1)*2-1,b/(nv-1)) for a in range(nu) for b in range(nv)];from scipy.interpolate import PchipInterpolator;w=PchipInterpolator([0,.12,.40,.68,.84,.93,.975,1],[.10,.15,.31,.385,.34,.24,.14,.012]);V=np.array([[u*w(t),t,.10*u*u*w(t)*2.2] for u,t in g]);F=K.gridF(nu,nv);N=normals(V,F);t=np.array([q[1] for q in g]);u=np.array([q[0] for q in g]);vn=.5+.5*np.cos(u*24);C=mix(mix(np.tile(H('#d97f95'),(len(V),1)),H('#fff4ea'),sm(.02,.55,t)),H('#eab9bd'),vn*.22*(1-t));K.pack('petal',V,N,np.clip(C,0,1),F,np.stack([t,u*.5+.5,np.ones(len(V))*.8,np.clip(.6+.5*t,0,1)],1));K.part('plants')
