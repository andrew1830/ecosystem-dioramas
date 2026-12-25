/* ---------- granite, meadow, riverbed ---------- */
const CELL='vec3 h33(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}\n';
function buildLand(){
 mesh(geo('land'),new T.MeshStandardMaterial({vertexColors:true,roughness:.92}),{key:'land',keepFace:true,fpars:TRI+CELL+'float gr(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}',
  color:`vec3 w3=pow(abs(normalize(vON)),vec3(5.));w3/=w3.x+w3.y+w3.z;vec3 dn=vec3(0.),d2=vec3(0.),d3=vec3(0.);float h1=0.,h2=0.,h3=0.,cl=smoothstep(7.,1.6,vViewPosition.z);tri(vOP*vec3(.6,.42,.6),w3,dn,h1,1.);tri(vOP*vec3(2.4,1.7,2.4),w3,d2,h2,1.);tri(vOP*7.3,w3,d3,h3,1.);
   float gk=1.-vX.x;gH=h1*.4+h2*.35+h3*.25;gN=normalize(normalize(vON)+dn*.55+d2*.55+d3*(.25+.45*cl));
   /* granite is a crowd of crystals: pale feldspar, gray quartz, black mica */
   float mic=0.,fel=0.;if(cl>.02){for(int k=0;k<2;k++){vec3 q=vOP*(k==0?120.:210.)+float(k)*7.3,i=floor(q),f=fract(q);vec3 r=h33(i);float e=length((f-.30-.40*r)*vec3(1.,.8+.5*r.x,1.));mic=max(mic,smoothstep(.34,.20,e)*step(.70,r.z));fel=max(fel,smoothstep(.42,.25,e)*step(r.z,.28));}}vec3 gra=diffuseColor.rgb*mix(.74,1.22,smoothstep(.32,.68,gH));gra*=mix(1.,mix(1.+.16*fel,.42,mic),.18+.62*cl);
   vec3 so=diffuseColor.rgb*mix(.55,1.38,smoothstep(.32,.68,h2*.45+h3*.55));diffuseColor.rgb=mix(so,gra,gk);
   float wt=vX.y;diffuseColor.rgb*=mix(1.,.62,wt);
   if(vOP.y<.004&&length(vOP.xz)<1.922){float dp=clamp(-vOP.y/.34,0.,1.);diffuseColor.rgb*=mix(vec3(.80,.84,.72),vec3(.34,.56,.44),dp);}`,
  rough:'roughnessFactor=clamp(.95-.55*vX.y+(.5-gH)*.3,.25,1.);',normal:'normal=normalize(mat3(viewMatrix)*gN);'})}
/* ---------- everything rooted ---------- */
const leafM=(r=.68)=>new T.MeshStandardMaterial({vertexColors:true,roughness:r,side:T.DoubleSide});
function buildPlants(){
 for(const k of['firA','firB','firC'])planted(k,leafM(.8),{key:'fir',leaf:1,wind:.010});
 for(const k of['grassA','grassB','sedge']){const m=planted(k,leafM(.6),{key:'grass',leaf:1,wind:.020,few:.75});m.castShadow=false}
 for(const k of['shoot','lupine','fern']){const m=planted(k,leafM(.55),{key:'herb',leaf:1,wind:.018});m.castShadow=!coarse}
 planted('litter',leafM(.9),{key:'dead'}).castShadow=false;planted('cone',leafM(.8),{key:'dead'});
 planted('tuft',leafM(.5),{leaf:1,wind:.016});
 mesh(geo('plimb'),new T.MeshStandardMaterial({vertexColors:true,roughness:.9}),{key:'wood',fpars:TRI,color:'vec3 w3=pow(abs(normalize(vON)),vec3(4.));w3/=w3.x+w3.y+w3.z;gN=vec3(0.);gH=0.;tri(vOP*vec3(5.,3.,5.),w3,gN,gH,1.);diffuseColor.rgb*=.55+.9*gH;',normal:'normal=normalize(normal+mat3(viewMatrix)*gN*.6);'});
 mesh(geo('snag'),new T.MeshStandardMaterial({vertexColors:true,roughness:.92}),{key:'snag',fpars:TRI,color:'vec3 w3=pow(abs(normalize(vON)),vec3(4.));w3/=w3.x+w3.y+w3.z;gN=vec3(0.);gH=0.;tri(vOP*vec3(7.,1.5,7.),w3,gN,gH,.6);tri(vOP*vec3(17.,4.,17.),w3,gN,gH,.4);diffuseColor.rgb*=mix(.62,1.32,smoothstep(.34,.66,gH));',normal:'normal=normalize(normal+mat3(viewMatrix)*gN*.65);'});
 /* the acorns light up from the bottom of the store to the top. phase = height */
 planted('nut',new T.MeshPhysicalMaterial({vertexColors:true,roughness:.42,clearcoat:.25,clearcoatRoughness:.4}),{uniforms:{uSw:NUTS},fpars:'uniform float uSw;',emit:'{float g=exp(-pow((vT.w-uSw)/.16,2.))+.45*smoothstep(uSw,uSw-.1,vT.w)*step(.0,uSw)*smoothstep(2.2,1.3,uSw);totalEmissiveRadiance+=vec3(1.5,.62,.12)*g*.75;}'})}
const NUTS={value:-1};

/* ---------- the river ---------- */
const RV=M.riv,CK=M.crk;
const WATF=`uniform float uT,uFl,uNear;uniform vec3 uKey;uniform sampler2D tD,tG;varying vec3 w;varying vec3 f;
 float gh(vec2 p){return texture2D(tG,(p+2.)/4.*(${GN-1}./${GN}.)+.5/${GN}.).r;}
 float cloud(vec2 q){float c=texture2D(tD,q*.045+vec2(uT*.0035,uT*.0016)).b*.6+texture2D(tD,q*.11-vec2(uT*.0022,-uT*.004)).b*.4;return mix(.66,1.08,smoothstep(.40,.56,c));}`;
const RIP={value:Array.from({length:4},()=>new T.Vector4(0,0,-1,0))};let ripN=0;const ripple=(x,z,s=1)=>{RIP.value[ripN=(ripN+1)%4].set(x,z,0,s)};
const NEAR={value:0};
function ribbon(P,wide,n,m,yf){const pos=[],fl=[],ix=[],L=P.length-1;let run=0,px=null;for(let i=0;i<=n;i++){const t=i/n*L,a=Math.min(L-1,t|0),k=t-a,c=(j)=>{const g=(q)=>{const A=P[Math.max(0,q-1)],B=P[Math.min(L,q+1)];return(B[j]-A[j])/2};const e=P[a][j],h=P[a+1][j],k2=k*k,k3=k2*k;return e*(2*k3-3*k2+1)+h*(3*k2-2*k3)+g(a)*(k3-2*k2+k)+g(a+1)*(k3-k2)},x=c(0),z=c(1),r=c(2);const d=.01,t2=Math.min(L,t+d),a2=Math.min(L-1,t2|0),q=P[a2+1],o=P[a2];let tx=q[0]-o[0],tz=q[1]-o[1];const l=Math.hypot(tx,tz);tx/=l;tz/=l;if(px)run+=Math.hypot(x-px[0],z-px[1])/Math.max(.10,r);px=[x,z];
  for(let j=0;j<=m;j++){const u=j/m*2-1,W=(r+wide);pos.push(x-tz*u*W,yf(t,x,z),z+tx*u*W);fl.push(run,u*W/r,r)}}
 for(let i=0;i<n;i++)for(let j=0;j<m;j++){const a=i*(m+1)+j;ix.push(a,a+1,a+m+1,a+1,a+m+2,a+m+1)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('flow',new T.Float32BufferAttribute(fl,3));g.setIndex(ix);return g}
function buildWater(){
 const u={uT:U.uT,uKey:U.uKey,tD:U.tD,tG:U.tG,uFl:U.uFl,uR:RIP,uNear:NEAR},vs='attribute vec3 flow;varying vec3 w,f;void main(){f=flow;w=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}';
 const surf=(creek)=>new T.ShaderMaterial({side:T.DoubleSide,transparent:true,depthWrite:!creek,uniforms:u,vertexShader:vs,fragmentShader:WATF+`uniform vec4 uR[4];
  void main(){vec2 q=w.xz;float r=length(q);if(r>1.926)discard;float bed=gh(q),dp=max(0.,w.y-bed);${creek?'dp=max(.006,dp);float edge=smoothstep(1.35,.55,abs(f.y))*smoothstep(-.05,.35,uFl);':'float edge=1.;'}
   float t=uT*${creek?'1.5':'.62'};vec2 a=vec2(f.x*.42-t*.55,f.y*f.z*1.9),b=vec2(f.x*.23-t*.37+.4,f.y*f.z*1.1+.3);vec3 n1=texture2D(tD,a*.55,1.6).rgb,n2=texture2D(tD,b*.95,1.6).rgb,n3=texture2D(tD,vec2(f.x*.6-t*1.2,f.y*f.z*2.6),1.2).rgb;
   float ch=1./(1.+f.z*3.);vec2 nn=((n1.rg-.5)*1.+(n2.rg-.5)*1.+(n3.rg-.5)*.45)*(.20+.42*ch);vec2 rp=vec2(0.);float rg=0.;for(int i=0;i<4;i++){float e=uR[i].z;if(e<0.||e>3.)continue;vec2 d=q-uR[i].xy;float l=length(d)+1e-4,ph=(l-e*.30)*62.;float am=exp(-pow((l-e*.30)/.075,2.))*exp(-e*1.4)*uR[i].w;rp+=d/l*cos(ph)*am*.75;rg+=am*max(0.,sin(ph));}nn+=rp;
   vec3 n=normalize(vec3(-nn.x,1.,-nn.y)),v=normalize(cameraPosition-w);bool up=v.y>0.;if(!up)n=-n;float c0=max(0.,dot(n,v)),F=.025+.975*pow(1.-c0,5.);
   vec3 rf=reflect(-v,n);float g=smoothstep(-.05,.75,rf.y);vec3 sky=mix(vec3(.46,.42,.38),vec3(.20,.36,.54),g);/* cliffs stand in the reflection toward the back */sky=mix(sky,vec3(.21,.24,.19)*(.8+.5*n2.b),smoothstep(.52,.22,rf.y)*smoothstep(.1,-.5,rf.z)*.8);
   float cs=cloud(q),sp=pow(max(0.,dot(n,normalize(v+uKey))),320.)*5.*cs;vec3 deep=mix(vec3(.17,.28,.19),vec3(.022,.165,.140),smoothstep(.02,.30,dp))*cs;
   vec3 c=mix(deep,sky,clamp(F*1.05,0.,.92))+vec3(1.,.90,.72)*sp;float al=clamp(mix(.16,.62,smoothstep(.0,.33,dp))+F*1.1+sp,0.,.97);if(!up){c=mix(vec3(.45,.62,.55),vec3(.07,.20,.17),F);al=.72;}
   /* white water: where it is shallow and quick, along the banks, and round the boulders */
   float fo=smoothstep(.52,.70,n1.b*.5+n3.b*.5+.10*(1.-smoothstep(0.,.05,dp)))*${creek?'.85':'(smoothstep(.050,.0,dp)*.85+.42*smoothstep(.24,.16,f.z)*smoothstep(.40,.62,n2.b))'};
   vec2 bd[5];bd[0]=vec2(-.36,1.46);bd[1]=vec2(.26,.92);bd[2]=vec2(.80,.36);bd[3]=vec2(.52,.62);bd[4]=vec2(1.18,.05);vec2 br[5];br[0]=vec2(.150,.125);br[1]=vec2(.095,.085);br[2]=vec2(.08,.07);br[3]=vec2(.07,.06);br[4]=vec2(.075,.065);for(int i=0;i<5;i++){float d=length((q-bd[i])/br[i]);fo+=smoothstep(1.32,1.0,d)*smoothstep(.42,.60,n3.b*.6+n1.b*.5)*(i==1||i==3?.22:.75);}
   fo=clamp(fo+rg*.5,0.,1.);c=mix(c,vec3(.93,.95,.93)*cs,fo*.86);al=max(al,fo*.9);gl_FragColor=vec4(c,al*edge);}`});
 const riv=new T.Mesh(ribbon(RV,.13,220,18,()=>0),surf(false));riv.renderOrder=3;scene.add(riv);
 const cy=AT.crk.map(q=>Math.max(q[1]+.022,-.001)),crk=new T.Mesh(ribbon(CK.slice(0,8),.030,150,6,t=>{const a=Math.min(6,t|0);return Math.max(mix(cy[a],cy[a+1],t-a),.0015)}),surf(true));crk.renderOrder=4;scene.add(crk);
 /* the cut face of the river: clear, green and lit from above */
 const cg=new T.CylinderGeometry(1.9275,1.9275,.40,420,8,true);cg.translate(0,-.20,0);const side=new T.Mesh(cg,new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:u,vertexShader:'varying vec3 w,f;void main(){w=position;f=vec3(0.);gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',
  fragmentShader:WATF+`void main(){vec2 q=w.xz;float g=gh(q*.997);if(g>-.004)discard;vec3 v=normalize(cameraPosition-w),n=normalize(vec3(w.x,0.,w.z));float F=pow(1.-max(0.,dot(n,v)),3.);float an=atan(w.x,w.z)*1.93;float ca=texture2D(tD,vec2(an*.8+uT*.012,w.y*.5+uT*.010)).b,cb=texture2D(tD,vec2(an*1.5-uT*.017,w.y*.7)).b;float ray=smoothstep(.42,.62,ca*.55+cb*.45);
   vec3 c=mix(vec3(.030,.150,.125),vec3(.16,.40,.32),smoothstep(-.32,.0,w.y));c+=vec3(.42,.46,.30)*ray*smoothstep(-.34,-.01,w.y)*.42;float ln=exp(-pow((w.y+.004)/.0045,2.));c+=vec3(.75,.85,.80)*ln*.8;float al=mix(.40,.26,smoothstep(-.3,-.02,w.y))*mix(1.,.45,uNear)+F*.4+ln*.6+ray*.08;gl_FragColor=vec4(c,clamp(al,0.,.92));}`}));side.renderOrder=6;scene.add(side);
 updaters.push((t,dt)=>{for(const r of RIP.value)if(r.z>=0){r.z+=dt;if(r.z>3)r.z=-1}})}

/* ---------- the falls ---------- */
function buildFalls(puff){
 const prof=AT.fall,zAt=y=>{for(let i=0;i<prof.length-1;i++)if(y<=prof[i][0]&&y>=prof[i+1][0]){const k=(prof[i][0]-y)/(prof[i][0]-prof[i+1][0]);return mix(prof[i][1],prof[i+1][1],k)}return y>prof[0][0]?prof[0][1]:prof.at(-1)[1]};
 const vs='attribute vec3 flow;varying vec3 f,w;void main(){f=flow;w=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}';
 const fall=(y0,y1,w0,w1,push,ph,layer)=>{const n=64,m=10,pos=[],fl=[],ix=[];let zf=-9;for(let i=0;i<=n;i++){const t=i/n,y=mix(y0,y1,t);zf=Math.max(zf-.004,zAt(y)+.012);const z=Math.max(zf,zAt(y0)+push*Math.sqrt(t))+layer*.014,W=mix(w0,w1,Math.pow(t,.8));for(let j=0;j<=m;j++){const u=j/m*2-1;pos.push(-.72+.012*Math.sin(t*5+ph)+u*W,y+(t<.02?.006:0)-.010*u*u*(1-t),z-.018*u*u+.01*(1-u*u));fl.push(t*(y0-y1),u,t)}}
  for(let i=0;i<n;i++)for(let j=0;j<m;j++){const a=i*(m+1)+j;ix.push(a,a+m+1,a+1,a+1,a+m+1,a+m+2)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('flow',new T.Float32BufferAttribute(fl,3));g.setIndex(ix);
  const me=new T.Mesh(g,new T.ShaderMaterial({side:T.DoubleSide,transparent:true,depthWrite:false,uniforms:{uT:U.uT,tD:U.tD,uFl:U.uFl,uKey:U.uKey,ph:{value:ph}},vertexShader:vs,fragmentShader:`varying vec3 f,w;uniform float uT,uFl,ph;uniform sampler2D tD;
   void main(){float t=f.z,s=uT*.34;/* water speeds up as it drops, so the pattern stretches */float d=sqrt(max(f.x,0.)+.012);float a=texture2D(tD,vec2(f.y*.34*(1.-.35*t)+ph,d*.95-s*1.05)).b,b=texture2D(tD,vec2(f.y*.85+ph*2.,d*1.7-s*1.9)).b,c=texture2D(tD,vec2(f.y*1.9,d*2.6-s*3.+ph)).b;
    float n=a*.50+b*.32+c*.18;float wd=mix(.10,1.,uFl);float e=1.-smoothstep(wd*(.55+.35*(b-.4)),wd*(1.02+.5*(a-.5)),abs(f.y+(1.-uFl)*.12*sin(t*9.)));float cov=smoothstep(.62-.34*uFl,.80-.30*uFl,n+.10*(1.-abs(f.y)));
    float al=e*mix(cov,1.,.42*uFl*(1.-t*.55))*smoothstep(.0,.04,uFl)*smoothstep(1.,.90,t*.999)*mix(1.,.80,t);vec3 col=mix(vec3(.60,.68,.74),vec3(1.05,1.03,.98),smoothstep(.34,.60,n));gl_FragColor=vec4(col*1.05,al*${layer?'.55':'.96'});}`}));me.renderOrder=3+layer;scene.add(me)};
 fall(2.20,1.02,.040,.105,.055,0,0);fall(2.20,1.03,.030,.135,.085,.37,1);fall(1.02,.70,.085,.070,.03,.6,0);fall(.72,.10,.060,.105,.05,.81,0);fall(.72,.10,.040,.125,.07,.2,1);
 /* mist: soft puffs that rise off the ledge and the pool and lean with the wind */
 const N=coarse?34:58,g=new T.InstancedBufferGeometry();const pl=new T.PlaneGeometry(1,1);g.index=pl.index;g.setAttribute('position',pl.attributes.position);g.setAttribute('uv',pl.attributes.uv);const A=new Float32Array(N*4);for(let i=0;i<N;i++){A.set([Math.random(),Math.random(),i%5<2?1:i%5<4?0:2,Math.random()],i*4)}g.setAttribute('iA',new T.InstancedBufferAttribute(A,4));g.instanceCount=N;
 const zl=zAt(1.0)+.06,zp=zAt(.14)+.08;const m=new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{uT:U.uT,uFl:U.uFl,t:{value:puff}},vertexShader:`attribute vec4 iA;uniform float uT,uFl;varying vec2 u;varying float a;void main(){u=uv;float l=fract(uT*(.055+.03*iA.y)+iA.x);vec3 p;float s;if(iA.z<.5){p=vec3(-.72+(iA.w-.5)*.22+l*.20*(iA.y-.35),.08+l*(.16+.22*iA.y),${zp.toFixed(3)}+(iA.x-.3)*.10+l*.10);s=.14+.26*l;}else if(iA.z<1.5){p=vec3(-.72+(iA.w-.5)*.20+l*.24*(iA.y-.35),1.00+l*(.12+.26*iA.y),${zl.toFixed(3)}+.05+l*.06);s=.12+.26*l;}else{float y=mix(2.0,1.1,iA.w)-l*.2;p=vec3(-.72+(iA.y-.45)*.30*l+(iA.y-.5)*.1,y,${zAt(1.5).toFixed(3)}+.10+.08*l);s=.10+.22*l;}a=sin(l*3.1416)*uFl*(iA.z>1.5?.22:.42);float an=iA.x*6.28+uT*.05*(iA.y-.5);vec2 q=mat2(cos(an),sin(an),-sin(an),cos(an))*position.xy*s;vec4 v=viewMatrix*vec4(p,1.);v.xy+=q;gl_Position=projectionMatrix*v;}`,
  fragmentShader:'uniform sampler2D t;varying vec2 u;varying float a;void main(){vec4 c=texture2D(t,u);float k=c.a*a;if(k<.004)discard;gl_FragColor=vec4(mix(vec3(.62,.68,.74),vec3(1.,.97,.90),c.r),k);}'});const me=new T.Mesh(g,m);me.frustumCulled=false;me.renderOrder=7;scene.add(me);
 updaters.push((t,dt)=>{const c=clock.falls,on=focus===12&&c<40,g=on?1+.10*win(c,.4,1.2,4,6)-.985*ss(cue('falls',2)-.9,cue('falls',2)+1.5,c)*(1-ss(15.5,18.5,c)):1;U.uFl.value=ap(U.uFl.value,g,dt,on?5:1.2)})}

/* ---------- drops, bubbles, sparks and dust ---------- */
const res={value:900};let emit=()=>{};
function buildParts(){const n=coarse?260:460,g=new T.BufferGeometry(),P=new Float32Array(n*3).fill(-9),Q=new Float32Array(n*4),L=Array.from({length:n},()=>({k:-1}));let h=0;g.setAttribute('position',new T.BufferAttribute(P,3).setUsage(T.DynamicDrawUsage));g.setAttribute('q',new T.BufferAttribute(Q,4).setUsage(T.DynamicDrawUsage));
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,uniforms:{uH:res},vertexShader:'attribute vec4 q;uniform float uH;varying vec2 a;void main(){vec4 v=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*v;gl_PointSize=clamp(q.x*uH*2./-v.z,1.2,60.);a=q.yz;}',
  fragmentShader:'varying vec2 a;void main(){vec2 p=gl_PointCoord*2.-1.;float d=length(p);if(d>1.||a.x<.003)discard;vec3 c;float k;if(a.y<.5){k=smoothstep(1.,.45,d)*.75;c=vec3(.86,.93,.95)+smoothstep(.45,0.,length(p-vec2(-.3,-.35)))*.6;}else if(a.y<1.5){float r=smoothstep(.60,.93,d)*smoothstep(1.,.95,d),h=smoothstep(.34,.0,length(p-vec2(-.34,-.40)));k=r*.75+h*.9+.08;c=vec3(.85,.98,.96)*(r*.85+h*1.4+.06)/max(k,.01);}else if(a.y<2.5){k=smoothstep(1.,.0,d);gl_FragColor=vec4(vec3(3.2,1.05,.16)*k*k*a.x,0.);return;}else{k=pow(1.-d,1.4)*.45;c=vec3(.66,.61,.54);}gl_FragColor=vec4(c*k*a.x,k*a.x);}'}),pt=new T.Points(g,m);pt.frustumCulled=false;pt.renderOrder=8;scene.add(pt);
 emit=(k,x,y,z,vx=0,vy=0,vz=0,s=.006,life=1.2)=>{const b=L[h=(h+1)%n];b.k=k;b.x=x;b.y=y;b.z=z;b.vx=vx;b.vy=vy;b.vz=vz;b.s=s;b.a=0;b.l=life};
 updaters.push((t,dt)=>{for(let i=0;i<n;i++){const b=L[i];if(b.k>=0){b.a+=dt;if(b.k===0)b.vy-=2.6*dt;else if(b.k===1){b.vy+=(.42-b.vy)*Math.min(1,dt*5);b.x+=dt*.05*Math.sin(t*9+i)}else if(b.k===2){b.vy+=.25*dt;b.vx+=dt*.5*Math.sin(t*5+i);b.vz+=dt*.4*Math.cos(t*4+i*2)}else{b.vx*=1-dt*1.5;b.vy=b.vy*(1-dt*2)+.02*dt;b.vz*=1-dt*1.5}
   b.x+=b.vx*dt;b.y+=b.vy*dt;b.z+=b.vz*dt;if(b.a>b.l||b.k===1&&b.y>-.004||b.k===0&&b.vy<0&&b.y<Math.max(.0,ground(b.x,b.z)))b.k=-1}
   const on=b.k>=0;P[i*3]=on?b.x:0;P[i*3+1]=on?b.y:-9;P[i*3+2]=on?b.z:0;Q[i*4]=on?b.s*(b.k===3?1+b.a*2:1):0;Q[i*4+1]=on?ss(0,.06,b.a)*(1-ss(b.l*.6,b.l,b.a)):0;Q[i*4+2]=on?b.k:0}g.attributes.position.needsUpdate=g.attributes.q.needsUpdate=true})}
const splash=(x,z,n,v=1)=>{ripple(x,z,1);for(let i=0;i<n;i++){const a=Math.random()*6.283,r=Math.random();emit(0,x+Math.cos(a)*.03,.006,z+Math.sin(a)*.03,Math.cos(a)*r*.32*v,(.45+.75*Math.random())*v,Math.sin(a)*r*.32*v,.0035+.006*Math.random()**2,1.4)}};
/* pollen and small flies in the sun */
function buildMotes(){const n=coarse?110:190,P=new Float32Array(n*3),R=new Float32Array(n*2);for(let i=0;i<n;i++){const a=Math.random()*6.283,r=1.8*Math.sqrt(Math.random());P.set([Math.cos(a)*r,Math.random()*1.5,Math.sin(a)*r],i*3);R.set([Math.random(),Math.random()],i*2)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('r',new T.BufferAttribute(R,2));
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{uT:U.uT,uH:res},vertexShader:'attribute vec2 r;uniform float uT,uH;varying float a;void main(){vec3 p=position;p.y=mod(p.y+uT*(.006+.012*r.x),1.5)+.10;p.x+=.12*sin(uT*.31+r.y*40.)+.02*sin(uT*2.3+r.x*30.);p.z+=.12*cos(uT*.27+r.x*40.);vec4 v=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;float s=(.0030+.0040*r.y*r.y)*uH*2./-v.z;a=(.10+.50*r.x*r.x)*smoothstep(.25,.9,-v.z)*min(1.,s*.7)*smoothstep(.10,.3,p.y)*smoothstep(1.6,1.2,p.y);gl_PointSize=clamp(s,1.2,12.);}',
  fragmentShader:'varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(1.,.86,.58)*a*pow(max(0.,1.-d),1.5),1.);}'});const p=new T.Points(g,m);p.frustumCulled=false;p.renderOrder=7;scene.add(p)}

/* ---------- light ---------- */
let lamp;const LT={};
function buildLights(){
 const key=new T.SpotLight(0xffe3ba,760,0,.30,.6,2);key.position.copy(KEY);key.target.position.set(0,1.0,0);key.castShadow=true;key.shadow.mapSize.setScalar(coarse?2048:3072);key.shadow.camera.near=5;key.shadow.camera.far=15;key.shadow.bias=-.0004;key.shadow.normalBias=.008;key.shadow.radius=2.4;scene.add(key,key.target);
 const rim=new T.DirectionalLight(0xa9ccff,1.35);rim.position.set(3.6,3.4,-4.2);scene.add(rim);const hemi=new T.HemisphereLight(0xb4d0ee,0x7d7a50,.95);scene.add(hemi);Object.assign(LT,{key,rim,hemi});
 lamp=new T.PointLight(0xfff0da,0,6,2);scene.add(lamp)}
/* last light on far ridges */
function buildBackdrop(){const m=new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{tD:U.tD,as:ASP},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy*2.,.9999,1.);}',fragmentShader:`varying vec2 u;uniform sampler2D tD;uniform float as;
  float rg(float x,float s,float o){return texture2D(tD,vec2(x*s+o,.21+o)).b*.6+texture2D(tD,vec2(x*s*2.7+o*3.,.63)).b*.28+texture2D(tD,vec2(x*s*7.+o,.37)).b*.12;}
  void main(){float x=(u.x-.5)*as,y=u.y;vec3 c=mix(vec3(.150,.120,.105),vec3(.034,.058,.092),smoothstep(.40,.86,y));c=mix(c,vec3(.018,.030,.050),smoothstep(.80,1.05,y));c+=vec3(.105,.060,.030)*exp(-pow((y-.46)/.12,2.))*exp(-pow((x+.18)/.75,2.));
   float a=.44+.34*(rg(x,.10,.13)-.45);c=mix(c,vec3(.080,.076,.082),smoothstep(.022,-.022,y-a)*.80);float b=.37+.40*(rg(x,.13,.57)-.45);c=mix(c,vec3(.040,.047,.050),smoothstep(.020,-.020,y-b)*.88);c=mix(c,vec3(.011,.014,.013),smoothstep(.36,.10,y));gl_FragColor=vec4(c*.92,1.);}`});const q=new T.Mesh(new T.PlaneGeometry(1,1),m);q.frustumCulled=false;q.renderOrder=-10;scene.add(q)}
const ASP={value:1};
