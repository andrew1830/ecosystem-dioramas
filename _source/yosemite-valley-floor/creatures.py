"""The treefrog and the rainbow trout."""
from fishkit import *
import sys
@njit(fastmath=True)
def frogd(x,y,z):
    az=abs(z);Z=z/1.16
    d=rc(x,y,Z,-.215,.105,0.,.085,.205,0.,.092,.118);d=smin(d,el(x-.185,y-.232,z,.135,.080,.122),.06);d=smin(d,el(x-.265,y-.222,z,.066,.052,.070),.05)
    d=smin(d,el(x-.198,y-.292,az-.078,.052,.046,.044),.028) # brow
    q=math.sqrt((x-.212)**2+(y-.300)**2+(az-.094)**2)-.0385;d=max(d,-q)
    l=rc(x,y,az,-.205,.115,.085,.035,.088,.205,.056,.040);l=smin(l,rc(x,y,az,.035,.084,.207,-.185,.040,.178,.036,.024),.012);l=smin(l,rc(x,y,az,-.185,.036,.178,-.030,.016,.245,.022,.012),.012)
    for i in range(4):
        a=.10+.30*i;bx=-.045+.012*i;bz=.236+.006*i;L=(.085,.105,.090,.066)[i];ex=bx+math.cos(a-.35)*L;ez=bz+math.sin(a-.35)*L;l=smin(l,rc(x,y,az,bx,.012,bz,ex,.0085,ez,.0075,.0055),.010);l=smin(l,el(x-ex,y-.0085,az-ez,.0125,.0075,.0125),.006)
    d=smin(d,l,.018)
    l=rc(x,y,az,.090,.165,.105,.085,.090,.178,.040,.027);l=smin(l,rc(x,y,az,.085,.090,.178,.180,.024,.150,.026,.018),.014)
    for i in range(4):
        a=-.85+.55*i;L=(.050,.062,.064,.052)[i];ex=.188+math.cos(a)*L;ez=.150+math.sin(a)*L;l=smin(l,rc(x,y,az,.184,.014,.150,ex,.0085,ez,.0085,.0055),.010);l=smin(l,el(x-ex,y-.0090,az-ez,.0130,.0080,.0130),.006)
    d=smin(d,l,.022)
    m=abs(y-(.205-.022*min(1.,(abs(z)/.10)**2)+.012*max(0.,(.24-x)*3)));d+=.0040*math.exp(-(m/.0036)**2)*min(max((x-.10)/.03,0.),1.)*(1 if y<.26 else 0)
    n=math.sqrt((x-.318)**2+(y-.238)**2+(az-.020)**2);d+=.004*math.exp(-(n/.0055)**2)
    d-=.0022*gn(x*46.,y*46.,z*46.)*min(max((y-.10)/.05,0.),1.)+.003*gn(x*13.,y*13.,z*13.)
    return d
@njit(parallel=True,fastmath=True)
def fgrid(xs,ys,zs):
    o=np.empty((len(xs),len(ys),len(zs)),np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for k in range(len(zs)):o[i,j,k]=frogd(xs[i],ys[j],zs[k])
    return o
def frog():
    V,F=mc(fgrid,(),((-.34,.36),(-.012,.36),(-.36,.36)),.0044);print('frog raw',len(F));o=add('f',V,F);decimate(o,min(1,58000/len(F)));g=add('g',[[-3,0,-3],[3,0,-3],[3,0,3],[-3,0,3]],[[0,2,1],[0,3,2]]);ao=bakeAO(o,.22,48);drop(g);V,N,F=read(o);drop(o)
    x,y,z=V.T;az=np.abs(z);n1,n2=nz(V,9.,3,3.),nz(V,26.,3,9.);C=np.tile(hexc('#7ba432'),(len(V),1));C=mix(C,hexc('#5b8228'),sm(-.05,.25,n1));C=mix(C,hexc('#a5c24a'),sm(.1,.3,n2)*.4)
    leg=(az>.15)|((x>.06)&(az>.125)&(y<.17));C=mix(C,hexc('#8c9a45'),leg*.55);C=mix(C,hexc('#57492a'),leg*sm(.35,.75,np.sin(x*62+az*30))*sm(.0,.5,N[:,1])*.75)
    sp=sm(.30,.22,wz(V*np.array([1,1,1.]),8.5,4.)+.10*n1)*(N[:,1]>.35)*(y>.13)*(~leg)*(x<.13);C=mix(C,hexc('#4a5a24'),sp*.8)
    belly=sm(.05,-.45,N[:,1]+.25*n1)*(y<.225)*(~leg);C=mix(C,hexc('#efe6c8'),belly);thr=(x>.06)&(y<.205)&(az<.115);C=mix(C,hexc('#e6d9a2'),thr*sm(.0,-.3,N[:,1])*.9)
    ln=np.interp(x,[-.02,.05,.13,.212,.30,.335],[.150,.175,.225,.285,.238,.232]);wd=np.interp(x,[-.02,.05,.13,.20,.25,.335],[.004,.016,.026,.020,.015,.006]);st=sm(1.15,.80,np.abs(y-ln)/wd)*(az>.045-.10*np.clip(x-.27,0,1)*4)*(x>-.03);C=mix(C,hexc('#3a2614'),st*.94);C=mix(C,hexc('#efe6c8'),sm(1.0,.7,np.abs(y-(ln-wd*1.55))/(wd*.42))*(x>.03)*(x<.26)*(az>.05)*.75)
    ed=np.sqrt((x-.212)**2+(y-.300)**2+(az-.094)**2);C=mix(C,hexc('#1c130b'),sm(.0425,.0390,ed));pad=(y<.018)&(N[:,1]<.2);C=mix(C,hexc('#d8c993'),pad*.6)
    m=np.abs(y-(.205-.022*np.minimum(1,(az/.10)**2)+.012*np.maximum(0,(.24-x)*3)));C=mix(C,hexc('#4a3a1c'),sm(.0055,.0025,m)*(x>.12)*(y<.25)*.7)
    c=np.array([.150,.150,0]);d=np.linalg.norm((V-c)*np.array([1,1,.95]),axis=1);t=sm(.215,.188,y+.02*(az/.1)**2)*sm(.02,.10,x)*sm(.150,.105,az)*(y>.055)*sm(-.02,-.25,N[:,1]-N[:,0]*.45);fl=np.exp(-(((x+.06)/.10)**2+((y-.14)/.07)**2))*(az>.07)*(~leg)
    pack('frog',V,N,np.clip(C,0,1),F,np.stack([np.clip(t,0,1),fl,0*x,ao],1));META['frog']=dict(eye=[.212,.300,.094],er=.0375,sac=c.tolist())
def trout():
    top=pick([[0,.002],[.012,.022],[.04,.040],[.10,.060],[.22,.093],[.36,.106],[.50,.099],[.65,.074],[.78,.049],[.86,.040],[.905,.045]]);bot=pick([[0,-.012],[.012,-.029],[.04,-.047],[.10,-.066],[.22,-.098],[.36,-.110],[.50,-.102],[.65,-.075],[.78,-.047],[.86,-.038],[.905,-.043]]);wid=pick([[0,.006],[.012,.016],[.04,.028],[.10,.046],[.22,.060],[.36,.063],[.50,.057],[.65,.040],[.78,.022],[.86,.014],[.905,.006]])
    u=np.concatenate([np.linspace(.0005,.26,62),np.linspace(.27,.905,60)]);V,N,F=ringbody(top,bot,wid,u,64,1.0);x=V[:,0];v=V[:,1];h=np.where(v>0,v/np.maximum(top(np.clip(x,0,.905)),1e-4),-v/np.minimum(bot(np.clip(x,0,.905)),-1e-4));n=nz(V,14.,3,3.)
    C=np.tile(hexc('#c9cdc4'),(len(V),1));C=mix(C,hexc('#5d6b3c'),sm(.18,.72,h+.05*n));C=mix(C,hexc('#39452a'),sm(.70,1.,h));C=mix(C,hexc('#f2efe6'),sm(-.35,-.85,h));bd=np.exp(-((h-.02-.05*n)/.21)**2)*sm(.02,.14,x);C=mix(C,hexc('#d0566a'),bd*.72);ck=np.exp(-(((x-.150)/.045)**2+((v+.010)/.030)**2));C=mix(C,hexc('#d24a5c'),ck*.75)
    P,Q,R=flip(V,N,F);pack('trout',P,Q,np.clip(C,0,1),R,np.stack([np.clip(h*.5+.5,0,1),sm(.05,.4,h)*0+1,0*x,.75+.25*sm(-1,.2,h)],1));m=MB();ol=hexc('#7d8450');pk=hexc('#cf7a66');wh=hexc('#f3ede2')
    def ad(B,T_,n,k,col,op,ty,off=None):
        v,nn,c,f,x=fin(B,T_,n,k,col,op,ty);v=v*[-1,1,1]
        if off is not None:v=off(v)
        m.add(v,normals(v,f),c,f,x)
    tq=lambda a:(a,float(top(a))-.004);bq=lambda a:(a,float(bot(a))+.004)
    ad([tq(.40),tq(.46),tq(.53)],[(.435,.175),(.50,.165),(.555,.115)],22,7,lambda a,t:ol*(1.1-.2*t),lambda a,t:.96-.2*t,.2);ad([tq(.715),tq(.735),tq(.755)],[(.750,.082),(.768,.083),(.778,.066)],8,5,lambda a,t:mix(ol,hexc('#2a2f1c'),np.array(t*.7)),lambda a,t:.95,.3)
    ad([bq(.655),bq(.70),bq(.74)],[(.700,-.150),(.735,-.140),(.765,-.082)],16,6,lambda a,t:mix(pk,wh,np.array(ss1(.0,.12,1-a)*0+ss1(.86,1.,1-a))),lambda a,t:.92-.2*t,.4);ad([(.890,-.043),(.905,-.02),(.908,0),(.905,.02),(.890,.045)],[(1.005,-.120),(.990,-.055),(.972,0),(.990,.057),(1.005,.124)],34,9,lambda a,t:mix(ol,hexc('#a86a55'),np.array(.45*(1-abs(a*2-1)))),lambda a,t:.96-.12*t,1.)
    for s in(1,-1):
        ad([(.475,-.098),(.49,-.100),(.505,-.099)],[(.535,-.150),(.555,-.140),(.560,-.118)],9,5,lambda a,t:mix(pk,wh,np.array(ss1(.80,1.,1-a))),lambda a,t:.92-.2*t,.0,lambda v:v+np.stack([0*v[:,0],0*v[:,0],s*(.022+.55*np.clip(-v[:,1]-.098,0,1))],1))
    pack('trout_fins',*m.out());m=MB();ad([(0,.013),(.006,0),(.0,-.013)],[(.085,.030),(.100,.002),(.070,-.032)],14,6,lambda a,t:mix(pk,wh,np.array(ss1(.82,1.,a)))*(1-.1*t),lambda a,t:.92-.25*t,.0);pack('trout_pec',*m.out());META['trout']=dict(eye=[-.082,.0135,float(wid(.082))*.90],er=.0150,pec=[-.225,-.062,.045])
if __name__=='__main__':frog();trout();part('creatures')
