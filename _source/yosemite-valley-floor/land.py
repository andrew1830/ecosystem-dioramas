"""The valley: granite walls, talus, meadow, and the river channel cut through to the front of the case."""
from common import *
import sys, os
WL=0.0 # river level
RIV=np.array([[2.15,-.02,.15],[1.70,.02,.155],[1.30,.10,.165],[.95,.22,.185],[.66,.40,.21],[.40,.66,.26],[.18,.98,.34],[-.02,1.36,.44],[-.10,1.70,.52],[-.12,2.20,.58]])
CRK=np.array([[-.70,-.72,.085],[-.60,-.55,.062],[-.42,-.40,.055],[-.22,-.22,.055],[.00,-.12,.055],[.16,.06,.060],[.22,.28,.065],[.34,.50,.085],[.44,.66,.12]])
# boulders: x y z rx ry rz
BL=np.array([[-.36,-.12,1.46,.150,.215,.125],[.60,.03,1.40,.135,.125,.115],[.26,-.10,.92,.095,.130,.085],[.80,-.06,.36,.080,.105,.070],[.52,-.08,.62,.070,.100,.060],[1.18,-.05,.05,.075,.095,.065],[-.12,-.30,1.72,.085,.075,.07],[.34,-.31,1.60,.075,.065,.075],[.10,-.30,1.40,.070,.060,.065],
 [-1.02,.10,-.64,.110,.110,.090],[-.38,.10,-.60,.090,.095,.085],[-.20,.10,-.70,.13,.13,.10],[-1.25,.13,-.74,.14,.13,.12],[.12,.12,-.70,.10,.10,.09],[.30,.09,-.62,.075,.075,.07],[1.42,.10,-.78,.10,.11,.10],[-.88,.05,-.50,.055,.055,.05],[1.05,.10,-.70,.08,.08,.075],[-1.62,.07,.62,.10,.09,.12],[1.30,.05,1.05,.075,.06,.07],[-.55,.27,-.84,.10,.10,.09],[-1.0,.25,-.86,.11,.10,.09]])
DC=np.array([.64,1.00,-1.02]);FN=unit(np.array([-.86,.03,.51]));FT=unit(np.array([.51,0,.86]));CUT=.16 # the dome, the way its wall faces, and how far from the summit it was cut
@njit(fastmath=True,inline='always')
def smax(a,b,k):
    h=max(k-abs(a-b),0.)/k; return max(a,b)+h*h*k*.25
@njit(fastmath=True,inline='always')
def sst(a,b,x):
    t=min(max((x-a)/(b-a),0.),1.);return t*t*(3-2*t)
@njit(fastmath=True)
def path(P,x,z):
    """signed distance outside the edge of a stream, and how far along"""
    m=9.;s=0.
    for i in range(len(P)-1):
        ax=P[i,0];az=P[i,1];bx=P[i+1,0]-ax;bz=P[i+1,1]-az;t=((x-ax)*bx+(z-az)*bz)/(bx*bx+bz*bz);t=min(max(t,0.),1.)
        d=math.hypot(x-ax-bx*t,z-az-bz*t)-(P[i,2]+(P[i+1,2]-P[i,2])*t)
        if d<m:m=d;s=i+t
    return m,s
@njit(fastmath=True)
def gh(x,z):
    y=.075+.035*gn(x*.9+3.1,0.,z*.9)+.016*gn(x*2.6,3.,z*2.6)+.10*sst(-.45,-1.0,z)+.03*sst(.9,1.7,abs(x))
    r,_=path(RIV,x,z);r+=.030*gn(x*3.1,7.,z*3.1);c,_=path(CRK,x,z);c+=.014*gn(x*6.,9.,z*6.)
    b=-.055-.27*sst(.0,-.30,r)+.018*gn(x*7.,5.,z*7.);k=sst(.075,-.055,r);y=y*(1-k)+b*k
    k=sst(.045,-.045,c);y=min(y,y*(1-k)+(-.030+.035*sst(-.1,-.7,z))*k)
    return y
@njit(fastmath=True)
def vor(x,y,z):
    """nearest cell: distance to its edge, and a number of its own"""
    i=int(np.floor(x));j=int(np.floor(y));k=int(np.floor(z));a=9.;b=9.;h=0.
    for u in range(-1,2):
        for v in range(-1,2):
            for w in range(-1,2):
                q=P[P[P[(i+u)&255]+((j+v)&255)]+((k+w)&255)];dx=i+u+(q*37%256)/256-x;dy=j+v+(q*91%256)/256-y;dz=k+w+(q*151%256)/256-z;e=dx*dx+dy*dy+dz*dz
                if e<a:b=a;a=e;h=(q*73%256)/256
                elif e<b:b=e
    return math.sqrt(b)-math.sqrt(a),h
@njit(fastmath=True)
def joints(x,y,z,s):
    """granite breaks along joints into tall blocks: each stands a little proud of its neighbours"""
    wx=x+.05*gn(x*2.,y*.7,z*2.);wz=z+.05*gn(x*2.+9.,y*.7,z*2.);wy=y+.10*gn(x*3.,y*.5,z*3.)
    e,h=vor(wx*3.6*s,wy*1.0*s,wz*3.6*s);e2,h2=vor(wx*8.5*s+5.,wy*2.7*s,wz*8.5*s);e3,h3=vor(wx*19.*s+3.,wy*8.*s,wz*19.*s)
    return .100*(h-.5)+.040*(h2-.5)+.013*(h3-.5)-.022*math.exp(-(e/.05)**2)-.009*math.exp(-(e2/.06)**2)
@njit(fastmath=True)
def fulldome(x,y,z,ra=.95):
    wx=x+.03*gn(x*1.4,y*1.4,z*1.4)-DC[0];wz=z+.03*gn(x*1.4+30.,y*1.4,z*1.4)-DC[2];a=wx*FN[0]+wz*FN[2];b=wx*FT[0]+wz*FT[2]
    A=a/ra if a>0 else a/.86;B=b/.60;Y=(y-DC[1])/1.20
    return ((abs(A)**2.1+abs(Y)**2.3+abs(B)**2.4)**(1/2.25)-1)*.44
@njit(fastmath=True)
def facecut(x,y,z):return (x-DC[0])*FN[0]+(y-1.4)*FN[1]+(z-DC[2])*FN[2]-CUT
@njit(fastmath=True)
def dome(x,y,z):
    d=fulldome(x,y,z)
    if d>.35:return d
    # smooth shells on the round side, a clean wall with fine cracks on the cut side
    sh=y*3.1+1.2*gn(x*1.6,y*1.2,z*1.6);d-=.012*abs(gn(x*2.4,y*5.,z*2.4))+.006*fbm(x*11.,y*8.,z*11.,3)
    f=facecut(x,y,z);e,h=vor(x*6.,y*1.5,z*6.);e2,h2=vor(x*15.,y*5.,z*15.);f-=.018*(h-.5)+.007*(h2-.5)-.008*math.exp(-(e/.05)**2)+.003*gn(x*20.,y*12.,z*20.)
    f-=.10*sst(1.20,1.02,y+.05*gn(x*4.,2.,z*4.))
    return smax(d,f,.006)
@njit(fastmath=True)
def cliffs(x,y,z):
    wx=x+.09*gn(x*1.3,y*.9,z*1.3+11.);wz=z+.08*gn(x*1.5+40.,y*.8,z*1.5)
    # the falls wall: a lower step, and an upper wall set back behind a ledge
    top=2.18+.16*gn(x*1.6+5.,1.,z*1.6)-.42*sst(-.30,.06,wx)-.30*sst(-1.25,-1.75,wx)
    fx=abs(wx+.72)
    up=max(max(abs(wx+.78)-.86,-(wz+2.0)),wz+1.150-.10*sst(.40,.0,fx)*-1.)   # recessed where the water falls
    up=max(up,(y-top)*.8)
    lo=max(max(abs(wx+.74)-.80,wz+.930+.05*sst(.22,.0,fx)),(y-(.98+.07*gn(x*3.,2.,z*3.)-.35*sst(-.10,.12,wx)))*.85)
    d=smin(up,lo,.07)
    # the shoulder between, and the pedestal of the dome
    d=smin(d,el(wx-.12,y-.10,wz+1.38,.34,.62,.34),.12)
    p=max(max(math.hypot(wx-.84,(wz+1.22)*1.05)-.70,-(wz+2.1)),(y-(.86+.10*gn(x*2.2,4.,z*2.2)-.45*sst(.35,.72,math.hypot(wx-.86,wz+1.24))))*.75)
    d=smin(d,p,.10)
    if d<.30:d-=joints(x,y,z,1.)+.010*fbm(x*9.,y*7.,z*9.,3)
    q=dome(x,y,z)
    d=smin(d,q,.03)
    # talus against the foot of the walls
    t=y-(.44*sst(-.62,-1.12,z+.10*gn(x*2.3,6.,z*2.3))-.02);t=t*.72-.05*(.5-worley(x*7.,y*7.,z*7.))-.020*(.5-worley(x*15.,y*15.,z*15.))
    d=smin(d,t,.03) if z<-.42 else d
    return d
@njit(fastmath=True)
def rocks(x,y,z):
    d=9.
    for i in range(len(BL)):
        p=BL[i];q=el(x-p[0],y-p[1],z-p[2],p[3],p[4],p[5])
        if q<.12:
            s=i*3.7;q-=.030*gn(x*8.+s,y*8.,z*8.)+.010*gn(x*19.+s,y*19.,z*19.)
            a=.8*math.sin(s);b=.8*math.cos(s);q=smax(q,((x-p[0])*a+(y-p[1])*.35+(z-p[2])*b)-min(p[3],p[5])*.62,.03)
        d=min(d,q)
    return d
@njit(fastmath=True)
def solid(x,y,z):
    g=(y-gh(x,z))*.88
    if g<.02 and y<.3: # cobbles on the bed and the bars
        r,_=path(RIV,x,z)
        if r<.10:g-=.026*sst(.10,-.02,r)*max(0.,.60-worley(x*11.,y*9.,z*11.))+.010*sst(.10,-.02,r)*max(0.,.55-worley(x*23.,y*20.,z*23.))
    d=smin(g,rocks(x,y,z),.022)
    if z<-.35:d=smin(d,cliffs(x,y,z),.035)
    return d
@njit(fastmath=True)
def land(x,y,z):
    r=math.hypot(x,z);cut=r-1.93+.004*fbm(x*6,y*6,z*6,2);return max(smax(solid(x,y,z),cut,.018),-.62-y)
@njit(parallel=True,fastmath=True)
def grid(xs,ys,zs):
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for k in range(len(zs)):o[i,j,k]=land(xs[i],ys[j],zs[k])
    return o
@njit(fastmath=True)
def _ray(ox,oy,oz,dx,dy,dz,n):
    t=0.
    for _ in range(n):
        s=land(ox+dx*t,oy+dy*t,oz+dz*t)
        if s<.0015:return t
        t+=max(.002,s*.45)
        if t>6:break
    return -1.
def ray(o,d):
    d=unit(d);t=_ray(*np.array(o,float),*d,1400);return np.array(o,float)+d*max(t,0.),t>=0
def grad(p,e=.02):
    E=np.eye(3)*e;return unit(np.array([land(*(p+E[i]))-land(*(p-E[i])) for i in range(3)]))
def top(x,z,y0=2.8):return ray((x,y0,z),(0,-1,0))[0]
if __name__=='__main__':
    v=float(os.environ.get('VOX','.0165'));V,F=mc(lambda a,b,c:grid(a,b,c),(),((-2.02,2.03),(-.66,2.50),(-2.02,2.03)),v);print('land raw',len(F))
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _,l=connected_components(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(V),)*2),directed=False);m=np.bincount(l).argmax();F=F[(l==m)[F].all(1)];u,i=np.unique(F,return_inverse=True);V=V[u];F=i.reshape(-1,3)
    o=add('land',V,F);decimate(o,min(1,float(os.environ.get('TRI','170000'))/len(F)))
    for q in ('plants','trees'): # what stands on the ground darkens it
        if not os.path.exists(f'parts/{q}.npz') or not os.path.exists('parts/occ.json'):continue
        Z=np.load(f'parts/{q}.npz');I=json.load(open('parts/occ.json'))
        for k,L in I.items():
            if f'{k}|V' not in Z.files:continue
            m=add('occ_'+k,Z[f'{k}|V'],Z[f'{k}|F']).data
            for a in L:e=bpy.data.objects.new('i',m);sc.collection.objects.link(e);e.location=a[:3];e.scale=(a[3],)*3;e.rotation_mode='QUATERNION';e.rotation_quaternion=(a[7],a[4],a[5],a[6])
            bpy.data.objects['occ_'+k].location=(50,0,0)
    ao=bakeAO(o,.75,72);V,N,F=read(o);print('land',len(V),len(F))
    x,y,z=V.T;R=np.hypot(x,z);n1,n2,n3,n4=nz(V,1.7,4,0.),nz(V,4.2,4,30.),nz(V,3.1,4,60.),nz(V,11.,3,90.)
    g=np.array([gh(a,b) for a,b in zip(x,z)]);rv=np.array([path(RIV,a,b)[0] for a,b in zip(x,z)]);ck=np.array([path(CRK,a,b)[0] for a,b in zip(x,z)]);dr=np.array([rocks(*p) for p in V]);cl=np.array([cliffs(*p) if p[2]<-.3 else 9. for p in V]);dg=(y-g);fd=np.array([fulldome(*p) for p in V])
    t=lambda h:np.tile(hexc(h),(len(V),1));up=N[:,1]
    soil=sm(.045,.010,np.abs(dg))*sm(.006,.030,np.minimum(dr,cl))*sm(.35,.7,up);soil=np.where(z>-.35,np.maximum(soil,(np.abs(dg)<.03)*(dr>.012)),soil)
    # granite: pale, warm where it is fresh, streaked where water has run
    G=mix(t('#a8a39a'),t('#cfc8ba'),sm(-.25,.30,n1+.3*n4));G=mix(G,t('#c9a98a'),sm(.05,.35,n3)*.45);G=mix(G,t('#7c7a78'),sm(.10,.40,n2)*.45)
    S=V*np.array([9.,.55,9.]);st=nz(S,1.,4,7.);G=mix(G,t('#57534f'),sm(.10,.34,st)*sm(.75,.25,np.abs(up))*sm(.30,.6,y)*.75);G=mix(G,t('#d8c7a8'),sm(.12,.36,nz(S,1.,4,47.))*sm(.7,.3,np.abs(up))*.5)
    fl=np.exp(-((x+.72)/.15)**2)*(z>-1.35)*(z<-.6)*sm(.75,.2,up)*(y>.12);G=mix(G,t('#4a4845'),fl*.75)
    fc=(np.abs(np.array([facecut(*p) for p in V]))<.05)&(y>1.12)&(x>.1);G=mix(G,mix(t('#948d83'),t('#4d4945'),sm(-.05,.28,nz(V*np.array([14.,.45,14.]),1.,4,77.))),fc*.92);dm=(fd<.02)&~fc&(y>.95)&(x>.1);G=mix(G,mix(t('#b9b4ab'),t('#d6cfc2'),sm(-.2,.3,n1)),dm*.55)
    ln=sm(.42,.26,wz(V,9.,3.)+.25*n4)*sm(-.1,.5,up);G=mix(G,t('#8f8f52'),ln*.35*(y<1.4)*(y>.1))
    # river stones: many colours
    h=wz(V,11.,0.);cel=nz(np.floor(V*7.)+.5,3.1,2,5.);C2=mix(t('#7d7a73'),t('#b3a68f'),sm(-.2,.3,cel));C2=mix(C2,t('#8d6a52'),sm(.12,.3,nz(np.floor(V*6.+.3),2.3,2,9.))*.6);C2=mix(C2,t('#4b4a47'),sm(.40,.62,h)*.55)
    bed=sm(.06,-.02,rv);C=G;rk=(dr<.012)&(cl>.03);C=mix(C,G*.86,rk*.6)
    # meadow
    M=mix(t('#5a6330'),t('#737c3b'),sm(-.25,.30,n2+.3*n4));M=mix(M,t('#6b5836'),sm(.05,.45,n3)*.40);pn=sm(.95,.35,np.hypot(x+1.28,z+.02));M=mix(M,t('#7d5633'),pn*sm(-.45,.15,n2)*.9);M=mix(M,t('#6d5a3e'),sm(-.38,-.70,z)*.6);M=mix(M,t('#b7a683'),sm(.11,.02,rv)*sm(-.02,.03,rv)*.8);M=mix(M,t('#7b6a4d'),sm(.05,.0,ck)*.8)
    C=mix(C,M,soil*(1-bed));C=mix(C,C2,np.maximum(bed,sm(.02,-.01,ck)*.8)*(np.abs(dg)<.05)*(dr>.004))
    al=sm(.05,-.02,y)*sm(.05,-.1,rv)*rk;C=mix(C,t('#5d6038'),al*.55)
    # the cut face: turf, layered river gravel and sand, granite below
    face=sm(1.905,1.922,R)*(np.abs(up)<.62);an=np.arctan2(z,x);lv=np.minimum(g,.12);dp=lv-y+.012*n4;wob=y+.030*np.sin(an*3+1)+.05*n1
    bd=.5+.5*np.sin(wob*78+n1*5);bb=.5+.5*np.sin(wob*23+n1*3);A=mix(mix(t('#8d7552'),t('#b39d74'),bd),t('#6f5a41'),sm(.45,.8,bb)*.8);vv=np.array([vor(a*9.,b*11.,c*9.) for a,b,c in V]);cb=sm(.10,.22,vv[:,0])*sm(.25,.55,1-bb+.3*n2);A=mix(A,mix(mix(t('#6f6a62'),t('#c9bfae'),vv[:,1]),t('#a17c5c'),(vv[:,1]*7%1>.7)*.6),cb*.95);A=mix(A,t('#4c3a28'),sm(.085,.04,dp));B=mix(t('#8f8a83'),t('#c0b9ad'),sm(-.25,.25,n2+n4*.5));B=mix(B,t('#565350'),sm(.10,.35,nz(V,7.,3,510.))*.5)
    K=mix(A,B,sm(-.40,-.42,wob+.03*n2));wall=face*((z>-.62)|(y<.2));Cg=mix(G,B,.4);C=mix(C,mix(Cg,K,(y<g+.02)[:]*1.),face*np.where(z<-.62,(y<.25)*1.,1.)*(y<g+.02))
    kind=np.clip(soil*(1-bed)+face*(y<g+.02)*sm(-.42,-.40,wob+.03*n2)*.8,0,1);wet=np.clip(np.maximum(sm(.035,-.01,y)*sm(.10,.02,rv),fl*.9),0,1)
    pack('land',V,N,np.clip(C,0,1),F,np.stack([kind,wet,np.clip(rk*1.+bed,0,1)*.5+.5*(face>.5),ao],1))
    # heights for feet, water depth and grass
    q=np.linspace(-2,2,161);H=[[round(float(gh(a,b)),4) for a in q] for b in q];META['gh']=dict(n=161,h=H);META['riv']=RIV.tolist();META['crk']=CRK.tolist()
    # the rock that is gone: full dome minus what is left, above the ledge
    def lost(xs,ys,zs):
        o=np.empty((len(xs),len(ys),len(zs)),np.float32)
        for i,a in enumerate(xs):
            for j,b in enumerate(ys):
                for k,c in enumerate(zs):o[i,j,k]=max(max(fulldome(a,b,c,.31)+.004,-(facecut(a,b,c)-.012)),1.12+.05*gn(a*4.,2.,c*4.)-b)
        return o
    lost=njit(lost);V,F=mc(lost,(),((.0,1.2),(1.0,2.3),(-1.2,-.3)),.02);o=add('l',V,F);decimate(o,min(1,5000/len(F)));V,N,F=read(o);drop(o);u=(V-DC)@np.cross(FN,[0,1,0]);sl=np.clip(((V-DC)@FN-CUT)/.14,0,1);pack('lost',V,N,np.tile(hexc('#d8cfc0'),(len(V),1)),F,np.stack([sl,np.clip(u+.5,0,1),np.clip((V[:,1]-1.1)/1.1,0,1),0*u+1],1))
    META['face']=FN.tolist();part('land')
