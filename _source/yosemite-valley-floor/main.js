import * as T from 'three';
import {gunzipSync} from 'three/examples/jsm/libs/fflate.module.js';
const D=window.__ASSETS, $=s=>document.querySelector(s);
const b64=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u};
const V3=(x,y,z)=>new T.Vector3(x,y,z), clamp=(x,a,b)=>Math.min(b,Math.max(a,x)), ss=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x)}, mix=(a,b,t)=>a+(b-a)*t;
const coarse=matchMedia('(pointer:coarse)').matches, calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const stage=$('#stage'),canvas=$('#gl'),app=$('#app');

/* ---------- content ---------- */
const HO=D.scene.meta.hole,BM=D.scene.meta.bloom,AC=D.scene.meta.acorns;
const SUBJECTS=[
 {id:'bear',nav:'Black bear',name:'Black bear',latin:'Ursus americanus',target:V3(-.40,.47,.40),dir:V3(-.10,.10,1),dist:2.95,mark:V3(-.36,.62,.46)},
 {id:'deer',nav:'Mule deer',name:'Mule deer',latin:'Odocoileus hemionus',target:V3(.50,.51,-.10),dir:V3(-.16,.10,1),dist:1.95,mark:V3(.62,.52,-.1)},
 {id:'wood',nav:'Woodpecker',name:'Acorn woodpecker',latin:'Melanerpes formicivorus',target:V3(HO.p[0]-.030,HO.p[1]-.030,HO.p[2]+.035),dir:V3(.86,.06,.72),dist:.98,mark:V3(HO.p[0]-.05,HO.p[1]+.06,HO.p[2]+.08)},
 {id:'jay',nav:'Steller’s jay',name:'Steller’s jay',latin:'Cyanocitta stelleri',target:V3(-1.655,1.250,.33),dir:V3(-.10,.04,1),dist:1.10,mark:V3(-1.64,1.36,.34)},
 {id:'dipper',nav:'Dipper',name:'American dipper',latin:'Cinclus mexicanus',target:V3(-.15,-.035,1.60),dir:V3(.10,.12,1),dist:1.42,mark:V3(-.36,.24,1.47)},
 {id:'trout',nav:'Trout',name:'Rainbow trout',latin:'Oncorhynchus mykiss',target:V3(.13,-.03,1.62),dir:V3(-.05,.10,1),dist:1.62,mark:V3(.12,-.10,1.86)},
 {id:'frog',nav:'Treefrog',name:'Sierran treefrog',latin:'Pseudacris sierra',target:V3(.592,.222,1.42),dir:V3(-.30,.20,1),dist:.72,mark:V3(.58,.30,1.44)},
 {id:'oak',big:true,nav:'Black oak',name:'California black oak',latin:'Quercus kelloggii',target:V3(1.085,.865,.18),dir:V3(-.30,.03,1),dist:1.10,mark:V3(1.36,1.20,.10)},
 {id:'pine',big:true,nav:'Ponderosa',name:'Ponderosa pine',latin:'Pinus ponderosa',target:V3(-1.27,.47,.10),dir:V3(.24,.05,1),dist:1.62,mark:V3(-1.28,.72,.14)},
 {id:'snow',nav:'Snow plant',name:'Snow plant',latin:'Sarcodes sanguinea',target:V3(-1.03,.225,.98),dir:V3(.20,.30,1),dist:1.12,mark:V3(-.98,.40,1.05)},
 {id:'dog',big:true,nav:'Dogwood',name:'Pacific dogwood',latin:'Cornus nuttallii',target:V3(...BM),dir:V3(-.10,.36,1),dist:.66,mark:V3(1.06,.66,1.14)},
 {id:'dome',big:true,nav:'Half Dome',name:'Half Dome',latin:'Granodiorite',target:V3(.46,1.45,-.95),dir:V3(.10,.05,1),dist:3.7,mark:V3(.62,1.66,-.55)},
 {id:'falls',big:true,nav:'The falls',name:'Yosemite Falls',latin:'Upper and lower falls',target:V3(-.66,1.22,-.9),dir:V3(.16,.05,1),dist:4.9,mark:V3(-.72,1.58,-1.2)}
];
for(const s of SUBJECTS)s.text=D.text[s.id];
const VOICE=2.6,RW=1.93,HOME={target:V3(0,.79,0),pos:V3(0,.79,0).add(V3(-.05,.225,1).normalize().multiplyScalar(14.5))};

/* ---------- renderer ---------- */
const renderer=new T.WebGLRenderer({canvas,antialias:false,powerPreference:'high-performance',alpha:false});
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.shadowMap.autoUpdate=false;renderer.autoClear=true;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(28,.8,.06,60);
scene.fog=new T.Fog(0x59656f,12,24);

/* ---------- decode geometry ---------- */
const H=D.scene,bin=gunzipSync(b64(D.bin)).buffer,LUT=new Uint16Array(256);
for(let i=0;i<256;i++){const c=i/255;LUT[i]=65535*(c<=.04045?c/12.92:Math.pow((c+.055)/1.055,2.4))}
/* columns were stored as zigzag differences in byte planes: undo that */
function cols(o,n,c,nb){const A=new Int32Array(n*c),b=new Uint8Array(bin,o,n*c*nb);for(let k=0;k<c;k++){let s=0;for(let i=0;i<n;i++){let z=0;for(let p=0;p<nb;p++)z|=b[p*n*c+k*n+i]<<(8*p);s+=(z>>>1)^-(z&1);A[i*c+k]=s}}return A}
const gcache={};
function geo(k){if(gcache[k])return gcache[k];const m=H[k],n=m.n,q=cols(m.p,n,3,2),P=new Float32Array(n*3);for(let i=0;i<n*3;i++)P[i]=m.lo[i%3]+q[i]/16383*(m.hi[i%3]-m.lo[i%3]);
 const cb=cols(m.c,n,3,1),C=new Uint16Array(n*3);for(let i=0;i<n*3;i++)C[i]=LUT[Math.min(255,Math.round(cb[i]*255/127))];
 const nb=cols(m.nr,n,3,1),N=new Int8Array(n*4);for(let i=0;i<n;i++){N[i*4]=nb[i*3]*2;N[i*4+1]=nb[i*3+1]*2;N[i*4+2]=nb[i*3+2]*2}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));
 const ib=new T.InterleavedBuffer(N,4);g.setAttribute('normal',new T.InterleavedBufferAttribute(ib,3,0,true));
 const xb=cols(m.x,n,4,1),X=new Uint8Array(n*4);for(let i=0;i<n*4;i++)X[i]=xb[i]*255/127;g.setAttribute('color',new T.BufferAttribute(C,3,true));g.setAttribute('aX',new T.BufferAttribute(X,4,true));
 if(m.bi!==undefined){g.setAttribute('aI',new T.BufferAttribute(Uint8Array.from(cols(m.bi,n,4,1)),4));g.setAttribute('aW',new T.BufferAttribute(Uint8Array.from(cols(m.bw,n,4,1)),4))}
 const f=m.f/3,b=new Uint8Array(bin,m.i,m.f*3),I=new Uint32Array(m.f),z=(c,i)=>{const o=c*f+i,v=b[o]|b[o+m.f]<<8|b[o+2*m.f]<<16;return(v>>>1)^-(v&1)};let a=0;for(let i=0;i<f;i++){a+=z(0,i);I[i*3]=a;I[i*3+1]=a+z(1,i);I[i*3+2]=a+z(2,i)}
 g.setIndex(new T.BufferAttribute(I,1));return gcache[k]=g}
const M=H.meta,AT=M.at,CUE=D.cues,KEY=V3(-4.6,6.6,5.0),U={uT:{value:0},uKey:{value:KEY.clone().normalize()},tD:{value:null},tG:{value:null},uFl:{value:1},uHt:{value:0},uGlow:{value:0}};
const cue=(id,i)=>VOICE+CUE[id][i],win=(c,a,b,e,f)=>ss(a,b,c)*(1-ss(e,f,c)),ap=(v,g,dt,r)=>v+(g-v)*(1-Math.exp(-dt*r));
/* ground heights, for feet and for water depth */
const GN=M.gh.n,GH=M.gh.h;function ground(x,z){const u=clamp((x+2)/4*(GN-1),0,GN-1.001),v=clamp((z+2)/4*(GN-1),0,GN-1.001),i=u|0,j=v|0,a=u-i,b=v-j;return(GH[j][i]*(1-a)+GH[j][i+1]*a)*(1-b)+(GH[j+1][i]*(1-a)+GH[j+1][i+1]*a)*b}
{const h=new Uint16Array(GN*GN);for(let j=0;j<GN;j++)for(let i=0;i<GN;i++)h[j*GN+i]=T.DataUtils.toHalfFloat(GH[j][i]);const t=new T.DataTexture(h,GN,GN,T.RedFormat,T.HalfFloatType);t.minFilter=t.magFilter=T.LinearFilter;t.needsUpdate=true;U.tG.value=t}
const loadTex=src=>new Promise((r,j)=>{const im=new Image();im.onload=()=>{const t=new T.Texture(im);t.needsUpdate=true;r(t)};im.onerror=j;im.src=src});

/* ---------- materials: sunlight dims as clouds drift over, and brightens where water bends it onto the riverbed ---------- */
const NFB=T.ShaderChunk.normal_fragment_begin.replace(/gl_FrontFacing\s*\?\s*1\.0\s*:\s*-\s*1\.0/,'1.0');
const SKYL=`uniform sampler2D tD;uniform vec3 uKey;
 float sun(vec3 p){vec2 q=p.xz-uKey.xz/uKey.y*p.y;float c=texture2D(tD,q*.045+vec2(uT*.0035,uT*.0016)).b*.6+texture2D(tD,q*.11-vec2(uT*.0022,-uT*.004)).b*.4;float s=mix(.66,1.08,smoothstep(.40,.56,c));
  if(p.y<-.004&&length(p.xz)<1.925){vec2 w=.03*vec2(sin(q.y*9.+uT*1.4),cos(q.x*8.-uT*1.1));float a=texture2D(tD,q*1.9+w+uT*.012).b,b=texture2D(tD,q*2.7-w-uT*.015+.3).b;float k=1.-abs(a-b)*5.;s*=.72+.95*pow(max(0.,k),4.);}return s;}`;
function patch(mat,o={}){mat.onBeforeCompile=s=>{Object.assign(s.uniforms,U,o.uniforms||{});
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 aX;varying vec4 vX;varying vec3 vOP;varying vec3 vON;varying vec3 vWP;uniform float uT;\n'+(o.vpars||''))
   .replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\nif(dot(objectNormal,objectNormal)<.01)objectNormal=vec3(0.,1.,0.);vec3 transformedP=position;'+(o.v||'')+'\nvON=objectNormal;')
   .replace('#include <begin_vertex>',(o.depth?'vec3 objectNormal=vec3(0.,1.,0.);vec3 transformedP=position;'+(o.v||''):'')+'vec3 transformed=transformedP;vX=aX;vOP='+(o.rest?'position':'transformed')+';')
   .replace('#include <project_vertex>',`{vec4 w4=vec4(transformed,1.);
    #ifdef USE_INSTANCING
    w4=instanceMatrix*w4;
    #endif
    vWP=(modelMatrix*w4).xyz;}
    #include <project_vertex>`);
  if(!o.depth)s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec4 vX;varying vec3 vOP;varying vec3 vON;varying vec3 vWP;uniform float uT;\n'+SKYL+(o.fpars||''))
   .replace('#include <normal_fragment_begin>',o.keepFace?'#include <normal_fragment_begin>':NFB)
   .replace('#include <color_fragment>','#include <color_fragment>\n'+(o.color||''))
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n'+(o.rough||''))
   .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+(o.normal||''))
   .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n'+(o.emit||''))
   .replace('#include <aomap_fragment>',`#include <aomap_fragment>
    float bakedAO=${o.noAO?'1.':'vX.w'};reflectedLight.directDiffuse*=sun(vWP);
    reflectedLight.indirectDiffuse*=bakedAO;reflectedLight.indirectSpecular*=bakedAO*bakedAO;reflectedLight.directDiffuse*=mix(.42,1.,bakedAO);reflectedLight.directSpecular*=mix(.15,1.,bakedAO);${o.late||''}`)};
 mat.customProgramCacheKey=()=>(o.key||'')+(o.depth?'d':'');return mat}
function mesh(g,mat,o,p){const m=new T.Mesh(g,patch(mat,o));m.castShadow=m.receiveShadow=true;if(o.v){m.customDepthMaterial=patch(new T.MeshDepthMaterial({side:T.DoubleSide}),{...o,depth:true});m.frustumCulled=false}(p||scene).add(m);return m}
const updaters=[],act=Object.fromEntries(SUBJECTS.map(s=>[s.id,0]));
const TRI=`vec3 gN;float gH;
  void tri(vec3 q,vec3 w,inout vec3 n,inout float h,float k){vec3 a=texture2D(tD,q.zy).rgb,b=texture2D(tD,q.xz+.37).rgb,c=texture2D(tD,q.xy+.71).rgb;
   h+=k*(a.b*w.x+b.b*w.y+c.b*w.z);vec2 p=(a.rg*2.-1.)*w.x,q2=(b.rg*2.-1.)*w.y,r=(c.rg*2.-1.)*w.z;n+=k*(vec3(0.,p.g,p.r)+vec3(q2.r,0.,q2.g)+vec3(r.r,r.g,0.));}`;
/* leaves glow when the sun is behind them */
const LEAF='{vec3 V=normalize(vViewPosition);vec3 Lk=normalize((viewMatrix*vec4(uKey,0.)).xyz);float bk=pow(max(0.,dot(V,-normalize(Lk+normal*.4))),2.);totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.15,1.1,.55)*vX.z*(.09+.55*bk)*vX.w;}';
/* instances: position and scale, rotation, tint and phase */
const LV='attribute vec4 iP,iQ,iT;varying vec4 vT;varying vec3 vL;vec3 qr(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}\n';
const WINDV='float wv=sin(uT*1.15+iP.x*1.7+iP.z*1.3)*.6+sin(uT*2.3+iP.x*3.1+aX.y*6.283)*.4;float am=aX.x*iP.w*WA*(.6+.4*sin(uT*.31+iP.x));w0.x+=am*wv;w0.z+=am*.6*cos(uT*1.4+aX.y*6.283+iP.x*2.);';
function planted(k,mat,o={}){const g0=geo(k),ig=new T.InstancedBufferGeometry();ig.index=g0.index;for(const a in g0.attributes)ig.setAttribute(a,g0.attributes[a]);const I=H['i_'+k],F=new Float32Array(bin,I.o,I.n*12),ib=new T.InstancedInterleavedBuffer(F,12);
 ig.setAttribute('iP',new T.InterleavedBufferAttribute(ib,4,0));ig.setAttribute('iQ',new T.InterleavedBufferAttribute(ib,4,4));ig.setAttribute('iT',new T.InterleavedBufferAttribute(ib,4,8));ig.instanceCount=Math.ceil(I.n*(coarse?(o.few||1):1));
 return mesh(ig,mat,{...o,key:'pl'+(o.key||k),vpars:LV+(o.vpars||''),v:`{vec3 lp=transformedP;${o.move||''}vL=lp;vec3 w0=qr(iQ,lp*iP.w);${o.wind?WINDV.replace('WA',o.wind.toFixed(4)):''}transformedP=iP.xyz+w0;${o.after||''}objectNormal=normalize(qr(iQ,objectNormal));vT=iT;}`,fpars:'varying vec4 vT;varying vec3 vL;'+(o.fpars||''),color:'diffuseColor.rgb*=vT.rgb;'+(o.color||''),emit:(o.leaf?LEAF:'')+(o.emit||'')})}

async function build(){
 const names=['detail','puff'],L=await Promise.all(names.map(k=>loadTex(D[k]))),X={};names.forEach((k,i)=>X[k]=L[i]);
 {const t=X.detail;t.wrapS=t.wrapT=T.RepeatWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=coarse?2:6;U.tD.value=t}X.puff.premultiplyAlpha=false;
 /* image-based light: open sky, a low warm sun, pale cliffs, green below */
 {const e=new T.Scene();e.background=new T.Color(0x6f7f8e);const box=(c,i,x,y,z,w,h)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)};
  box(0xffe0b0,9,-4.5,6,5,4.2,3.2);box(0xa9cdf2,2.3,0,8,0,12,12);box(0xc9dcf0,1.5,6,2,-4,6,6);box(0xffd2a0,1.3,-6,1.5,-2,5,6);box(0x5f6a3c,.8,0,-6,0,12,12);
  const p=new T.PMREMGenerator(renderer);scene.environment=p.fromScene(e,.04).texture;scene.environmentIntensity=.50}
 buildLand();buildPlants();buildWater();buildFalls(X.puff);buildParts();buildBeasts();buildBirds();buildTrout();buildFrog();buildOak();buildPine();buildSnow();buildDogwood();buildDome();buildPlinth();buildMotes();buildLights();buildBackdrop();buildHits()}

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

/* ---------- the bear and the deer: bones, coats and eyes ---------- */
const Y=V3(0,1,0),noise1=(t,s=0)=>Math.sin(t+s)*.5+Math.sin(t*1.93+s*2.1)*.3+Math.sin(t*3.07+s*3.7)*.2,M4=()=>new T.Matrix4(),m1=M4(),m2=M4(),e1=new T.Euler(0,0,0,'YZX');
const look=(o,d)=>o.quaternion.setFromUnitVectors(V3(0,0,1),d.normalize());
const axes=(d,p)=>{const x=d.clone().normalize(),z=p.clone().addScaledVector(x,-p.dot(x)).normalize();return M4().makeBasis(x,z,x.clone().cross(z))};
function eye(r,iris,rim,pupil,ia,slit=0){const m=new T.MeshPhysicalMaterial({color:0xffffff,roughness:.06,clearcoat:1,clearcoatRoughness:.02,envMapIntensity:1.5});m.onBeforeCompile=s=>{Object.assign(s.uniforms,{cI:{value:new T.Color(iris)},cR:{value:new T.Color(rim)}});s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vG;').replace('#include <begin_vertex>','#include <begin_vertex>\nvG=normalize(position);');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vG;uniform vec3 cI,cR;').replace('#include <color_fragment>',`vec3 g=normalize(vG);float a=acos(clamp(g.z,-1.,1.)),th=atan(g.y,g.x),pu=${slit?`g.z>0.?length(vec2(g.x*${(1-slit*.35).toFixed(2)},g.y*${(1+slit*1.6).toFixed(2)})):9.`:'a'};vec3 c=cI*(.76+.24*sin(th*29.)*sin(th*17.+1.))*mix(1.35,.60,smoothstep(${pupil.toFixed(2)},${ia.toFixed(2)},a));c=mix(vec3(.004),c,smoothstep(${(pupil-.04).toFixed(2)},${(pupil+.03).toFixed(2)},pu));c=mix(c,cR,smoothstep(${(ia-.10).toFixed(2)},${ia.toFixed(2)},a));diffuseColor.rgb=c;`)};m.customProgramCacheKey=()=>'eye'+pupil+ia+slit;const e=new T.Mesh(new T.SphereGeometry(r,28,20),m);e.castShadow=false;return e}
const COAT='if(uCm>0.){float l=dot(diffuseColor.rgb,vec3(.35,.5,.15))/.055;diffuseColor.rgb=mix(diffuseColor.rgb,uCo*clamp(l,.25,2.4),vX.z*uCm);}';
class Beast{
 constructor(id,o){const r=M.rigs[id],n=r.bones.length;this.id=id;this.r=r;this.o=o;this.ph=id.length*1.7;this.ix=Object.fromEntries(r.bones.map((b,i)=>[b,i]));this.piv=r.piv.map(p=>V3(...p));this.M=r.bones.map(M4);this.uB={value:new Float32Array(n*12)};this.rot={};this.off=V3(0,0,0);this.g=new T.Group();this.g.matrixAutoUpdate=false;scene.add(this.g);this.pos=V3(o.p[0],ground(o.p[0],o.p[1]),o.p[1]);this.yaw=o.yaw;this.pitch=0;this.roll=0;this.S=o.s;this.blink=0;
  this.legs=[];for(const k of['L','R','FL','FR']){const i=[1,2,3,4].map(j=>this.ix[k+j]),[h,kn,a,t]=i.map(j=>this.piv[j]);const ax=a.clone().sub(h).normalize(),b=kn.clone().sub(h);b.addScaledVector(ax,-b.dot(ax));if(b.length()<.012)b.set(.02,0,0);b.normalize();this.legs.push({k,i,h,kn,a,t,b,l1:kn.distanceTo(h),l2:a.distanceTo(kn),F1:axes(kn.clone().sub(h),b).invert(),F2:axes(a.clone().sub(kn),b).invert(),par:r.par[i[0]],T:t.clone(),phi:0,toe:0,hang:null,att:0})}
  this.co={value:new T.Color(1,1,1)};this.cm={value:0};const un={uB:this.uB,uRo:this.ro={value:new T.Matrix3()},uCo:this.co,uCm:this.cm},vp=`uniform vec4 uB[${n*3}];attribute vec4 aI,aW;`,
   v=`{vec4 a=vec4(0.),b=vec4(0.),c=vec4(0.);for(int i=0;i<4;i++){int k=int(aI[i]+.5)*3;float w=aW[i]/127.;a+=uB[k]*w;b+=uB[k+1]*w;c+=uB[k+2]*w;}vec4 p4=vec4(transformedP,1.);transformedP=vec3(dot(a,p4),dot(b,p4),dot(c,p4));objectNormal=normalize(vec3(dot(a.xyz,objectNormal),dot(b.xyz,objectNormal),dot(c.xyz,objectNormal)));}`;
  mesh(geo('b_'+id),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.7,side:T.DoubleSide,sheen:.15,sheenRoughness:.5,sheenColor:new T.Color(...o.sheen)}),{key:'sk'+id,rest:true,uniforms:un,vpars:vp,v,fpars:'uniform vec3 uCo;uniform float uCm;',color:'diffuseColor.rgb*=mix(1.,.80,vX.x);'+COAT,rough:'roughnessFactor=mix(roughnessFactor,.26,smoothstep(.2,.65,vX.y));',late:'reflectedLight.directSpecular*=1.+vX.y;'},this.g);
  this.fur(id,o.fur,un,vp,v);
  this.eyes=r.meta.eyes.map(([p,rr],i)=>{rr*=o.er||1;const G=new T.Group(),z=i?-1:1,e=eye(rr,o.iris,0x0b0705,o.pupil,o.ia||1.15,o.slit||0);e.quaternion.setFromUnitVectors(V3(0,0,1),V3(o.ef??.3,o.eu??.06,z).normalize());G.matrixAutoUpdate=false;G.add(e);const lid=new T.Mesh(new T.SphereGeometry(rr*1.06,20,10,0,6.2832,0,1.45),new T.MeshStandardMaterial({color:o.lid,roughness:.7}));const lg=new T.Group();lg.add(lid);G.add(lg);this.g.add(G);return{G,p:V3(...p),e,lg,z}});
  this.hits=r.meta.hits.map(h=>({p:V3(h[0],h[1],h[2]),r:h[3],b:h[4],m:null}))}
 /* the coat: one tapered blade per hair, rooted in the skin and coloured from it */
 fur(id,o,un,vp,v){const g=geo('b_'+id),P=g.attributes.position.array,Nn=g.attributes.normal,Co=g.attributes.color.array,ix=g.index.array,ax=g.attributes.aX.array,bi=g.attributes.aI.array,bw=g.attributes.aW.array,nT=ix.length/3,cdf=new Float32Array(nT),q=V3(0,0,0),nv=V3(0,0,0),fl=V3(0,0,0),sd=V3(0,0,0),a=V3(0,0,0),b=V3(0,0,0),c=V3(0,0,0),x1=V3(0,0,0),x2=V3(0,0,0);let tot=0;
  for(let i=0;i<nT;i++){const A=ix[i*3],B=ix[i*3+1],C=ix[i*3+2];a.fromArray(P,A*3);b.fromArray(P,B*3);c.fromArray(P,C*3);const f=Math.min(ax[A*4],ax[B*4],ax[C*4])/255;tot+=x1.subVectors(b,a).cross(x2.subVectors(c,a)).length()*(f>.5?o.den(a):0);cdf[i]=tot}
  const n=coarse?o.n*.45|0:o.n,pos=new Float32Array(n*9),nr=new Int8Array(n*12),cc=new Uint16Array(n*9),xx=new Uint8Array(n*12),bI=new Uint8Array(n*12),bW=new Uint8Array(n*12);let seed=7;const R=()=>(seed=(seed*16807)%2147483647)/2147483647;const wd=coarse?1.45:1;
  for(let k=0;k<n;k++){const r=R()*tot;let lo=0,hi=nT-1;while(lo<hi){const m=lo+hi>>1;cdf[m]<r?lo=m+1:hi=m}const A=ix[lo*3],B=ix[lo*3+1],C=ix[lo*3+2];let s=R(),t=R();if(s+t>1){s=1-s;t=1-t}const w=1-s-t;q.set(0,0,0);nv.set(0,0,0);let cr=0,cg=0,cb=0;for(const[j,f]of[[A,w],[B,s],[C,t]]){q.x+=P[j*3]*f;q.y+=P[j*3+1]*f;q.z+=P[j*3+2]*f;nv.x+=Nn.getX(j)*f;nv.y+=Nn.getY(j)*f;nv.z+=Nn.getZ(j)*f;cr+=Co[j*3]*f;cg+=Co[j*3+1]*f;cb+=Co[j*3+2]*f}nv.normalize();
   let near=9;for(const[p,rr]of M.rigs[id].meta.eyes)near=Math.min(near,Math.hypot(q.x-p[0],q.y-p[1],q.z-p[2])/rr);const L=o.len(q,nv)*(.65+.7*R())*ss(1.02,o.eyeR||2.2,near);o.flow(q,nv,fl);fl.addScaledVector(nv,-fl.dot(nv)).normalize();fl.x+=(R()-.5)*o.mess;fl.y+=(R()-.5)*o.mess;fl.z+=(R()-.5)*o.mess;sd.crossVectors(nv,fl).normalize();const W=o.w*wd,rn=R()*255,li=o.lift,nx=clamp(nv.x+(R()-.5)*.5,-1,1),ny=clamp(nv.y+(R()-.5)*.5,-1,1),nz=clamp(nv.z+(R()-.5)*.5,-1,1);
   for(let m=0;m<3;m++){const d=k*9+m*3,tp=m===2,sg=m?1:-1;pos[d]=q.x+(tp?fl.x*L+nv.x*L*li:sd.x*W*sg);pos[d+1]=q.y+(tp?fl.y*L+nv.y*L*li:sd.y*W*sg);pos[d+2]=q.z+(tp?fl.z*L+nv.z*L*li:sd.z*W*sg);cc[d]=cr;cc[d+1]=cg;cc[d+2]=cb;const h=k*12+m*4;nr[h]=nx*127;nr[h+1]=ny*127;nr[h+2]=nz*127;xx[h]=tp?255:0;xx[h+1]=rn;xx[h+2]=ax[A*4+2];xx[h+3]=ax[A*4+3];for(let z=0;z<4;z++){bI[h+z]=bi[A*4+z];bW[h+z]=bw[A*4+z]}}}
  const hg=new T.BufferGeometry();hg.setAttribute('position',new T.BufferAttribute(pos,3));hg.setAttribute('normal',new T.InterleavedBufferAttribute(new T.InterleavedBuffer(nr,4),3,0,true));hg.setAttribute('color',new T.BufferAttribute(cc,3,true));hg.setAttribute('aX',new T.BufferAttribute(xx,4,true));hg.setAttribute('aI',new T.BufferAttribute(bI,4));hg.setAttribute('aW',new T.BufferAttribute(bW,4));
  const h=new T.Mesh(hg,patch(new T.MeshStandardMaterial({vertexColors:true,roughness:.58,side:T.DoubleSide}),{key:'hair'+id,uniforms:un,vpars:vp,v,fpars:'uniform vec3 uCo;uniform float uCm;',color:COAT+'diffuseColor.rgb*=mix(.50,1.32,vX.x)*(.78+.44*vX.y);'}));h.frustumCulled=false;h.receiveShadow=true;this.g.add(h);updaters.push(()=>{const d=cam.position.distanceTo(this.pos),f=clamp(1.35-(d-2)/9,.34,1);hg.setDrawRange(0,Math.floor(n*f)*3)})}
 R(b){return this.rot[b]||(this.rot[b]=[0,0,0])}
 zero(){for(const k in this.rot){const q=this.rot[k];q[0]=q[1]=q[2]=0}this.off.set(0,0,0);this.blink=0;for(const l of this.legs){l.T.copy(l.t);l.phi=0;l.toe=0;l.att=0}}
 spread(names,x,y,z){const n=names.length;for(const b of names){const r=this.R(b);r[0]+=x/n;r[1]+=y/n;r[2]+=z/n}}
 pose(){const r=this.r,Ms=this.M;
  for(let i=0;i<Ms.length;i++){const nm=r.bones[i];if(this.legs.some(l=>l.i.includes(i)))continue;const R=this.rot[nm],p=this.piv[i],P=r.par[i];if(R){e1.set(R[0],R[1],R[2],'YZX');m1.makeRotationFromEuler(e1)}else m1.identity();m1.setPosition(p.x+(P<0?this.off.x:0),p.y+(P<0?this.off.y:0),p.z+(P<0?this.off.z:0));m1.multiply(m2.makeTranslation(-p.x,-p.y,-p.z));if(P<0)Ms[i].copy(m1);else Ms[i].multiplyMatrices(Ms[P],m1)}
  for(const l of this.legs){const P=Ms[l.par],h=l.h.clone().applyMatrix4(P);if(l.att>0)l.T.lerp(h.clone().add(l.hang),l.att);m1.makeRotationZ(l.phi);const a=l.a.clone().sub(l.t).applyMatrix4(m1).add(l.T);const d=a.clone().sub(h);let D0=d.length();const mx=(l.l1+l.l2)*.9995;if(D0>mx){a.copy(h).addScaledVector(d,mx/D0);d.copy(a).sub(h);D0=mx}
   const ax=d.clone().divideScalar(D0),b=l.b.clone().transformDirection(P);b.addScaledVector(ax,-b.dot(ax)).normalize();const x=(l.l1*l.l1-l.l2*l.l2+D0*D0)/(2*D0),y=Math.sqrt(Math.max(0,l.l1*l.l1-x*x)),k=h.clone().addScaledVector(ax,x).addScaledVector(b,y);
   Ms[l.i[0]].multiplyMatrices(axes(k.clone().sub(h),b),l.F1).setPosition(0,0,0);let o=l.h.clone().applyMatrix4(Ms[l.i[0]]);Ms[l.i[0]].setPosition(h.x-o.x,h.y-o.y,h.z-o.z);
   Ms[l.i[1]].multiplyMatrices(axes(a.clone().sub(k),b),l.F2).setPosition(0,0,0);o=l.kn.clone().applyMatrix4(Ms[l.i[1]]);Ms[l.i[1]].setPosition(k.x-o.x,k.y-o.y,k.z-o.z);
   Ms[l.i[2]].makeRotationZ(l.phi);o=l.a.clone().applyMatrix4(Ms[l.i[2]]);Ms[l.i[2]].setPosition(a.x-o.x,a.y-o.y,a.z-o.z);const t=l.t.clone().applyMatrix4(Ms[l.i[2]]);Ms[l.i[3]].makeRotationZ(l.phi+l.toe);o=l.t.clone().applyMatrix4(Ms[l.i[3]]);Ms[l.i[3]].setPosition(t.x-o.x,t.y-o.y,t.z-o.z)}
  const B=this.uB.value;for(let i=0;i<Ms.length;i++){const e=Ms[i].elements;for(let k=0;k<3;k++)for(let c=0;c<4;c++)B[i*12+k*4+c]=e[c*4+k]}
  e1.set(this.roll,this.yaw,this.pitch,'YZX');this.g.matrix.makeRotationFromEuler(e1).scale(V3(this.S,this.S,this.S)).setPosition(this.pos);this.g.matrixWorldNeedsUpdate=true;this.ro.value.setFromMatrix4(this.g.matrix).multiplyScalar(1/this.S);
  const hd=this.M[this.ix.head];for(const e of this.eyes){e.G.matrix.copy(hd).multiply(m1.makeTranslation(e.p.x,e.p.y,e.p.z));e.lg.rotation.set(e.z*mix(this.o.lz??-1.0,.32,clamp(this.blink,0,1)),0,0);e.G.matrixWorldNeedsUpdate=true}
  for(const h of this.hits)if(h.m){h.m.position.copy(h.p).applyMatrix4(this.M[h.b]).applyMatrix4(this.g.matrix);h.m.updateMatrixWorld()}}}
let BR,DE;const ANT={value:.62};
function buildBeasts(){
 const flat=(q,nv,f)=>{const az=Math.abs(q.z);return az};
 BR=new Beast('bear',{p:[-.60,.36],yaw:-.36,s:.78,iris:0x3a1d0c,lid:0x3a2516,pupil:.55,er:.92,lz:-1.15,ef:.55,eu:.10,sheen:[.55,.38,.22],
  fur:{n:88000,w:.00125,lift:.42,mess:.42,den:a=>a.x>.47&&a.y>.34?2.6:a.y>.08&&a.y<.37?2.0:1,len:(q,n)=>{if(q.x>.44&&q.y>.33){const m=ss(.52,.64,q.x);return mix(.019,.0055,m)}return q.y<.10?.016:n.y<-.4?.040:q.y<.22?.030:.031},flow:(q,n,f)=>{if(q.x>.46&&q.y>.34)f.set(q.x-.78,q.y-.47,q.z*1.2);else if(q.y<.20)f.set(-.35,-1,0);else f.set(-1,-.62*(Math.abs(q.z)>.05?1:.2),0)}}});
 DE=new Beast('deer',{p:[.66,-.13],yaw:-2.62,s:.66,iris:0x2a1408,lid:0x6b4a30,pupil:.60,slit:.8,er:1.10,ia:1.3,lz:-1.2,ef:.30,eu:.06,sheen:[.6,.45,.3],
  fur:{n:56000,w:.00085,lift:.24,mess:.22,den:a=>a.x>.38&&a.y>.68?2.4:1,len:(q,n)=>{if(q.x>.375&&q.y>.68)return mix(.0105,.0038,ss(.45,.55,q.x));return q.x<-.355&&q.y>.42?.022:q.y<.30?.0065:.0125},flow:(q,n,f)=>{if(q.x>.375&&q.y>.68)f.set(q.x-.62,q.y-.74,q.z*1.2);else if(q.y<.36)f.set(-.15,-1,0);else if(q.x>.24)f.set(-.75,-1,0);else f.set(-1,-.45*(Math.abs(q.z)>.03?1:.1),0)}}});
 for(const k of['antL','antR']){const m=mesh(geo(k),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.85,sheen:1,sheenRoughness:.35,sheenColor:new T.Color(.75,.58,.42)}),{key:'ant',vpars:'uniform float uG;',v:'{float r=aX.y*.02,k=clamp((uG-aX.x)/.09,0.,1.);k=sqrt(k);transformedP-=objectNormal*r*(1.-k*mix(.72,1.,smoothstep(.1,.9,uG)));}',emit:'totalEmissiveRadiance+=diffuseColor.rgb*.10+vec3(.55,.16,.05)*smoothstep(.16,.02,uG-vX.x)*step(vX.x,uG)*uGl;',fpars:'uniform float uG,uGl;',uniforms:{uG:ANT,uGl:ANTG}},DE.g);m.matrixAutoUpdate=false;m.matrix=DE.M[DE.ix.head];m.updateMatrixWorld=function(){this.matrixWorld.multiplyMatrices(DE.g.matrixWorld,this.matrix);this.normalMatrix.getNormalMatrix(this.matrixWorld)}}
 /* coats a black bear can have: black, brown, cinnamon, blond */
 const C=[[.0065,.0060,.0062],[.075,.034,.0145],[.215,.074,.022],[.52,.31,.135]].map(c=>new T.Color(...c));let up=0,cm=0,k=1;const hang=[V3(.115,-.235,.075),V3(.150,-.205,-.075)];BR.legs[2].hang=hang[0];BR.legs[3].hang=hang[1];
 updaters.push((t,dt)=>{const b=BR,c=clock.bear,on=focus===0&&c<30,p=b.ph;b.zero();up=ap(up,on?win(c,.5,2.0,cue('bear',2)+3.2,cue('bear',2)+5.2):0,dt,on?7:2);const q=up,br=Math.sin(t*1.3+p);
  const want=!on||c>14.2?[1,0]:c<cue('bear',0)-.5?[1,ss(.3,1.2,c)*.0]:c<cue('bear',1)-.1?[0,1]:c<cue('bear',2)-.1?[1,1]:c<cue('bear',2)+1.35?[2,1]:[3,1];cm=ap(cm,want[1],dt,3.2);if(want[1])b.co.value.lerp(C[want[0]],1-Math.exp(-dt*3.4));else if(cm<.02)b.co.value.copy(C[1]);b.cm.value=cm;
  b.R('hip')[2]+=1.02*q;b.off.x+=.11*q;b.off.y+=.055*q+.003*br;b.R('chest')[2]+=.10*q+.010*br;b.spread(['neck1','neck2'],0,noise1(t*.23,p)*.30*(1-q*.4)+.42*q*win(c,2.0,3.2,12,14),-.42*q+.05*Math.sin(t*.35)*(1-q));b.R('head')[2]+=-.50*q+.05*Math.sin(t*5.2)*q*win(c,1.6,2.0,4.6,5.4)+.06*noise1(t*.4,2);b.R('head')[1]+=.20*q+noise1(t*.21,4)*.18;b.R('head')[0]+=.05*noise1(t*.3,1);
  for(const l of b.legs)if(l.hang){const e=ss(.06,.42,q);l.att=e;l.phi=-1.15*e;l.T.y+=.02*Math.sin(q*3.14)}
  b.R('earL')[0]+=.10*noise1(t*.9,1);b.R('earR')[0]-=.10*noise1(t*.8,3);const z=(t*.9+p*3)%4.9;b.blink=z<.16?Math.sin(z/.16*3.14):0;b.off.z+=.005*Math.sin(t*.45)*(1-q);b.pose()});
 let an=.62,al=0;updaters.push((t,dt)=>{const b=DE,c=clock.deer,on=focus===1&&c<30,p=b.ph;b.zero();const st=cue('deer',0)+1.6,g=!on?.62:c<1.4?mix(.62,1.06,ss(.2,1.2,c)):c<st+.8?mix(1.06,.05,ss(cue('deer',0)-.6,cue('deer',0)+.9,c)):c<14.6?mix(.05,1.08,Math.pow(clamp((c-st-.8)/(cue('deer',2)+2.3-st-.8),0,1),.9)):.62;an=ap(an,g,dt,on?9:1.3);ANT.value=an;ANTG.value=ap(ANTG.value,on&&c>st+.6&&c<cue('deer',2)+2.4?1:0,dt,4);
  al=ap(al,on?1:0,dt,2);const gz=(1-al)*ss(.35,.75,Math.sin(t*.17+1.2));/* now and then he grazes */b.spread(['neck1','neck2','neck3'],0,noise1(t*.21,p)*.40*(1-gz)*(1-al*.5)+.18*al,-1.30*gz+.03*Math.sin(t*.8));b.R('head')[2]+=.10*gz-.03*al+.05*gz*Math.sin(t*6)+.04*noise1(t*.5,3);b.R('head')[1]+=.10*al+noise1(t*.33,8)*.22*(1-gz);b.R('head')[0]+=.06*noise1(t*.41,5);b.R('hip')[2]-=.0;b.off.y-=.012*gz;b.R('chest')[2]-=.10*gz;
  const jk=(k,s)=>{const n=Math.floor(t/k+s),f=ss(0,.12,(t/k+s-n)*k),r=i=>{const v=Math.sin(i*127.1+s*31)*43758.5;return v-Math.floor(v)};return mix(r(n),r(n+1),f)-.5};b.R('earL')[1]+=.95*jk(1.7,.3);b.R('earL')[0]+=.35*jk(2.3,.9);b.R('earR')[1]+=.95*jk(1.9,1.7);b.R('earR')[0]+=.35*jk(2.6,2.2);b.R('tail1')[1]+=.5*Math.sin(t*9)*Math.pow(Math.max(0,Math.sin(t*.6)),8);b.R('chest')[2]+=.008*Math.sin(t*1.6);const z=(t*.8+p)%3.7;b.blink=z<.16?Math.sin(z/.16*3.14):0;b.pose()})}
const ANTG={value:0};

/* ---------- birds ---------- */
const E3=new T.Euler(0,0,0,'YZX'),jerk=(t,k,s=0)=>{t+=s;const n=Math.floor(t/k),f=ss(0,.16,(t/k-n)*k);const r=i=>{const v=Math.sin(i*127.1+k*31+s)*43758.5;return v-Math.floor(v)};return mix(r(n),r(n+1),f)-.5};
const BIRD={};
function mkBird(pre,pos,fwd,S,piv,hd,ep,er,iris,ib,crest){const G=new T.Group(),x=fwd.clone().normalize(),z=x.clone().cross(Y).normalize(),y=z.clone().cross(x),W=new T.Group();G.matrixAutoUpdate=false;const base=M4().makeBasis(x.clone().multiplyScalar(S),y.multiplyScalar(S),z.clone().multiplyScalar(S));G.matrix.copy(base).setPosition(pos);G.updateMatrixWorld(true);scene.add(G);G.add(W);
 const B={uHd:{value:new T.Matrix3()},uRf:{value:0},uWet:{value:0}},f3=a=>`vec3(${a.map(q=>q.toFixed(3)).join(',')})`;const vp='uniform mat3 uHd;uniform float uRf;\n',hw=`{float w=smoothstep(-.035,.075,dot(transformedP-${f3(piv)},normalize(${f3(hd)})));vec3 q=transformedP-${f3(piv)};transformedP=${f3(piv)}+mix(q,uHd*q,w);objectNormal=normalize(mix(objectNormal,uHd*objectNormal,w));}`,br='transformedP+=objectNormal*.0030*sin(uT*2.3);';
 const wet='diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.50,.58,.58)*(.5+.9*dot(diffuseColor.rgb,vec3(.33))*3.),uWet*.34);';
 mesh(geo(pre+'_body'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.55}),{key:pre+'b',uniforms:B,vpars:vp,v:br+hw,rest:true,fpars:'uniform float uWet;',color:wet,emit:'totalEmissiveRadiance+=diffuseColor.rgb*uWet*.22;'},W);
 const f=mesh(geo(pre+'_feath'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.48,side:T.DoubleSide,sheen:.6,sheenRoughness:.4,sheenColor:new T.Color(...ib)}),{key:pre+'f',uniforms:B,vpars:vp,v:br+'transformedP+=objectNormal*aX.x*uRf*.022*(.6+.8*aX.z);'+hw,fpars:'uniform float uWet;',color:`float av=abs(vX.y-.5)*2.;float bb=sin((vX.x+av*.55)*130.);float nr=smoothstep(2.6,.8,vViewPosition.z);diffuseColor.rgb*=mix(1.,.95+.06*bb,nr)*mix(1.07,.86,av*av);diffuseColor.rgb+=diffuseColor.rgb*exp(-pow(av/.06,2.))*.20*nr;diffuseColor.rgb*=.78+.44*vX.z;`+wet,emit:'totalEmissiveRadiance+=diffuseColor.rgb*uWet*.22;'},W);f.castShadow=!coarse;
 const head=new T.Group();head.matrixAutoUpdate=false;W.add(head);const bm=()=>new T.MeshPhysicalMaterial({vertexColors:true,roughness:.30,clearcoat:.5,clearcoatRoughness:.3,side:T.DoubleSide}),bi=M.birds.bill[{jay:0,wood:1,dip:2}[pre]];const up=mesh(geo(pre+'_up'),bm(),{key:'bill'},head),lg=new T.Group();lg.position.set(bi[0]-.02,bi[1],0);head.add(lg);const lo=mesh(geo(pre+'_lo'),bm(),{key:'bill'},lg);lo.position.set(.02-bi[0],-bi[1],0);
 const eyes=[-1,1].map(s=>{const e=eye(er,...iris);e.position.set(ep[0],ep[1],s*ep[2]);look(e,V3(.30,.05,s));head.add(e);const l=new T.Mesh(new T.SphereGeometry(er*1.07,18,10,0,6.3,0,Math.PI/2),new T.MeshStandardMaterial({color:crest?0x141416:0xd9dcd8,roughness:.35,transparent:!crest,opacity:crest?1:.93}));l.position.copy(e.position);head.add(l);l.s=s;return l});
 let cr=null;if(crest){cr=new T.Group();cr.position.set(.150,.560,0);head.add(cr);const c=mesh(geo('jay_crest'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.5,side:T.DoubleSide,sheen:.5,sheenColor:new T.Color(.15,.18,.28)}),{key:'crest',uniforms:CR,vpars:'uniform float uCr;',v:'{float a=(uCr-.5)*(.9-.35*aX.z)*aX.x;vec2 p=transformedP.xy-vec2(.185-.115*aX.z,.575);float c=cos(-a),s=sin(-a);transformedP.xy=mat2(c,s,-s,c)*p+vec2(.185-.115*aX.z,.575);}'},cr);c.position.set(-.150,-.560,0)}
 const R=M4(),m4=M4(),b={G,W,B,head,lg,eyes,base,S,pos:pos.clone(),pose(yaw,pit,rol,ox=0,oy=0){E3.set(rol,yaw,pit);R.makeRotationFromEuler(E3);B.uHd.value.setFromMatrix4(R);head.matrix.makeTranslation(...piv).multiply(R).multiply(m4.makeTranslation(-piv[0],-piv[1],-piv[2]));head.matrixWorldNeedsUpdate=true},blink(k){for(const l of eyes)l.rotation.set(l.s*mix(-1.35,1.3,k)*0+(l.s>0?mix(-1.5,.55,k):mix(1.5,-.55,k)),0,0)},place(p,yaw=0,pit=0){m1.makeRotationY(yaw);m2.makeRotationZ(pit);G.matrix.copy(base).multiply(m1).multiply(m2).setPosition(p);G.updateMatrixWorld(true)}};return BIRD[pre]=b}
const CR={uCr:{value:.3}};
function buildBirds(){
 /* Steller's jay on a dead branch */
 {const JB=M.jayb,p=V3(-1.655,1.118,.306),b=mkBird('jay',p,V3(.80,0,.62),.42,[.085,.420,0],[.45,.90,0],[.166,.532,.0585],.0138,[0x2a1a10,0x060505,.62,1.2],[.10,.30,.75],true);
  updaters.push((t,dt)=>{const c=clock.jay,on=focus===3&&c<30,a=act.jay;/* the scream, then his own rasp */const sc=on?win(c,.85,1.05,2.05,2.35):0,q=cue('jay',1)-.30,rs=on?[0,.20,.40].reduce((s,d)=>s+win(c,q-.62+d,q-.57+d,q-.50+d,q-.44+d),0):0,mim=on?win(c,cue('jay',2)+.2,cue('jay',2)+.4,cue('jay',2)+1.3,cue('jay',2)+1.6)*.8:0,g=Math.max(sc,rs,mim);
   b.pose(mix(jerk(t,1.9)*1.5,.15+jerk(t,2.4,3)*.75,a),mix(jerk(t,2.7)*.35,.05+jerk(t,3.1)*.2,a)+.30*Math.max(sc,mim)-.12*rs,jerk(t,3.3,5)*.45);b.lg.rotation.z=-.03-.46*g;CR.uCr.value=ap(CR.uCr.value,on?.35+.75*Math.max(sc,mim*.8,rs)+.25*a:.30+.4*Math.max(0,jerk(t,4.1)),dt,9);b.B.uRf.value=.15+.55*Math.max(sc,mim);const z=(t*.7)%2.9;b.blink(z<.12?Math.sin(z/.12*3.14):0);const hop=on?0:Math.pow(Math.max(0,Math.sin(t*.42)),40);b.place(p.clone().add(V3(0,.02*hop,0)),jerk(t,8.3)*.35*(1-a),.02*Math.sin(t*1.1)+.05*g-.06*rs)})}
 /* acorn woodpecker at the granary */
 {const n=V3(Math.cos(HO.a),0,Math.sin(HO.a)),S=.40,p=V3(...HO.p).addScaledVector(n,.128*S).add(V3(0,-.512*S,0)),b=mkBird('wood',p,n.clone().negate(),S,[-.050,.430,0],[.10,1,0],[.018,.545,.0600],.0138,[0xe9e4d2,0x1a1512,.42,1.12],[.12,.22,.26],false);b.eyes.forEach(l=>l.material=new T.MeshStandardMaterial({color:0x17181c}));
  const nut=mesh(geo('acorn'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.38,clearcoat:.4}),{key:'acorn0',color:'if(vX.x>.5)discard;'},scene);nut.scale.setScalar(.42);const mouth=V3(.166,.512,0),hole=V3(...HO.p),qd=new T.Quaternion().setFromUnitVectors(V3(0,-1,0),n.clone().negate());
  updaters.push((t,dt)=>{const c=clock.wood,on=focus===2&&c<30;/* set the acorn, tamp it, then keep tapping */const T0=.95,taps=[1.25,1.50,1.72,1.92,2.10,2.26,cue('wood',1)+.5,cue('wood',1)+.72,cue('wood',1)+.92,cue('wood',1)+1.10,cue('wood',1)+1.26,cue('wood',1)+1.42];let hit=0,wind=0;const T1=on?taps:[0,.16,.31,.45,.58].map(q=>q+Math.floor(t/6.4)*6.4+2),cc=on?c:t;for(const k of T1){const u=cc-k;if(u>-.13&&u<.09){wind+=u<-.03?ss(-.13,-.06,u):1-ss(-.03,0,u);hit+=u>-.03?(1-ss(.0,.09,u))*ss(-.03,0,u):0}}
   const bring=on?1-ss(T0-.35,T0,c):0,lk=on?win(c,2.7,3.0,cue('wood',1)-.1,cue('wood',1)+.3)+win(c,cue('wood',2),cue('wood',2)+.4,14,15):(1-win((t%6.4),1.5,1.8,2.9,3.2));b.pose(jerk(t,1.6)*1.3*lk,-.02+jerk(t,2.3)*.35*lk+.26*wind-.10*hit+.12*bring,jerk(t,2.9)*.4*lk);b.lg.rotation.z=-.02-.16*(on&&c<T0?1:0);b.B.uRf.value=.08;const z=(t*.8)%3.3;b.blink(z<.12?Math.sin(z/.12*3.14):0);
   b.place(p.clone().addScaledVector(n,.022*S*wind*2+.018*bring),0,.10*wind+.05*bring);const s=on?ss(T0-.25,T0,c):1;const mw=mouth.clone().applyMatrix4(b.head.matrix).applyMatrix4(b.G.matrix),deep=on?.010*(taps.filter(q=>c>q).length/taps.length):.010;nut.visible=!on||c>.15;nut.position.copy(mw).lerp(hole.clone().addScaledVector(n,.0125-deep),s);nut.quaternion.copy(qd);
   if(on&&hit>.5&&Math.random()<.5)emit(3,hole.x+n.x*.01,hole.y,hole.z+n.z*.01,n.x*.10+(Math.random()-.5)*.1,.05*Math.random(),n.z*.10+(Math.random()-.5)*.1,.0035,.7);
   NUTS.value=on&&c>cue('wood',2)?mix(-.2,2.4,clamp((c-cue('wood',2)-.1)/4.6,0,1)):-1})}
 /* the dipper: bobs on its boulder, then walks into the river and along the bottom */
 {const r0=V3(...AT.dip).add(V3(0,.004,0)),S=.36,b=mkBird('dip',r0,V3(.86,0,.51),S,[.110,.290,0],[.50,.86,0],[.166,.360,.0530],.0128,[0x2c1a0e,0x070606,.60,1.25],[.20,.22,.24],false),legs=['dip_legL','dip_legR'].map((k,i)=>{const m=mesh(geo(k),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.5,clearcoat:.3}),{key:'leg'},b.G);m.s=i?-1:1;return m});b.W.position.y=0;
  const bed=AT.bed.map(p=>V3(p[0],p[1]+.004,p[2])),curve=new T.CatmullRomCurve3(bed),q=V3(0,0,0),tan=V3(0,0,0);let wet=0,yaw=0,inw=false,film=0;const face=(d)=>Math.atan2(-(d.dot(V3(-.51,0,.86).normalize())),d.dot(V3(.86,0,.51).normalize()));
  updaters.push((t,dt)=>{const c=clock.dipper,on=focus===4&&c<30,t0=1.35,t1=2.05,t2=13.4,t3=14.2;let y=0,pit=0,walk=0,peck=0,wy=0;b.under=false;const idle=!on||c<t0||c>t3,bob=Math.pow(Math.max(0,Math.sin(t*3.6)),3)*(idle?1:0)*(on||Math.sin(t*.5)>-.2?1:0);
   if(idle){q.copy(r0);wy=on?0:jerk(t,5.3)*1.1}
   else if(c<t1){const k=(c-t0)/(t1-t0);q.lerpVectors(r0,bed[0],k);q.y=mix(r0.y,bed[0].y,k*k)+.17*Math.sin(k*3.14)*(1-k*.5);pit=mix(.25,-.95,k);wy=.1}
   else if(c<t2){const h0=cue('dipper',2)-.9,h1=h0+3.3,cw=c<h0?c:c<h1?h0:c-(h1-h0),still=c>h0&&c<h1,k=clamp((cw-t1)/(t2-t1-(h1-h0)),0,1),st=still?Math.round(k*7):k*7,f=st-Math.floor(st),e=clamp((Math.floor(st)+ss(0,.55,f))/7,0,1);curve.getPoint(e,q);curve.getTangent(e,tan);wy=still?face(V3(.93,0,.36).normalize()):face(V3(tan.x,0,tan.z).normalize())+.25*Math.sin(st*3.14);walk=f<.55?Math.sin(f/.55*3.14*3):0;peck=f>.62&&k<.93?Math.sin((f-.62)/.38*3.14):0;pit=-.16-.05*Math.sin(t*4);b.under=true;q.y+=.004*Math.abs(walk)}
   else{const k=(c-t2)/(t3-t2);q.lerpVectors(bed.at(-1),r0,k);q.y=mix(bed.at(-1).y,r0.y,k)+.22*Math.sin(k*3.14);pit=.55*(1-k);wy=2.9*(1-ss(.7,1,k))}
   const wasIn=inw;inw=q.y<-.035;if(on&&inw!==wasIn&&c<20){splash(q.x,q.z,26,.8);if(inw)for(let i=0;i<22;i++)emit(1,q.x+(Math.random()-.5)*.08,q.y-.02-Math.random()*.06,q.z+(Math.random()-.5)*.08,0,-.05,0,.0025+.005*Math.random()**2,2.2)}
   wet=ap(wet,b.under?1:0,dt,b.under?9:2);b.B.uWet.value=wet;if(b.under&&Math.random()<dt*16)emit(1,q.x+(Math.random()-.5)*.05,q.y+.09,q.z+(Math.random()-.5)*.05,0,0,0,.0018+.003*Math.random()**2,2);if(peck>.8&&Math.random()<dt*20)emit(3,q.x+.06,q.y+.02,q.z,(Math.random()-.5)*.1,.03,(Math.random()-.5)*.05,.006,.8);
   yaw+=((wy-yaw+Math.PI*3)%(Math.PI*2)-Math.PI)*(1-Math.exp(-dt*9));b.place(q,yaw,0);const dn=-.030*bob-.022*peck;b.W.position.set(0,dn,0);b.W.rotation.z=pit*(b.under||c>=t0&&c<t3&&on?1:.2)+.10*bob-.42*peck;b.W.position.y+=.0;const air=on&&(c>=t0&&c<t1||c>=t2&&c<t3);legs.forEach((l,i)=>{l.scale.y=clamp(1+dn/.1-(air?.45:0),.4,1.1);l.position.x=.030*walk*l.s;l.position.y=Math.max(0,walk*l.s)*.012});
   b.pose((b.under?.10+(film>.01?.22:0):jerk(t,1.8)*1.2*(idle?1:0)),peck*-.35+jerk(t,2.6)*.25*(idle?1:0),jerk(t,3.4)*.3*(idle?1:0));b.lg.rotation.z=-.02-.25*peck;b.B.uRf.value=b.under?0:.10;
   /* the pale third eyelid: a flick in air, drawn across under water while we look at it */
   const z=(t*1.1)%2.1;film=on&&c>cue('dipper',2)-.1&&c<13?.5+.5*Math.sin((c-cue('dipper',2))*2.6-1.3):z<.14?Math.sin(z/.14*3.14):0;b.blink(film);b.q=q});
  b.legs=legs}
}

/* ---------- rainbow trout ---------- */
const SWIM='uniform float uW,uSw,uBd,uFl;vec3 swim(vec3 p,float fin,float typ){float s=max(0.,-p.x-.24);p.z+=s*s*uBd+s*(.35+s)*uSw*sin(uW-s*4.6);if(typ>.05&&typ<.55)p.z+=fin*uFl*sin(p.x*36.+uW*1.25+typ*7.);if(typ>.9)p.z+=fin*uSw*.30*sin(uW-4.4);return p;}\n';
const RAYS=(n,c)=>`{float rr=abs(fract(vX.x*${n}.)-.5)*2.;float ry=smoothstep(.25,.75,rr);diffuseColor.a=vX.w*mix(${c},1.,ry);diffuseColor.rgb*=mix(1.14,.70,ry);}`;
const SPOT='vec2 h2(vec2 p){return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453);}float spots(vec2 p){vec2 i=floor(p),f=fract(p);float m=9.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){vec2 g=vec2(x,y),o=h2(i+g);m=min(m,length(g+.18+.64*o-f)-.05-.13*o.x);}return smoothstep(.09,.0,m);}\n';
let TR;
function buildTrout(){const G=new T.Group(),S=.50,u={uW:{value:0},uSw:{value:.12},uBd:{value:0},uFl:{value:.012}};G.matrixAutoUpdate=false;scene.add(G);const sw={uniforms:u,vpars:SWIM,rest:true};
 mesh(geo('trout'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.30,clearcoat:.65,clearcoatRoughness:.2,metalness:.10,iridescence:.35,iridescenceIOR:1.35}),{...sw,key:'trout',v:'transformedP=swim(transformedP,0.,0.);',fpars:SPOT,
  color:`{float side=sign(vON.z+1e-4);vec2 q=vOP.xy;float hh=vX.x;float sp=spots(vec2(q.x*37.+side*7.,q.y*37.))*smoothstep(.44,.62,hh+.20*smoothstep(-.62,-.85,q.x))*smoothstep(-.03,-.16,q.x);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.018,.020,.014),sp*.88);
   vec2 sc=vec2(q.x*92.,q.y*92.);sc.x+=.5*mod(floor(sc.y),2.);vec2 f=fract(sc)-.5;float sl=smoothstep(.20,.62,length(f+vec2(.2,0.)));diffuseColor.rgb*=mix(1.06,.86,sl*smoothstep(-.21,-.25,q.x));
   float gl=abs(length((q-vec2(-.125,-.012))*vec2(1.,.92))-.088);float gc=smoothstep(.0050,.0015,gl)*step(q.x,-.13)*smoothstep(.085,.06,abs(q.y+.01));float mo=smoothstep(.0035,.0010,abs(q.y+.0205+.10*(-q.x)))*step(-.095,q.x);diffuseColor.rgb*=1.-.72*max(gc,mo);if(!gl_FrontFacing)diffuseColor.rgb*=.3;}`,emit:'totalEmissiveRadiance+=diffuseColor.rgb*.09;'},G);
 const f=mesh(geo('trout_fins'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.42,side:T.DoubleSide,transparent:true}),{...sw,key:'troutf',v:'transformedP=swim(transformedP,aX.y,aX.z);',fpars:SPOT,color:RAYS(15,.55)+'diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.02),spots(vOP.xy*37.)*.8*(1.-step(.35,vX.z)*step(vX.z,.45))*step(.1,vX.z));',emit:'totalEmissiveRadiance+=diffuseColor.rgb*.10;'},G);f.renderOrder=1;f.receiveShadow=false;
 const pc=M.trout.pec,P=[-1,1].map(s=>{const h=new T.Group();h.position.set(pc[0],pc[1],s*pc[2]);const m=mesh(geo('trout_pec'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.4,side:T.DoubleSide,transparent:true}),{key:'tpec',noAO:true,color:RAYS(11,.5)});m.scale.x=-1;m.rotation.y=0;m.renderOrder=1;h.add(m);h.s=s;G.add(h);return h});
 for(const s of[-1,1]){const e=eye(M.trout.er,0xc9a24a,0x14120c,.52,1.05);const q=M.trout.eye;e.position.set(q[0],q[1],s*(q[2]-.004));look(e,V3(.12,.05,s));G.add(e)}
 const p=V3(.12,-.17,1.62),x=V3(-1,0,0),y=V3(0,1,0),z=V3(0,0,1);let ph=0,wasUp=false,lead=V3(-1,0,-.2).normalize();TR={G,p,hits:null};
 /* a leap: up through the surface toward the falls, and back */
 const J=[1.30,cue('trout',1)-.35],DU=.95;
 updaters.push((t,dt)=>{const c=clock.trout,on=focus===5&&c<30;let gx=.16+.05*Math.sin(t*.35),gy=-.165+.014*Math.sin(t*.8),gz=1.60+.035*Math.sin(t*.27),pit=.04*Math.sin(t*.6),sp=.5,jump=-1;if(focus===4){gx=.17;gz=1.02;gy=-.13}if(on)for(const j of J){const k=(c-j)/DU;if(k>=0&&k<=1)jump=k;else if(k>-.7&&k<0){sp=3;gy-=.07*ss(-.7,-.2,k);gx+=.12*ss(-.7,-.1,k)}else if(k>1&&k<2.4){gx=mix(-.10,gx,ss(1,2.4,k))}}
  if(jump>=0){const k=jump;p.set(mix(.28,-.12,k),-.235+.58*4*k*(1-k)*.92,mix(1.62,1.58,k));pit=Math.atan2(.58*3.68*(1-2*k),.40)*.80;sp=4;x.set(-Math.cos(pit),Math.sin(pit),-.08).normalize()}
  else{const v=V3(gx,gy,gz).sub(p);p.addScaledVector(v,1-Math.exp(-dt*(on?3.2:1.4)));lead.set(-1,.10*Math.sin(t*.5),-.22+.16*Math.sin(t*.31)).normalize();x.lerp(lead,1-Math.exp(-dt*5)).normalize()}
  const up=p.y>.02;if(up!==wasUp){splash(p.x,p.z,up?34:48,up?1:1.25);wasUp=up}if(up&&Math.random()<dt*50)emit(0,p.x+.2*Math.random(),p.y-.02,p.z+(Math.random()-.5)*.03,0,-.1,0,.0035,1);
  z.crossVectors(x,Y).normalize();y.crossVectors(z,x);G.matrix.makeBasis(x.clone().multiplyScalar(S),y.multiplyScalar(S),z.multiplyScalar(S)).setPosition(p).multiply(m1.makeTranslation(.42,0,0));G.updateMatrixWorld(true);
  ph+=dt*(4.2+5.5*sp);u.uW.value=ph;u.uSw.value=ap(u.uSw.value,.10+.075*sp,dt,6);u.uBd.value=.10*Math.sin(t*.5);u.uFl.value=.010;for(const h of P)h.rotation.set(h.s*.55,h.s*(-.35-.25*Math.sin(t*2.1+h.s)),-.35)})}

/* ---------- treefrog ---------- */
let FR;
function buildFrog(){const G=new T.Group(),S=.30,r=AT.frog,yaw=Math.atan2(-.80,-.60);G.position.set(r[0],r[1]-.004,r[2]);G.rotation.y=yaw;G.scale.setScalar(S);scene.add(G);const u={uSa:{value:0},uBr:{value:0}},s=M.frog.sac,q=M.frog.eye;
 mesh(geo('frog'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.36,clearcoat:.55,clearcoatRoughness:.22}),{key:'frog',rest:true,uniforms:u,vpars:'uniform float uSa,uBr;',v:`{vec3 c=vec3(${s[0]+.015},${s[1]-.010},0.);vec3 d=transformedP-c;float l=length(d);float w=aX.x*uSa;vec3 n=normalize(d*vec3(1.,1.,1.)+vec3(.03,-.03,0.));vec3 tg=c+n*vec3(.130,.122,.138);transformedP=mix(transformedP,tg,smoothstep(0.,.85,w)*.96);objectNormal=normalize(mix(objectNormal,n,min(1.,w*1.3)));transformedP+=objectNormal*aX.y*uBr;}`,fpars:TRI+'uniform float uSa;',
  color:`{vec3 w3=pow(abs(normalize(vON)),vec3(4.));w3/=w3.x+w3.y+w3.z;gN=vec3(0.);gH=0.;tri(vOP*9.,w3,gN,gH,1.);diffuseColor.rgb*=mix(.80,1.20,gH);float a=vX.x*uSa;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.74,.62,.24),a*.45);}`,normal:'normal=normalize(normal+mat3(viewMatrix)*gN*.22*(1.-.8*vX.x*uSa));',emit:'totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.85,.4)*vX.x*uSa*.22;'},G);
 const lids=[-1,1].map(k=>{const e=eye(M.frog.er,0xd79a3a,0x1a0f06,.40,1.18,.75);e.position.set(q[0],q[1],k*q[2]);look(e,V3(.35,.16,k));G.add(e);const l=new T.Mesh(new T.SphereGeometry(M.frog.er*1.05,22,12,0,6.3,0,Math.PI/2),new T.MeshPhysicalMaterial({color:0x5d7a2a,roughness:.4,clearcoat:.5}));l.position.copy(e.position);G.add(l);l.k=k;return l});FR={G,S};let sa=0;const c0=cue('frog',0),c2=cue('frog',2);
 const calls=[.55,1.30,2.05,cue('frog',0)+.0,c2+2.41,c2+3.01].filter((x,i)=>i!==3);
 updaters.push((t,dt)=>{const c=clock.frog,on=focus===6&&c<30;let g=0,k=0;const L=on?calls:[0,.75,1.5].map(q=>q+Math.floor(t/9.5)*9.5+3),cc=on?c:t;for(const j of L){const v=cc-j;/* two notes: rib, bit */if(v>-.22&&v<.62){g=Math.max(g,.55*ss(-.22,-.02,v)+.45*ss(0,.10,v)-.18*win(v,.12,.17,.19,.24)-ss(.36,.62,v)*.72);k+=win(v,0,.03,.12,.17)+win(v,.19,.22,.33,.38)}}if(on&&c<2.8)g=Math.max(g,ss(.2,.4,c)*.28*(1-ss(2.5,2.8,c)));sa=ap(sa,g,dt,g>sa?26:9);
  u.uSa.value=clamp(sa+.035*Math.sin(t*46)*k+.05*Math.max(0,Math.sin(t*7.))*(1-sa),0,1);u.uBr.value=.006*Math.sin(t*3.1)-.012*k;G.position.y=r[1]-.004+.0018*Math.sin(t*46)*k;G.rotation.z=.05*sa;const z=(t*.7)%4.3,b=z<.22?Math.sin(z/.22*3.14):0;for(const l of lids)l.rotation.x=l.k*mix(-1.25,.45,b)})}

/* ---------- black oak: two years in ten seconds ---------- */
const SE={value:1.02};
const LEAFT=`uniform float uSe;varying float vS;float lh(float p){return fract(p*7.31);}float lsz(float p){float h=lh(p);float s=uSe;float a=smoothstep(-.02,.18,s-h*.06)*(1.-smoothstep(.50,.62,s-h*.10));float b=smoothstep(.76,.95,s-h*.06)*(1.-step(.62,h)*smoothstep(1.52,1.62,s-h*.08));return max(a,b);}\n`;
const LEAFC=`{float y=vS<.70?vS:vS-.80;float h=fract(vT.w*13.7);vec3 yg=mix(vec3(.55,.20,.13),vec3(.50,.52,.16),h);vec3 g=diffuseColor.rgb;float l=dot(g,vec3(.35,.5,.15))/.16;g=mix(yg*l,g,smoothstep(.04,.17,y));vec3 au=mix(vec3(.86,.48,.05),vec3(.62,.19,.035),h)*l;au=mix(au,vec3(.30,.15,.06)*l,smoothstep(.58,.72,y-h*.05));g=mix(g,au,smoothstep(.36,.49,y+h*.05));diffuseColor.rgb=g;}`;
function buildOak(){
 for(const[k,w]of[['oleaf',.012],['hleaf',.010]]){const m=planted(k,leafM(.5),{key:k,leaf:1,wind:w,few:.72,uniforms:{uSe:SE},vpars:LEAFT,move:`lp*=lsz(iT.w)${k==='oleaf'&&coarse?'*1.18':''};vS=uSe;`,fpars:'varying float vS;',color:LEAFC+(k==='hleaf'?'{float a=abs(fract(vL.z*62.-abs(vL.x)*48.)-.5)*2.;diffuseColor.rgb*=mix(1.,.86+.22*smoothstep(.0,.35,a),.8)*mix(1.25,1.,smoothstep(.0,.0022,abs(vL.x)));}':'')});}
 mesh(geo('owood'),new T.MeshStandardMaterial({vertexColors:true,roughness:.92}),{key:'owood',fpars:TRI,color:'vec3 w3=pow(abs(normalize(vON)),vec3(4.));w3/=w3.x+w3.y+w3.z;gN=vec3(0.);gH=0.;tri(vOP*vec3(6.,2.6,6.),w3,gN,gH,1.);diffuseColor.rgb*=.50+1.0*gH;',normal:'normal=normalize(normal+mat3(viewMatrix)*gN*.65);'});mesh(geo('otwig'),new T.MeshStandardMaterial({vertexColors:true,roughness:.85}),{key:'wood2'});const ri={value:0},ac=AC.map(a=>{const G=new T.Group();G.position.set(a[0],a[1],a[2]);G.quaternion.setFromUnitVectors(V3(0,1,0),V3(a[3],a[4],a[5]));const cup=mesh(geo('acorn'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.4,clearcoat:.45,clearcoatRoughness:.25}),{key:'acorn',uniforms:{uRi:ri},fpars:'uniform float uRi;',color:'if(vX.x<.5){float st=.92+.10*sin(atan(vOP.z,vOP.x)*24.);diffuseColor.rgb=mix(vec3(.20,.34,.07),diffuseColor.rgb*1.15,uRi)*st;}else diffuseColor.rgb=mix(vec3(.22,.28,.08),diffuseColor.rgb,.35+.65*uRi);'},G);scene.add(G);return{G,y:a[1],v:0,p:a}});
 /* leaves on their way down */
 const n=coarse?26:44,lf=new T.InstancedMesh(geo('oleaf'),patch(new T.MeshStandardMaterial({vertexColors:true,roughness:.6,side:T.DoubleSide}),{key:'fall',color:'diffuseColor.rgb=mix(vec3(.80,.42,.05),vec3(.55,.17,.03),fract(vWP.x*9.))*dot(diffuseColor.rgb,vec3(1.8));'}),n),F=Array.from({length:n},()=>({k:0}));lf.frustumCulled=false;lf.castShadow=false;scene.add(lf);const zero=M4().makeScale(0,0,0),q=new T.Quaternion(),e=new T.Euler();for(let i=0;i<n;i++)lf.setMatrixAt(i,zero);let sc=1.02,j=0;
 updaters.push((t,dt)=>{const c=clock.oak,on=focus===7&&c<30,a=cue('oak',1),b=cue('oak',2),K=[[0,1.02],[.5,1.02],[1.7,0],[cue('oak',0),.02],[cue('oak',0)+2.2,.16],[a,.20],[a+1.0,.50],[a+1.7,.70],[a+2.2,.74],[a+3.0,1.0],[a+3.7,1.18],[a+4.5,1.44],[b+.6,1.50],[b+2.4,1.60],[15.2,1.60],[16.6,1.02]];let s=1.02;if(on)for(let i=0;i<K.length-1;i++)if(c>=K[i][0]&&c<K[i+1][0])s=mix(K[i][1],K[i+1][1],(c-K[i][0])/(K[i+1][0]-K[i][0]));sc=on?s:ap(sc,1.02,dt,3);SE.value=sc;
  const g=sc<.75?mix(.10,.34,ss(.02,.45,sc)):mix(.34,1,ss(.80,1.36,sc));ri.value=ss(1.24,1.46,sc);ac.forEach((o,i)=>{const drop=on&&c>b-.25+i*1.25&&c<16.2;if(drop){o.v+=2.2*dt;o.G.position.y-=o.v*dt}else{o.v=0;o.G.position.y=o.y}o.G.scale.setScalar(g*1.0);o.G.rotation.z+=0;o.G.visible=o.G.position.y>.05});
  const falling=on&&(sc>.46&&sc<.66&&c>4||sc>1.46&&sc<1.60);if(falling)for(let k=0;k<1;k++)if(Math.random()<dt*(coarse?16:30)){const o=F[j=(j+1)%n];o.k=1;o.x=.80+Math.random()*.95;o.y=.72+Math.random()*.6;o.z=-.55+Math.random()*.95;o.r=Math.random()*6;o.a=0}
  for(let i=0;i<n;i++){const o=F[i];if(!o.k)continue;o.a+=dt;o.y-=dt*(.20+.07*Math.sin(o.r));o.x+=dt*.10*Math.sin(o.a*2.6+o.r);o.z+=dt*.08*Math.cos(o.a*2.2+o.r);if(o.y<ground(o.x,o.z)+.01){o.k=0;lf.setMatrixAt(i,zero);continue}e.set(o.a*2.1+o.r,o.a*1.3,o.a*1.7);lf.setMatrixAt(i,m1.compose(V3(o.x,o.y,o.z),q.setFromEuler(e),V3(1,1,1).multiplyScalar(Math.min(1,o.a*4))))}lf.instanceMatrix.needsUpdate=true})}

/* ---------- ponderosa: armor of loose plates ---------- */
function buildPine(){
 const heat={value:0};mesh(geo('ptrunk'),new T.MeshStandardMaterial({vertexColors:true,roughness:.9}),{key:'bark',uniforms:{uH:heat},fpars:TRI+'uniform float uH;',color:'vec3 w3=pow(abs(normalize(vON)),vec3(4.));w3/=w3.x+w3.y+w3.z;gN=vec3(0.);gH=0.;tri(vOP*vec3(3.,1.6,3.),w3,gN,gH,.5);tri(vOP*vec3(11.,6.,11.),w3,gN,gH,.5);diffuseColor.rgb*=mix(.58,1.32,smoothstep(.32,.68,gH));',normal:'normal=normalize(normal+mat3(viewMatrix)*gN*.60);',
  emit:'{float lo=smoothstep(.62,.10,vOP.y)*uH;float cr=1.-vX.x;totalEmissiveRadiance+=(vec3(2.6,.62,.06)*cr*cr*(.75+.35*sin(uT*7.+vOP.y*40.))+vec3(.55,.13,.02)*.35)*lo;diffuseColor.rgb*=1.-.35*lo;}'});
 /* plates */
 const A=[];for(const k of['flake0','flake1','flake2']){const I=H['i_'+k],g=geo(k),m=new T.InstancedMesh(g,patch(new T.MeshStandardMaterial({vertexColors:true,roughness:.85}),{key:'flake',uniforms:{uH:heat},fpars:TRI+'uniform float uH;',color:'gN=vec3(0.);gH=0.;tri(vWP*13.,vec3(.3,.3,.4),gN,gH,1.);diffuseColor.rgb*=mix(.65,1.3,gH);',emit:'{float e=smoothstep(.45,1.,length(vOP.xy)/.0245);totalEmissiveRadiance+=vec3(2.2,.5,.05)*e*uH*smoothstep(.75,.1,vWP.y)*.8;}'}),I.n);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;scene.add(m);for(let i=0;i<I.n;i++){const f=new Float32Array(bin,I.o+i*48,12);A.push({m,i,p:V3(f[0],f[1],f[2]),s:f[3],q:new T.Quaternion(f[4],f[5],f[6],f[7]),r:f[11],t:0,pos:V3(0,0,0),v:V3(0,0,0),w:V3(0,0,0),a:0,off:false,k:1})}}
 A.sort((a,b)=>a.r-b.r);const N0=8,fr=cue('pine',2);A.forEach((o,i)=>{o.t=i<N0?[.75,1.15,1.6,2.05,3.2,3.9,4.5,5.4][i]:fr+1.55+(i-N0)/(A.length-N0)*2.5+o.p.y*1.1});
 /* a low fire passes */
 const n=26,fg=new T.InstancedBufferGeometry(),pl=new T.PlaneGeometry(1,1);pl.translate(0,.5,0);fg.index=pl.index;fg.setAttribute('position',pl.attributes.position);fg.setAttribute('uv',pl.attributes.uv);const Q=new Float32Array(n*4);for(let i=0;i<n;i++){const a=i/n*6.283+.3*Math.sin(i*7),r=.185+.055*((i*37%10)/10),x=-1.30+Math.cos(a)*r,z=-.02+Math.sin(a)*r;Q.set([x,ground(x,z)-.008,z,(i*61%17)/17],i*4)}fg.setAttribute('iA',new T.InstancedBufferAttribute(Q,4));fg.instanceCount=n;const fu={value:0};
 const fm=new T.Mesh(fg,new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,uniforms:{uT:U.uT,tD:U.tD,uF:fu},vertexShader:'attribute vec4 iA;uniform float uF;varying vec2 u;varying float s;void main(){u=uv;s=iA.w;float k=uF*smoothstep(0.,.35,uF*1.35-iA.w*.35);vec4 v=viewMatrix*vec4(iA.xyz,1.);vec3 up=(viewMatrix*vec4(0.,1.,0.,0.)).xyz;v.xyz+=vec3(1.,0.,0.)*position.x*.12+up*position.y*(.14+.17*iA.w)*k;gl_Position=projectionMatrix*v;}',
  fragmentShader:'varying vec2 u;varying float s;uniform float uT,uF;uniform sampler2D tD;void main(){float a=texture2D(tD,vec2(u.x*.22+s,u.y*.20-uT*.42+s*3.)).b,b=texture2D(tD,vec2(u.x*.5+s*2.,u.y*.4-uT*.75)).b;float n=(a*.6+b*.4-.5)*2.4;float w=(1.-u.y)*.42*smoothstep(0.,.10,u.y+.04);float d=smoothstep(w,w*.25,abs(u.x-.5+n*.16*u.y));d*=smoothstep(1.,.35,u.y+n*.35);vec3 c=mix(vec3(1.9,.34,.03),vec3(2.6,1.5,.35),d*d*(1.-u.y));gl_FragColor=vec4(c*d*uF*.62,1.);}'}));fm.frustumCulled=false;fm.renderOrder=8;scene.add(fm);
 const nw=V3(0,0,0),S3=V3(1,1,1),dq=new T.Quaternion(),ax=V3(0,0,0),fire=new T.PointLight(0xff8a3a,0,1.6,2);fire.position.set(-1.12,.22,.24);scene.add(fire);let ht=0,fl=0;
 updaters.push((t,dt)=>{const c=clock.pine,on=focus===8&&c<30;ht=ap(ht,on?win(c,fr+.4,fr+2.0,13.6,15.6):0,dt,4);fl=ap(fl,on?win(c,fr-.1,fr+1.1,13.0,14.8):0,dt,5);heat.value=ht;fu.value=fl;fm.visible=fl>.004;fire.intensity=fl*(1.5+.35*Math.sin(t*13)+.25*Math.sin(t*21));
  if(fl>.2&&Math.random()<dt*26*fl){const a=Math.random()*6.28;emit(2,-1.30+Math.cos(a)*.2,.15,-.02+Math.sin(a)*.2,0,.25,0,.0035,1.6)}if(fl>.2&&Math.random()<dt*7)emit(3,-1.3+(Math.random()-.5)*.4,.30,.12*(Math.random()-.5),0,.18,0,.03,2);
  for(const o of A){if(on&&!o.off&&c>o.t&&c<14.4){o.off=true;o.a=0;o.pos.copy(o.p);nw.set(o.p.x+1.30,0,o.p.z+.02).normalize();const h=c>fr?1:0;o.v.copy(nw).multiplyScalar(.10+.22*h*(.5+Math.random())).add(V3((Math.random()-.5)*.08,.05+.22*h*Math.random(),0));o.w.set(Math.random()-.5,Math.random()-.5,Math.random()-.5).multiplyScalar(9);o.qq=o.q.clone();if(h)for(let i=0;i<4;i++)emit(2,o.p.x,o.p.y,o.p.z,nw.x*.25+(Math.random()-.5)*.2,.15*Math.random(),nw.z*.25+(Math.random()-.5)*.2,.0025,.9)}
   if(o.off){o.a+=dt;const gy=ground(o.pos.x,o.pos.z)+.012;if(o.pos.y>gy){o.v.y-=2.4*dt;o.pos.addScaledVector(o.v,dt);const l=o.w.length();dq.setFromAxisAngle(ax.copy(o.w).divideScalar(l+1e-6),l*dt);o.qq.premultiply(dq)}else{o.pos.y=gy}if(!on||c>16){o.k=ap(o.k,0,dt,5);if(o.k<.03){o.off=false;o.k=.03}}m1.compose(o.pos,o.qq,S3.setScalar(o.s*o.k))}else{o.k=ap(o.k,1,dt,2);m1.compose(o.p,o.q,S3.setScalar(o.s*o.k))}o.m.setMatrixAt(o.i,m1)}for(const o of A)o.m.instanceMatrix.needsUpdate=true})}

/* ---------- snow plant ---------- */
function buildSnow(){const gr={value:new T.Vector3(1,1,1)},th={value:0},u={uG:gr};
 for(let i=0;i<3;i++)planted('snow'+i,new T.MeshPhysicalMaterial({vertexColors:true,roughness:.42,clearcoat:.30,clearcoatRoughness:.3,envMapIntensity:.55,side:T.DoubleSide,sheen:.3,sheenColor:new T.Color(1,.25,.2)}),{key:'snow'+i,uniforms:u,vpars:'uniform vec3 uG;',move:`float g=iT.w>.65?1.:uG.${'xyz'[i]};float hh=${[.300,.215,.165][i].toFixed(3)};float sq=mix(.55,1.,smoothstep(.2,1.,g-aX.x*.25));lp.xz*=mix(.62,1.,smoothstep(.0,.8,g))*sq;lp.y=lp.y*mix(.55,1.,g)-(1.-g)*hh*1.02;lp.xz+=aX.x*aX.x*.010*vec2(sin(uT*1.1+iP.x*9.),cos(uT*.9+iP.z*7.));`,emit:'{vec3 V=normalize(vViewPosition);vec3 Lk=normalize((viewMatrix*vec4(uKey,0.)).xyz);float bk=pow(max(0.,dot(V,-normalize(Lk+normal*.4))),2.);totalEmissiveRadiance+=diffuseColor.rgb*(.13+vX.z*(.18+.8*bk))*vX.w;}'});
 const m=mesh(geo('thread'),new T.MeshBasicMaterial({color:0x000000,transparent:true,depthWrite:false}),{key:'thread',noAO:true,uniforms:{uTh:th},fpars:'uniform float uTh;'});m.material=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{uT:U.uT,uTh:th},vertexShader:'attribute vec4 aX;varying vec4 x;void main(){x=aX;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}',fragmentShader:'varying vec4 x;uniform float uT,uTh;void main(){float r=smoothstep(uTh*1.25-.0,uTh*1.25-.18,x.x);float p=fract(x.x*1.6-uT*.42+x.y*3.);float g=.30+2.4*pow(1.-abs(p-.5)*2.,7.);gl_FragColor=vec4(mix(vec3(1.,.62,.22),vec3(1.,.86,.55),p)*g*r*min(1.,uTh*3.)*2.6,1.);}'});m.castShadow=m.receiveShadow=false;m.renderOrder=5;
 updaters.push((t,dt)=>{const c=clock.snow,on=focus===9&&c<30,g=i=>!on?1:c<.5?1-ss(.1,.5,c)*.92:.08+.92*ss(.7+i*.35,4.2+i*.55,c)*(1+.03*Math.sin(c*5+i));gr.value.set(...[0,1,2].map(i=>ap(gr.value.getComponent(i),g(i),dt,on?14:2)));th.value=ap(th.value,on?win(c,cue('snow',2)-.5,cue('snow',2)+2.2,13.6,15.6):0,dt,8);m.visible=th.value>.004;if(on&&c>.8&&c<3.6&&Math.random()<dt*14)emit(3,-1+(Math.random()-.5)*.14,.09,1+(Math.random()-.5)*.12,(Math.random()-.5)*.12,.10,(Math.random()-.5)*.12,.007,.8)})}

/* ---------- dogwood ---------- */
function buildDogwood(){const op={value:1},gn={value:0},bl={value:.5},HB=BM.map(q=>q.toFixed(4)).join(',');
 mesh(geo('dtree'),new T.MeshStandardMaterial({vertexColors:true,roughness:.85}),{key:'wood3'});
 planted('dleaf',leafM(.42),{key:'dleaf',leaf:1,wind:.010,color:'{/* veins curve toward the tip */float v=vX.y,l=vX.z;float a=abs(fract((l-v*.24)*7.)-.5)*2.;diffuseColor.rgb*=mix(1.,.80+.26*smoothstep(.0,.4,a),.75)*mix(1.28,1.,smoothstep(.0,.07,v));}'});
 const Bv='uniform float uOp;varying float vHero;';const hero=`float he=step(distance(iP.xyz,vec3(${HB})),.03);vHero=he;`;
 planted('bract',new T.MeshPhysicalMaterial({vertexColors:true,roughness:.55,side:T.DoubleSide,sheen:.4,sheenColor:new T.Color(1,1,.9)}),{key:'bract',wind:.006,uniforms:{uOp:op,uGn:gn},vpars:Bv,move:hero+`{float o=mix(.94+.06*sin(iP.x*50.),uOp,he);float az=iT.w*6.28318,r=lp.y,x=lp.x;float el=mix(1.42,.20+.07*sin(iT.w*31.),o);float cu=mix(.55,-.22,o)*r*r;float R=r*cos(el)-cu*sin(el)+.055,H=r*sin(el)+cu*cos(el)*.6+.16*x*x*(1.-r*.4)-.02;R=max(R,.03);x*=mix(.55,1.,o);lp=vec3(cos(az)*R-sin(az)*x,H,sin(az)*R+cos(az)*x);objectNormal=normalize(vec3(-cos(az)*sin(el),cos(el),-sin(az)*sin(el))+vec3(-sin(az),0.,cos(az))*x*-.5);}`,fpars:'uniform float uGn;varying float vHero;',
  color:'{float v=abs(vX.y-.5)*2.;float ve=pow(.5+.5*cos((v+.12*vX.x)*23.),6.);float nz=texture2D(tD,vX.xy*1.3+vT.w).b;diffuseColor.rgb*=mix(vec3(.60,.60,.55),vec3(.80,.79,.74),smoothstep(.35,.65,nz))*mix(1.,.80,ve*(1.-.5*v));vec3 g=mix(vec3(.16,.30,.05),vec3(.30,.44,.10),vX.x)*(.85+.2*cos(v*14.));diffuseColor.rgb=mix(diffuseColor.rgb,g,uGn*vHero);}',emit:'{vec3 V=normalize(vViewPosition);vec3 Lk=normalize((viewMatrix*vec4(uKey,0.)).xyz);float bk=max(0.,-dot(normal,Lk)*sign(dot(normal,V)));totalEmissiveRadiance+=diffuseColor.rgb*(.03+.12*bk);}'});
 planted('button',new T.MeshStandardMaterial({vertexColors:true,roughness:.6}),{key:'button',wind:.006,uniforms:{uBl:bl},vpars:'uniform float uBl;varying float vHero;',move:hero+'{float b=mix(.8,uBl,he);float k=smoothstep(aX.y*.6,aX.y*.6+.4,b);vec3 c=normalize(lp+vec3(0.,.003,0.))*vec3(.0145,.0112,.0145)+vec3(0.,-.003,0.);if(aX.x>.5)lp=mix(c,lp,k);}',fpars:'uniform float uBl;varying float vHero;',emit:'totalEmissiveRadiance+=diffuseColor.rgb*(.10+.35*vHero*smoothstep(.5,1.,uBl));'});
 updaters.push((t,dt)=>{const c=clock.dog,on=focus===10&&c<30;op.value=ap(op.value,on?(c<.5?.08:.08+.92*ss(.8,3.3,c)):1,dt,on?(c<.5?14:12):2);gn.value=ap(gn.value,on?win(c,cue('dog',1)-.55,cue('dog',1)+.2,cue('dog',1)+.9,cue('dog',1)+2.2):0,dt,8);bl.value=ap(bl.value,on?(c<cue('dog',2)?0:ss(cue('dog',2)+.2,cue('dog',2)+4.2,c)):.75,dt,on?10:2)})}

/* ---------- Half Dome: the slab that is gone ---------- */
function buildDome(){const u={uA:{value:0},uD:{value:0},uT:U.uT,tD:U.tD},F=M.face;const m=new T.Mesh(geo('lost'),new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.FrontSide,uniforms:u,vertexShader:`attribute vec4 aX;uniform float uD;varying vec3 n,v,p;varying vec4 x;varying float a;void main(){x=aX;p=position;float id=floor(aX.y*4.999),t=max(0.,uD-id*.0-mod(id*3.,5.)*.62);vec3 q=position;q+=vec3(${F.map(k=>k.toFixed(3)).join(',')})*t*.10;q.y-=.42*t*t;a=1.-smoothstep(.55,1.25,.42*t*t);n=mat3(viewMatrix)*normal;vec4 w=viewMatrix*vec4(q,1.);v=-w.xyz;gl_Position=projectionMatrix*w;}`,
  fragmentShader:`varying vec3 n,v,p;varying vec4 x;varying float a;uniform float uA,uD,uT;uniform sampler2D tD;void main(){float f=pow(1.-abs(dot(normalize(n),normalize(v))),1.6);float g=texture2D(tD,p.xy*.9+p.z).b;float cr=smoothstep(.045,.0,abs(fract(x.y*4.999)-.0)*.2)+smoothstep(.045,.0,abs(1.-fract(x.y*4.999))*.2);vec3 c=mix(vec3(.42,.70,.98),vec3(.86,.97,1.),f);float sw=smoothstep(.06,0.,abs(x.z-fract(uT*.22)*1.3+.1));gl_FragColor=vec4(c*(.75+.5*g)+sw*.5,(.26+.70*f+.30*cr*smoothstep(.0,.2,uD+.05)+.22*sw)*uA*a*smoothstep(0.,.10,x.z+.02));}`}));m.renderOrder=6;m.frustumCulled=false;scene.add(m);
 updaters.push((t,dt)=>{const c=clock.dome,on=focus===11&&c<30,q=cue('dome',2);u.uA.value=ap(u.uA.value,on?win(c,.7,2.4,14.2,15.2):0,dt,6);u.uD.value=on?Math.max(0,c-q-.35)*1.05:0;m.visible=u.uA.value>.004;if(on&&c>q+.7&&c<q+4.6&&Math.random()<dt*34){const s=Math.random();emit(3,.30+.34*s,1.12+.08*Math.random(),-.98+.52*s,-.12+(Math.random()-.5)*.15,.10*Math.random(),.10*Math.random(),.030+.025*Math.random(),2.2)}})}

/* ---------- display base ---------- */
function buildPlinth(){
 const prof=[[0,-.62],[2.06,-.62],[2.10,-.635],[2.115,-.665],[2.115,-.985],[2.13,-1.0],[2.13,-1.035],[2.11,-1.05],[0,-1.05]].reverse().map(p=>new T.Vector2(...p));
 const wood=new T.MeshPhysicalMaterial({color:0x7a4a2c,roughness:.45,clearcoat:.5,clearcoatRoughness:.3});
 wood.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>','#include <begin_vertex>\nvW=position;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vW;float h1(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+1.),f.x),f.y);}')
  .replace('#include <color_fragment>','#include <color_fragment>\nfloat an=atan(vW.z,vW.x)*2.1;float g=n2(vec2(an*1.5,vW.y*26.+n2(vec2(an*2.,vW.y*4.))*7.))*.6+n2(vec2(an*9.,vW.y*130.))*.4;diffuseColor.rgb*=mix(.55,1.9,g);')};
 const m=new T.Mesh(new T.LatheGeometry(prof,128),wood);m.receiveShadow=true;m.castShadow=true;scene.add(m);
 const brass=new T.MeshStandardMaterial({color:0xd09a4c,metalness:.75,roughness:.42});const r=new T.Mesh(new T.TorusGeometry(2.03,.022,12,160),brass);r.rotation.x=Math.PI/2;r.position.y=-.618;scene.add(r);
 const c=document.createElement('canvas');c.width=1024;c.height=176;const x=c.getContext('2d');const gr=x.createLinearGradient(0,0,1024,176);gr.addColorStop(0,'#a8854c');gr.addColorStop(.5,'#d3b377');gr.addColorStop(1,'#9c7a43');x.fillStyle=gr;x.fillRect(0,0,1024,176);for(let i=0;i<900;i++){x.fillStyle=`rgba(${Math.random()<.5?'255,240,200':'60,40,10'},.05)`;x.fillRect(Math.random()*1024,Math.random()*176,60+Math.random()*200,1)}
 x.strokeStyle='#4a3515';x.lineWidth=3;x.strokeRect(14,14,996,148);x.fillStyle='#2f210c';x.textAlign='center';x.font='500 62px Newsreader, Georgia, serif';x.fillText('Yosemite Valley floor',512,86);x.font='italic 400 36px Newsreader, Georgia, serif';x.fillText('Merced River, late May. Not to scale.',512,134);
 const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4;const w=.50,pl=new T.Mesh(new T.CylinderGeometry(2.121,2.121,.175,40,1,true,-w/2,w),new T.MeshStandardMaterial({map:tx,metalness:.55,roughness:.4}));pl.position.y=-.825;scene.add(pl)}

/* ---------- post: bloom, depth of field, film response ---------- */
const fsCam=new T.OrthographicCamera(-1,1,1,-1,0,1),fsq=new T.Mesh(new T.PlaneGeometry(2,2)),fsS=new T.Scene();fsq.frustumCulled=false;fsS.add(fsq);
const VS='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
const mkp=(u,f,d)=>new T.ShaderMaterial({uniforms:u,vertexShader:VS,fragmentShader:'varying vec2 u;\n'+f,depthTest:false,depthWrite:false,defines:d||{}});
const HF={type:T.HalfFloatType,depthBuffer:false};let R0,RA,RB,RC,RD;
const pBright=mkp({t:{value:null},px:{value:new T.Vector2()}},'uniform sampler2D t;uniform vec2 px;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(float(i%2)*2.-1.,float(i/2)*2.-1.);c+=min(texture2D(t,u+o*px).rgb,vec3(8.));}c*=.25;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.55,1.6,l),1.);}');
const pBlur=mkp({t:{value:null},d:{value:new T.Vector2()}},'uniform sampler2D t;uniform vec2 d;void main(){vec3 c=texture2D(t,u).rgb*.196;c+=(texture2D(t,u+d*1.41).rgb+texture2D(t,u-d*1.41).rgb)*.297;c+=(texture2D(t,u+d*3.29).rgb+texture2D(t,u-d*3.29).rgb)*.094;c+=(texture2D(t,u+d*5.2).rgb+texture2D(t,u-d*5.2).rgb)*.012;gl_FragColor=vec4(c,1.);}');
const pOut=mkp({t:{value:null},z:{value:null},b1:{value:null},b2:{value:null},px:{value:new T.Vector2()},nf:{value:new T.Vector2(.06,60)},foc:{value:10},ap:{value:0},uT:U.uT,asp:{value:.8},mx:{value:.016},fade:{value:0}},`uniform sampler2D t,z,b1,b2;uniform vec2 px,nf;uniform float foc,ap,uT,asp,mx,fade;
 float ld(vec2 q){float d=texture2D(z,q).r;return nf.x*nf.y/(nf.y-d*(nf.y-nf.x));}
 float coc(float d){return clamp((d-foc)/d*ap,-1.,1.);}
 vec3 aces(vec3 x){x*=.92;const mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);x=a*x;x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081);return clamp(b*x,0.,1.);}
 float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
 void main(){float d0=ld(u),c0=abs(coc(d0));vec3 c=texture2D(t,u).rgb;if(!(c.r+c.g+c.b<1e5))c=vec3(.1);float w=1.;float j=h(gl_FragCoord.xy)*6.283;
  if(ap>.01){for(int i=0;i<TAPS;i++){float f=(float(i)+.5)/float(TAPS),r=sqrt(f),a=float(i)*2.39996+j;vec2 o=vec2(cos(a),sin(a)*asp)*r*mx;float d=ld(u+o),k=abs(coc(d));if(d>d0)k=min(k,c0*1.5);float q=smoothstep(r-.18,r+.18,k)*step(.02,k);c+=min(texture2D(t,u+o).rgb,vec3(6.))*q;w+=q;}c/=w;}
  c+=texture2D(b1,u).rgb*.11+texture2D(b2,u).rgb*.15;vec2 v=(u-.5)*vec2(.92,1.);c*=1.-smoothstep(.36,.90,length(v))*.50;c=aces(c*1.12);{float l=dot(c,vec3(.30,.59,.11));c=max(vec3(0.),mix(vec3(l),c,1.14));}c=mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c));c+=(h(gl_FragCoord.xy+fract(uT)*91.)-.5)*.018;gl_FragColor=vec4(c*fade,1.);}`,{TAPS:coarse?14:26});
const pass=(m,rt)=>{fsq.material=m;renderer.setRenderTarget(rt);renderer.render(fsS,fsCam)};
let dpr=Math.min(devicePixelRatio||1,coarse?1.75:2),fw=0,fh=0;
/* The scene fills the screen. Every view was composed in a 4:5 box, so a 4:5 box is placed where the title, menu and
   caption leave room, and the camera shows that view inside it plus whatever lies around it, out to the screen edges.
   COMP is the part of the box that the case takes up in the opening view: left, top, right, bottom. */
const COMP=[.138,.178,.862,.848];let SW=0,SH=0,openBox=[0,0,8,10],closeBox=[0,0,8,10],box=[0,0,8,10];const aim=()=>focus<0?openBox:closeBox;
function layout(){const W=SW=stage.clientWidth,H=SH=stage.clientHeight,at=e=>{let x=0,y=0;for(let n=e;n;n=n.offsetParent){x+=n.offsetLeft;y+=n.offsetTop}return[x,y,x+e.offsetWidth,y+e.offsetHeight]};
 const head=at($('header>div')),tools=at($('.tools')),menu=at($('#nav')),g=clamp(Math.min(W,H)*.025,8,26),[x0,y0,x1,y1]=COMP,cw=x1-x0,ch=(y1-y0)*1.25,bot=menu[1]-g;
 const fit=(top,half)=>[Math.min((bot-top)/ch,2*half/cw),top];/* beside the title on a wide screen, below it on a narrow one */
 const a=fit(g,Math.min(W/2-head[2],tools[0]-W/2)-g),b=fit(Math.max(head[3],tools[3])+g*.5,W/2-g),[s,top]=a[0]>b[0]?a:b;
 openBox=[W/2-(x0+x1)/2*s,(top+bot)/2-(y0+y1)/2*1.25*s,s,s*1.25];
 if(W>H*1.1&&W>=600){const h=menu[1]*1.12;closeBox=[W*.54-h*.4,menu[1]*.5-h*.5,h*.8,h]}/* caption to the left of the subject */
 else{const c=at(cap)[1],t=head[3]*.6,h=Math.min(W*1.35,(c-t)*1.12);closeBox=[W/2-h*.4,(t+c)/2-h*.5,h*.8,h]}
 if(!view.move){box=aim().slice();project()}}
function settle(dt){const t=aim(),k=1-Math.exp(-dt*6);for(let i=0;i<4;i++)box[i]+=(t[i]-box[i])*k}
function project(){if(!SW)return;const[x,y,w,h]=box;cam.fov=28;cam.setViewOffset(w,h,-x,-y,SW,SH);res.value=h*fh/SH;pOut.uniforms.mx.value=.016*w/SW}
function resize(){const W=stage.clientWidth,H=stage.clientHeight,k=Math.min(dpr,Math.sqrt((coarse?2.3e6:4e6)/(W*H)))/* a full screen has far more pixels than the old frame had */,w=Math.max(2,Math.round(W*k)),h=Math.max(2,Math.round(H*k));if(W!==SW||H!==SH)layout();if(w===fw&&h===fh)return;fw=w;fh=h;renderer.setPixelRatio(1);renderer.setSize(w,h,false);[R0,RA,RB,RC,RD].forEach(x=>x&&x.dispose());
 const z=new T.DepthTexture(w,h,T.UnsignedIntType);R0=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,samples:4,depthTexture:z});const q=Math.ceil(w/4),e=Math.ceil(h/4),q2=Math.ceil(w/12),e2=Math.ceil(h/12);RA=new T.WebGLRenderTarget(q,e,HF);RB=new T.WebGLRenderTarget(q,e,HF);RC=new T.WebGLRenderTarget(q2,e2,HF);RD=new T.WebGLRenderTarget(q2,e2,HF);pOut.uniforms.asp.value=ASP.value=w/h;project()}
let fr=0;function draw(){fr++;renderer.shadowMap.needsUpdate=!coarse||fr%2===1||fr<3;renderer.setRenderTarget(R0);renderer.render(scene,cam);const u=pOut.uniforms;pBright.uniforms.t.value=R0.texture;pBright.uniforms.px.value.set(1/fw,1/fh);pass(pBright,RA);
 const bl=(a,b,n)=>{for(let i=0;i<n;i++){pBlur.uniforms.t.value=a.texture;pBlur.uniforms.d.value.set((1+i)/a.width,0);pass(pBlur,b);pBlur.uniforms.t.value=b.texture;pBlur.uniforms.d.value.set(0,(1+i)/a.height);pass(pBlur,a)}};bl(RA,RB,2);pBlur.uniforms.t.value=RA.texture;pBlur.uniforms.d.value.set(1/RA.width,0);pass(pBlur,RC);bl(RC,RD,3);
 u.t.value=R0.texture;u.z.value=R0.depthTexture;u.b1.value=RA.texture;u.b2.value=RC.texture;pass(pOut,null)}
/* ---------- camera ---------- */
const view={target:HOME.target.clone(),sph:new T.Spherical().setFromVector3(HOME.pos.clone().sub(HOME.target)),vt:0,vp:0,min:4,max:15,move:null,idle:0};
const goSph=(o,d)=>new T.Spherical().setFromVector3(o.clone().normalize().multiplyScalar(d));
let focus=-1;const clock=Object.fromEntries(SUBJECTS.map(s=>[s.id,1e3]));
function fly(target,sph,sec,min,max){const s=view.sph;let dth=sph.theta-s.theta;dth=((dth+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;view.move={b0:box.slice(),t:0,sec:calm?.6:sec,t0:view.target.clone(),t1:target.clone(),r0:s.radius,r1:sph.radius,p0:s.phi,p1:sph.phi,h0:s.theta,h1:s.theta+dth};view.min=min;view.max=max;view.vt=view.vp=0}
function camStep(dt){const v=view,s=v.sph;if(v.move){const m=v.move;m.t+=dt;const k=clamp(m.t/m.sec,0,1),e=k*k*k*(k*(k*6-15)+10);v.target.lerpVectors(m.t0,m.t1,e);for(let i=0;i<4;i++)box[i]=mix(m.b0[i],aim()[i],e);s.radius=Math.exp(mix(Math.log(m.r0),Math.log(m.r1),e));s.phi=mix(m.p0,m.p1,e);s.theta=mix(m.h0,m.h1,e);if(k>=1)v.move=null}
 else{settle(dt);s.theta+=v.vt*dt;s.phi+=v.vp*dt;const f=Math.exp(-dt*5);v.vt*=f;v.vp*=f;v.idle+=dt;if(!calm&&!ptrs.size){if(focus<0&&v.idle>2.5)s.theta+=dt*.035*ss(2.5,5,v.idle);else if(focus>=0)s.theta+=dt*.016*Math.sin(U.uT.value*.35)}}
 s.phi=clamp(s.phi,.28,focus<0?1.56:1.66);s.radius=clamp(s.radius,v.move?.5:v.min,v.move?20:v.max);cam.position.setFromSpherical(s).add(v.target);{const r=Math.hypot(cam.position.x,cam.position.z),f=r<1.97?Math.max(.06,ground(cam.position.x,cam.position.z)+.07):-.45;if(cam.position.y<f)cam.position.y=f}cam.lookAt(v.target);project();
 const near=clamp((9-s.radius)/6,0,1);NEAR.value=near;pOut.uniforms.foc.value=s.radius;pOut.uniforms.ap.value+=((focus<0?mix(.55,1.1,near):SUBJECTS[focus].ap||1.15)-pOut.uniforms.ap.value)*Math.min(1,dt*2.5);scene.fog.near=s.radius+.2;scene.fog.far=s.radius+mix(24,14,near);if(lamp){lamp.position.copy(cam.position).lerp(v.target,.25).add(V3(.25,.35,0));lamp.intensity=near*.30*s.radius*s.radius*.42}}
const ptrs=new Map();let drag=0,pinch=0,downAt=null;
canvas.addEventListener('pointerdown',e=>{try{canvas.setPointerCapture(e.pointerId)}catch{}ptrs.set(e.pointerId,[e.clientX,e.clientY]);drag=ptrs.size>1?99:0;pinch=0;view.idle=0;audio.unlock()});
canvas.addEventListener('pointermove',e=>{const p=ptrs.get(e.pointerId);if(!p){hover(e);return}const dx=e.clientX-p[0],dy=e.clientY-p[1];p[0]=e.clientX;p[1]=e.clientY;drag+=Math.hypot(dx,dy);view.idle=0;const k=Math.PI*1.15/stage.clientHeight;
 if(ptrs.size===1){if(drag>7){if(view.move&&view.move.t>.4)view.move=null;if(!view.move){view.sph.theta-=dx*k;view.sph.phi-=dy*k;view.vt=mix(view.vt,-dx*k*60,.35);view.vp=mix(view.vp,-dy*k*60,.35)}}}
 else{const[a,b]=[...ptrs.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pinch)zoom(pinch/d);pinch=d}});
const up=e=>{if(!ptrs.has(e.pointerId))return;ptrs.delete(e.pointerId);pinch=0;if(e.type==='pointerup'&&drag<=7){const i=pick(e);if(i>=0)select(i)}};
canvas.addEventListener('pointerup',up);canvas.addEventListener('pointercancel',up);
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(clamp(e.deltaY,-120,120)*.0012))},{passive:false});
function zoom(f){view.idle=0;if(view.move)view.move=null;view.sph.radius=clamp(view.sph.radius*f,view.min,view.max)}
/* picking against simple hit volumes */
const hit=[];function buildHits(){const ball=new T.IcosahedronGeometry(1,2),add=(i,r,x,y,z,ry=r,rz=r)=>{const m=new T.Mesh(ball);m.position.set(x,y,z);m.scale.set(r,ry,rz);m.updateMatrixWorld();m.userData.i=i;hit.push(m);return m};
 for(const[i,b]of[[0,BR],[1,DE]])for(const h of b.hits){h.m=add(i,h.r*b.S*1.02,0,0,0)}DE.hits.push({p:V3(.38,1.0,0),r:.12,b:DE.ix.head,m:add(1,.08,0,0,0)});
 const P=(o,i,L)=>{const ms=L.map(l=>[add(i,l[3],0,0,0),V3(l[0],l[1],l[2])]);updaters.push(()=>{for(const[m,p]of ms){m.position.copy(p).applyMatrix4(o.G.matrixWorld);m.updateMatrixWorld()}})};
 P(BIRD.wood,2,[[-.05,.25,0,.060],[-.02,.52,0,.045],[-.02,-.02,0,.035]]);P(BIRD.jay,3,[[-.02,.29,0,.065],[.13,.53,0,.045],[-.30,.05,0,.045]]);P(BIRD.dip,4,[[0,.21,0,.058],[.15,.35,0,.036]]);P(TR,5,[[-.20,0,0,.070],[-.42,0,0,.075],[-.68,0,0,.062],[-.92,0,0,.05]]);
 add(6,.085,AT.frog[0],AT.frog[1]+.06,AT.frog[2]);/* any acorn hole leads to the granary */for(let y=.15;y<1.4;y+=.12)add(2,.105,1.58+.035*y/1.42,y+.05,.46-.02*y/1.42,.09);
 for(const[x,y,z,r]of[[1.30,1.02,-.10,.26],[1.05,.98,-.20,.24],[1.62,1.05,-.25,.28],[1.36,1.30,-.35,.26],[1.72,.86,-.45,.24],[1.10,.80,.06,.16]])add(7,r,x,y,z);add(7,.075,1.37,.32,-.40,.26);
 for(let y=.05;y<1.4;y+=.16)add(8,.135-.02*y,-1.30-.02*y,y+.05,-.02,.12);for(const[y,r]of[[1.55,.36],[1.95,.36],[2.32,.29],[2.66,.20]])add(8,r,-1.32,y,-.01);
 add(9,.115,-1.0,.20,1.0,.17);add(9,.07,-.90,.16,1.045,.12);add(9,.07,-1.095,.14,1.06,.10);add(9,.055,-1.40,.13,.72,.08);
 for(const[x,y,z,r]of[[1.06,.44,1.12,.17],[.92,.52,1.24,.11],[1.24,.48,1.06,.14],[1.0,.30,1.10,.10]])add(10,r,x,y,z);
 add(11,.50,.80,1.55,-1.02,.64,.48);add(11,.44,.84,.80,-1.0,.55,.44);add(12,.42,-.80,1.62,-1.50,.62,.34);add(12,.22,-.35,1.55,-1.45,.55,.28);add(12,.20,-1.25,1.45,-1.45,.6,.25);add(12,.62,-.74,.62,-1.22,.46,.26)}
/* an animal that is touched wins; then the nearest marker; then the coral or rock behind. In a close-up the backdrop stays quiet */
const ray=new T.Raycaster();function pick(e){const r=canvas.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;ray.setFromCamera(new T.Vector2(x/r.width*2-1,1-y/r.height*2),cam);const h=ray.intersectObjects(hit)[0],i=h?h.object.userData.i:-1;if(i>=0&&!SUBJECTS[i].big)return i;
 if(focus<0){let b=-1,bd=e.pointerType==='mouse'?15:23;SUBJECTS.forEach((s,k)=>{if(!s.xy)return;const d=Math.hypot(s.xy[0]-x,s.xy[1]-y);if(d<bd){bd=d;b=k}});if(b>=0)return b}else if(i!==focus)return -1;return i}
let hv=-1;function hover(e){if(e.pointerType!=='mouse')return;const i=pick(e);if(i!==hv){hv=i;canvas.style.cursor=i>=0?'pointer':'grab';navB.forEach((b,k)=>{b.classList.toggle('hov',k===i);SUBJECTS[k].el.classList.toggle('hov',k===i)})}}
/* ---------- audio ---------- */
const audio={ctx:null,on:true,buf:{},cur:null,
 init(){if(this.ctx)return;const C=window.AudioContext||window.webkitAudioContext;if(!C)return;try{navigator.audioSession&&(navigator.audioSession.type='playback')}catch{}const c=this.ctx=new C();this.master=c.createGain();this.master.gain.value=this.on?1:0;this.master.connect(c.destination);this.bed=c.createGain();this.bed.gain.value=0;this.bed.connect(this.master);
  this.dec=k=>this.buf[k]||(this.buf[k]=new Promise((r,j)=>c.decodeAudioData(b64(D.audio[k]).buffer,r,j)));this.dec('amb').then(a=>{const s=c.createBufferSource();s.buffer=a;s.loop=true;s.loopStart=.3;s.loopEnd=24.3;s.connect(this.bed);s.start(0,.3);this.bed.gain.linearRampToValueAtTime(.55,c.currentTime+3)}).catch(e=>console.warn('audio',e))},
 unlock(){this.init();if(this.ctx&&this.ctx.state!=='running')this.ctx.resume().catch(()=>{})},
 stop(f=.35){const x=this.cur;this.cur=null;if(!x)return;const t=this.ctx.currentTime;x.g.gain.cancelScheduledValues(t);x.g.gain.setValueAtTime(x.g.gain.value,t);x.g.gain.linearRampToValueAtTime(0,t+f);x.s.stop(t+f+.05)},
 async play(id,since){this.unlock();if(!this.ctx)return;this.stop();const token=this.tok=Symbol();let b;try{b=await this.dec(id)}catch(e){console.warn('audio',e)}for(const k in this.buf)if(k!=='amb'&&k!==id)delete this.buf[k];if(this.tok!==token||!b)return;const s=this.ctx.createBufferSource(),g=this.ctx.createGain();s.buffer=b;s.connect(g);g.connect(this.master);const off=clamp(clock[id],0,s.buffer.duration-.1);s.start(0,off);this.cur={s,g,id,at:this.ctx.currentTime-off}},
 mute(b){this.on=!b;if(this.ctx)this.master.gain.setTargetAtTime(b?0:1,this.ctx.currentTime,.05)}};
/* ---------- interface ---------- */
const nav=$('#nav'),marks=$('#marks'),cap=$('#cap'),row=document.createElement('div'),many=SUBJECTS.length>5;row.className='row';row.style.setProperty('--n',many?Math.ceil(SUBJECTS.length/2):SUBJECTS.length);nav.append(row);document.body.classList.toggle('many',many);
const edge=()=>{row.classList.toggle('l',row.scrollLeft>6);row.classList.toggle('r',row.scrollLeft<row.scrollWidth-row.clientWidth-6)};row.addEventListener('scroll',edge,{passive:true});addEventListener('resize',edge);
const navB=SUBJECTS.map((s,i)=>{const b=document.createElement('button');b.type='button';b.textContent=s.nav;b.setAttribute('aria-pressed','false');b.onclick=()=>select(i);row.append(b);
 const m=document.createElement('button');m.type='button';m.className='mark';m.tabIndex=-1;m.setAttribute('aria-hidden','true');m.onclick=()=>select(i);marks.append(m);s.el=m;return b});
function select(i){const s=SUBJECTS[i];audio.unlock();focus=i;for(const k in clock)clock[k]=1e3;clock[s.id]=0;fly(s.target,goSph(s.dir,s.dist),2.6,s.dist*.45,s.dist*2.1);audio.play(s.id);
 navB.forEach((b,k)=>b.setAttribute('aria-pressed',k===i));{const b=navB[i];if(row.scrollWidth>row.clientWidth+2)row.scrollTo({left:b.offsetLeft-row.offsetLeft-(row.clientWidth-b.offsetWidth)/2,behavior:calm?'auto':'smooth'})}app.classList.add('focus');cap.classList.remove('show');cap.querySelector('h2').textContent=s.name;cap.querySelector('i').textContent=s.latin;cap.querySelector('p').textContent=s.text;cap.style.setProperty('--len',D.dur[s.id]+'s');void cap.offsetWidth;cap.classList.add('show');layout()}
function reset(){focus=-1;audio.tok=null;audio.ctx&&audio.stop(.6);for(const k in clock)if(clock[k]<900)clock[k]=Math.max(clock[k],60);fly(HOME.target,new T.Spherical().setFromVector3(HOME.pos.clone().sub(HOME.target)),2.2,4,15);navB.forEach(b=>b.setAttribute('aria-pressed','false'));app.classList.remove('focus');cap.classList.remove('show')}
$('#reset').onclick=reset;const bA=$('#audio');bA.onclick=()=>{audio.unlock();audio.mute(audio.on);bA.setAttribute('aria-pressed',!audio.on);bA.setAttribute('aria-label',audio.on?'Turn sound off':'Turn sound on')};
const bF=$('#full'),fsEl=()=>document.fullscreenElement||document.webkitFullscreenElement;bF.hidden=!(document.fullscreenEnabled||document.webkitFullscreenEnabled)/* iPhones have no full screen for pages */;
bF.onclick=()=>{const de=document.documentElement,p=fsEl()?(document.exitFullscreen||document.webkitExitFullscreen).call(document):(de.requestFullscreen||de.webkitRequestFullscreen).call(de);p&&p.catch&&p.catch(()=>{})};
for(const n of['fullscreenchange','webkitfullscreenchange'])document.addEventListener(n,()=>{const b=!!fsEl();document.body.classList.toggle('immersive',b);bF.setAttribute('aria-pressed',b);bF.setAttribute('aria-label',b?'Leave full screen':'Full screen')});
addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey)return;if(e.key>='1'&&e.key<='9'&&SUBJECTS[+e.key-1])select(+e.key-1);else if(e.key==='0'&&SUBJECTS[9])select(9);else if(e.key==='0'||e.key==='Escape')reset();else if(e.key==='m')bA.click();else if(e.key==='f')bF.click();else if(e.key.startsWith('Arrow')){e.preventDefault();view.idle=0;const k=e.key;if(k==='ArrowLeft')view.vt-=.9;if(k==='ArrowRight')view.vt+=.9;if(k==='ArrowUp')view.vp-=.6;if(k==='ArrowDown')view.vp+=.6}else if(e.key==='+'||e.key==='=')zoom(.88);else if(e.key==='-')zoom(1.14)});
document.addEventListener('visibilitychange',()=>{if(audio.ctx)document.hidden?audio.ctx.suspend():audio.ctx.resume()});


edge();document.fonts.ready.then(edge);
/* ---------- loop ---------- */
function step(dt){U.uT.value+=dt;for(const k in clock)clock[k]+=dt;const id=SUBJECTS[focus]?.id;for(const k in act)act[k]=ap(act[k],k===id&&clock[k]<16?1:0,dt,3);
 for(const f of updaters)f(U.uT.value,dt);closer();camStep(dt);const f=pOut.uniforms.fade;f.value=Math.min(1,f.value+dt/1.1);
 if(clock[SUBJECTS[focus]?.id]>D.dur[SUBJECTS[focus]?.id]+3.5)cap.classList.add('rest');else cap.classList.remove('rest');
 const r=stage.clientWidth,h=stage.clientHeight,v=V3(0,0,0);for(const s of SUBJECTS){v.copy(s.mark).project(cam);const vis=cam.position.clone().sub(view.target).normalize().dot(V3(s.mark.x,0,s.mark.z+.5).normalize())>-.1;const px=(v.x*.5+.5)*r,py=(.5-v.y*.5)*h;s.xy=focus<0&&vis?[px,py]:null;s.el.style.transform=`translate(${px}px,${py}px)`;s.el.classList.toggle('off',focus>=0||!vis)}}
/* a second, nearer look when the words are about something small; not if the viewer has taken over */
const NEARER={dipper:()=>[cue('dipper',2)-.75,cue('dipper',2)+2.6,()=>BIRD.dip.G.localToWorld(V3(.095,.275,0)),V3(.02,.08,1),.52],dog:()=>[cue('dog',2)-.3,99,()=>V3(...BM),V3(-.06,.62,1),.40]};let nearer=0;
function closer(){const s=SUBJECTS[focus],N=s&&NEARER[s.id];if(!N){nearer=0;return}const c=clock[s.id],[a,b,at,d,r]=N();if(c<.5)nearer=0;if(nearer===0&&c>a&&c<b-.5){if(view.move||ptrs.size||view.target.distanceTo(s.target)>.02||Math.abs(view.sph.radius-s.dist)>.05){nearer=9;return}nearer=1;fly(at(),goSph(d,r),1.5,r*.5,s.dist*2.1)}else if(nearer===1&&c>b){nearer=2;fly(s.target,goSph(s.dir,s.dist),1.8,s.dist*.45,s.dist*2.1)}}
let last=0,acc=0,cnt=0,run=true;
function tick(n){if(!run)return;requestAnimationFrame(tick);if(!last){last=n;return}const raw=(n-last)/1000;last=n;resize();for(let r=Math.min(raw,1.5);r>1e-4;r-=.05)step(Math.min(r,.05));draw();
 if(raw<.25){acc+=raw;cnt++;if(cnt>=50){const a=acc/cnt;acc=cnt=0;if(a>.0245&&dpr>.85){dpr=Math.max(.85,dpr*.86)}}}}
window.__diorama={get box(){return box},comp:COMP,step,draw,resize,select,reset,view,act,clock,audio,cam,U,scene,renderer,stop(){run=false},start(){if(!run){run=true;last=0;requestAnimationFrame(tick)}},setDpr(d){dpr=d},get focus(){return focus},get nearer(){return nearer},info:()=>renderer.info.render,emit:()=>emit,hit,pick,SUBJECTS};
(async()=>{try{await Promise.all([document.fonts.load('500 40px Newsreader'),document.fonts.load('italic 400 36px Newsreader')]);}catch{}
 try{await build();resize();step(.016);draw();document.body.classList.add('ready');requestAnimationFrame(tick)}catch(e){console.error(e);__fail()}})();

/* the gallery link only makes sense on the site, not in a downloaded copy */
if(location.protocol.startsWith('http'))$('.back').hidden=false;

