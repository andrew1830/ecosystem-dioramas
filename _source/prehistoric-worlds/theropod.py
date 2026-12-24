"""Shared plan for the two-legged meat eaters: body curve, legs, arms, a skull and jaw drawn from their side profile, teeth, eyes, paint."""
from kit import *
class Skull:
    """rows: x, top, bottom, half width. Units: skull length = 1, jaw hinge at 0"""
    def __init__(s,b,fr,up,jaw,open_=16,e=2.5,ej=2.4,k=.012,jawk=.012,eye=(.24,.20,.036),fr_up=None,neckk=.05):
        s.b=b;s.fr=fr;s.up=np.array(up,float);s.jw=np.array(jaw,float);s.e=e;b.meta['open']=math.radians(open_)
        T=lambda R,bone:[(r[0],(r[1]+r[2])/2,0,(r[1]-r[2])/2,(r[1]-r[2])/2,r[3],bone) for r in R]
        b.spine(T(s.up,'head'),k=neckk,e=e,fr=fr,tag='skull')
        s.fj=Frame(fr.p,0,fr.k);s.fj.R=fr.R@rotm(0,0,math.radians(-open_));b.spine(T(s.jw,'jaw'),k=jawk,e=ej,grp=1,fr=s.fj,tag='jaw')
        ex,ey,er=eye;s.eye(ex,ey,er)
    def w(s,x,R=None):R=s.up if R is None else R;return np.interp(x,R[:,0],R[:,3])
    def side(s,x,y,R=None,e=None):
        R=s.up if R is None else R;e=e or s.e;t=np.interp(x,R[:,0],R[:,1]);b=np.interp(x,R[:,0],R[:,2]);w=np.interp(x,R[:,0],R[:,3]);q=np.clip(abs((y-(t+b)/2)/((t-b)/2)),0,.999);return w*(1-q**e)**(1/e)
    def eye(s,x,y,r):
        z=s.side(x,y)-r*.42;s.b.el((x,y,z+r*.55),(r*1.18,r*.95,r*.95),k=.012,op=-1,fr=s.fr,mirror=True)
        # lids and brow
        s.b.el((x-r*.1,y+r*1.02,z+r*.35),(r*1.7,r*.42,r*.85),k=.02,bone='head',fr=s.fr,mirror=True,rot=(0,0,-8));s.b.el((x,y-r*1.05,z+r*.22),(r*1.35,r*.32,r*.75),k=.02,bone='head',fr=s.fr,mirror=True)
        s.b.meta['eyes']=[[s.fr((x,y,sg*z)).tolist(),r*s.fr.k*1.02] for sg in(1,-1)];s.b.meta['pitch']=0;s.b.meta['look']=s.fr((.42,.05,0)).tolist();s.b.meta['hs']=s.fr.k*1.05
    def teeth(s,x0,x1,n,L,r=.012,low=(.2,.88,16,.6),col='#e6dcc0',tip='#f4eedd',inset=.84,lean=-.15,yo=.012,jit=.3,seed=1,flat=.6):
        g=np.random.default_rng(seed);b=s.b
        for i,x in enumerate(np.linspace(x0,x1,n)):
            l=L(x) if callable(L) else L;l*=1-jit*g.random()
            for sg in(1,-1):b.cone(s.fr((x,np.interp(x,s.up[:,0],s.up[:,2])+yo,sg*s.w(x)*inset)),s.fr.R@np.array([lean,-1,sg*.10]),l*s.fr.k,r*s.fr.k*(.7+.5*l/.08),'head',col,tip,bend=s.fr.R@np.array([-.22,0,0]),flat=flat,sides=5,n=3,gloss=.8)
        a,c,m,q=low
        for x in np.linspace(a,c,m):
            l=(L(x) if callable(L) else L)*q*(1-jit*g.random())
            for sg in(1,-1):b.cone(s.fj((x,np.interp(x,s.jw[:,0],s.jw[:,1])-yo,sg*s.w(x,s.jw)*(inset-.04))),s.fj.R@np.array([lean,1,sg*.06]),l*s.fj.k,r*s.fj.k*(.7+.5*l/.08),'jaw',col,tip,bend=s.fj.R@np.array([-.22,0,0]),flat=flat,sides=5,n=3,gloss=.8)
    def tongue(s,x0=.12,x1=.72,w=.05,y=None):
        T=[]
        for t in np.linspace(0,1,5):x=x0+(x1-x0)*t;T.append((x,(np.interp(x,s.jw[:,0],s.jw[:,1])+.004+.022*math.sin(math.pi*t) if y is None else y),0,.022*(1-.6*t),.03,w*(1-.55*t*t),'jaw'))
        s.b.spine(T,k=.01,grp=1,fr=s.fj,sub=3,tag='tongue')
    def mouth(s,V,N,C,X,pink='#b5605a',deep='#4a1518',lipw=.90):
        """pink where the skin faces into the mouth"""
        q=(V-s.fr.p)@s.fr.R/s.fr.k;n=N@s.fr.R;b=np.interp(q[:,0],s.up[:,0],s.up[:,2]);w=s.w(q[:,0]);hd=~s.b.isjaw if hasattr(s.b,'isjaw') else np.ones(len(V),bool)
        a=sm(-.25,-.65,n[:,1])*sm(b+.05,b+.012,q[:,1])*sm(w*lipw,w*(lipw-.10),abs(q[:,2]))*(q[:,0]>.0)*(q[:,0]<1.02)*hd
        q=(V-s.fj.p)@s.fj.R/s.fj.k;n=N@s.fj.R;t=np.interp(q[:,0],s.jw[:,0],s.jw[:,1]);wj=s.w(q[:,0],s.jw);c=sm(.25,.65,n[:,1])*sm(t-.05,t-.012,q[:,1])*sm(wj*lipw,wj*(lipw-.10),abs(q[:,2]))*(q[:,0]>.0)*(q[:,0]<1.02)*(~hd)
        m=np.maximum(a,c);dp=sm(.42,.12,q[:,0]);C=mix(C,mix(np.tile(hexc(pink),(len(V),1)),hexc(deep),dp),m);X[:,0]*=1-m*.9;X[:,1]=X[:,1]*(1-m)+.75*m;return C,X
def arm(b,z,sh,el,wr,rad,fingers=3,fl=.05,cl=.03,names='A',root='chest',claw='#1d1a16',fr=.010,spread=22,curl=-.5,k=.03,cr=.6):
    n=names;B=[b.bone(n+'1',sh,root),b.bone(n+'2',el,n+'1'),b.bone(n+'3',wr,n+'2')];L=lambda a,c,t:np.array(a)*(1-t)+np.array(c)*t;R=rad
    b.spine([(*sh,*R[0],B[0]),(*L(sh,el,.5),*R[1],B[0]),(*L(sh,el,.9),*R[2],B[0]),(*L(el,wr,.2),*R[2],B[1]),(*L(el,wr,.8),*R[3],B[1]),(*L(el,wr,1.12),*R[3],B[2])],k=k,tag=n)
    f=unit(np.array(wr)-np.array(el))
    for i in range(fingers):
        a=math.radians((i-(fingers-1)/2)*spread);d=unit(f+np.array([0,math.sin(a)*.0,0])+np.array([math.sin(a)*.8,curl*.4,0]));l=fl*(1,.95,.72)[i%3];p=np.array(wr)+f*fr*.4+np.array([math.sin(a)*fr*1.2,0,0]);m=p+d*l*.55;d2=unit(d+np.array([-.1,curl,0]));e=m+d2*l*.45
        b.spine([(*p,fr,fr,fr,B[2]),(*m,fr*.85,fr*.85,fr*.85,B[2]),(*e,fr*.7,fr*.7,fr*.7,B[2])],k=.008,tag=n);b.cone(e,d2,cl,fr*.68,B[2],claw,bend=(-.15,-.45,0),side=(0,0,1),flat=.8,sides=6,gloss=.6)
def bodybones(b,names,st):
    """names: bone at each station; pivots are where one bone hands over to the next, chained outward from the hip"""
    pass
