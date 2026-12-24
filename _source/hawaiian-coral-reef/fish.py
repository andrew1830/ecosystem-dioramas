"""The reef triggerfish and spectacled parrotfish in full detail, and the small fish that fill the water.
Fish face +x, up is +y, length 1 from snout to tail tip."""
from common import *
import cv2
from scipy.interpolate import PchipInterpolator, splprep, splev
from scipy.spatial import Delaunay
rng=np.random.default_rng(17)
AW,AH=2048,816;ATL=np.zeros((AH,AW,4),np.float32);ATL[...,3]=.75
HW,HH=2048,1888;HERO=np.zeros((HH,HW,4),np.float32);HERO[...,3]=.75 # the two close-up fish get their own, larger sheet
SS=2 # paint at twice the size, then shrink
def curve(P,n=90,closed=False):
    P=np.array(P,float)
    if closed:P=np.vstack([P,P[:1]])
    t,_=splprep(P.T,s=0,per=closed,k=min(3,len(P)-1));return np.array(splev(np.linspace(0,1,n),t)).T
class Paint:
    """a canvas addressed in fish units: u back from the snout, v up"""
    def __init__(s,rect,u0,u1,v0,v1,hero=False):
        s.rect=rect;s.T,s.tw,s.th=(HERO,HW,HH) if hero else (ATL,AW,AH);s.b=(u0,u1,v0,v1);x,y,w,h=rect;s.w,s.h=w*SS,h*SS;s.C=np.zeros((s.h,s.w,3),np.float32);s.H=np.zeros((s.h,s.w),np.float32)
        s.U,s.V=np.meshgrid(u0+(np.arange(s.w)+.5)/s.w*(u1-u0),v1-(np.arange(s.h)+.5)/s.h*(v1-v0));s.k=s.w/(u1-u0)
    def px(s,P):u0,u1,v0,v1=s.b;P=np.asarray(P,float);return np.stack([(P[:,0]-u0)/(u1-u0)*s.w,(v1-P[:,1])/(v1-v0)*s.h],1)
    def mask(s,P,soft=0,smooth=True,closed=True):
        Q=curve(P,160,True) if smooth else np.asarray(P,float);m=np.zeros((s.h,s.w),np.uint8);cv2.fillPoly(m,[np.int32(np.round(s.px(Q)*16))],255,cv2.LINE_AA,4);return s.blur(m,soft)
    def line(s,P,wd,soft=0,smooth=True,taper=False):
        Q=curve(P,120) if smooth and len(P)>2 else np.asarray(P,float);q=s.px(Q);m=np.zeros((s.h,s.w),np.uint8)
        for i in range(len(q)-1):
            t=i/(len(q)-1);w=wd*(1-abs(2*t-1)**4*.7 if taper else 1);cv2.line(m,tuple(np.int32(q[i]*16)),tuple(np.int32(q[i+1]*16)),255,max(1,int(round(w*s.k))),cv2.LINE_AA,4)
        return s.blur(m,soft)
    def blur(s,m,soft):
        m=m.astype(np.float32)/255;return cv2.GaussianBlur(m,(0,0),soft*s.k) if soft>0 else m
    def put(s,col,m,op=1):
        c=hexc(col) if isinstance(col,str) else np.asarray(col);m=(np.clip(m,0,1)*op)[...,None];s.C=s.C*(1-m)+c*m
    def noise(s,f,o=3,sd=0.,fy=None):
        q=np.stack([s.U.ravel()*f+sd,s.V.ravel()*(fy or f),np.full(s.U.size,sd*.7)],1);return nz(q,1.,o,0.).reshape(s.U.shape).astype(np.float32)
    def done(s):
        x,y,w,h=s.rect;c=cv2.resize(np.clip(s.C,0,1),(w,h),interpolation=cv2.INTER_AREA);a=cv2.resize(s.H,(w,h),interpolation=cv2.INTER_AREA);s.T[y:y+h,x:x+w,:3]=c;s.T[y:y+h,x:x+w,3]=.75+.25*np.clip(a,-1,1)
    def uv(s,u,v):
        u0,u1,v0,v1=s.b;x,y,w,h=s.rect;return np.stack([(x+(u-u0)/(u1-u0)*w)/s.tw,(y+(v1-v)/(v1-v0)*h)/s.th],1)
def pick(P):
    P=np.array(P,float);P=P[np.argsort(P[:,0])];_,i=np.unique(P[:,0],return_index=True);return PchipInterpolator(P[i,0],P[i,1])
def ringbody(top,bot,wid,u,K,pw,bump=None):
    """a body from its outline, its half-width and how lens-like it is"""
    a=np.arange(K)/K*2*np.pi;V=[]
    for x in u:
        t,b,w=top(x),bot(x),wid(x);yc,h=(t+b)/2,(t-b)/2;s,c=np.sin(a),np.cos(a);V.append(np.stack([np.full(K,x),yc+h*np.sign(s)*np.abs(s)**.94,w*np.sign(c)*np.abs(c)**pw],1))
    V=np.concatenate(V)
    if bump:V=bump(V)
    n=len(u);F=tube(n,K);e0,e1=len(V),len(V)+1;V=np.vstack([V,V[:K].mean(0),V[-K:].mean(0)]);j=np.arange(K);k=(j+1)%K;F=np.concatenate([F,np.stack([np.full(K,e0),k,j],1),np.stack([np.full(K,e1),(n-1)*K+j,(n-1)*K+k],1)])
    N=normals(V,F);c=V-np.array([0,0,0])
    if (N*np.stack([V[:,0]*0,V[:,1]-(top(np.clip(V[:,0],u[0],u[-1]))+bot(np.clip(V[:,0],u[0],u[-1])))/2,V[:,2]],1)).sum()<0:F=F[:,::-1];N=-N
    return V,N,F
def flip(V,N,F):
    """paint space runs snout to tail; the model faces +x"""
    V=V*[-1,1,1];N=N*[-1,1,1];return V,N,F[:,::-1]
def fin(B,T_,n,m,col,op,typ,lift=None,both=False):
    """a membrane between a base curve and an edge curve. aX: along the base, out along the ray, kind, opacity"""
    B=curve(B,n);T_=curve(T_,n);V=[];X=[];C=[]
    for i in range(n):
        for j in range(m):
            t=j/(m-1);p=B[i]*(1-t)+T_[i]*t;V.append([p[0],p[1],0 if lift is None else lift(i/(n-1),t)]);X.append([i/(n-1),t,typ,op(i/(n-1),t)]);C.append(col(i/(n-1),t))
    V=np.array(V);F=gridF(n,m);return V,normals(V,F),np.array(C),F,np.array(X)
lerp=lambda a,b,t:np.asarray(a)*(1-t)+np.asarray(b)*t
# ================= humuhumunukunukuapuaa, Rhinecanthus rectangulus =================
def Hq(P,s0=(50,190),ang=8.3,L=1005):
    a=math.radians(ang);P=np.array(P,float)-s0;return np.stack([(P[:,0]*math.cos(a)+P[:,1]*math.sin(a))/L,(P[:,0]*math.sin(a)-P[:,1]*math.cos(a))/L],1)
def humu():
    top=Hq([(48,186),(56,166),(72,150),(120,126),(200,90),(260,60),(300,46),(350,39),(420,41),(540,58),(620,80),(700,128),(780,198),(835,250),(866,274)]);bot=Hq([(48,196),(54,214),(70,232),(100,252),(180,305),(260,345),(350,372),(430,383),(520,387),(620,380),(700,368),(770,346),(830,340),(860,344)])
    T,B=pick(top),pick(bot);W=pick([(0,.012),(.02,.022),(.06,.030),(.14,.043),(.26,.060),(.40,.066),(.55,.057),(.68,.036),(.76,.022),(.82,.017)])
    P=Paint((0,0,2048,940),-.012,.835,-.205,.185,True);U,V=P.U,P.V;n=P.noise(9);nf=P.noise(38,3,5.)
    P.C[:]=hexc('#dccfd6');P.put('#d9a873',sm(-.02,.075,V-.02+.10*(U-.12)));P.put('#b98658',sm(.03,.12,V)*sm(.30,.10,U),.75);P.put('#f4f6fa',sm(-.015,-.075,V));P.put('#cfe2ea',sm(-.10,-.17,V),.55)
    back=P.mask(Hq([(330,20),(338,100),(352,150),(380,172),(430,205),(520,243),(600,288),(690,335),(770,340),(880,350),(880,240),(760,150),(620,40),(420,10)]),.002)
    P.put('#f0a322',back);P.put('#ffd93c',back*sm(.36,.26,U)*sm(.02,.12,V),.95);P.put('#b8703c',back*sm(.40,.66,U+.5*V),.85);P.put('#8a5a52',back*sm(.055,.0,T(np.clip(U,0,.82))-V)*sm(.34,.55,U),.7);P.put('#e98f10',back*sm(.10,-.02,V)*sm(.38,.55,U)*sm(.74,.6,U),.7)
    band=P.mask(Hq([(284,92),(288,120),(292,160),(302,210),(318,262),(345,310),(400,355),(455,392),(620,392),(740,350),(690,338),(600,290),(520,246),(430,207),(385,178),(352,152),(336,110),(338,80),(322,60),(300,62)]),.0012);P.put('#0c0a12',band);P.put('#1b2130',band*sm(-.02,.06,V)*sm(.27,.33,U),.5)
    pd=P.mask(Hq([(648,276),(720,268),(806,250),(838,256),(860,268),(856,344),(836,340),(776,338),(712,312)]),.0012,False);P.put('#17141b',pd)
    # rows of small spines on the tail base
    for r in range(4):
        for q in range(9):
            c=Hq([(700+q*17,287+r*13-q*1.0)])[0];g=np.exp(-(((U-c[0])/.0034)**2+((V-c[1])/.0022)**2));P.put('#4c4a55',g*pd,.9);P.H+=g*pd*.9
    ln=lambda p,w,c,o=1,s=.0006:P.put(c,P.line(Hq(p),w,s),o)
    ln([(262,62),(276,110),(288,150),(296,200),(306,250),(330,300),(376,345),(430,376)],.0125,'#a8dcff');ln([(268,66),(281,110),(292,150),(300,200),(311,250),(335,298),(380,342),(430,374)],.0045,'#4d9df0');ln([(252,66),(262,112),(272,152),(280,200),(284,232)],.0060,'#e8c35a',.8)
    ln([(380,172),(430,205),(480,226),(527,240)],.0100,'#dff0ff');ln([(527,240),(600,286),(690,332),(748,346)],.0092,'#f7ee54');ln([(527,240),(620,240),(700,232),(794,217)],.0088,'#f7ee54');ln([(812,250),(770,262),(720,268),(650,276)],.0078,'#f7ee54');ln([(650,276),(700,302),(775,336)],.0074,'#f7ee54')
    P.put('#f3e04e',P.line(Hq([(862,272),(846,290),(840,318),(846,346)]),.0135,.0008))
    # bars over the top of the head, lips, and the red mark at the pectoral fin
    for q,(a,b,c) in enumerate([((262,40),(284,76),(300,96)),((290,34),(302,66),(312,90)),((318,30),(320,62),(324,90)),((344,30),(336,66),(334,96))]):ln([a,b,c],.0118,['#5fa9e6','#4d97d8','#4d97d8','#8fd0ff'][q],.92)
    P.put('#6fc0f7',P.line(Hq([(86,142),(74,160),(68,186),(74,206)]),.0135,.0010));P.put('#d9b7c4',P.mask(Hq([(40,150),(66,150),(62,186),(68,216),(84,244),(40,240)]),.0012),.9)
    P.put('#ff3a1c',P.line(Hq([(352,256),(366,272),(368,294),(358,312)]),.0145,.0008));P.put('#7a0f0a',P.line(Hq([(346,262),(356,282),(350,308)]),.004,.0006))
    P.put('#caa07a',sm(.0,.25,n)*(1-band)*(1-pd),.16);P.C*=(1+.10*nf[...,None])
    # diamond scale plates
    q=1/.0112;g1=np.abs(((U*.80+V)*q)%1-.5)*2;g2=np.abs(((U*.80-V)*q)%1-.5)*2;sc=np.minimum(sm(.0,.34,g1),sm(.0,.34,g2));P.H+=(sc-.8)*.42*sm(.04,.18,U)*(.35+.65*np.maximum(back,band));P.C*=(1-.105*(1-sc)*sm(.02,.12,U)*(.45+.55*np.maximum(back,band)))[...,None]
    gill=P.line(Hq([(376,226),(382,250),(388,276)]),.0035,.0008);P.put('#000000',gill,.8);P.done()
    u=np.concatenate([np.linspace(.001,.03,9),np.linspace(.036,.22,30),np.linspace(.228,.815,62)]);e=Hq([(310,104)])[0]
    def bump(Q):
        d=np.hypot(Q[:,0]-e[0],Q[:,1]-e[1]);Q=Q.copy();sg=np.sign(Q[:,2]);Q[:,2]+=sg*(.0095*np.exp(-(d/.030)**2)-.0060*np.exp(-(d/.013)**2))*(np.abs(Q[:,2])>.006);return Q
    Vv,N,F=ringbody(T,B,W,u,44,.80,bump);uv=P.uv(Vv[:,0],Vv[:,1]);s=np.clip((Vv[:,0]-.30)/.55,0,1);Vv,N,F=flip(Vv,N,F);pack('humu',Vv,N,[1,1,1],F,np.stack([s,s*0,s*0,s*0+1],1),uv)
    f=MB();dk,gy,or_=hexc('#3b2f31'),hexc('#8d97a5'),hexc('#c98a62')
    D=[fin(Hq([(596,70),(650,96),(720,146),(790,210),(846,262)]),Hq([(690,12),(745,30),(800,70),(850,140),(868,222)]),26,8,lambda i,t:lerp(or_,gy,min(1,t*2.2))*(1.25-.35*t),lambda i,t:.86-.46*t,.25),
       fin(Hq([(640,382),(700,372),(760,350),(836,342)]),Hq([(716,462),(772,462),(822,432),(858,372)]),24,8,lambda i,t:lerp(hexc('#c9b6a6'),gy,min(1,t*2.2))*(1.25-.3*t),lambda i,t:.84-.46*t,.5),
       fin(Hq([(858,270),(850,288),(846,308),(848,328),(854,346)]),Hq([(1004,196),(1040,252),(1050,316),(1022,392),(944,486)]),25,11,lambda i,t:lerp(hexc('#b0705c'),hexc('#8794ab'),min(1,t*1.7))*(1.18-.25*t),lambda i,t:.97-.45*t,1.)]
    for v_,n_,c_,f_,x_ in D:f.add(*(lambda a,b,c:(a,b,c_,c,x_))(*flip(v_,n_,f_)))
    pack('humu_fins',*f.out())
    # pectoral: hinge at the origin, blade trailing back (-x) in its own plane
    v_,n_,c_,f_,x_=fin([(0,.020),(.003,0),(0,-.020)],[(.066,.046),(.090,.004),(.066,-.044)],13,7,lambda i,t:lerp(hexc('#f0d48a'),hexc('#cfd8dc'),t),lambda i,t:.70-.35*t,0.,lift=lambda i,t:.010*math.sin(t*2.6));v_,n_,f_=flip(v_,n_,f_);pack('humu_pec',v_,n_,c_,f_,x_)
    # the trigger: a stout front spine and the smaller one that locks it; hinge at the origin, pointing up
    for nm,L,r in(('spine1',.135,.0150),('spine2',.080,.0098)):
        t=np.linspace(0,1,16);Pp=np.stack([-.012*t**2,t*L,t*0],1);R=r*(1-.86*t**1.25);v_,n_,f_=sweep(Pp,R,10);an=np.tile(np.arange(10)/10*2*np.pi,16);tt=np.repeat(t,10);fr=n_[:,0]>.6;v_[:,0]+=np.where(fr,.0022*np.abs(np.sin(tt*46))*(1-tt),0);c=mix(np.tile(hexc('#5a3322'),(160,1)),hexc('#e8a868'),sm(.05,.8,tt))*(.80+.20*np.abs(np.sin(tt*46)))[:,None];pack(nm,v_,normals(v_,f_)*np.sign((normals(v_,f_)*n_).sum()),c,f_,[0,0,0,1])
    META['humu']=dict(eye=[-float(e[0]),float(e[1]),round(float(W(e[0]))+.0005,4)],pec=[-float(Hq([(360,284)])[0][0]),float(Hq([(360,284)])[0][1]),round(float(W(.31))*.97,4)],sp=[-float(Hq([(352,40)])[0][0]),float(Hq([(352,44)])[0][1])],sp2=[-float(Hq([(388,41)])[0][0]),float(Hq([(388,46)])[0][1])],sp3=[-float(Hq([(470,50)])[0][0]),float(Hq([(470,52)])[0][1])],mouth=[0,float((T(.004)+B(.004))/2)],keel=[-float(.52),float(B(.52))])
humu()
# ================= spectacled parrotfish, terminal male, Chlorurus perspicillatus =================
def Uq(P,s0=(8,300),ang=2.0,L=1062):return Hq(P,s0,ang,L)
def uhu():
    top=Uq([(8,286),(14,262),(28,240),(48,220),(80,200),(120,180),(170,157),(235,136),(310,128),(400,133),(500,152),(600,183),(700,222),(760,246),(800,254),(850,250)]);bot=Uq([(8,306),(16,334),(34,352),(70,372),(130,398),(215,424),(300,438),(400,447),(500,446),(600,436),(700,408),(770,386),(820,380),(866,384)])
    T,B=pick(top),pick(bot);W=pick([(0,.022),(.02,.042),(.06,.058),(.13,.070),(.24,.079),(.38,.082),(.52,.072),(.66,.046),(.76,.027),(.82,.021)])
    P=Paint((0,948,2048,940),-.012,.835,-.180,.180,True);U,V=P.U,P.V;n=P.noise(8,4,2.);nf=P.noise(46,3,9.);tp=T(np.clip(U,0,.82));bt=B(np.clip(U,0,.82));h=(V-bt)/(tp-bt+1e-6)
    P.C[:]=hexc('#2a90ae');P.put('#1b6d92',sm(.55,.10,h),.75);P.put('#31b9cf',sm(.45,.80,U)*sm(.1,.5,h),.75);P.put('#6c668f',sm(.40,.17,U+.10*(h-.5)+.06*n),.90);P.put('#85647a',sm(.30,.10,np.hypot((U-.19)*1.0,(h-.72)*.22))*.75);P.put('#5b6fa8',sm(.30,.0,h)*sm(.36,.2,U),.7);P.put('#caa04a',sm(.16,.02,h)*sm(.28,.36,U)*sm(.58,.46,U),.7)
    # overlapping scales, free edge toward the tail
    sx,sy=.0268,.0262;rot=.10;X=(U*math.cos(rot)+V*math.sin(rot))/sx;Y=(-U*math.sin(rot)+V*math.cos(rot))/sy;best=np.full(U.shape,1e9,np.float32);ed=np.zeros(U.shape,np.float32)
    for k in range(-2,3):
        j=np.floor(Y)+k
        for m in range(-2,2):
            i=np.floor(X-.5*(j%2))+m;cx=i+.5*(j%2);d=np.hypot((X-cx)*.80,(Y-j-.5)*1.03);r=1.06;on=(d<r)&(cx<best);best=np.where(on,cx,best);ed=np.where(on,d/r,ed)
    sc=sm(.05,.22,U-.10*sm(.40,.12,h));grow=sm(.10,.46,U);edge=sm(.80,.95,ed)*sc;P.put('#8c4a45',edge*(1-sm(.80,.86,U)),.35+.0);P.C=P.C*(1-(edge*grow*.55)[...,None])+hexc('#a0564c')*(edge*grow*.55)[...,None]
    P.put('#4fd3e0',sm(.60,.15,ed)*grow*sm(.15,.6,h),.42);P.put('#0f4f72',sm(.55,.80,ed)*(1-edge)*grow*sm(.7,.2,h),.35);P.H+=-.80*sm(.88,1.0,ed)*sc*(.45+.55*grow)
    bk=sm(.060,.034,tp-V+.012*np.sin(U*150)*.3)*sm(.055,.10,U)*sm(.85,.78,U);P.put('#22bfe6',bk);P.put('#6fe6f8',bk*sm(.03,.0,tp-V),.6);P.put('#b0704c',P.line(np.stack([np.linspace(.10,.42,30),T(np.linspace(.10,.42,30))-.052+.004*np.sin(np.linspace(0,60,30))],1),.0065,.0016)*sm(.44,.36,U),.85)
    # the face: dark spectacle bar edged in blue, blue lips, green at the gill
    hd=P.mask(Uq([(-10,300),(10,240),(70,196),(110,200),(116,260),(130,330),(120,400),(40,380),(0,330)]),.012);P.put('#a893b4',hd,.85);P.put('#d9bccb',P.mask(Uq([(-10,300),(0,250),(32,226),(40,270),(52,310),(40,330),(0,325)]),.006),.9)
    bar=[(40,222),(37,250),(42,278),(54,304),(72,334),(86,342),(95,332),(82,310),(66,284),(57,256),(58,226)];P.put('#1f86f0',P.mask(Uq(bar),.0006)*0+P.line(Uq(bar+[bar[0]]),.0085,.0008));P.put('#17545e',P.mask(Uq(bar),.0010))
    for a,w in(([(88,184),(80,214),(78,240),(86,268)],.0062),([(112,176),(104,200),(100,222)],.0045),([(126,318),(142,326),(158,338)],.0055),([(76,366),(104,368),(132,362),(158,352),(170,348)],.0060),([(172,346),(176,368),(184,392)],.0050),([(60,376),(90,388),(120,394)],.0040)):P.put('#2a8cff',P.line(Uq(a),w,.0009,taper=True))
    P.put('#2f8dff',P.line(Uq([(10,322),(26,336),(44,344),(66,354),(84,366)]),.0130,.0012));P.put('#2f8dff',P.line(Uq([(4,300),(12,306),(28,318),(46,326)]),.0085,.0010),.8)
    P.put('#2ea84c',P.mask(Uq([(236,328),(256,322),(252,348),(230,376),(212,390),(208,374),(222,352)]),.0016));P.put('#1b7f3c',P.line(Uq([(230,334),(218,356),(208,382)]),.004,.0012),.8);op=P.line(Uq([(236,250),(256,300),(258,330),(236,372),(206,400)]),.0030,.0010);P.put('#33304a',op,.55);P.H-=op*.8
    for _ in range(150):
        u_=rng.normal(.185,.05);v_=rng.normal(.02,.045);r=rng.uniform(.0011,.0024);P.put('#a0523f',np.exp(-(((U-u_)/r)**2+((V-v_)/r)**2)),.55)
    l_=P.C.mean(-1,keepdims=True);P.C=np.clip(l_+(P.C-l_)*1.22,0,1)*.80;P.C*=(1+.09*nf[...,None]);P.done()
    u=np.concatenate([[.0012,.004,.009,.016,.024],np.linspace(.034,.22,26),np.linspace(.228,.822,58)]);e=Uq([(101,297)])[0]
    def bump(Q):
        d=np.hypot(Q[:,0]-e[0],Q[:,1]-e[1]);Q=Q.copy();sg=np.sign(Q[:,2]);Q[:,2]+=sg*(.0065*np.exp(-(d/.030)**2)-.0045*np.exp(-(d/.013)**2))*(np.abs(Q[:,2])>.01);return Q
    Vv,N,F=ringbody(T,B,W,u,48,.94,bump);uv=P.uv(Vv[:,0],Vv[:,1]);s=np.clip((Vv[:,0]-.25)/.60,0,1);Vv,N,F=flip(Vv,N,F);pack('uhu',Vv,N,[1,1,1],F,np.stack([s,s*0,s*0,s*0+1],1),uv)
    bl,tq,og,yl=hexc('#1f8cf0'),hexc('#23bfe0'),hexc('#d2683c'),hexc('#e8a62c');f=MB()
    def dcol(i,t):return lerp(tq,og,ss1(.10,.24,t)) if t<.66 else lerp(og,lerp(bl,tq,.35),ss1(.66,.78,t))
    ss1=lambda a,b,x:float(np.clip((x-a)/(b-a),0,1))**2*(3-2*float(np.clip((x-a)/(b-a),0,1)))
    D=[fin(Uq([(222,142),(310,134),(400,139),(500,158),(600,189),(700,228),(764,256)]),Uq([(262,106),(345,99),(450,112),(555,146),(655,186),(735,232),(790,288)]),34,9,dcol,lambda i,t:.98-.10*t,.25),
       fin(Uq([(590,432),(660,418),(730,396),(790,380)]),Uq([(612,446),(700,452),(770,438),(832,404)]),20,8,lambda i,t:lerp(hexc('#1a4e86'),og*.7,ss1(.15,.35,t)) if t<.6 else lerp(og*.7,bl,ss1(.6,.75,t)),lambda i,t:.97-.08*t,.5),
       fin(Uq([(842,248),(852,282),(858,316),(862,350),(862,386)]),Uq([(1000,192),(1022,252),(1030,316),(1052,386),(1086,452)]),27,12,lambda i,t:lerp(lerp(hexc('#1f93ba'),hexc('#74cfee'),min(1,t*1.25)),bl,ss1(.86,.97,abs(2*i-1)))*(1.0+.10*math.sin(i*66)*t),lambda i,t:.98-.12*t,1.)]
    for v_,n_,c_,f_,x_ in D:f.add(*(lambda a,b,c:(a,b,c_,c,x_))(*flip(v_,n_,f_)))
    for s_ in(-1,1): # pelvic fins, folded back under the belly
        v_,n_,c_,f_,x_=fin(Uq([(352,440),(372,444),(394,446)]),Uq([(468,494),(500,470),(486,452)]),9,7,lambda i,t:lerp(yl,bl,ss1(.2,.7,t)*(.4+.6*(i<.4))+.1),lambda i,t:.96-.1*t,.6,lift=lambda i,t:s_*(.030+.030*t));f.add(*(lambda a,b,c:(a,b,c_,c,x_))(*flip(v_,n_,f_)))
    pack('uhu_fins',*f.out())
    v_,n_,c_,f_,x_=fin([(0,.026),(.004,.004),(0,-.022)],[(.112,.060),(.140,.012),(.092,-.046)],17,9,lambda i,t:lerp(hexc('#1e90f0'),lerp(hexc('#b9c6c4'),hexc('#59717c'),t),ss1(.05,.22,i)),lambda i,t:(.95 if i<.16 else .62)-.28*t,0.,lift=lambda i,t:.016*math.sin(t*2.7));v_,n_,f_=flip(v_,n_,f_);pack('uhu_pec',v_,n_,c_,f_,x_)
    # the beak: fused teeth, upper and lower halves that open; hinge at the origin
    for nm,sg in(('beak_up',1),('beak_lo',-1)):
        k=34;an=np.linspace(-1.75,1.75,k);m=12;Vq=[];Cq=[];Nq=[]
        for i in range(k):
            for j in range(m):
                t=j/(m-1);th=t*1.30;ser=.0009*abs(math.sin(an[i]*9))*(t<.08);d=np.array([math.cos(an[i])*math.cos(th)*(1.12 if abs(an[i])<1.57 else 1.),sg*math.sin(th),math.sin(an[i])*math.cos(th)]);Vq.append(d*[.0215,.0195,.0215]+[0,sg*ser,0]);Nq.append(unit(d/np.array([.0215,.0195,.0215])));Cq.append(lerp(hexc('#fcfcf6'),hexc('#a9dcec'),ss1(.35,.95,t))*(.965+.035*math.cos(an[i]*30)))
        Vq,Nq=np.array(Vq),np.array(Nq);F=gridF(k,m);f_=np.cross(Vq[F[:,1]]-Vq[F[:,0]],Vq[F[:,2]]-Vq[F[:,0]])
        if (f_*Nq[F[:,0]]).sum()<0:F=F[:,::-1]
        In=Vq*.80;pack(nm,np.vstack([Vq,In]),np.vstack([Nq,-Nq]),np.vstack([np.array(Cq),np.array(Cq)*.40]),np.vstack([F,F[:,::-1]+len(Vq)]),[0,0,0,1])
    META['uhu']=dict(eye=[-float(e[0]),float(e[1]),round(float(W(e[0]))+.0005,4)],pec=[-float(Uq([(248,372)])[0][0]),float(Uq([(248,372)])[0][1]),round(float(W(.23))*.93,4)],mouth=[-.030,float(Uq([(20,326)])[0][1])],vent=[-float(Uq([(585,436)])[0][0]),float(Uq([(585,436)])[0][1])])
uhu()
# ================= small fish: a silhouette, inflated =================
def inflate(name,poly,thick,rect,paint,n=34,L=None,s0=None,wave=None):
    P=curve(poly,220,True) if not isinstance(poly,np.ndarray) else poly;s0=s0 or P[np.argmin(P[:,0])];L=L or np.ptp(P[:,0]);P=(P-s0)/L*[1,-1]
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];h=1.0/n;k=int(d[-1]/h);Bq=np.stack([np.interp(np.linspace(0,d[-1],k,endpoint=False),d,P[:,i]) for i in(0,1)],1)
    lo,hi=P.min(0),P.max(0);G=np.array([(x+(h*.5 if j%2 else 0),y) for j,y in enumerate(np.arange(lo[1],hi[1],h*.87)) for x in np.arange(lo[0],hi[0],h)]);c=np.float32(Bq.reshape(-1,1,2)*4096)
    dist=lambda q:np.array([cv2.pointPolygonTest(c,(float(a*4096),float(b*4096)),True)/4096 for a,b in q]);G=G[dist(G)>h*.55];Q=np.vstack([Bq,G]);D=Delaunay(Q).simplices;D=D[dist(Q[D].mean(1))>1e-5]
    e1,e2=Q[D[:,1]]-Q[D[:,0]],Q[D[:,2]]-Q[D[:,0]];ar=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0];D=D[np.abs(ar)>1e-8];ar=ar[np.abs(ar)>1e-8];D[ar<0]=D[ar<0][:,::-1]
    m=len(Bq);dd=np.clip(dist(Q),0,None);z=thick(Q[:,0],Q[:,1])*np.sqrt(np.clip(dd/.05,0,1))+.0032*np.clip(dd/.012,0,1);z[:m]=0;nq=len(Q);b=np.r_[np.arange(m),np.arange(nq-m)+nq];Vv=np.vstack([np.column_stack([Q,z]),np.column_stack([Q[m:],-z[m:]])]);F=np.vstack([D,b[D][:,::-1]])
    v0,v1=lo[1]-.02,hi[1]+.02;Pq=Paint(rect,-.02,hi[0]+.02,v0,v1);paint(Pq);Pq.done();uv=Pq.uv(Vv[:,0],Vv[:,1]);s=np.clip((Vv[:,0]-.35)/.65,0,1);N=normals(Vv,F)
    e=np.roll(Bq,-1,0)-np.roll(Bq,1,0);o=unit(np.column_stack([e[:,1],-e[:,0],e[:,0]*0]));sg=np.sign((o[:,:2]*(Bq-Bq.mean(0))).sum(1).mean());N[:m]=o*sg;bad=np.linalg.norm(N,axis=1)<.5;N[bad]=[0,0,1];Vv,N,F=flip(Vv,N,F);pack(name,Vv,N,[1,1,1],F,np.stack([s,s*0,s*0,s*0+1],1),uv);return s0,L
def rays(P,mask,c,ox,oy,k,op=.35):
    a=np.arctan2(P.V-oy,P.U-ox);P.put(c,mask*sm(.35,.95,np.cos(a*k)),op);P.H+=mask*np.cos(a*k)*.35
tq=lambda p:(np.array(p,float)-[85,380])/790*[1,-1]
TANG=[(85,380),(95,358),(130,345),(165,305),(200,235),(240,180),(285,128),(296,86),(330,42),(380,12),(440,-2),(520,4),(590,46),(640,112),(680,190),(700,268),(694,334),(722,352),(764,345),(820,312),(874,284),(862,382),(852,506),(800,476),(746,440),(712,430),(690,440),(702,512),(662,600),(600,660),(530,680),(480,664),(430,620),(396,572),(380,550),(330,546),(270,525),(215,480),(175,425),(150,405),(110,402),(88,391)]
def ptang(P):
    body=P.mask(tq([(85,380),(130,345),(200,235),(285,130),(420,140),(540,195),(640,295),(700,350),(760,350),(760,440),(700,430),(620,470),(500,540),(385,552),(270,525),(150,405)]),.004);P.C[:]=hexc('#f5bd08');P.put('#e3a200',1-body,.75);P.put('#ffd61f',body*sm(.15,.0,np.abs(P.V+.02)),.55);P.put('#d99500',body*sm(.10,.30,P.V),.45);rays(P,1-body,'#c98a00',.35,-.05,95,.45)
    P.put('#ffffff',P.line(tq([(640,384),(690,386)]),.014,.002),.95);P.put('#c98f00',P.line(tq([(300,300),(290,360),(240,400)]),.006,.003),.5);P.put('#b07a00',P.line(tq([(140,396),(180,385),(210,370)]),.005,.002),.5);P.put('#fff0b0',P.mask(tq([(208,262),(234,234),(262,262),(234,290)]),.002),.9);P.put('#0a0806',P.mask(tq([(216,262),(234,244),(254,262),(234,282)]),.0015));P.put('#ffffff',P.mask(tq([(224,254),(231,249),(236,255),(229,261)]),.001),.9)
inflate('tang',TANG,lambda x,y:.066*np.sqrt(np.clip(1-((x-.42)/.46)**2-((y-.01)/.31)**2,0,1))+.012*np.clip(1-np.abs(y)/.05,0,1)*(x>.6),(0,0,900,810),ptang,L=790,s0=(85,380))
MAN=[(0,55),(8,46),(20,36),(36,27),(52,22),(70,21),(88,24),(104,30),(116,40),(124,45),(134,42),(150,30),(146,52),(150,76),(134,62),(124,60),(112,68),(98,78),(80,84),(62,85),(44,80),(26,71),(10,62)]
mq=lambda p:(np.array(p,float)-[0,55])/150*[1,-1]
def pman(P):
    U,V=P.U,P.V;P.C[:]=hexc('#e9f0e2');P.put('#cfd98a',sm(.0,.17,V),.8);P.put('#ffffff',sm(-.05,-.16,V),.8)
    for x,w in((.125,.018),(.265,.022),(.405,.022),(.545,.021),(.680,.019),(.800,.016)):P.put('#15130f',sm(w,w*.55,np.abs(U-x-.10*(V+.01)**2-.02*V))*(sm(-.20,-.10,V) if x<.7 else 1))
    P.put('#0a0806',np.exp(-(((U-.135)/.016)**2+((V-.055)/.016)**2)**2));P.put('#ffffff',np.exp(-(((U-.130)/.005)**2+((V-.060)/.005)**2)))
inflate('manini',MAN,lambda x,y:.062*np.sqrt(np.clip(1-((x-.42)/.46)**2-((y)/.215)**2,0,1))+.010*np.clip(1-np.abs(y)/.05,0,1)*(x>.6),(908,0,560,316),pman,n=32,L=150,s0=(0,55))
IDOL=[(0,60),(3,56),(12,50),(20,40),(25,27),(31,15),(37,4),(46,-8),(62,-20),(84,-29),(112,-33),(140,-30),(112,-30),(86,-24),(66,-13),(54,1),(55,8),(63,17),(73,31),(80,44),(84,51),(92,49),(103,42),(100,57),(103,74),(92,65),(84,62),(80,70),(71,85),(61,99),(53,109),(48,100),(38,88),(28,79),(18,71),(8,65)]
iq=lambda p:(np.array(p,float)-[0,60])/104*[1,-1]
def pidol(P):
    U,V=P.U,P.V;P.C[:]=hexc('#fbf7e6');P.put('#ffd92e',sm(.40,.62,U+.25*V),.95);P.put('#ffffff',sm(.42,.75,V))
    P.put('#0d0b0c',P.mask(iq([(21,38),(27,22),(33,11),(40,18),(37,34),(35,52),(38,72),(46,92),(48,102),(36,89),(24,77),(20,58)]),.004));P.put('#0d0b0c',P.mask(iq([(55,14),(64,17),(73,31),(79,43),(78,70),(70,86),(60,101),(56,98),(62,82),(66,62),(64,40)]),.004));P.put('#ffd92e',P.mask(iq([(74,34),(81,45),(83,56),(80,69),(75,78),(77,60)]),.004))
    P.put('#0d0b0c',P.mask(iq([(85,51),(104,41),(101,57),(104,75),(85,63)]),.003));P.put('#ffffff',P.line(iq([(103,42),(100,57),(103,74)]),.020,.003));P.put('#f08a1c',P.mask(iq([(6,53),(13,48),(16,53),(9,57)]),.003));P.put('#0d0b0c',P.mask(iq([(5,63),(14,66),(20,72),(14,70)]),.003));P.put('#0a0806',np.exp(-(((U-.225)/.022)**2+((V-.14)/.022)**2)**2));P.put('#ffffff',np.exp(-(((U-.219)/.006)**2+((V-.147)/.006)**2)))
inflate('idol',IDOL,lambda x,y:.060*np.sqrt(np.clip(1-((x-.40)/.45)**2-((y-.02)/.46)**2,0,1))+.010*np.clip(1-np.abs(y+.03)/.06,0,1)*(x>.6),(1476,0,560,540),pidol,n=40,L=104,s0=(0,60))
CHR=[(0,50),(8,43),(24,36),(42,33),(60,37),(74,44),(82,46),(92,40),(104,34),(97,50),(104,66),(92,60),(82,54),(74,58),(60,65),(42,68),(24,64),(8,57)]
def pchr(P):
    U,V=P.U,P.V;P.C[:]=hexc('#f0b83a');P.put('#ffe9a0',sm(-.02,-.12,V),.8);P.put('#3f7fd8',sm(.03,.12,V),.85)
    for k in range(5):P.put('#3b8df5',sm(.012,.004,np.abs(V-.10+k*.045))*sm(.05,.15,U)*sm(.8,.6,U),.8)
    P.put('#141018',sm(.62,.70,U)*sm(-.02,-.10,V),.9);P.put('#0a0806',np.exp(-(((U-.115)/.030)**2+((V-.030)/.030)**2)**2));P.put('#e7f4ff',sm(.80,.92,U),.7)
inflate('chromis',CHR,lambda x,y:.075*np.sqrt(np.clip(1-((x-.38)/.44)**2-((y)/.165)**2,0,1))+.012*np.clip(1-np.abs(y)/.05,0,1)*(x>.55),(908,330,340,170),pchr,n=18,L=104,s0=(0,50))
# bleed colour past the paint so no seam shows when the texture shrinks
im=np.uint8(np.clip(ATL,0,1)*255);__import__('PIL.Image',fromlist=['Image']).fromarray(im).save('fishes.webp',quality=84,alpha_quality=40,method=6);im2=np.uint8(np.clip(HERO,0,1)*255);__import__('PIL.Image',fromlist=['Image']).fromarray(im2).save('heroes.webp',quality=85,alpha_quality=92,method=6)
part('fish');import os;print('fishes.webp',os.path.getsize('fishes.webp')//1024,'KB','heroes.webp',os.path.getsize('heroes.webp')//1024,'KB')
