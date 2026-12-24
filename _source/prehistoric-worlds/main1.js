import * as T from 'three';
import {gunzipSync} from 'three/examples/jsm/libs/fflate.module.js';
const D=window.__ASSETS, $=s=>document.querySelector(s);
const b64=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u};
const V3=(x,y,z)=>new T.Vector3(x,y,z), clamp=(x,a,b)=>Math.min(b,Math.max(a,x)), ss=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x)}, mix=(a,b,t)=>a+(b-a)*t, bell=(x,c,w)=>Math.exp(-(((x-c)/w)**2));
const coarse=matchMedia('(pointer:coarse)').matches, calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const stage=$('#stage'),canvas=$('#gl'),app=$('#app');
const H=D.scene,bin=gunzipSync(b64(D.bin)).buffer,LUT=new Uint16Array(256),M=H.meta;D.bin=null;
for(let i=0;i<256;i++){const c=i/255;LUT[i]=65535*(c<=.04045?c/12.92:Math.pow((c+.055)/1.055,2.4))}

/* ---------- content ---------- */
const TX=D.text;
const ERAS=[
 {id:'permian',name:'Early Permian',ma:280,place:'Red beds, Texas',top:0x6d8fa3,hor:0xf3c08a,low:0x2b1510,far:0xc4794f,near:0x7c3a22,ridge:[.115,1,0],glow:0xffc070,key:0xffdfb0,ki:1.04,sky:0xf2d2b0,gnd:0x8a4a2a,hi:1.0,rim:0xffb27a,water:0x8a6a48,wd:0x55361f,dust:0xffb87a,fog:0xe0a77a,mote:[.35,-.010]},
 {id:'triassic',name:'Late Triassic',ma:215,place:'Petrified Forest, Arizona',top:0x5f8f98,hor:0xe9dcae,low:0x161a17,far:0x8f9aa0,near:0x4e6257,ridge:[.085,.35,.55],glow:0xfff0c0,key:0xfff0d2,ki:1.0,sky:0xcfe0dc,gnd:0x7a6a55,hi:1.05,rim:0xbfe0e6,water:0x566a5c,wd:0x25332c,dust:0xe8e0b0,fog:0xc6cdb4,mote:[.8,.010]},
 {id:'jurassic',name:'Late Jurassic',ma:150,place:'Morrison Formation, Colorado',top:0x3f7fb8,hor:0xd9ecf2,low:0x101a18,far:0x7fa3b4,near:0x3f6a56,ridge:[.070,0,.75],glow:0xffffff,key:0xfff6e2,ki:1.12,sky:0xbfdcf2,gnd:0x6f7a48,hi:1.10,rim:0xbfe2ff,water:0x4a7478,wd:0x1d3a3c,dust:0xdff0c0,fog:0xbcd4d8,mote:[.7,.012]},
 {id:'kemkem',name:'Mid-Cretaceous',ma:95,place:'Kem Kem river, Morocco',top:0x2f8f9a,hor:0xd2f0dc,low:0x071c1f,far:0x6fb0a6,near:0x2c6a5c,ridge:[.030,0,.9],glow:0xf2ffd8,key:0xfff4d2,ki:1.08,sky:0xb6ece0,gnd:0x6a7a56,hi:1.08,rim:0xa6fff0,water:0x3f9088,wd:0x0c4644,dust:0xbff5e4,fog:0xa8d8c8,mote:[1.,.006]},
 {id:'hellcreek',name:'Late Cretaceous',ma:66,place:'Hell Creek, Montana',top:0x56608f,hor:0xf0b490,low:0x150d16,far:0x8a5f80,near:0x3c2c46,ridge:[.095,0,.55],glow:0xffc48a,key:0xffe0b8,ki:1.06,sky:0xd9b8cc,gnd:0x5a4a3c,hi:1.02,rim:0xff9ac0,water:0x5a5560,wd:0x211f2c,dust:0xffc9a0,fog:0xd49a8a,mote:[.9,-.014]}];
const NE=ERAS.length,MA0=ERAS[0].ma,MA1=ERAS[NE-1].ma;
/* where an animal stands: model space to case space */
const LA=Object.fromEntries(M.animals.map(a=>[a.id,a]));
const at=(id,x,y,z)=>{const a=LA[id],c=Math.cos(a.yaw),s=Math.sin(a.yaw),g=a.y??.092;return V3(a.p[0]+a.s*(x*c+z*s),g+a.s*y,a.p[1]+a.s*(-x*s+z*c))};
const SUBJECTS=[
 {id:'dime',era:0,nav:'Dimetrodon',name:'Dimetrodon',latin:'Synapsid, not a dinosaur',target:at('dime',.36,.30,0),dir:V3(.50,.17,1),dist:3.30,mark:at('dime',.10,1.02,0)},
 {id:'eryops',era:0,nav:'Eryops',name:'Eryops',latin:'Amphibian, about 6 feet long',target:at('eryops',.42,.12,0),dir:V3(.55,.36,1),dist:2.15,mark:at('eryops',.2,.5,0)},
 {id:'diplo',era:0,nav:'Diplocaulus',name:'Diplocaulus',latin:'Amphibian, about 3 feet long',target:at('diplo',.30,.0,0),dir:V3(-.50,.62,1),dist:1.75,mark:at('diplo',.55,.42,0)},
 {id:'cala',era:0,big:1,nav:'Calamites',name:'Calamites',latin:'Tree horsetail',target:V3(-.98,.55,-.70),dir:V3(.62,.10,1),dist:3.5,mark:V3(-1.1,2.35,-.5)},
 {id:'coelo',era:1,nav:'Coelophysis',name:'Coelophysis',latin:'Dinosaur, about 9 feet long',target:V3(.8,.3,.72),dir:V3(.10,.16,1),dist:2.75,mark:V3(.8,.85,.7),live:1},
 {id:'desma',era:1,nav:'Desmatosuchus',name:'Desmatosuchus',latin:'Crocodile relative, about 15 feet long',target:at('desma',.42,.16,0),dir:V3(.55,.48,1),dist:2.35,mark:at('desma',.2,.66,0)},
 {id:'placer',era:1,nav:'Placerias',name:'Placerias',latin:'Dicynodont, about 9 feet long',target:at('placer',.40,.26,0),dir:V3(.62,.24,1),dist:2.75,mark:at('placer',.1,.95,0)},
 {id:'arau',era:1,big:1,nav:'Conifers',name:'Araucarioxylon',latin:'Conifer, nearly 200 feet tall',target:V3(-.12,1.2,-1.30),dir:V3(.12,.0,1),dist:4.3,mark:V3(.05,2.3,-1.2)},
 {id:'brach',era:2,nav:'Brachiosaurus',name:'Brachiosaurus',latin:'Dinosaur, about 70 feet long',target:at('brach',.62,1.36,0),dir:V3(.42,.03,1),dist:4.3,mark:at('brach',.95,1.75,0)},
 {id:'stego',era:2,nav:'Stegosaurus',name:'Stegosaurus',latin:'Dinosaur, about 30 feet long',target:at('stego',-.16,.34,0),dir:V3(.34,.24,1),dist:3.75,mark:at('stego',.0,1.02,0)},
 {id:'allo',era:2,nav:'Allosaurus',name:'Allosaurus',latin:'Dinosaur, about 28 feet long',target:at('allo',.50,.62,0),dir:V3(-.45,.08,1),dist:2.25,mark:at('allo',.2,1.02,0)},
 {id:'flora',era:2,big:1,nav:'Ferns',name:'Ferns and cycads',latin:'The ground before grass',target:V3(.30,.17,.55),dir:V3(.02,.46,1),dist:1.95,mark:V3(.24,.52,.5)},
 {id:'spino',era:3,nav:'Spinosaurus',name:'Spinosaurus',latin:'Dinosaur, up to 50 feet long',target:at('spino',.06,.40,0),dir:V3(-.26,.36,1),dist:5.6,mark:at('spino',.2,1.02,0),live:1},
 {id:'carch',era:3,nav:'Carcharodontosaurus',short:'Carcharodon­tosaurus',name:'Carcharodontosaurus',latin:'Dinosaur, about 40 feet long',target:at('carch',.62,.62,0),dir:V3(.62,.10,1),dist:2.55,mark:at('carch',.2,1.05,0)},
 {id:'alan',era:3,nav:'Alanqa',name:'Alanqa',latin:'Pterosaur, up to 20 feet across',target:V3(0,2,0),dir:V3(.2,-.02,1),dist:3.6,mark:V3(0,2.3,0),live:1},
 {id:'weich',era:3,big:1,nav:'Weichselia',name:'Weichselia',latin:'Tree fern',target:V3(1.02,.72,-.62),dir:V3(-.10,.10,1),dist:3.3,mark:V3(1.08,1.35,-.6)},
 {id:'rex',era:4,nav:'T. rex',name:'Tyrannosaurus rex',latin:'Dinosaur, about 40 feet long',target:at('rex',.62,.64,0),dir:V3(.30,.0,1),dist:2.75,mark:at('rex',.3,1.05,0)},
 {id:'trice',era:4,nav:'Triceratops',name:'Triceratops',latin:'Dinosaur, about 28 feet long',target:at('trice',.44,.42,0),dir:V3(-.62,.17,1),dist:2.65,mark:at('trice',.1,.92,0)},
 {id:'anky',era:4,nav:'Ankylosaurus',name:'Ankylosaurus',latin:'Dinosaur, about 25 feet long',target:at('anky',-.38,.16,0),dir:V3(.46,.40,1),dist:2.55,mark:at('anky',.0,.70,0)},
 {id:'magn',era:4,big:1,nav:'Magnolia',name:'Magnolia relative',latin:'Flowering tree',target:V3(1.30,.985,.42),dir:V3(-.16,.42,1),dist:.95,mark:V3(1.44,1.25,.0)}
];
for(const s of SUBJECTS)s.text=TX[s.id];
const CUE=D.cues,VOICE=2.6,RW=1.945,HOME={target:V3(0,.75,0),pos:V3(0,.75,0).add(V3(-.05,.235,1).normalize().multiplyScalar(14.7))};

/* ---------- renderer ---------- */
const renderer=new T.WebGLRenderer({canvas,antialias:false,powerPreference:'high-performance',alpha:false});
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.shadowMap.autoUpdate=false;renderer.autoClear=true;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(28,.8,.08,60);scene.fog=new T.Fog(0xbcd4d8,12,24);

/* ---------- decode geometry: columns were stored as zigzag differences in byte planes ---------- */
function cols(o,n,c,nb){const A=new Int32Array(n*c),b=new Uint8Array(bin,o,n*c*nb);for(let k=0;k<c;k++){let s=0;for(let i=0;i<n;i++){let z=0;for(let p=0;p<nb;p++)z|=b[p*n*c+k*n+i]<<(8*p);s+=(z>>>1)^-(z&1);A[i*c+k]=s}}return A}
const gcache={};
function geo(k){if(gcache[k])return gcache[k];const m=H[k],n=m.n,q=cols(m.p,n,3,2),P=new Float32Array(n*3);for(let i=0;i<n*3;i++)P[i]=m.lo[i%3]+q[i]/m.q*(m.hi[i%3]-m.lo[i%3]);
 const cb=cols(m.c,n,3,1),C=new Uint16Array(n*3);for(let i=0;i<n*3;i++)C[i]=LUT[Math.min(255,Math.round(cb[i]*255/63))];
 const nb=cols(m.nr,n,3,1),N=new Int8Array(n*4);for(let i=0;i<n;i++){N[i*4]=nb[i*3]*2;N[i*4+1]=nb[i*3+1]*2;N[i*4+2]=nb[i*3+2]*2}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));const ib=new T.InterleavedBuffer(N,4);g.setAttribute('normal',new T.InterleavedBufferAttribute(ib,3,0,true));
 const xb=cols(m.x,n,4,1),X=new Uint8Array(n*4);for(let i=0;i<n*4;i++)X[i]=xb[i]*255/127;g.setAttribute('color',new T.BufferAttribute(C,3,true));g.setAttribute('aX',new T.BufferAttribute(X,4,true));
 if(m.bi!==undefined){g.setAttribute('aI',new T.BufferAttribute(Uint8Array.from(cols(m.bi,n,4,1)),4));g.setAttribute('aW',new T.BufferAttribute(Uint8Array.from(cols(m.bw,n,4,1)),4))}
 const f=m.f/3,b=new Uint8Array(bin,m.i,m.f*3),I=new Uint32Array(m.f),z=(c,i)=>{const o=c*f+i,v=b[o]|b[o+m.f]<<8|b[o+2*m.f]<<16;return(v>>>1)^-(v&1)};let a=0;for(let i=0;i<f;i++){a+=z(0,i);I[i*3]=a;I[i*3+1]=a+z(1,i);I[i*3+2]=a+z(2,i)}
 g.setIndex(new T.BufferAttribute(I,1));return gcache[k]=g}
/* heights of the five landscapes, for the shader and for feet */
const LD=M.land,HN=LD.n,HTS=new Float32Array(HN*HN*NE),HH=new Uint16Array(HN*HN*NE);
{const n=HN*HN*NE,b=new Uint8Array(bin,H.heights.o,n*3);for(let e=0;e<NE;e++)for(let j=0;j<HN;j++){let s=0;for(let i=0;i<HN;i++){const o=(e*HN+j)*HN+i,z=b[o]|b[o+n]<<8|b[o+2*n]<<16;s+=(z>>>1)^-(z&1);HTS[o]=LD.lo+s/65535*(LD.hi-LD.lo);HH[o]=T.DataUtils.toHalfFloat(HTS[o])}}}
function ground(e,x,z){const u=clamp((x+2)/4*HN-.5,0,HN-1.001),v=clamp((z+2)/4*HN-.5,0,HN-1.001),i=u|0,j=v|0,a=u-i,b=v-j,o=e*HN*HN+j*HN+i;return(HTS[o]*(1-a)+HTS[o+1]*a)*(1-b)+(HTS[o+HN]*(1-a)+HTS[o+HN+1]*a)*b}
for(const s of SUBJECTS)if(LA[s.id]&&LA[s.id].y===undefined&&!s.live){const a=LA[s.id],d=ground(a.era,a.p[0],a.p[1])-.092;s.target.y+=d;s.mark.y+=d}

/* ---------- time: s runs from 0 to 4; between two whole numbers a front crosses the case from left to right ---------- */
const KEY=V3(-4.4,7.4,5.2),time={s:2,want:null,move:null,hold:false,vel:0,k:2,f:0};
const U={uT:{value:0},uKey:{value:KEY.clone().normalize()},uFr:{value:new T.Vector4(1,0,-9,0)},uK:{value:2},uCut:{value:0},uGl:{value:new T.Color(1,.6,.25)},tH:{value:null},tD:{value:null},uFlu:{value:0}};
const SGN=ERAS.map(()=>({value:1})),VIS=ERAS.map(()=>false),FM=RW+.85;
const loadTex=src=>new Promise((r,j)=>{const im=new Image();im.onload=()=>{const t=new T.Texture(im);t.needsUpdate=true;r(t)};im.onerror=j;im.src=src});

/* ---------- materials ---------- */
const NFB=T.ShaderChunk.normal_fragment_begin.replace(/gl_FrontFacing\s*\?\s*1\.0\s*:\s*-\s*1\.0/,'1.0');
const ERAF='uniform vec4 uFr;uniform float uSg;float eraV(vec3 p){return uSg*(dot(p.xz,uFr.xy)-uFr.z)-.30;}\n';
const DITH='float dth(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}\n';
function patch(mat,o={}){mat.onBeforeCompile=s=>{Object.assign(s.uniforms,U,o.uniforms||{});
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 aX;varying vec4 vX;varying vec3 vOP;varying vec3 vON;varying vec3 vWP;uniform float uT;\n'+ERAF+(o.vpars||''))
   .replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\nvec3 transformedP=position;vON=objectNormal;'+(o.v||''))
   .replace('#include <begin_vertex>',(o.depth?'vec3 objectNormal=vec3(0.,1.,0.);vec3 transformedP=position;'+(o.v||''):'')+'vec3 transformed=transformedP;vX=aX;vOP='+(o.rest?'position':'transformed')+';')
   .replace('#include <project_vertex>','vWP=(modelMatrix*vec4(transformed,1.)).xyz;\n#include <project_vertex>');
  const cut=o.diss?`float ed=eraV(vWP)+(texture2D(tD,vOP.xy*1.7+vOP.zz*1.1).b-.5)*.30;if(uFr.w>0.&&ed<0.)discard;`:'';
  if(o.depth)s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWP,vOP;uniform sampler2D tD;\n'+ERAF).replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\n'+cut);
  else s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec4 vX;varying vec3 vOP;varying vec3 vON;varying vec3 vWP;uniform float uT,uCut;uniform vec3 uKey,uGl;uniform sampler2D tD;\n'+ERAF+DITH+(o.fpars||''))
   .replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\n'+(o.near?'{float q=uCut*'+(o.nk||'1.')+';if(q>.01&&vViewPosition.z<q&&dth(gl_FragCoord.xy)>smoothstep(q*'+(o.nk?'.93':'.62')+',q,vViewPosition.z)-.02)discard;}':'')+cut)
   .replace('#include <normal_fragment_begin>',o.keepFace?'#include <normal_fragment_begin>':NFB)
   .replace('#include <color_fragment>','#include <color_fragment>\n'+(o.color||''))
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n'+(o.rough||''))
   .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+(o.normal||''))
   .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n'+(o.emit||'')+(o.diss?'if(uFr.w>0.){float gl=smoothstep(.16,.0,ed);totalEmissiveRadiance+=uGl*(gl*gl*3.2+gl*.35);if(!gl_FrontFacing){diffuseColor.rgb=vec3(0.);totalEmissiveRadiance=uGl*(.5+2.*gl);}}':''))
   .replace('#include <aomap_fragment>',`#include <aomap_fragment>
    float bakedAO=${o.noAO?'1.':'vX.w'};reflectedLight.indirectDiffuse*=bakedAO;reflectedLight.indirectSpecular*=bakedAO*bakedAO;reflectedLight.directDiffuse*=mix(${o.aod||'.45'},1.,bakedAO);reflectedLight.directSpecular*=mix(.15,1.,bakedAO);${o.late||''}`)};
 mat.customProgramCacheKey=()=>(o.key||'')+(o.depth?'d':'');return mat}
function mesh(g,mat,o,p){const m=new T.Mesh(g,patch(mat,o));m.castShadow=m.receiveShadow=true;if(o.v||o.diss){m.customDepthMaterial=patch(new T.MeshDepthMaterial({side:T.DoubleSide}),{...o,depth:true})}m.frustumCulled=false;(p||scene).add(m);return m}
const updaters=[],act=Object.fromEntries(SUBJECTS.map(s=>[s.id,0]));
const TRI=`vec3 gN;float gH;void tri(sampler2D t,vec3 q,vec3 w,inout vec3 n,inout float h,float k){vec3 a=texture2D(t,q.zy).rgb,b=texture2D(t,q.xz+.37).rgb,c=texture2D(t,q.xy+.71).rgb;
   h+=k*(a.b*w.x+b.b*w.y+c.b*w.z);vec2 p=(a.rg*2.-1.)*w.x,q2=(b.rg*2.-1.)*w.y,r=(c.rg*2.-1.)*w.z;n+=k*(vec3(0.,p.g,p.r)+vec3(q2.r,0.,q2.g)+vec3(r.r,r.g,0.));}`;
/* plants: one mesh each, planted many times. They rise as the front passes and sway in the wind */
const EG=ERAS.map(()=>{const g=new T.Group();scene.add(g);return g});
const WIND={value:1},STONE={value:0};
function planted(e,k,mat,o={}){const g0=geo(k),ig=new T.InstancedBufferGeometry();ig.index=g0.index;for(const a in g0.attributes)ig.setAttribute(a,g0.attributes[a]);const I=H[`i_${e}_${k}`],F=new Float32Array(bin,I.o,I.n*12),ib=new T.InstancedInterleavedBuffer(F,12);
 ig.setAttribute('iP',new T.InterleavedBufferAttribute(ib,4,0));ig.setAttribute('iQ',new T.InterleavedBufferAttribute(ib,4,4));ig.setAttribute('iT',new T.InterleavedBufferAttribute(ib,4,8));const small=/^(fern[12]|seedf|litter1|rock.)$/.test(k);ig.instanceCount=coarse&&small?Math.ceil(I.n*.72):I.n;
 const me=mesh(ig,mat,{...o,key:'pl'+(o.key||'')+(o.solid?'s':''),near:!o.solid,uniforms:{uSg:SGN[e],uWi:WIND,uSt:STONE},vpars:'uniform float uWi;attribute vec4 iP,iQ,iT;varying vec4 vT;vec3 qr(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}',
  v:`{float gr=1.;if(uFr.w>0.){float q=clamp((eraV(iP.xyz)+.10+iT.w*.16)/.62,0.,1.);gr=q*q*(3.-2.*q);gr*=1.+.10*sin(q*3.1416);}vec3 lp=transformedP*iP.w;float wv=sin(uT*1.15+iP.x*1.7+iP.z*1.3)*.6+sin(uT*2.3+iP.x*3.1+aX.y*6.283)*.4;vec3 w0=qr(iQ,lp*vec3(mix(.6,1.,gr),1.,mix(.6,1.,gr))*gr);float am=aX.x*uWi*iP.w*(.020+.012*sin(uT*.31+iP.x));w0.x+=am*wv;w0.z+=am*.6*cos(uT*1.4+aX.y*6.283+iP.x*2.);w0.y+=aX.x*aX.x*iP.w*.006*sin(uT*3.1+aX.y*20.)*uWi;transformedP=iP.xyz+w0;objectNormal=normalize(qr(iQ,objectNormal));vT=iT;}`,
  fpars:'uniform float uSt;varying vec4 vT;'+(o.fpars||''),color:'diffuseColor.rgb*=vT.rgb;'+(o.color||''),
  emit:(o.emit||'')+'{vec3 V=normalize(vViewPosition);vec3 Lk=normalize((viewMatrix*vec4(uKey,0.)).xyz);float bk=pow(max(0.,dot(V,-normalize(Lk+normal*.4))),2.);totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.1,1.2,.6)*vX.z*(.10+.55*bk)*vX.w;}'},EG[e]);if(small&&(coarse||k==='litter1'))me.castShadow=false;return me}
async function build(){
 const names=['detail','scales','ground'],L=await Promise.all(names.map(k=>loadTex(D[k]))),X={};names.forEach((k,i)=>X[k]=L[i]);
 for(const k of['detail','scales']){const t=X[k];t.wrapS=t.wrapT=T.RepeatWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=coarse?2:6}
 X.ground.colorSpace=T.SRGBColorSpace;X.ground.anisotropy=coarse?2:8;X.ground.flipY=false;X.ground.generateMipmaps=true;X.ground.minFilter=T.LinearMipmapLinearFilter;U.tD.value=X.detail;
 const th=new T.DataArrayTexture(HH,HN,HN,NE);th.format=T.RedFormat;th.type=T.HalfFloatType;th.minFilter=th.magFilter=T.LinearFilter;th.needsUpdate=true;U.tH.value=th;
 {const e=new T.Scene();e.background=new T.Color(0x5a6a74);const box=(c,i,x,y,z,w,h)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)};
  box(0xfff2dc,9,-4,6.5,4.6,3.6,3);box(0xdcecff,2.4,0,8,0,11,11);box(0xcfe4ff,1.5,6,2,-4,6,6);box(0xffe2c0,1.2,-6,1.5,-3,5,6);box(0x7a6a52,.8,0,-6,0,12,12);
  const p=new T.PMREMGenerator(renderer);scene.environment=p.fromScene(e,.04).texture;scene.environmentIntensity=.55}
 buildLand(X);buildPlants();buildWater();buildAnimals(X);buildBloom();buildPlinth();buildDust();buildLights();buildBackdrop()}

/* ---------- land: the ground itself changes shape as the front passes over it ---------- */
const HGT=`uniform mediump sampler2DArray tH;uniform float uK;uniform vec4 uFr;
 float eW(vec2 p){return smoothstep(.46,-.46,dot(p,uFr.xy)-uFr.z);}float hs(vec2 p,float k){return texture(tH,vec3((p+2.)/4.,k)).r;}
 float hAt(vec2 p){float w=uFr.w>0.?eW(p):0.;float d=dot(p,uFr.xy)-uFr.z;return mix(hs(p,uK),w>0.?hs(p,min(uK+1.,${NE-1}.)):0.,w)+uFr.w*.075*exp(-d*d*9.)*smoothstep(${RW.toFixed(3)},1.6,length(p));}\n`;
const LV=LD.level.map(v=>v.toFixed(4));const LVL=`uniform float uLv[${NE}];float lv(vec2 p){int k=int(uK+.5);float w=uFr.w>0.?eW(p):0.;return mix(uLv[k],uLv[min(k+1,${NE-1})],w);}\n`;
const ULV={value:LD.level};
const NOI='float hn(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(hn(i),hn(i+vec3(1,0,0)),f.x),mix(hn(i+vec3(0,1,0)),hn(i+vec3(1,1,0)),f.x),f.y),mix(mix(hn(i+vec3(0,0,1)),hn(i+vec3(1,0,1)),f.x),mix(hn(i+vec3(0,1,1)),hn(i+vec3(1,1,1)),f.x),f.y),f.z);}\n';
const BLOB={value:Array.from({length:10},()=>new T.Vector4(0,0,1,0))},BLOBD={value:Array.from({length:10},()=>new T.Vector2(1,0))};
const SNOW={value:2};
function buildLand(X){
 const g=new T.RingGeometry(.0005,RW,coarse?168:224,coarse?64:92);g.rotateX(-Math.PI/2);const n=g.attributes.position.count;g.setAttribute('aX',new T.BufferAttribute(new Uint8Array(n*4).fill(255),4,true));
 const m=new T.MeshStandardMaterial({color:0xffffff,roughness:.95});
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U,{tG:{value:X.ground},uLv:ULV,uB:BLOB,uBd:BLOBD});
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vP;\n'+HGT).replace('#include <begin_vertex>','vec3 transformed=position;transformed.y=hAt(position.xz);vP=transformed;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vP;uniform sampler2D tG,tD;uniform float uT;uniform vec3 uGl;uniform vec4 uB[10];uniform vec2 uBd[10];\n'+HGT+LVL)
   .replace('#include <normal_fragment_begin>',`nW=normalize(nW+vec3(dn.x,0.,dn.y)*mix(.62,.10,wet));vec3 normal=normalize((viewMatrix*vec4(nW,0.)).xyz);vec3 nonPerturbedNormal=normal;float faceDirection=1.;`)
   .replace('#include <color_fragment>',`vec2 p=vP.xz;float e=.013;vec3 nW=normalize(vec3(hAt(p-vec2(e,0.))-hAt(p+vec2(e,0.)),2.*e,hAt(p-vec2(0.,e))-hAt(p+vec2(0.,e))));float cl=smoothstep(9.,2.,vViewPosition.z);
    vec3 d1=texture2D(tD,p*.62).rgb,d2=texture2D(tD,p*2.3+.31).rgb,d3=texture2D(tD,p.yx*6.7+.7).rgb;float hh=d1.b*.35+d2.b*.4+d3.b*.25;vec2 dn=(d1.rg-.5)*.9+(d2.rg-.5)*.8+(d3.rg-.5)*.7*cl;float L0=lv(p),up=vP.y-L0,wet=smoothstep(.055,.004,up+(hh-.5)*.03);
    float w=uFr.w>0.?eW(vP.xz):0.;vec2 uv0=(vP.xz+2.)/4.;vec3 ca=texture2D(tG,vec2(uv0.x,(uv0.y+uK)/${NE}.)).rgb,cb=texture2D(tG,vec2(uv0.x,(uv0.y+min(uK+1.,${NE-1}.))/${NE}.)).rgb;vec3 gc=mix(ca,cb,w);
    diffuseColor.rgb=gc;`)
   .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(.95,.34,wet);diffuseColor.rgb*=mix(.62,1.34,smoothstep(.32,.68,hh))*mix(1.,.9,wet);{float o=1.;for(int i=0;i<10;i++){vec2 q=vP.xz-uB[i].xy;vec2 u=vec2(dot(q,uBd[i]),dot(q,vec2(-uBd[i].y,uBd[i].x)));u/=vec2(uB[i].z,uB[i].z*.42);o*=1.-uB[i].w*exp(-dot(u,u));}diffuseColor.rgb*=o;}')
   .replace('#include <emissivemap_fragment>','if(uFr.w>0.){float d=dot(vP.xz,uFr.xy)-uFr.z+(hh-.5)*.16;float gl=exp(-d*d*150.),g2=exp(-d*d*9.);totalEmissiveRadiance+=uGl*(gl*1.5+g2*.10)*uFr.w;}')};
 const land=new T.Mesh(g,m);land.receiveShadow=true;land.castShadow=true;land.customDepthMaterial=new T.MeshDepthMaterial();land.customDepthMaterial.onBeforeCompile=s=>{Object.assign(s.uniforms,U);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+HGT).replace('#include <begin_vertex>','vec3 transformed=position;transformed.y=hAt(position.xz)-.012;')};land.frustumCulled=false;scene.add(land);
 /* the cut edge: five bands of rock, oldest at the bottom. The one for the era on show is lit */
 const w=new T.CylinderGeometry(RW,RW,1,coarse?168:224,24,true);w.translate(0,.5,0);const wm=new T.MeshStandardMaterial({roughness:.92});
 wm.onBeforeCompile=s=>{Object.assign(s.uniforms,U,{uS:SNOW,uLv:ULV,tG:{value:X.ground}});
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vP;varying float vH;\n'+HGT).replace('#include <begin_vertex>','vec3 transformed=position;vH=hAt(position.xz*.9995);transformed.y=mix(-.62,vH,position.y);vP=transformed;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vP;varying float vH;uniform sampler2D tG,tD;uniform float uS,uT;uniform vec3 uGl;\n'+HGT+LVL+NOI+`
   vec3 band(int i){return i==0?vec3(.42,.135,.065):i==1?vec3(.36,.22,.24):i==2?vec3(.40,.40,.31):i==3?vec3(.60,.40,.22):vec3(.24,.19,.155);}`)
   .replace('#include <color_fragment>',`float an=atan(vP.z,vP.x);vec3 q=vec3(vP.x,vP.y,vP.z);float wob=(vn(q*vec3(2.1,3.,2.1))-.5)*.050+(vn(q*7.)-.5)*.016;float y=(vP.y+.62+wob)/.60*5.;float bi=clamp(floor(y),0.,4.);int ib=int(bi);float fy=y-bi;
    vec3 c=band(ib);float ly=vn(vec3(q.x*3.,vP.y*70.+wob*40.,q.z*3.));c*=.72+.55*ly;c=mix(c,c*vec3(1.35,1.25,1.15),smoothstep(.62,.8,vn(vec3(q.x*1.5,vP.y*26.+float(ib)*7.,q.z*1.5)))*.7);
    float seam=smoothstep(.05,.0,abs(fy-.0)*.6)+smoothstep(.05,.0,abs(1.-fy)*.6);c*=1.-.45*clamp(seam,0.,1.);float peb=smoothstep(.74,.86,vn(q*34.))*step(fy,.35);c=mix(c,c*1.7+.03,peb*.7);
    float on=smoothstep(1.,.15,abs(uS-float(ib)));c*=mix(.42,1.12,on);
    float so=smoothstep(.075,.03,vH-vP.y+wob*.4);float wk=uFr.w>0.?eW(vP.xz):0.;vec2 uv0=(vP.xz*.985+2.)/4.;vec3 gc=mix(texture2D(tG,vec2(uv0.x,(uv0.y+uK)/${NE}.)).rgb,texture2D(tG,vec2(uv0.x,(uv0.y+min(uK+1.,${NE-1}.))/${NE}.)).rgb,wk);c=mix(c,gc*.55,so);
    diffuseColor.rgb=c;`)
   .replace('#include <normal_fragment_maps>','{vec2 uq=vec2(atan(vP.z,vP.x)*1.95,vP.y);vec3 t1=texture2D(tD,uq*.8).rgb,t2=texture2D(tD,uq*2.9+.3).rgb;vec2 b=(t1.rg-.5)*.8+(t2.rg-.5)*.8;vec3 nr=normalize(vec3(vP.x,0.,vP.z)),tg=vec3(-nr.z,0.,nr.x);normal=normalize((viewMatrix*vec4(nr+tg*b.x+vec3(0.,b.y,0.),0.)).xyz);diffuseColor.rgb*=.70+.6*t2.b;}')
   .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=diffuseColor.rgb*on*(1.-so)*(.42+.06*sin(uT*1.1));if(uFr.w>0.){float d=dot(vP.xz,uFr.xy)-uFr.z;totalEmissiveRadiance+=uGl*exp(-d*d*190.)*.55*uFr.w;}')};
 const wall=new T.Mesh(w,wm);wall.receiveShadow=true;wall.frustumCulled=false;scene.add(wall)}

function buildPlants(){
 const leaf=()=>new T.MeshStandardMaterial({vertexColors:true,roughness:.68,side:T.DoubleSide});
 const BARK={fpars:TRI,color:`{float wd=1.-smoothstep(.02,.3,vX.z);if(wd>.0){vec3 w3=pow(abs(normalize(vON)),vec3(4.));w3/=w3.x+w3.y+w3.z;gN=vec3(0.);gH=0.;tri(tD,vOP*vec3(3.4,1.5,3.4),w3,gN,gH,1.);diffuseColor.rgb*=mix(1.,.55+.9*gH,wd);`,normal:`if(vX.z<.3)normal=normalize(normal+mat3(viewMatrix)*gN*.55);`};
 const stone=`float st=uSt*smoothstep(-.1,.25,uSt*1.6-fract(vOP.y*1.7+vT.w)*.5);if(st>.001){float b=texture2D(tD,vOP.xy*.7+vOP.z).b,b2=texture2D(tD,vOP.zy*1.7).b;vec3 ag=mix(vec3(.62,.10,.045),vec3(.90,.52,.14),smoothstep(.40,.58,b));ag=mix(ag,vec3(.86,.78,.66),smoothstep(.56,.70,b2));ag=mix(ag,vec3(.20,.10,.16),smoothstep(.40,.28,b));diffuseColor.rgb=mix(diffuseColor.rgb,ag*(.55+.7*gH),st*wd);}`;
 for(const k in H){const m=k.match(/^i_(\d)_(.+)$/);if(!m)continue;const e=+m[1],p=m[2],st=p==='arau1'||p==='log1',o={...BARK,key:st?'st':'',color:BARK.color+(st?stone:'')+'}}'};planted(e,p,leaf(),{...o,solid:p==='log1'||p.startsWith('rock')||p==='pads1'||p==='litter1'})}}
