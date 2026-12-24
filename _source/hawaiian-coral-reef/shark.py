"""Whitetip reef shark, Triaenodon obesus. Snout at the origin, tail tip at x=-1, belly down."""
from common import *
from scipy.interpolate import PchipInterpolator,splprep,splev
st=np.array([0,.006,.016,.032,.055,.085,.12,.16,.21,.28,.36,.44,.52,.60,.66,.71,.76,.82,.90,1.0])
ry=np.array([.004,.012,.0185,.0250,.0320,.0385,.0435,.0475,.0505,.0530,.0510,.0455,.0380,.0290,.0225,.0180,.0135,.0090,.0055,.002])
rz=np.array([.006,.0215,.0325,.0410,.0480,.0535,.0560,.0565,.0560,.0540,.0500,.0435,.0345,.0245,.0175,.0125,.0085,.0055,.0035,.002])
yc=np.array([-.004,-.004,-.0035,-.002,.000,.001,.001,.000,.000,.001,.003,.004,.005,.007,.008,.009,.013,.023,.043,.070])
g=np.linspace(0,1,801);TB=np.stack([PchipInterpolator(st,q)(g) for q in(ry,rz,yc)],1)
def poly(P,n=30):
    P=np.array(P,float);t,_=splprep(np.vstack([P,P[:1]]).T,s=0,per=True,k=2);return np.array(splev(np.linspace(0,1,n,endpoint=False),t)).T
# fins drawn in their own plane: (back from the snout, out from the body)
FN=[('d1',poly([(.268,-.030),(.290,.000),(.318,.036),(.345,.066),(.368,.084),(.384,.089),(.390,.080),(.387,.056),(.391,.028),(.404,.008),(.424,-.002),(.405,-.020),(.340,-.034)]),.030),
 ('d2',poly([(.556,-.022),(.578,.004),(.602,.032),(.622,.050),(.634,.053),(.637,.044),(.635,.022),(.644,.006),(.664,-.002),(.648,-.016),(.605,-.024)]),.012),
 ('an',poly([(.592,.012),(.614,-.020),(.636,-.048),(.648,-.054),(.654,-.046),(.652,-.026),(.660,-.010),(.674,-.002),(.660,.008),(.620,.015)]),-.006),
 ('cu',poly([(.700,.012),(.735,.040),(.780,.060),(.850,.086),(.920,.110),(.970,.122),(.996,.118),(1.0,.106),(.984,.084),(.968,.074),(.962,.086),(.930,.070),(.880,.040),(.840,.012),(.822,-.014),(.826,-.052),(.836,-.088),(.826,-.094),(.800,-.070),(.768,-.030),(.735,-.004),(.705,-.006)],46),.0)]
PC=poly([(-.030,-.030),(.010,.020),(.052,.080),(.088,.128),(.106,.148),(.118,.146),(.118,.126),(.104,.086),(.092,.046),(.084,.012),(.062,-.022),(.020,-.040)]);PV=poly([(-.016,-.012),(.012,.022),(.038,.054),(.050,.064),(.058,.056),(.056,.032),(.054,.006),(.040,-.014),(.010,-.020)])
@njit(fastmath=True)
def pd(P,x,y):
    n=len(P);d=1e9;s=1.
    for i in range(n):
        j=(i-1)%n;ex=P[j,0]-P[i,0];ey=P[j,1]-P[i,1];wx=x-P[i,0];wy=y-P[i,1];t=min(max((wx*ex+wy*ey)/(ex*ex+ey*ey+1e-12),0.),1.);bx=wx-ex*t;by=wy-ey*t;d=min(d,bx*bx+by*by)
        a=y>=P[i,1];b=y<P[j,1];c=ex*wy>ey*wx
        if (a and b and c) or (not a and not b and not c):s=-s
    return s*math.sqrt(d)
@njit(fastmath=True)
def blade(P,u,v,w,th):
    q=pd(P,u,v)
    if q>.05:return q
    t=th*min(1.,math.sqrt(max(-q,0.)/.045))+.0006;return max(q*.9,(abs(w)-t)*.85) if q<0 else math.sqrt(q*q+max(abs(w)-.0006,0.)**2)
D1,D2,AN,CU=[f[1] for f in FN]
@njit(fastmath=True)
def shark(x,y,z,TB,D1,D2,AN,CU,PC,PV):
    s=-x;az=abs(z);i=min(max(s,0.),.9999)*800.;k=int(i);f=i-k;ry=TB[k,0]*(1-f)+TB[k+1,0]*f;rz=TB[k,1]*(1-f)+TB[k+1,1]*f;yc=TB[k,2]*(1-f)+TB[k+1,2]*f
    dy=y-yc;fl=1.+.22*min(max(-dy/ry,0.),1.) if s<.6 else 1. # flatter underneath
    p=2.35;e=(abs(dy*fl/ry)**p+(az/rz)**p)**(1/p);d=(e-1)*min(ry,rz)*.86
    if s<0:d=math.sqrt(max(d,0.)**2+s*s) if d>0 else max(d,-s)
    # brow ridge, eye socket, nostril flap, jaw
    d=smin(d,el(x+.052,y-.0185,az-.0405,.020,.0042,.0085),.008)
    q=math.sqrt((x+.0535)**2+((y-.0100)*1.15)**2+(az-.0505)**2)-.0088;d=-smin(-d,q,.004)
    d=smin(d,rc(x,y,az,-.0155,-.0125,.0205,-.0185,-.0205,.0225,.0030,.0020),.004)
    d=smin(d,el(x+.060,y+.0215,z,.032,.0125,.034),.010)
    m=min(max((s-.020)/.012,0.),1.)*min(max((.082-s)/.012,0.),1.);ym=-.0165-.0040*math.cos((s-.03)*30.)+.10*max(0.,s-.055);d+=.0022*m*math.exp(-((y-ym)/.0024)**2)*(1. if az>.012 else .6)
    if s>.25 and s<.45:d=smin(d,blade(D1,s,y-.050,z,.0078),.011)
    if s>.53 and s<.72:d=smin(d,blade(D2,s,y-.030,z,.0052),.008)
    if s>.55 and s<.72:d=smin(d,blade(AN,s,y+.010,z,.0055),.010)
    if s>.66:d=smin(d,blade(CU,s,y,z,.0085),.012)
    if s>.08 and s<.36: # pectorals spread and tip down to the sand
        u=s-.152;a=.36;V=(az-.034)*math.cos(a)-(y+.022)*math.sin(a);w=(az-.034)*math.sin(a)+(y+.022)*math.cos(a);d=smin(d,blade(PC,u,V,w+.10*V*V,.0088),.014)
    if s>.36 and s<.54:
        u=s-.418;a=.62;V=(az-.022)*math.cos(a)-(y+.028)*math.sin(a);w=(az-.022)*math.sin(a)+(y+.028)*math.cos(a);d=smin(d,blade(PV,u,V,w,.0060),.010)
    return d
@njit(parallel=True,fastmath=True)
def grid(TB,D1,D2,AN,CU,PC,PV,xs,ys,zs):
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for k in range(len(zs)):o[i,j,k]=shark(xs[i],ys[j],zs[k],TB,D1,D2,AN,CU,PC,PV)
    return o
A=(TB,D1,D2,AN,CU,PC,PV)
v=.00270;V,F=mc(grid,A,((-1.02,.02),(-.135,.160),(-.185,.185)),v);print('raw',len(F))
o=add('shark',V,F);w=o.vertex_groups.new(name='h');hd=V[:,0]>-.17;w.add(np.where(~hd)[0].tolist(),1.0,'REPLACE');w.add(np.where(hd)[0].tolist(),.30,'REPLACE')
active(o);q=o.modifiers.new('sm','SMOOTH');q.factor=.5;q.iterations=2;bpy.ops.object.modifier_apply(modifier='sm');q=o.modifiers.new('d','DECIMATE');q.ratio=26000/len(F);q.vertex_group='h';bpy.ops.object.modifier_apply(modifier='d')
floor=add('g',[[-3,-.058,-3],[3,-.058,-3],[3,-.058,3],[-3,-.058,3]],[[0,2,1],[0,3,2]]);ao=bakeAO(o,.10,64);drop(floor)
V,N,F=read(o);x,y,z=V.T;s=-x;az=np.abs(z);n1,n2=nz(V,9.,4,3.),nz(V,34.,3,8.)
t=lambda h:np.tile(hexc(h),(len(V),1))
i=np.clip(s,0,1);yc_=np.interp(i,g,TB[:,2]);ry_=np.interp(i,g,TB[:,0]);h=(y-yc_)/(ry_+.004)
fin=(np.abs(h)>1.35)|(az>np.interp(i,g,TB[:,1])*1.35)
C=mix(t('#cfc9bd'),t('#746e67'),sm(-.62,.10,h+.25*n1));C=mix(C,t('#4f4a47'),sm(.15,.95,h+.2*n1));C=np.where(fin[:,None],mix(t('#645f5a'),t('#4b4744'),sm(-.2,.2,n1)),C)
under=(az>np.interp(i,g,TB[:,1])*1.25)&(N[:,1]<-.15);C=np.where(under[:,None],t('#b9b3a8'),C);C*=(1+.18*n1+.10*n2)[:,None]
wht=np.maximum(sm(.0705,.0800,y-.050)*(s>.33)*(s<.42),sm(.955,.975,s)*(y>.095));edge=sm(.056,.072,y-.050)*(s>.33)*(s<.42)*(1-wht);C=C*(1-.35*edge)[:,None]
jaw=sm(-.012,-.022,y)*sm(.090,.070,s)*sm(.022,.032,s);pump=np.exp(-((s-.115)/.045)**2)*sm(.9,-.2,np.abs(h+.35))
pack('shark',V,N,np.clip(C,0,1),F,np.stack([wht,jaw,pump,ao],1))
r=np.random.default_rng(8);META['shark']=dict(eye=[-.0535,.0100,.0500],spots=[[round(float(-a),4),round(float(b),4),round(float(c),4),int(d)] for a,b,c,d in zip(r.uniform(.17,.86,16),r.uniform(-.018,.045,16),r.uniform(.0035,.0082,16),r.choice([-1,1],16))])
part('shark')
