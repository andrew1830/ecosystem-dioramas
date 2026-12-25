"""The black bear and the mule deer: curves with bones, meshed once. Their coats are grown hair by hair in the page.
X = how furry, gloss, how much the coat colour can change, shading."""
from kit import *
import sys
def simplehead(b,p,pitch,L,up,eye,e=2.2,neckk=.04,line=None,nos=None,lid=1.,pop=.50):
    fr=Frame(p,pitch,L);up=np.array(up,float);b.spine([(r[0],(r[1]+r[2])/2,0,(r[1]-r[2])/2,(r[1]-r[2])/2,r[3],'head') for r in up],k=neckk,e=e,fr=fr,tag='skull')
    side=lambda x,y:(lambda t,bt,w:w*(1-np.clip(abs((y-(t+bt)/2)/((t-bt)/2)),0,.999)**e)**(1/e))(np.interp(x,up[:,0],up[:,1]),np.interp(x,up[:,0],up[:,2]),np.interp(x,up[:,0],up[:,3]))
    x,y,r=eye;z=side(x,y)-r*pop;b.el((x,y,z+r*.55),(r*1.18,r*.95,r*.95),k=.012,op=-1,fr=fr,mirror=True);b.el((x-r*.1,y+r*1.02,z+r*.35),(r*1.6,r*.42*lid,r*.85),k=.02,bone='head',fr=fr,mirror=True,rot=(0,0,-6));b.el((x,y-r*1.02,z+r*.2),(r*1.35,r*.32*lid,r*.75),k=.02,bone='head',fr=fr,mirror=True)
    b.meta['eyes']=[[fr((x,y,s*z)).tolist(),r*L*1.02] for s in(1,-1)];b.meta['look']=fr((.4,.0,0)).tolist();b.meta['hs']=L*1.1
    if line:
        for t in np.linspace(0,1,int(line[4])):
            x=line[0]+(line[2]-line[0])*t;y=line[1]+(line[3]-line[1])*t+line[5]*math.sin(math.pi*t);b.el((x,y,side(x,y)*.985),(.042,line[6],.020),k=.010,op=-1,fr=fr,mirror=True)
    if nos:b.el((nos[0],nos[1],side(nos[0],nos[1])*.75),(nos[2],nos[2]*.8,nos[2]*.8),k=.010,op=-1,fr=fr,mirror=True)
    return fr,side
def legs(b,H,F,hr,fr_,ha,fa):
    for z,n in((1,'L'),(-1,'R')):
        s=0 if z>0 else 1;q=[np.array(p,float)*[1,1,z] for p in H[:4]];d=H[4]*s;q[1][0]+=d*.45;q[2][0]+=d;q[3][0]+=d;b.leg(z,*q,hr,names=n,**ha)
        q=[np.array(p,float)*[1,1,z] for p in F[:4]];d=F[4]*s;q[1][0]+=d*.45;q[2][0]+=d;q[3][0]+=d;b.leg(z,*q,fr_,names='F'+n,hipbone='chest',**fa)
def ear(b,fr,root,tip,wid,cup,col,inn,bone,thick=.0035,rim=None,round_=1.):
    """a cupped leaf of skin"""
    nu,nv=15,11;root=np.asarray(root,float);tip=np.asarray(tip,float);ax=tip-root;L=np.linalg.norm(ax);ax/=L;fw=unit(np.array([.75,.1,np.sign(root[2])*.65]));fw=unit(fw-ax*fw.dot(ax));sd=np.cross(ax,fw);P=np.empty((nu,nv,3));K_=np.empty((nu,nv));C=np.empty((nu,nv,3));X=np.empty((nu,nv,4))
    for i in range(nu):
        t=i/(nu-1);w=wid*(math.sin(math.pi*min(1,(t*.80+.20)))**.75 if round_>=1 else math.sqrt(max(0,1-(max(0,t-.38)/.625)**2))*(.72+.28*min(1,t/.38)))+.0008
        for j in range(nv):
            v=j/(nv-1)*2-1;a=v*cup;P[i,j]=root+ax*L*t+sd*math.sin(a)/max(math.sin(min(cup,1.57)),.5)*w-fw*(math.cos(a)-math.cos(cup))*w*.9;K_[i,j]=thick*(1-.6*t)*(1-.4*abs(v));C[i,j]=inn*(1-abs(v)**3*.6)+col*abs(v)**3*.6;X[i,j]=(.0,.2,1,1)
    W=np.zeros((nu,nv,64));W[...,b.bones.index(bone)]=1;b.sheet(P,None,K_,C,W,X);v=b.hard[-1];k=nu*nv;c=v[2].copy();n0=v[1][:k];
    back=slice(k,2*k) if (n0@fw).mean()>0 else slice(0,k);c[back]=col;x=v[4].copy();x[back,0]=1;b.hard[-1]=(v[0],v[1],c,v[3],x,v[5])
def shade(V,C,amp=.06,sd=0):return C*(1+amp*nz(V,18.,3,sd)*2+amp*nz(V,60.,2,sd+9))[:,None]
def bear():
    b=Beast('bear',3);b.am=.005;b.fr=8
    for n,p,q in(('hip',(-.30,.40,0),None),('chest',(-.02,.42,0),'hip'),('neck1',(.27,.44,0),'chest'),('neck2',(.39,.465,0),'neck1')):b.bone(n,p,q)
    i=b.spine([(-.455,.385,0,.080,.110,.080,'hip'),(-.40,.402,0,.115,.160,.115,'hip'),(-.28,.420,0,.140,.180,.150,'hip'),(-.10,.415,0,.145,.195,.162,'chest'),(.08,.420,0,.150,.195,.158,'chest'),(.23,.440,0,.150,.180,.140,'chest'),(.35,.455,0,.118,.135,.115,'neck1'),(.45,.470,0,.095,.100,.095,'neck2'),(.52,.480,0,.070,.075,.075,'head')],k=.05)
    b.bone('head',(.47,.475,0),'neck2')
    fr,side=simplehead(b,(.485,.478,0),-9,.275,[(-.12,.27,-.27,.28),(.06,.34,-.30,.335),(.24,.330,-.29,.310),(.36,.265,-.270,.240),(.48,.175,-.250,.185),(.62,.130,-.235,.155),(.78,.105,-.215,.138),(.88,.060,-.180,.108),(.93,.0,-.130,.060)],(.425,.120,.044),e=2.15,line=(.86,-.125,.46,-.130,24,-.010,.010),nos=(.905,.040,.022),lid=.6,pop=-.02)
    b.el((.885,.050,0),(.062,.052,.066),k=.012,bone='head',fr=fr);b.el((.18,-.10,.20),(.17,.15,.10),k=.06,bone='head',fr=fr,mirror=True)
    b.bone('earL',fr((.06,.29,.20)),'head');b.bone('earR',fr((.06,.29,-.20)),'head');dk=hexc('#54371f');inn=hexc('#7a5a3e')
    for z,n in((1,'earL'),(-1,'earR')):b.el((.05,.32,.205*z),(.050,.095,.080),k=.03,bone='head',fr=fr);ear(b,fr,fr((.045,.27,.205*z)),fr((.005,.505,.275*z)),.0305,1.15,dk,inn,n,.0065,round_=0)
    b.el((-.05,.555,0),(.0,.0,.0),k=.01) if 0 else None;b.el((.17,.545,0),(.13,.055,.075),k=.08,bone='chest');b.el((-.49,.41,0),(.045,.035,.026),k=.02,bone='hip')
    legs(b,[(-.305,.345,.088),(-.245,.205,.118),(-.318,.080,.112),(-.250,.030,.112),.10],[(.225,.330,.090),(.175,.205,.108),(.240,.085,.104),(.275,.030,.104),-.09],
     [(.125,.150,.086),(.105,.115,.080),(.072,.078,.062),(.062,.066,.056),(.050,.052,.047),(.044,.040,.050),(.034,.030,.050)],[(.105,.100,.075),(.086,.084,.068),(.066,.070,.058),(.058,.060,.053),(.048,.050,.047),(.044,.042,.050),(.036,.030,.052)],
     *[dict(toes=5,foot=(.036,.028,.048),tl=.052,tr=.0165,cl=.030,claw='#2b2320',spread=17,k=.05,cw=.42,yaw=6)]*2)
    def paint(b,V,N):
        q=(V-fr.p)@fr.R/fr.k;k=b.nr[0];n1,n2=nz(V,4.,4,3.),nz(V,12.,3,9.);C=np.tile(hexc('#6b4526'),(len(V),1));C=mix(C,hexc('#8d6136'),sm(-.1,.35,n1)*.6*sm(.25,.5,V[:,1]));C=mix(C,hexc('#4a2f1c'),sm(.24,.05,V[:,1])*.75)
        hd=(V[:,0]>.44)&(V[:,1]>.30);mz=hd*sm(.40,.58,q[:,0]);C=mix(C,hexc('#a8845a'),mz*.90);C=mix(C,hexc('#5c3d24'),mz*sm(.03,.09,q[:,1])*sm(.80,.55,q[:,0])*.5)
        eyes=np.min([np.linalg.norm(V-np.array(e[0]),axis=1) for e in b.meta['eyes']],0);C=mix(C,hexc('#1d120b'),sm(.0155,.0110,eyes));ns=hd*sm(.088,.066,np.sqrt(((q[:,0]-.905)*1.0)**2+((q[:,1]-.050)*1.15)**2+(q[:,2]*.82)**2));C=mix(C,hexc('#17110f'),ns)
        ln=hd*sm(.012,.004,np.abs(q[:,1]-(-.1275-.010*np.sin(np.pi*np.clip((.86-q[:,0])/.40,0,1)))))*sm(.46,.52,q[:,0]);C=mix(C,hexc('#22150e'),ln*.9);pad=sm(.016,.004,V[:,1])*sm(-.2,-.7,N[:,1]);C=mix(C,hexc('#2a1f1a'),pad)
        fur=np.clip(1-ns-pad-ln-sm(.0145,.0105,eyes),0,1);X=np.stack([fur,.12+.6*ns,np.clip(1-mz*.85-ns-ln,0,1),fur*0+1],1);return np.clip(shade(V,C),0,1),X
    b.meta['flow']='bear';b.build(.0078,((-.56,.80),(-.01,.64),(-.23,.23)),.0034,((.47,.80),(.37,.62),(-.10,.10)),(13000,13000),paint,ao=.30,sig=.028)
def deer():
    b=Beast('deer',5);b.am=.0025;b.fr=9
    for n,p,q in(('hip',(-.22,.54,0),None),('chest',(-.02,.54,0),'hip'),('neck1',(.22,.575,0),'chest'),('neck2',(.31,.655,0),'neck1'),('neck3',(.372,.735,0),'neck2')):b.bone(n,p,q)
    b.spine([(-.375,.520,0,.030,.050,.038,'hip'),(-.335,.525,0,.062,.090,.066,'hip'),(-.23,.535,0,.078,.110,.086,'hip'),(-.08,.530,0,.072,.120,.094,'chest'),(.07,.525,0,.078,.130,.092,'chest'),(.19,.545,0,.082,.125,.076,'chest'),(.265,.605,0,.070,.100,.062,'neck1'),(.322,.675,0,.059,.078,.052,'neck2'),(.372,.740,0,.051,.062,.046,'neck3'),(.408,.790,0,.042,.046,.040,'head')],k=.04)
    b.bone('head',(.398,.785,0),'neck3');b.bone('tail1',(-.375,.545,0),'hip')
    fr,side=simplehead(b,(.398,.803,0),-20,.222,[(-.14,.15,-.17,.165),(.03,.200,-.235,.210),(.20,.205,-.255,.215),(.35,.165,-.245,.185),(.50,.115,-.215,.140),(.66,.085,-.195,.112),(.80,.065,-.180,.106),(.90,.030,-.155,.090),(.95,-.025,-.110,.050)],(.262,.045,.056),e=2.15,neckk=.03,line=(.89,-.108,.54,-.100,22,-.006,.0085),nos=(.91,.010,.022),lid=.32,pop=.42)
    b.el((.905,.012,0),(.052,.047,.066),k=.012,bone='head',fr=fr)
    tan=hexc('#a5764b');inn=hexc('#e6d3bd')
    for z,n in((1,'earL'),(-1,'earR')):p=fr((-.02,.145,.150*z));b.bone(n,p,'head');b.el((-.02,.14,.150*z),(.055,.06,.05),k=.02,bone='head',fr=fr);t=p+np.array([-.045,.088,.112*z]);ear(b,fr,p-[0,.004,0],t,.0345,1.25,hexc('#7d6249'),inn,n,.0030)
    b.spine([(-.365,.552,0,.020,.018,.022,'tail1'),(-.400,.530,0,.018,.016,.021,'tail1'),(-.415,.485,0,.014,.014,.018,'tail1'),(-.414,.440,0,.009,.010,.012,'tail1')],k=.015)
    ha=dict(toes=2,foot=(.013,.013,.013),tl=.022,tr=.0092,cl=.021,claw='#1c1613',spread=15,k=.045,midk=.006,cw=.95)
    legs(b,[(-.265,.495,.052),(-.195,.375,.066),(-.318,.235,.052),(-.292,.044,.050),.07],[(.165,.475,.050),(.125,.372,.058),(.168,.215,.050),(.176,.042,.050),-.09],
     [(.095,.085,.050),(.074,.068,.045),(.046,.048,.031),(.031,.034,.023),(.0165,.0225,.0165),(.0120,.0135,.0115),(.0125,.0150,.0130)],[(.066,.064,.042),(.050,.050,.036),(.036,.036,.027),(.025,.026,.020),(.0165,.0165,.0165),(.0110,.0120,.0110),(.0125,.0150,.0130)],ha,ha)
    b.meta['ped']=[fr((.015,.165,z*.085)).tolist() for z in(1,-1)]
    def paint(b,V,N):
        q=(V-fr.p)@fr.R/fr.k;n1=nz(V,5.,4,3.);x,y,z=V.T;C=np.tile(hexc('#97673f'),(len(V),1));C=mix(C,hexc('#ae8054'),sm(-.1,.35,n1)*.5);C=mix(C,hexc('#7f5430'),sm(.3,.95,N[:,1])*.45*(y>.5));body=(x<.30)&(y>.30)&(y<.66)
        C=mix(C,hexc('#d9bf9c'),body*sm(-.35,-.85,N[:,1])*(y<.47));C=mix(C,hexc('#dcc8aa'),sm(-.355,-.385,x)*(y>.40)*(y<.60)*(np.abs(z)<.055));tl=(x<-.372)&(y>.425);C=mix(C,hexc('#ece2d0'),tl*(y<.56)*1.);C=mix(C,hexc('#15100d'),tl*sm(.472,.455,y));C=mix(C,hexc('#c39a6c'),sm(.36,.22,y)*.45);C=mix(C,hexc('#e3cfb0'),(y<.42)*(y>.2)*sm(.1,.8,-np.sign(z)*N[:,2])*.6)
        hd=sm(.36,.385,x)*sm(.67,.72,y);C=mix(C,hexc('#9a7350'),hd*.6);C=mix(C,hexc('#3d2a1c'),hd*sm(.10,.17,q[:,1])*sm(.02,.12,q[:,0])*sm(.42,.30,q[:,0])*sm(.17,.08,np.abs(q[:,2]))*.85);mz=hd*sm(.58,.74,q[:,0]+.10*(-q[:,1]));C=mix(C,hexc('#e9dfd0'),mz*.92);C=mix(C,hexc('#ddcbb0'),hd*sm(-.14,-.19,q[:,1])*.85);thr=(y>.62)&(y<.80)&(x>.30);C=mix(C,hexc('#e6d9c6'),thr*sm(.045,.018,np.abs(z))*sm(.45,.85,N[:,0])*sm(.64,.70,y)*.85)
        ed=np.min([np.linalg.norm(V-np.array(e[0]),axis=1) for e in b.meta['eyes']],0);C=mix(C,hexc('#d8c3a2'),sm(.022,.016,ed)*.6);C=mix(C,hexc('#15100c'),sm(.0140,.0112,ed));ns=hd*sm(.082,.062,np.sqrt((q[:,0]-.920)**2+((q[:,1]-.012)*1.1)**2+(q[:,2]*.85)**2));C=mix(C,hexc('#16110f'),ns);C=mix(C,hexc('#2c1e16'),hd*sm(.030,.018,np.abs(q[:,0]-.80))*sm(-.13,-.10,q[:,1])*(1-ns)*.0)
        ln=hd*sm(.011,.004,np.abs(q[:,1]+.106))*sm(.54,.60,q[:,0]);C=mix(C,hexc('#2a1c14'),ln*.8);hf=sm(.020,.012,y);C=mix(C,hexc('#1d1714'),hf);fur=np.clip(1-ns-ln-hf-sm(.0135,.0108,ed),0,1);return np.clip(shade(V,C,.045),0,1),np.stack([fur,.12+.6*ns,fur*0+1,fur*0+1],1)
    b.meta['flow']='deer';b.build(.0062,((-.45,.68),(-.01,1.02),(-.15,.15)),.0027,((.37,.62),(.69,.90),(-.066,.066)),(12000,11000),paint,ao=.25,sig=.022)
if __name__=='__main__':
    for n in sys.argv[1:] or ['bear','deer']:globals()[n]()
