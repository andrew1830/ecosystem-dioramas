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
