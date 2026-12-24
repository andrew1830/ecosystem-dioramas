import * as T from 'three';
import {gunzipSync} from 'three/examples/jsm/libs/fflate.module.js';
const D=window.__ASSETS, $=s=>document.querySelector(s);
const b64=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u};
const V3=(x,y,z)=>new T.Vector3(x,y,z), clamp=(x,a,b)=>Math.min(b,Math.max(a,x)), ss=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x)}, mix=(a,b,t)=>a+(b-a)*t;
const coarse=matchMedia('(pointer:coarse)').matches, calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const stage=$('#stage'),canvas=$('#gl'),app=$('#app');

/* ---------- content ---------- */
const SUBJECTS=[
 {id:'jaguar',name:'Jaguar',latin:'Panthera onca',text:'When the river floods this forest, jaguars don’t leave. They climb. For up to four months they live in the treetops, hunting, mating, and raising their young.',target:V3(.17,1.33,.60),dir:V3(-.34,.10,1),dist:2.15,mark:V3(.10,1.62,.68)},
 {id:'toucan',name:'Toucan',latin:'Ramphastos tucanus',text:'A toucan’s bill is also a radiator. Tests on the toco toucan showed that it sheds body heat, by sending warm blood into its bill.',target:V3(-1.03,2.09,.16),dir:V3(-.36,.03,1),dist:1.55,mark:V3(-1.10,2.33,.12)},
 {id:'macaw',name:'Macaw',latin:'Ara ararauna',text:'Look at the bare white cheek. Captive blue-and-yellow macaws have been seen to blush, and ruffle their head feathers, when a familiar keeper talks to them.',target:V3(.74,2.42,.20),dir:V3(-.10,.02,1),dist:1.45,mark:V3(.74,2.66,.2)},
 {id:'lily',name:'Water lily',latin:'Victoria amazonica',text:'The giant water lily opens white at dusk, then closes, with beetles trapped inside. By the next evening it has turned pink, and lets them go.',target:V3(-.24,.13,1.02),dir:V3(-.10,.60,1),dist:1.75,mark:V3(-.24,.26,1.02)},
 {id:'kapok',name:'Kapok',latin:'Ceiba pentandra',text:'Kapok pods burst into silky fluff, light and water resistant. It helps the seeds ride the wind, and float across the flooded forest.',target:V3(-.26,2.46,.46),dir:V3(.12,-.04,1),dist:1.75,mark:V3(-.36,2.36,.55)}
];
const VOICE=2.6, HOME={target:V3(0,1.17,0),pos:V3(0,1.17,0).add(V3(-.08,.17,1).normalize().multiplyScalar(12.9))};

/* ---------- renderer ---------- */
const renderer=new T.WebGLRenderer({canvas,antialias:false,powerPreference:'high-performance',alpha:false});
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.shadowMap.autoUpdate=false;renderer.autoClear=true;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(28,.8,.08,60);
scene.fog=new T.FogExp2(0x5f6f4a,.012);

/* ---------- decode geometry ---------- */
const H=D.scene,bin=gunzipSync(b64(D.bin)).buffer,LUT=new Uint16Array(256);
for(let i=0;i<256;i++){const c=i/255;LUT[i]=65535*(c<=.04045?c/12.92:Math.pow((c+.055)/1.055,2.4))}
function geo(k){const m=H[k],n=m.n,q=new Uint16Array(bin,m.p,n*3),P=new Float32Array(n*3);for(let i=0;i<n*3;i++)P[i]=m.lo[i%3]+q[i]/65535*(m.hi[i%3]-m.lo[i%3]);
 const cb=new Uint8Array(bin,m.c,n*3),C=new Uint16Array(n*3);for(let i=0;i<n*3;i++)C[i]=LUT[cb[i]];
 const nb=new Int8Array(bin,m.nr,n*3),N=new Int8Array(n*4);for(let i=0;i<n;i++){N[i*4]=nb[i*3];N[i*4+1]=nb[i*3+1];N[i*4+2]=nb[i*3+2]}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));
 const ib=new T.InterleavedBuffer(N,4);g.setAttribute('normal',new T.InterleavedBufferAttribute(ib,3,0,true));
 g.setAttribute('color',new T.BufferAttribute(C,3,true));g.setAttribute('aX',new T.BufferAttribute(new Uint8Array(bin,m.x,n*4),4,true));
 if(m.uv!==undefined)g.setAttribute('uv',new T.BufferAttribute(new Uint16Array(bin,m.uv,n*2),2,true));
 g.setIndex(new T.BufferAttribute(new Uint32Array(bin,m.i,m.f),1));return g}
const M=H.meta,KEY=V3(-4.6,5.7,6.6),U={uT:{value:0},uDusk:{value:0},uKey:{value:KEY.clone().normalize()}};
const loadTex=src=>new Promise((r,j)=>{const im=new Image();im.onload=()=>{const t=new T.Texture(im);t.needsUpdate=true;r(t)};im.onerror=j;im.src=src});

/* ---------- materials ---------- */
const NFB=T.ShaderChunk.normal_fragment_begin.replace(/gl_FrontFacing\s*\?\s*1\.0\s*:\s*-\s*1\.0/,'1.0');
function patch(mat,o={}){mat.onBeforeCompile=s=>{Object.assign(s.uniforms,U,o.uniforms||{});
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 aX;varying vec4 vX;varying vec3 vOP;varying vec3 vON;uniform float uT;\n'+(o.vpars||''))
   .replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\nvec3 transformedP=position;'+(o.v||'')+'\nvON=objectNormal;')
   .replace('#include <begin_vertex>',(o.depth?'vec3 objectNormal=vec3(0.,1.,0.);vec3 transformedP=position;'+(o.v||''):'')+'vec3 transformed=transformedP;vX=aX;vOP='+(o.rest?'position':'transformed')+';');
  if(!o.depth)s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec4 vX;varying vec3 vOP;varying vec3 vON;uniform float uT,uDusk;uniform vec3 uKey;\n'+(o.fpars||''))
   .replace('#include <normal_fragment_begin>',o.keepFace?'#include <normal_fragment_begin>':NFB)
   .replace('#include <color_fragment>','#include <color_fragment>\n'+(o.color||''))
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n'+(o.rough||''))
   .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+(o.normal||''))
   .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n'+(o.emit||''))
   .replace('#include <aomap_fragment>','#include <aomap_fragment>\nfloat bakedAO=vX.w;reflectedLight.indirectDiffuse*=bakedAO;reflectedLight.indirectSpecular*=bakedAO*bakedAO;reflectedLight.directDiffuse*=mix(.4,1.,bakedAO);reflectedLight.directSpecular*=mix(.15,1.,bakedAO);')};
 mat.customProgramCacheKey=()=>(o.key||'')+(o.depth?'d':'');return mat}
function mesh(g,mat,o,p){const m=new T.Mesh(g,patch(mat,o));m.castShadow=m.receiveShadow=true;if(o.v){m.customDepthMaterial=patch(new T.MeshDepthMaterial({side:T.DoubleSide}),{...o,depth:true});m.frustumCulled=false}(p||scene).add(m);return m}
const noReflect=[],updaters=[],act={jaguar:0,toucan:0,macaw:0,lily:0,kapok:0};
const TRI=`uniform sampler2D tD;vec3 gN;float gH;
  void tri(vec3 q,vec3 w,inout vec3 n,inout float h,float k){vec3 a=texture2D(tD,q.zy).rgb,b=texture2D(tD,q.xz+.37).rgb,c=texture2D(tD,q.xy+.71).rgb;
   h+=k*(a.b*w.x+b.b*w.y+c.b*w.z);vec2 p=(a.rg*2.-1.)*w.x,q2=(b.rg*2.-1.)*w.y,r=(c.rg*2.-1.)*w.z;n+=k*(vec3(0.,p.g,p.r)+vec3(q2.r,0.,q2.g)+vec3(r.r,r.g,0.));}
  void surf(float ys,float amp){vec3 w3=pow(abs(normalize(vON)),vec3(5.));w3/=w3.x+w3.y+w3.z;vec3 dn=vec3(0.);float dh=0.;vec3 q=vOP*vec3(1.,ys,1.);float cl=smoothstep(7.,2.,vViewPosition.z);tri(q*.8,w3,dn,dh,.34);tri(q*2.6,w3,dn,dh,.40);tri(q*7.,w3,dn,dh,.24+.14*cl);gN=normalize(normalize(vON)+dn*amp*(1.+.4*cl));gH=dh;}`;
const SKIN='vec3 rotAt(vec3 p,vec3 c,mat3 m,float w){return mix(p,m*(p-c)+c,w);}\n';

async function build(){
 const [det,fluff,coat]=await Promise.all([loadTex(D.detail),loadTex(D.fluff),loadTex(D.coat)]);
 det.wrapS=det.wrapT=T.RepeatWrapping;det.minFilter=T.LinearMipmapLinearFilter;det.generateMipmaps=true;det.anisotropy=coarse?2:6;fluff.premultiplyAlpha=false;coat.colorSpace=T.SRGBColorSpace;coat.anisotropy=coarse?2:8;
 {const e=new T.Scene();e.background=new T.Color(0x2c3a20);const box=(c,i,x,y,z,w,h)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)};
  box(0xfff0d2,8,-4,5.2,5,4.5,3);box(0xd6e6b8,2.6,0,8,0,9,9);box(0xb8d6c0,2.6,5,2.4,-5,5,6);box(0x9fb27a,1.3,-6,1,-3,4,6);box(0x3a2c14,1.,0,-6,0,12,12);
  const p=new T.PMREMGenerator(renderer);scene.environment=p.fromScene(e,.04).texture;scene.environmentIntensity=.60}
 const tD={tD:{value:det}};
 /* trunks and riverbed */
 mesh(geo('trees'),new T.MeshStandardMaterial({vertexColors:true,roughness:.9}),{key:'tree',keepFace:true,uniforms:tD,fpars:TRI,color:`surf(mix(.62,.34,1.-vX.z),mix(1.,1.5,1.-vX.z));diffuseColor.rgb=mix(diffuseColor.rgb*.40,diffuseColor.rgb*1.35,smoothstep(.36,.64,gH));diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.030,.052,.008),vec3(.14,.19,.03),smoothstep(.4,.62,gH)),smoothstep(.35,.75,vX.x+(gH-.5)*1.1)*.85);`,rough:'roughnessFactor=clamp(mix(.95,.34,vX.y)+(.5-gH)*.3,.22,1.);',normal:'normal=normalize(mat3(viewMatrix)*gN);'});
 noReflect.push(mesh(geo('bed'),new T.MeshStandardMaterial({vertexColors:true,roughness:.8}),{key:'bed',keepFace:true,uniforms:tD,fpars:TRI,color:'surf(1.,1.2);diffuseColor.rgb=mix(diffuseColor.rgb*.4,diffuseColor.rgb*1.4,smoothstep(.36,.64,gH));',normal:'normal=normalize(mat3(viewMatrix)*gN);'}));
 mesh(geo('twigs'),new T.MeshStandardMaterial({vertexColors:true,roughness:.8,side:T.DoubleSide}),{key:'twig',uniforms:tD,fpars:'uniform sampler2D tD;',color:'float bn=texture2D(tD,vOP.xy*vec2(9.,3.)).b*.5+texture2D(tD,vOP.zy*vec2(9.,3.)+.3).b*.5;diffuseColor.rgb*=mix(.5,1.35,smoothstep(.3,.7,bn));'});
 /* foliage */
 const LV=`attribute vec4 iP,iQ;attribute vec2 iT;varying float vT;vec3 qr(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}`;
 const foliage=(k,src,amp,mat,o={})=>{const g0=geo(src),ig=new T.InstancedBufferGeometry();ig.index=g0.index;for(const a in g0.attributes)ig.setAttribute(a,g0.attributes[a]);const I=H['i_'+k],F=new Float32Array(bin,I.o,I.n*10),A=new Float32Array(I.n*4),B=new Float32Array(I.n*4),C=new Float32Array(I.n*2);
  for(let i=0;i<I.n;i++){A.set(F.subarray(i*10,i*10+4),i*4);B.set(F.subarray(i*10+4,i*10+8),i*4);C.set(F.subarray(i*10+8,i*10+10),i*2)}ig.setAttribute('iP',new T.InstancedBufferAttribute(A,4));ig.setAttribute('iQ',new T.InstancedBufferAttribute(B,4));ig.setAttribute('iT',new T.InstancedBufferAttribute(C,2));ig.instanceCount=I.n;
  return mesh(ig,new T.MeshPhysicalMaterial({vertexColors:true,roughness:.42,side:T.DoubleSide,...mat}),{key:'leaf'+k,vpars:LV,
   v:`{vec3 lp=transformedP;float wv=sin(uT*(.9+iT.y*.7)+iT.y*40.+iP.x*2.)*${amp}+sin(uT*2.9+iT.y*70.)*${amp}*.35;float c=cos(wv*aX.x),s=sin(wv*aX.x);lp.yz=mat2(c,s,-s,c)*lp.yz;lp.x+=wv*.5*aX.x*aX.x;transformedP=iP.xyz+qr(iQ,lp*iP.w);transformedP.xz+=vec2(sin(uT*.5+iP.y*2.),cos(uT*.43+iP.x*2.))*.006*smoothstep(.8,3.,iP.y);objectNormal=normalize(qr(iQ,objectNormal));vT=iT.x;}`,
   fpars:'varying float vT;',color:`diffuseColor.rgb*=vT;${o.vein||''}`,emit:`{vec3 L=normalize(mat3(viewMatrix)*uKey);float back=max(0.,-dot(normal,L));totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.25,1.15,.35)*back*${o.tr||1.1}*(1.-uDusk*.85)*vX.w;}`})};
 const vein='float av=abs(vX.y-.5)*2.;diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*1.7+vec3(.02,.03,.0),exp(-pow(av/.07,2.))*.7);float sv=abs(fract(vX.x*9.-av*1.6)-.5);diffuseColor.rgb*=mix(.80,1.08,smoothstep(.0,.16,sv));';
 foliage('palmate','palmate',.16,{});foliage('leaf','leaf',.13,{},{vein});foliage('heart','heart',.10,{roughness:.32},{vein});foliage('frond','frond',.07,{});foliage('brom','brom',.03,{roughness:.36},{tr:.7});foliage('helic','helic',.08,{roughness:.38},{tr:.5});
 {const I=H.i_litter,g=foliage('litter','leaf','0.',{roughness:.8},{vein:'diffuseColor.rgb=mix(vec3(.12,.055,.018),vec3(.20,.11,.035),fract(vT*7.));',tr:0});noReflect.push(g)}
 buildJaguar(coat);buildBirds();buildLily();buildKapok(fluff,tD);buildWater(det);buildFish();buildButterflies();buildPlinth();buildMotes();buildLights();buildBackdrop();
}
/* an eye: iris, round pupil, dark rim, wet highlight */
function eye(r,iris,rim,pupil,ia){const m=new T.MeshPhysicalMaterial({color:0xffffff,roughness:.06,clearcoat:1,clearcoatRoughness:.02,envMapIntensity:1.6});m.onBeforeCompile=s=>{Object.assign(s.uniforms,{cI:{value:new T.Color(iris)},cR:{value:new T.Color(rim)}});s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vG;').replace('#include <begin_vertex>','#include <begin_vertex>\nvG=normalize(position);');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vG;uniform vec3 cI,cR;').replace('#include <color_fragment>',`float a=acos(clamp(normalize(vG).z,-1.,1.)),th=atan(vG.y,vG.x);vec3 c=cI*(.72+.28*sin(th*31.)*sin(th*17.+1.))*mix(1.35,.6,smoothstep(${(pupil).toFixed(2)},${ia.toFixed(2)},a));c=mix(vec3(.004),c,smoothstep(${(pupil-.04).toFixed(2)},${(pupil+.03).toFixed(2)},a));c=mix(c,cR,smoothstep(${(ia-.10).toFixed(2)},${ia.toFixed(2)},a));diffuseColor.rgb=c;`)};m.customProgramCacheKey=()=>'eye'+pupil+ia;const e=new T.Mesh(new T.SphereGeometry(r,28,20),m);e.castShadow=false;return e}
const look=(o,d)=>o.quaternion.setFromUnitVectors(V3(0,0,1),d.normalize());

/* ---------- jaguar ---------- */
const E3=new T.Euler(0,0,0,'YZX');
function buildJaguar(coat){
 const G=new T.Group(),dir=V3(-.868,.02,.496).normalize(),z=dir.clone().cross(V3(0,1,0)).normalize(),y=z.clone().cross(dir);G.matrixAutoUpdate=false;const S=.92;G.matrix.makeBasis(dir.clone().multiplyScalar(S),y.multiplyScalar(S),z.clone().multiplyScalar(S)).setPosition(.52,1.128,.415);G.updateMatrixWorld(true);scene.add(G);
 const J={uHd:{value:new T.Matrix3()},uBr:{value:0},uTl:{value:0},uEar:{value:0}},piv=[.43,.295,0],g=geo('jaguar');
 const v=`{vec3 p=transformedP;p+=objectNormal*uBr*exp(-pow((p.x+.02)/.24,2.))*step(.02,p.y);float tw=smoothstep(.10,-.50,p.y)*smoothstep(-.52,-.56,p.x);float ta=uTl*tw,cc=cos(ta),sn=sin(ta);p.yz=mat2(cc,sn,-sn,cc)*(p.yz-vec2(.12,0.))+vec2(.12,0.);p.x+=sin(uT*.8-tw*3.)*.05*tw*tw;
  float er=smoothstep(.452,.480,p.y)*smoothstep(.045,.06,abs(p.z))*step(.46,p.x);p.x-=uEar*er*.022*step(p.z,0.);p.y-=uEar*er*.010*step(p.z,0.);
  float w=smoothstep(.36,.49,p.x+(p.y-.27)*.35)*smoothstep(.15,.235,p.y);transformedP=rotAt(p,vec3(${piv.join('.,').replace(/\.43\.,/,'.43,').replace(/\.295\.,/,'.295,')}.),uHd,w);objectNormal=normalize(mix(objectNormal,uHd*objectNormal,w));}`;
 const vp=SKIN+'uniform mat3 uHd;uniform float uBr,uTl,uEar;\n';
 const skin=mesh(g,new T.MeshPhysicalMaterial({map:coat,roughness:.62,sheen:.5,sheenRoughness:.45,sheenColor:new T.Color(.9,.7,.45)}),{key:'jag',uniforms:J,vpars:vp,v,rest:true,rough:'float nz=length(vOP-vec3(.743,.342,0.));roughnessFactor=mix(.28,roughnessFactor,smoothstep(.016,.024,nz));roughnessFactor=max(roughnessFactor,.42);'},G);
 /* the coat: one tapered triangle per hair, coloured from the skin beneath it */
 {const P=g.attributes.position.array,Nn=g.attributes.normal,uv=g.attributes.uv.array,ix=g.index.array,ax=g.attributes.aX.array,nT=ix.length/3,cdf=new Float32Array(nT);let tot=0;const a=V3(0,0,0),b=V3(0,0,0),c=V3(0,0,0),e1=V3(0,0,0),e2=V3(0,0,0);
  for(let i=0;i<nT;i++){a.fromArray(P,ix[i*3]*3);b.fromArray(P,ix[i*3+1]*3);c.fromArray(P,ix[i*3+2]*3);const face=a.x>.44&&a.y>.2;tot+=e1.subVectors(b,a).cross(e2.subVectors(c,a)).length()*(face?2.6:1);cdf[i]=tot}
  const n=coarse?34000:78000,pos=new Float32Array(n*9),nr=new Int8Array(n*12),uu=new Uint16Array(n*6),xx=new Uint8Array(n*12);const nv=V3(0,0,0),fl=V3(0,0,0),sd=V3(0,0,0),q=V3(0,0,0);let k=0,seed=7;const R=()=>(seed=(seed*16807)%2147483647)/2147483647;
  for(let i=0;i<n;i++){const r=R()*tot;let lo=0,hi=nT-1;while(lo<hi){const m=lo+hi>>1;cdf[m]<r?lo=m+1:hi=m}const A=ix[lo*3],B=ix[lo*3+1],C=ix[lo*3+2];let s=R(),t=R();if(s+t>1){s=1-s;t=1-t}const w=1-s-t;
   q.set(0,0,0);nv.set(0,0,0);for(const[j,f]of[[A,w],[B,s],[C,t]]){q.x+=P[j*3]*f;q.y+=P[j*3+1]*f;q.z+=P[j*3+2]*f;nv.x+=Nn.getX(j)*f;nv.y+=Nn.getY(j)*f;nv.z+=Nn.getZ(j)*f}nv.normalize();
   const head=q.x>.44&&q.y>.2,az=Math.abs(q.z);if(head&&(Math.hypot(q.x-.743,q.y-.342,q.z)<.024||Math.hypot(q.x-.648,(q.y-.3715)*1.5,az-.05)<.026))continue;
   if(head)fl.set(q.x-.78,q.y-.345,q.z*1.1);else if(q.y<.03)fl.set(-.25,-1,0);else fl.set(-1,-.45*(az>.05?1:0),0);fl.normalize();fl.addScaledVector(nv,-fl.dot(nv)).normalize();fl.x+=(R()-.5)*.24;fl.y+=(R()-.5)*.24;fl.z+=(R()-.5)*.24;sd.crossVectors(nv,fl).normalize();
   const L=(head?mix(.0045,.0125,ss(.70,.50,q.x)):q.y<-.2?.009:nv.y<-.4?.020:.0135)*(.7+.6*R()),W=.00075;const nx=clamp(nv.x+(R()-.5)*.5,-1,1),ny=clamp(nv.y+(R()-.5)*.5,-1,1),nzz=clamp(nv.z+(R()-.5)*.5,-1,1),rn=R()*255;
   for(let m=0;m<3;m++){const o=k*9+m*3,tp=m===2;pos[o]=q.x+(tp?fl.x*L+nv.x*L*.30:sd.x*W*(m?1:-1));pos[o+1]=q.y+(tp?fl.y*L+nv.y*L*.30:sd.y*W*(m?1:-1));pos[o+2]=q.z+(tp?fl.z*L+nv.z*L*.30:sd.z*W*(m?1:-1));
    const h=k*12+m*4;nr[h]=nx*127;nr[h+1]=ny*127;nr[h+2]=nzz*127;xx[h]=tp?255:0;xx[h+1]=rn;xx[h+3]=ax[A*4+3];uu[k*6+m*2]=uv[A*2]*w+uv[B*2]*s+uv[C*2]*t;uu[k*6+m*2+1]=uv[A*2+1]*w+uv[B*2+1]*s+uv[C*2+1]*t}k++}
  const hg=new T.BufferGeometry();hg.setAttribute('position',new T.BufferAttribute(pos.slice(0,k*9),3));hg.setAttribute('normal',new T.InterleavedBufferAttribute(new T.InterleavedBuffer(nr.slice(0,k*12),4),3,0,true));hg.setAttribute('uv',new T.BufferAttribute(uu.slice(0,k*6),2,true));hg.setAttribute('aX',new T.BufferAttribute(xx.slice(0,k*12),4,true));
  const hair=new T.Mesh(hg,patch(new T.MeshStandardMaterial({map:coat,roughness:.55,side:T.DoubleSide}),{key:'hair',uniforms:J,vpars:vp,v,color:'diffuseColor.rgb*=mix(.62,1.22,vX.x)*(.82+.36*vX.y);'}));hair.frustumCulled=false;hair.receiveShadow=true;G.add(hair);noReflect.push(hair);updaters.push(()=>{const d=cam.position.distanceTo(V3(.2,1.3,.6)),f=clamp(1.35-(d-2)/9,.30,1);hg.setDrawRange(0,Math.floor(k*f)*3)})}
 const head=new T.Group();head.matrixAutoUpdate=false;G.add(head);const eyes=[],lids=[],lm=new T.MeshStandardMaterial({color:0x140b07,roughness:.6,side:T.DoubleSide});
 for(const s of[-1,1]){const e=eye(.0170,0xb07a1c,0x100803,.50,1.20);e.position.set(.6400,.3698,s*.0480);look(e,V3(.92,.02,s*.36));head.add(e);eyes.push(e);const l=new T.Mesh(new T.SphereGeometry(.0181,24,10,0,6.3,0,Math.PI/2),lm);l.position.copy(e.position);head.add(l);lids.push([l,s])}
 /* whiskers */
 {const p=[],r=V3(0,0,0);for(const s of[-1,1])for(let i=0;i<9;i++){const a=V3(.712-.012*(i%4),.314-.007*(i%3),s*.058),d=V3(.10-.05*(i%4),-.05+.045*(i%3),s*1).normalize(),L=.085+.05*((i*7)%5)/5;let pr=a.clone();for(let k=1;k<=6;k++){const t=k/6,c=a.clone().addScaledVector(d,L*t);c.y-=.03*t*t;c.x-=.02*t*t;const w=.0006*(1.1-t),w0=.0006*(1.1-(k-1)/6);p.push(pr.x,pr.y-w0,pr.z,pr.x,pr.y+w0,pr.z,c.x,c.y-w,c.z,c.x,c.y-w,c.z,pr.x,pr.y+w0,pr.z,c.x,c.y+w,c.z);pr=c}}const wg=new T.BufferGeometry();wg.setAttribute('position',new T.Float32BufferAttribute(p,3));wg.computeVertexNormals();head.add(new T.Mesh(wg,new T.MeshBasicMaterial({color:0xcfc6b4,side:T.DoubleSide})))}
 const m4=new T.Matrix4(),R=new T.Matrix4();
 updaters.push(t=>{const a=act.jaguar,c=clock.jaguar;const yaw=mix(.10*Math.sin(t*.21),.24+.12*Math.sin(t*.45),a),pit=mix(-.10+.03*Math.sin(t*.37),.02+.03*Math.sin(t*.7),a),rol=mix(.04,-.10,a);E3.set(rol,yaw,pit);R.makeRotationFromEuler(E3);J.uHd.value.setFromMatrix4(R);head.matrix.makeTranslation(...piv).multiply(R).multiply(m4.makeTranslation(-piv[0],-piv[1],-piv[2]));
  J.uBr.value=.006*Math.sin(t*1.5)+a*.004*Math.sin(t*5);J.uTl.value=.10*Math.sin(t*.6)+a*.38*Math.sin(t*2.3);J.uEar.value=Math.max(0,Math.sin(t*.9+2)*12-11)+ss(1.6,1.75,c)*(1-ss(1.85,2.1,c));
  const bl=Math.pow(Math.max(0,Math.sin(t*.55)),180)+Math.pow(Math.max(0,Math.sin(t*.37+1)),260),op=clamp(mix(.30,.56,a)-bl*1.2,-.2,1.2);for(const[l]of lids)l.rotation.z=op*1.35;});
}

/* ---------- toucan and macaw ---------- */
function buildBirds(){
 const mk=(pre,pos,fwd,S,piv,eyeP,er,iris,hinge)=>{const G=new T.Group(),x=fwd.normalize(),z=x.clone().cross(V3(0,1,0)).normalize();G.matrixAutoUpdate=false;G.matrix.makeBasis(x.clone().multiplyScalar(S),V3(0,S,0),z.multiplyScalar(S)).setPosition(pos);G.updateMatrixWorld(true);scene.add(G);
  const B={uHd:{value:new T.Matrix3()},uRf:{value:0},uBl:{value:0},uHot:{value:0},uGp:{value:0},uFl:{value:0}},pv=`vec3(${piv.map(q=>q.toFixed(3)).join(',')})`;
  const vp=SKIN+'uniform mat3 uHd;uniform float uRf,uGp,uFl;\n',hw=`{float w=smoothstep(.47,.60,transformedP.y+max(0.,transformedP.x-.15)*2.);transformedP=rotAt(transformedP,${pv},uHd,w);objectNormal=normalize(mix(objectNormal,uHd*objectNormal,w));}`;
  const br='transformedP+=objectNormal*.0035*sin(uT*2.1)*exp(-pow((transformedP.y-.32)/.12,2.));';
  mesh(geo(pre+'_body'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.55}),{key:pre+'b',uniforms:B,vpars:vp,v:br+hw,rest:true,fpars:'uniform float uBl;',color:'diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.,.50,.50)+vec3(.02,0.,.004),uBl*vX.z);'},G);
  const ruf=`transformedP+=objectNormal*aX.x*(uRf*.026*smoothstep(.48,.58,transformedP.y)*(.6+.8*aX.z)+uFl*.004*sin(uT*9.+aX.z*20.));`;
  mesh(geo(pre+'_feath'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.46,side:T.DoubleSide,sheen:.6,sheenRoughness:.4,sheenColor:pre==='mac'?new T.Color(.10,.35,.6):new T.Color(.12,.16,.22)}),{key:pre+'f',uniforms:B,vpars:vp,v:br+ruf+hw,
   color:`float av=abs(vX.y-.5)*2.;float bb=sin((vX.x*1.0+av*.55)*150.);float nr=smoothstep(3.6,1.2,vViewPosition.z);diffuseColor.rgb*=mix(1.,.955+.055*bb,nr)*mix(1.06,.88,av*av);diffuseColor.rgb+=diffuseColor.rgb*exp(-pow(av/.06,2.))*.22*nr;diffuseColor.rgb*=.78+.44*vX.z;`,normal:'normal=normalize(normal+mat3(viewMatrix)*vec3(0.,1.,0.)*.018*sin((vX.x+abs(vX.y-.5)*1.1)*150.)*smoothstep(3.,1.2,vViewPosition.z));'},G);
  const hot='{float hf=smoothstep(vX.x-.30,vX.x+.05,uHot*1.35-.05);vec3 hc=mix(vec3(1.,.86,.35),vec3(.95,.16,.10),smoothstep(0.,.55,vX.x));hc=mix(hc,vec3(.42,.03,.35),smoothstep(.55,1.,vX.x));float pl=.88+.12*sin(uT*3.2-vX.x*9.);totalEmissiveRadiance+=hc*hf*uHot*.95*pl;diffuseColor.rgb*=1.-.75*hf*uHot;}';
  const bm=()=>new T.MeshPhysicalMaterial({vertexColors:true,roughness:.30,clearcoat:.55,clearcoatRoughness:.25,side:T.DoubleSide});
  const bo={uniforms:B,vpars:vp,rest:true,fpars:'uniform float uHot;',emit:pre==='tou'?hot:''};
  mesh(geo(pre+'_up'),bm(),{...bo,key:pre+'u',v:hw},G);mesh(geo(pre+'_lo'),bm(),{...bo,key:pre+'l',v:`{float c=cos(uGp),s=sin(uGp);vec2 h=vec2(${hinge.map(q=>q.toFixed(3)).join(',')});transformedP.xy=mat2(c,-s,s,c)*(transformedP.xy-h)+h;}`+hw},G);
  const head=new T.Group();head.matrixAutoUpdate=false;G.add(head);for(const s of[-1,1]){const e=eye(er,iris[0],iris[1],iris[2],iris[3]);e.position.set(eyeP[0],eyeP[1],s*eyeP[2]);look(e,V3(.32,.05,s));head.add(e)}
  const R=new T.Matrix4(),m4=new T.Matrix4();return{B,pose(yaw,pit,rol){E3.set(rol,yaw,pit);R.makeRotationFromEuler(E3);B.uHd.value.setFromMatrix4(R);head.matrix.makeTranslation(...piv).multiply(R).multiply(m4.makeTranslation(-piv[0],-piv[1],-piv[2]))}}};
 const tou=mk('tou',V3(-1.18,1.884,.06),V3(.80,0,.60),.60,[.10,.55,0],[.182,.690,.0765],.0135,[0x4a2a12,0x0a0604,.62,1.05],[.215,.632]),mac=mk('mac',V3(.70,2.188,.14),V3(.62,0,.78),.60,[.085,.53,0],[.168,.672,.0805],.0132,[0xf0e2a0,0x2a2018,.45,1.10],[.190,.572]);
 const jerk=(t,k)=>{const n=Math.floor(t/k),f=ss(0,.22,(t/k-n)*k);const r=i=>{const s=Math.sin(i*127.1+k*31)*43758.5;return s-Math.floor(s)};return mix(r(n),r(n+1),f)-.5};
 updaters.push(t=>{const a=act.toucan,c=clock.toucan,calls=c<3?ss(.62,.72,c%.62+(c>.9&&c<2.7?.35:-9)):0,yelp=(c>.95&&c<2.75)?Math.pow(Math.abs(Math.sin((c-.95)*Math.PI/.45)),.6):0;
  tou.pose(mix(jerk(t,2.7)*.9,-.10+jerk(t,3.1)*.25,a),mix(jerk(t,3.9)*.22,.06+yelp*.30,a),jerk(t,4.7)*.25*(1-a*.6));tou.B.uGp.value=.02+yelp*.24;tou.B.uHot.value=ss(3.0,6.2,c)*(1-ss(12.2,15,c));tou.B.uFl.value=yelp;
  const b=act.macaw,d=clock.macaw,sq=(d>.75&&d<2.4)?Math.pow(Math.abs(Math.sin((d-.75)*Math.PI/.82)),.5):0;
  mac.pose(mix(.55+jerk(t,3.3)*.7,.62+jerk(t,2.6)*.18+.05*Math.sin(t*1.3),b),mix(jerk(t,4.1)*.2,-.05+sq*.22+.05*Math.sin(t*2.6),b),mix(jerk(t,3.7)*.3,.16*Math.sin(t*1.1),b));mac.B.uGp.value=.02+sq*.34;mac.B.uRf.value=ss(2.8,4.6,d)*(1-ss(12,14.5,d))*(1+.12*Math.sin(t*2.2))+.12;mac.B.uBl.value=ss(3.4,6.4,d)*(1-ss(12.5,16,d))});
}

/* ---------- giant water lily ---------- */
function buildLily(){
 const pads=[[-.82,.90,.44,.4],[-.02,1.40,.35,2.2],[.80,1.27,.35,4.],[.34,.80,.23,1.],[-1.42,.52,.26,5.],[1.30,.95,.24,.2],[-.62,1.52,.24,3.1]],g=geo('pad'),im=new T.InstancedMesh(g,patch(new T.MeshPhysicalMaterial({vertexColors:true,roughness:.40,clearcoat:.25,clearcoatRoughness:.4,side:T.DoubleSide}),{key:'pad',color:'float pn=sin(vOP.x*61.+sin(vOP.z*37.)*2.)*sin(vOP.z*53.+sin(vOP.x*41.)*2.);diffuseColor.rgb*=.93+.10*pn;',emit:'totalEmissiveRadiance+=diffuseColor.rgb*vec3(.10,.10,.03)*(1.-uDusk);'}),pads.length),m=new T.Matrix4(),q=new T.Quaternion(),e=new T.Euler();im.castShadow=im.receiveShadow=true;im.frustumCulled=false;scene.add(im);
 updaters.push(t=>{pads.forEach((p,i)=>{e.set(.010*Math.sin(t*.7+i),p[3]+.03*Math.sin(t*.13+i),.010*Math.cos(t*.6+i*2));m.compose(V3(p[0]+.008*Math.sin(t*.3+i),.010+.004*Math.sin(t*.8+i*1.7),p[1]+.008*Math.cos(t*.27+i)),q.setFromEuler(e),V3(p[2],p[2]*.9,p[2]));im.setMatrixAt(i,m)});im.instanceMatrix.needsUpdate=true});
 const FV=`{float w=aX.y,u=position.y,v=position.x;float ln=mix(1.,.56,w)*(w>.85?.55:1.);float op=clamp(uOp*1.35-w*.35,0.,1.);float th=mix(.10+.05*(1.-w),mix(1.50,.62,pow(w,.8)),op)+.03*sin(uT*.9+aX.z*20.)*op;float a0=th*.42,k=th*.86+.001;float ph=a0+k*u;float r=(cos(a0)-cos(ph))/k*ln+.13*(1.-w*.55),y=(sin(ph)-sin(a0))/k*ln;float wd=.225*ln*min(1.,.42+u*1.25)*sqrt(max(0.,1.03-pow(u,4.5)));float cu=v*v*wd*.95;r-=cu*cos(ph);y+=cu*sin(ph)*.6;float az=aX.z*6.2832;vec3 R=vec3(cos(az),0.,sin(az)),Tg=vec3(-sin(az),0.,cos(az));
  transformedP=R*r+vec3(0.,y,0.)+Tg*v*wd;objectNormal=normalize(-R*cos(ph)+vec3(0.,sin(ph),0.)-Tg*v*.55);}`;
 const mk=(x,z,s,op,pk)=>{const u={uOp:{value:op},uPk:{value:pk}};const f=mesh(geo('flower'),new T.MeshPhysicalMaterial({color:0xffffff,roughness:.5,side:T.DoubleSide,sheen:.3}),{key:'flower',uniforms:u,vpars:'uniform float uOp;',v:FV,fpars:'uniform float uPk;',color:`float w=vX.y,uu=vX.x;vec3 wh=mix(vec3(.80,.74,.60),vec3(.93,.90,.84),smoothstep(.0,.5,uu));vec3 pk=mix(vec3(.62,.05,.20),vec3(.90,.42,.56),smoothstep(.1,1.,uu)*(1.-w*.75));float pt=smoothstep(0.,1.,uPk*1.6-(1.-w)*.6);vec3 c=mix(wh,pk,pt);if(w<.09)c=mix(c,vec3(.20,.15,.06),.55);if(w>.85)c=mix(vec3(.85,.62,.22),vec3(.70,.20,.22),uPk);c*=.97+.035*sin(vX.w*60.);c*=mix(.78,1.04,smoothstep(0.,.4,uu));diffuseColor.rgb=c;`.replace('vX.w*70.','(vX.w-.5)*70.'),emit:'totalEmissiveRadiance+=diffuseColor.rgb*(.07+.10*uDusk);'});f.position.set(x,.045,z);f.scale.setScalar(s);return u};
 const A=mk(-.24,1.02,.235,.6,.0),B=mk(.47,1.13,.17,.92,1.);
 /* the flower stores v in aX.w, so baked shading must stay neutral */
 const bm=new T.MeshPhysicalMaterial({color:0x2a1206,roughness:.25,clearcoat:1}),beet=[0,1,2,3].map(i=>{const b=new T.Group(),s=new T.Mesh(new T.SphereGeometry(.0115,16,12),bm);s.scale.set(1,.72,1.45);b.add(s);const h=new T.Mesh(new T.SphereGeometry(.0062,12,8),bm);h.position.z=.0165;b.add(h);const w=new T.Mesh(new T.CircleGeometry(.020,16),new T.MeshBasicMaterial({color:0xcdb98a,transparent:true,opacity:.30,side:T.DoubleSide,depthWrite:false}));w.position.y=.008;w.scale.set(1.5,.5,1);w.rotation.x=-1.2;b.add(w);b.w=w;scene.add(b);return b});
 updaters.push(t=>{const c=clock.lily,a=act.lily;U.uDusk.value=a;const on=c<60,k=on?ss(14,20,c):1;/* white and open, shut on the beetles, then open again and pink */
  const seq=.12+.88*ss(.9,3.6,c)-.80*ss(6.0,7.6,c)+.78*ss(9.0,11.2,c);A.uOp.value=on?mix(seq,.62,k):.62+.05*Math.sin(t*.2);A.uPk.value=on?ss(7.2,9.6,c)*(1-ss(18,24,c)):0;B.uOp.value=.88+.05*Math.sin(t*.23);
  beet.forEach((b,i)=>{const q=(c-2.2-i*.45),inn=ss(0,2.0,q),out=ss(10.6+i*.35,12.8+i*.35,c),vis=c<16&&q>-.4;b.visible=vis;if(!vis)return;const an=i*1.7+t*3*(1-inn)+out*3,far=(1-inn)*.55+out*.75,r=.028+far*.55;b.position.set(-.24+Math.cos(an)*r+far*.4*(out?1:-1),.115+far*.55+.012*Math.sin(t*9+i)*far*4,1.02+Math.sin(an)*r);b.rotation.set(0,-an,0);b.w.visible=far>.03;b.w.rotation.z=Math.sin(t*90+i)*.7})});
}

/* ---------- kapok pods and drifting floss ---------- */
function buildKapok(fluff,tD){
 const v='{float hg=max(0.,2.98-transformedP.y);transformedP.x+=sin(uT*.8+transformedP.x*2.)*.020*hg;transformedP.z+=cos(uT*.63+transformedP.x*3.)*.016*hg;}';
 mesh(geo('pods'),new T.MeshStandardMaterial({vertexColors:true,roughness:.75,side:T.DoubleSide}),{key:'pods',uniforms:tD,fpars:'uniform sampler2D tD;',v,color:'float pn=texture2D(tD,vOP.xy*2.7).b*.5+texture2D(tD,vOP.zy*2.7+.3).b*.5;diffuseColor.rgb*=mix(.55,1.3,smoothstep(.3,.7,pn));'});
 const fl=mesh(geo('floss'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.8,side:T.DoubleSide,sheen:1,sheenRoughness:.3,sheenColor:new T.Color(1,.96,.86)}),{key:'floss',v:v+'transformedP+=objectNormal*aX.x*.010*sin(uT*2.3+aX.y*30.);',emit:'totalEmissiveRadiance+=diffuseColor.rgb*.16*(1.-uDusk*.7);'});noReflect.push(fl);
 const n=coarse?46:70,P=[],src=M.pods.filter(p=>p[4]>.3);for(let i=0;i<n;i++)P.push({i,amb:i<9,r:Math.random(),q:Math.random(),a:Math.random()*6.28});
 const q=new T.PlaneGeometry(1,1),g=new T.InstancedBufferGeometry();g.index=q.index;g.setAttribute('position',q.attributes.position);g.setAttribute('uv',q.attributes.uv);const A=new Float32Array(n*4),B=new Float32Array(n*2),ia=new T.InstancedBufferAttribute(A,4).setUsage(T.DynamicDrawUsage),ib=new T.InstancedBufferAttribute(B,2).setUsage(T.DynamicDrawUsage);g.setAttribute('iA',ia);g.setAttribute('iB',ib);g.instanceCount=n;
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{tP:{value:fluff},uDusk:U.uDusk},vertexShader:'attribute vec4 iA;attribute vec2 iB;varying vec2 u;varying float a;void main(){u=uv;a=iB.y;float c=cos(iB.x),s=sin(iB.x);vec4 v=viewMatrix*vec4(iA.xyz,1.);v.xy+=mat2(c,s,-s,c)*position.xy*iA.w;gl_Position=projectionMatrix*v;}',fragmentShader:'uniform sampler2D tP;uniform float uDusk;varying vec2 u;varying float a;void main(){vec4 t=texture2D(tP,u);float d=t.a*a;if(d<.01)discard;gl_FragColor=vec4(mix(vec3(.10,.05,.03),vec3(1.05,1.0,.86),t.r)*(1.-.75*uDusk),d);}'});
 const me=new T.Mesh(g,m);me.frustumCulled=false;me.renderOrder=6;scene.add(me);noReflect.push(me);
 updaters.push(t=>{const c=clock.kapok;for(let i=0;i<n;i++){const p=P[i],s=src[i%src.length];let u,al;if(p.amb){u=(t*.035+p.r)%1;al=ss(0,.05,u)*(1-ss(.92,1,u))}else{u=(c-1.15-p.r*5.5)/(6.5+p.q*4);al=u>0&&u<1?ss(0,.03,u)*(1-ss(.9,1,u)):0}
   u=clamp(u,0,1);const T_=u*9,x=s[0]+.02+(p.q-.35)*1.9*u+.10*Math.sin(T_*1.1+p.a),y0=s[1]-.13*(1+p.q*.5),y=Math.max(.02+.004*Math.sin(t*2+i),y0+.32*u*(p.r-.2)*Math.sin(u*3.1)-u*u*(p.amb?2.4:2.0)*(.6+p.q)+.05*Math.sin(T_*1.7+p.a)*u),z=s[2]+.10+(p.r-.25)*1.1*u+.08*Math.cos(T_*.9+p.a);
   A[i*4]=x;A[i*4+1]=y;A[i*4+2]=z;A[i*4+3]=(.055+.045*p.q)*ss(0,.05,u+.02);B[i*2]=p.a+Math.sin(T_+p.a)*.8;B[i*2+1]=al*(y<.03?.75:1)}ia.needsUpdate=ib.needsUpdate=true});
}

/* ---------- water ---------- */
const RM=new T.PerspectiveCamera(),uRM={value:new T.Matrix4()},tR={value:null};let RT=null,waterTop;
function buildWater(det){
 const un={tD:{value:det},tR,uRM,uT:U.uT,uDusk:U.uDusk,uKey:U.uKey,uCam:{value:cam.position}};
 const RIP='vec2 rip(vec2 p){vec2 n=(texture2D(tD,p*.22+vec2(uT*.006,uT*.004)).rg-.5)*.9+(texture2D(tD,p*.57-vec2(uT*.009,-uT*.005)).rg-.5)*.6;for(int i=0;i<4;i++){float f=float(i),pd=5.5+f*1.7,tt=mod(uT+f*2.3,pd),k=floor((uT+f*2.3)/pd);vec2 c=vec2(fract(sin(k*12.9+f*4.1)*437.5)-.5,fract(sin(k*7.3+f*9.7)*919.1)-.5)*2.9;float d=length(p-c),e=exp(-pow((d-tt*.20)/.045,2.))*exp(-tt*1.0)*step(.05,tt);n+=normalize(p-c+1e-4)*e*sin((d-tt*.20)*95.)*1.3;}return n;}';
 const mt=new T.ShaderMaterial({transparent:true,uniforms:un,vertexShader:'uniform mat4 uRM;varying vec3 w;varying vec4 r;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;r=uRM*p;gl_Position=projectionMatrix*viewMatrix*p;}',
  fragmentShader:`uniform sampler2D tD,tR;uniform float uT,uDusk;uniform vec3 uKey,uCam;varying vec3 w;varying vec4 r;${RIP}
  void main(){vec2 n2=rip(w.xz);vec3 n=normalize(vec3(n2.x*.16,1.,n2.y*.16)),v=normalize(uCam-w);float F=.035+.965*pow(1.-max(0.,dot(n,v)),4.2);F=clamp(F*1.25+.05,0.,1.);vec2 q=r.xy/r.w*.5+.5+n2*vec2(.030,.055);vec3 R=texture2D(tR,clamp(q,.002,.998)).rgb;vec3 h=normalize(v+uKey);float sp=pow(max(0.,dot(n,h)),420.)*5.*(1.-uDusk);
   float a=.74;vec3 tint=mix(vec3(.040,.034,.010),vec3(.006,.009,.014),uDusk);vec3 o=R*F+tint*(1.-F)*a+vec3(1.,.92,.7)*sp;gl_FragColor=vec4(o,1.);float al=F+(1.-F)*a;gl_FragColor=vec4(o,al);}`,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,depthWrite:true});
 waterTop=new T.Mesh(new T.CircleGeometry(1.932,96),mt);waterTop.rotation.x=-Math.PI/2;waterTop.renderOrder=4;scene.add(waterTop);noReflect.push(waterTop);
 const ms=new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:un,vertexShader:'varying vec3 w,n;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;n=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*p;}',
  fragmentShader:`uniform sampler2D tD;uniform float uT,uDusk;uniform vec3 uKey,uCam;varying vec3 w,n;void main(){vec3 v=normalize(uCam-w);float F=pow(1.-max(0.,dot(normalize(n),v)),3.);float dp=clamp(-w.y/.45,0.,1.);float an=atan(w.z,w.x);float ca=texture2D(tD,vec2(an*.5+uT*.006,w.y*.6-uT*.004)).b;vec3 c=mix(vec3(.150,.120,.034),vec3(.040,.028,.008),dp)*(.75+.7*ca*(1.-dp));c+=vec3(.9,.85,.55)*exp(-pow((w.y+.004)/.006,2.))*.35;c+=vec3(.55,.62,.45)*F*.22+vec3(1.,.95,.8)*pow(max(0.,dot(normalize(n),normalize(v+uKey))),60.)*.35;c*=1.-uDusk*.78;float a=mix(.66,.86,dp);gl_FragColor=vec4(c,a);}`});
 const s=new T.Mesh(new T.CylinderGeometry(1.94,1.94,.62,128,1,true),ms);s.position.y=-.31;s.renderOrder=3;scene.add(s);noReflect.push(s)}
/* the scene seen from below the surface, for the reflection */
const cpl=new T.Plane(),c4=new T.Vector4(),q4=new T.Vector4();
function reflect(){if(!RT)return;RM.copy(cam,false);RM.up.set(0,-1,0);RM.position.set(cam.position.x,-cam.position.y,cam.position.z);RM.lookAt(view.target.x,-view.target.y,view.target.z);RM.updateMatrixWorld();RM.projectionMatrix.copy(cam.projectionMatrix);RM.projectionMatrix.elements[8]*=-1;/* this camera is upside down, so an off-center view flips sideways */uRM.value.multiplyMatrices(RM.projectionMatrix,RM.matrixWorldInverse);
 cpl.set(V3(0,1,0),.012).applyMatrix4(RM.matrixWorldInverse);c4.set(cpl.normal.x,cpl.normal.y,cpl.normal.z,cpl.constant);const e=RM.projectionMatrix.elements;q4.set((Math.sign(c4.x)+e[8])/e[0],(Math.sign(c4.y)+e[9])/e[5],-1,(1+e[10])/e[14]);c4.multiplyScalar(2/c4.dot(q4));e[2]=c4.x;e[6]=c4.y;e[10]=c4.z+1;e[14]=c4.w;RM.projectionMatrixInverse.copy(RM.projectionMatrix).invert();
 for(const o of noReflect){o.userData.v=o.visible;o.visible=false}renderer.setRenderTarget(RT);renderer.clear();renderer.render(scene,RM);for(const o of noReflect)o.visible=o.userData.v;tR.value=RT.texture}

/* ---------- small life ---------- */
function buildFish(){const n=coarse?12:18,g=geo('fish'),im=new T.InstancedMesh(g,patch(new T.MeshStandardMaterial({vertexColors:true,roughness:.35,metalness:.25,side:T.DoubleSide}),{key:'fish',uniforms:{},v:'transformedP.z+=sin(transformedP.x*5.-uT*7.)*.05*smoothstep(.3,-.6,transformedP.x);'}),n),m=new T.Matrix4(),q=new T.Quaternion();im.frustumCulled=false;scene.add(im);noReflect.push(im);
 const F=[...Array(n)].map((_,i)=>({r:1.25+.5*((i*37)%10)/10,s:(i%3?1:-1)*(.05+.03*((i*13)%7)/7),a:i*2.4,y:-.13-.19*((i*29)%10)/10,k:.085+.05*((i*17)%9)/9}));updaters.push(t=>{F.forEach((f,i)=>{const a=f.a+t*f.s+.2*Math.sin(t*.3+i),r=f.r+.08*Math.sin(t*.4+i*2);q.setFromAxisAngle(V3(0,1,0),-a+(f.s>0?-Math.PI/2:Math.PI/2));m.compose(V3(Math.cos(a)*r,f.y+.015*Math.sin(t*.7+i),Math.sin(a)*r),q,V3(f.k,f.k,f.k));im.setMatrixAt(i,m)});im.instanceMatrix.needsUpdate=true})}
function buildButterflies(){const sh=new T.Shape();sh.moveTo(0,0);sh.bezierCurveTo(.3,.55,.95,1.0,1.25,.85);sh.bezierCurveTo(1.35,.55,1.0,.2,.80,.02);sh.bezierCurveTo(1.05,-.25,.95,-.75,.60,-.80);sh.bezierCurveTo(.30,-.80,.08,-.4,0,0);const g=new T.ShapeGeometry(sh,10);
 const mt=new T.MeshPhysicalMaterial({color:0x1460e0,roughness:.28,metalness:.45,side:T.DoubleSide,iridescence:.8,emissive:0x04245c});mt.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vS;').replace('#include <begin_vertex>','#include <begin_vertex>\nvS=position.xy;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vS;').replace('#include <color_fragment>','float e=smoothstep(.78,1.02,length(vS*vec2(.86,1.05)));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.006,.005,.008),e);').replace('#include <emissivemap_fragment>','totalEmissiveRadiance*=1.-e;')};
 const L=[0,1,2].map(i=>{const G=new T.Group(),a=new T.Mesh(g,mt),b=new T.Mesh(g,mt),pa=new T.Group(),pb=new T.Group();a.rotation.x=-Math.PI/2;b.rotation.x=-Math.PI/2;b.scale.x=-1;pa.add(a);pb.add(b);G.add(pa,pb);const bd=new T.Mesh(new T.CapsuleGeometry(.05,.6,3,8),new T.MeshStandardMaterial({color:0x120d0a}));bd.rotation.x=Math.PI/2;G.add(bd);G.scale.setScalar(.062);a.castShadow=b.castShadow=true;scene.add(G);return{G,pa,pb,i}});
 updaters.push(t=>{for(const l of L){const o=l.i*2.1,a=t*.21+o,p=s=>V3(1.15*Math.sin(s*1.0+o)+.35*Math.sin(s*2.3),.85+l.i*.42+.28*Math.sin(s*1.7+o),1.0+.55*Math.cos(s*1.3+o));const c=p(a),n=p(a+.02);l.G.position.copy(c);l.G.lookAt(n);const f=.25+1.0*Math.abs(Math.sin(t*5.2+l.i*2))*(.5+.5*Math.sin(t*.9+l.i)**2);l.pa.rotation.z=f;l.pb.rotation.z=-f;l.G.position.y+=.03*Math.sin(t*10.4+l.i*4)}})}
function buildMotes(){const n=coarse?160:260,P=new Float32Array(n*3),R=new Float32Array(n*2);for(let i=0;i<n;i++){const a=Math.random()*6.283,r=2.1*Math.sqrt(Math.random());P.set([Math.cos(a)*r,Math.random()*3.6,Math.sin(a)*r],i*3);R.set([Math.random(),Math.random()],i*2)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('r',new T.BufferAttribute(R,2));
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{uT:U.uT,uH:res,uDusk:U.uDusk},vertexShader:'attribute vec2 r;uniform float uT,uH;varying float a;void main(){vec3 p=position;p.y=mod(p.y+uT*(.006+.02*(r.x-.4)),3.6)+.05;p.x+=.16*sin(uT*.17+r.y*40.);p.z+=.14*cos(uT*.13+r.x*40.);vec4 v=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;float s=(.006+.009*r.y*r.y)*uH*2./-v.z;a=(.08+.30*r.x*r.x)*smoothstep(.35,1.2,-v.z)*min(1.,s*.6)*(.6+.4*sin(uT*(.6+r.x)+r.y*50.));gl_PointSize=clamp(s,1.2,20.);}',
  fragmentShader:'uniform float uDusk;varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(1.,.88,.55)*a*pow(max(0.,1.-d),1.6)*(1.-uDusk*.8),1.);}'});const p=new T.Points(g,m);p.frustumCulled=false;p.renderOrder=6;scene.add(p);noReflect.push(p);
 /* low mist over the water */
 const k=9,mg=new T.InstancedBufferGeometry(),q=new T.PlaneGeometry(1,1);mg.index=q.index;mg.setAttribute('position',q.attributes.position);mg.setAttribute('uv',q.attributes.uv);const I=new Float32Array(k*4);for(let i=0;i<k;i++){const a=i*2.4,r=.5+1.1*((i*31)%10)/10;I.set([Math.cos(a)*r,.16+.10*((i*7)%5)/5,Math.sin(a)*r-.35,1.1+.6*((i*13)%7)/7],i*4)}mg.setAttribute('iA',new T.InstancedBufferAttribute(I,4));mg.instanceCount=k;
 const mm=new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{uT:U.uT,uDusk:U.uDusk},vertexShader:'attribute vec4 iA;uniform float uT;varying vec2 u;varying float f;void main(){u=uv*2.-1.;vec3 c=iA.xyz;c.x+=.18*sin(uT*.07+iA.z*3.);vec4 v=viewMatrix*vec4(c,1.);f=smoothstep(1.4,3.4,-v.z);v.xy+=position.xy*vec2(iA.w*1.5,iA.w*.42);gl_Position=projectionMatrix*v;}',fragmentShader:'uniform float uDusk;varying vec2 u;varying float f;void main(){float a=exp(-dot(u,u)*3.2)*.10*f;gl_FragColor=vec4(mix(vec3(.72,.76,.58),vec3(.14,.20,.30),uDusk),a);}'});const me=new T.Mesh(mg,mm);me.frustumCulled=false;me.renderOrder=5;scene.add(me);noReflect.push(me)}

/* ---------- light ---------- */
let lamp;const res={value:900};
function buildLights(){
 const key=new T.SpotLight(0xffe9c4,470,0,.34,.65,2);key.position.copy(KEY);key.target.position.set(0,1.35,0);key.castShadow=true;key.shadow.mapSize.setScalar(coarse?1536:2560);key.shadow.camera.near=4;key.shadow.camera.far=16;key.shadow.bias=-.0005;key.shadow.normalBias=.010;key.shadow.radius=3.5;scene.add(key,key.target);
 const rim=new T.DirectionalLight(0xd9efc0,1.9);rim.position.set(3.4,3.6,-4.4);scene.add(rim);const rim2=new T.DirectionalLight(0x9fc4b0,.8);rim2.position.set(-4,1.6,-2.5);scene.add(rim2);const hemi=new T.HemisphereLight(0xdfe9c4,0x2e2a12,.55);scene.add(hemi);
 lamp=new T.PointLight(0xfff0dc,0,6,2);scene.add(lamp);const moon=new T.DirectionalLight(0x8fb4ff,0);moon.position.set(-1.5,4,3.5);scene.add(moon);const kc=new T.Color(0xffe9c4),dc=new T.Color(0xff9a5a);
 updaters.push(()=>{const d=U.uDusk.value;key.intensity=470*(1-.80*d);key.color.copy(kc).lerp(dc,d*.8);rim.intensity=1.9*(1-.8*d);rim2.intensity=.8*(1-.6*d);hemi.intensity=.55*(1-.75*d);moon.intensity=2.6*d;scene.environmentIntensity=.60*(1-.72*d);scene.fog.color.setRGB(mix(.115,.012,d),mix(.158,.020,d),mix(.068,.040,d))});
 /* sun shafts through the crown */
 for(const[x,z,r,k]of[[-.95,.55,.30,.055],[.15,.2,.22,.045],[.95,.5,.26,.05]]){const L=5.2,g=new T.CylinderGeometry(r*.45,r,L,32,1,true);g.translate(0,-L/2,0);const sh=new T.Mesh(g,new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,uniforms:{uT:U.uT,uDusk:U.uDusk},vertexShader:'varying vec3 n,v;varying vec2 u;void main(){u=uv;vec4 m=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;v=-m.xyz;gl_Position=projectionMatrix*m;}',fragmentShader:`varying vec3 n,v;varying vec2 u;uniform float uT,uDusk;void main(){float f=pow(abs(dot(normalize(n),normalize(v))),2.4);float s=.7+.3*sin(u.x*31.+uT*.15)*sin(u.x*13.-uT*.1);gl_FragColor=vec4(vec3(1.,.86,.52)*f*s*smoothstep(.0,.55,u.y)*smoothstep(1.,.72,u.y)*${k}*(1.-uDusk)*smoothstep(2.,5.,length(v)),1.);}`}));
  const top=V3(x,.3,z).addScaledVector(KEY.clone().normalize(),4.1);sh.position.copy(top);sh.quaternion.setFromUnitVectors(V3(0,-1,0),KEY.clone().normalize().negate());sh.renderOrder=7;sh.frustumCulled=false;scene.add(sh);noReflect.push(sh)}}
const uAs={value:.8},uTh={value:0},uNr={value:0};
function buildBackdrop(){const m=new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{uTh,uDusk:U.uDusk,uNr,uAs},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy*2.,.9999,1.);}',
 fragmentShader:`uniform float uTh,uDusk,uNr,uAs;float wr(float x){return mod(x+.07,1.1)-.07;}varying vec2 u;float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}
 float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
 float fb(vec2 p){return vn(p)*.5+vn(p*2.1+3.)*.28+vn(p*4.3+7.)*.15+vn(p*8.7)*.07;}
 float tk(vec2 p,float x0,float w,float lean,float sf){float yy=p.y;float c=x0+lean*(yy-.4)+.012*sin(yy*7.+x0*30.);w*=1.+.9*exp(-max(0.,yy-.22)*7.)-.25*yy;return smoothstep(w+sf,w-sf*.5,abs(p.x-c));}
 void main(){vec2 p=(u-vec2(.47,.58))*vec2(.90,1.);float d=length(p);vec3 hz=mix(vec3(.62,.62,.34),vec3(.075,.105,.040),smoothstep(0.,.72,d));vec3 c=hz;float sx=(u.x-.5)*uAs/.8+.5,x=sx+sin(uTh)*.10;vec2 q=vec2(wr(x),u.y);float sf=mix(.010,.05,uNr),st=mix(1.,.45,uNr);
  float f1=fb(vec2(x*5.+2.,u.y*6.)),f2=fb(vec2(x*9.+8.,u.y*11.+3.));
  c=mix(c,hz*.78,smoothstep(.42,.70,f1+.35*abs(u.x-.5)+.25*max(0.,u.y-.6))*.7*st);
  float t1=max(max(tk(q,.12,.012,.03,sf),tk(q,.71,.010,-.04,sf)),max(tk(q,.39,.008,.05,sf),tk(q,.93,.014,-.02,sf)));c=mix(c,hz*.66,t1*.75*st);
  vec2 q2=vec2(wr(sx+sin(uTh)*.17),u.y);float t2=max(max(tk(q2,.04,.024,.05,sf*1.5),tk(q2,.86,.020,-.06,sf*1.5)),tk(q2,.60,.011,.03,sf*1.5));c=mix(c,hz*.42,t2*.7*st);
  float und=smoothstep(.40,.22,u.y+.16*(f2-.5)+.10*(f1-.5));c=mix(c,hz*.34+vec3(.004,.008,.002),und*.85);float top=smoothstep(.80,1.02,u.y+.26*(f2-.5)+.18*abs(u.x-.5));c=mix(c,hz*.32,top*.75);c=mix(c,vec3(.018,.020,.010),smoothstep(.24,.02,u.y)*.85);
  vec3 n=mix(vec3(.105,.120,.200),vec3(.010,.016,.034),smoothstep(0.,.75,d))+vec3(.20,.065,.045)*exp(-pow((u.y-.42)/.13,2.))*.6;float lm=dot(c,vec3(.3,.6,.1))/max(.001,dot(hz,vec3(.3,.6,.1)));c=mix(c,n*lm,uDusk);gl_FragColor=vec4(c,1.);}`});const q=new T.Mesh(new T.PlaneGeometry(1,1),m);q.frustumCulled=false;q.renderOrder=-10;scene.add(q);updaters.push(()=>{uTh.value=view.sph.theta;uNr.value=clamp((8-view.sph.radius)/5,0,1)})}
/* ---------- display base ---------- */
function buildPlinth(){
 const prof=[[0,-.62],[2.06,-.62],[2.10,-.635],[2.115,-.665],[2.115,-.985],[2.13,-1.0],[2.13,-1.035],[2.11,-1.05],[0,-1.05]].reverse().map(p=>new T.Vector2(...p));
 const wood=new T.MeshPhysicalMaterial({color:0x8a5230,roughness:.45,clearcoat:.5,clearcoatRoughness:.3});
 wood.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>','#include <begin_vertex>\nvW=position;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vW;float h1(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+1.),f.x),f.y);}')
  .replace('#include <color_fragment>','#include <color_fragment>\nfloat an=atan(vW.z,vW.x)*2.1;float g=n2(vec2(an*1.5,vW.y*26.+n2(vec2(an*2.,vW.y*4.))*7.))*.6+n2(vec2(an*9.,vW.y*130.))*.4;diffuseColor.rgb*=mix(.55,1.9,g);')};
 const m=new T.Mesh(new T.LatheGeometry(prof,128),wood);m.receiveShadow=true;m.castShadow=true;scene.add(m);
 const brass=new T.MeshStandardMaterial({color:0xd09a4c,metalness:.75,roughness:.42});const r=new T.Mesh(new T.TorusGeometry(2.03,.022,12,160),brass);r.rotation.x=Math.PI/2;r.position.y=-.618;scene.add(r);
 const c=document.createElement('canvas');c.width=1024;c.height=176;const x=c.getContext('2d');const gr=x.createLinearGradient(0,0,1024,176);gr.addColorStop(0,'#a8854c');gr.addColorStop(.5,'#d3b377');gr.addColorStop(1,'#9c7a43');x.fillStyle=gr;x.fillRect(0,0,1024,176);for(let i=0;i<900;i++){x.fillStyle=`rgba(${Math.random()<.5?'255,240,200':'60,40,10'},.05)`;x.fillRect(Math.random()*1024,Math.random()*176,60+Math.random()*200,1)}
 x.strokeStyle='#4a3515';x.lineWidth=3;x.strokeRect(14,14,996,148);x.fillStyle='#2f210c';x.textAlign='center';x.font='500 62px Newsreader, Georgia, serif';x.fillText('Amazon flooded forest',512,86);x.font='italic 400 36px Newsreader, Georgia, serif';x.fillText('Mamirauá, Brazil. Not to scale.',512,134);
 const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4;const w=.50,pl=new T.Mesh(new T.CylinderGeometry(2.121,2.121,.175,40,1,true,-w/2,w),new T.MeshStandardMaterial({map:tx,metalness:.55,roughness:.4}));pl.position.y=-.825;scene.add(pl)}

/* ---------- post: bloom, depth of field, film response ---------- */
const fsCam=new T.OrthographicCamera(-1,1,1,-1,0,1),fsq=new T.Mesh(new T.PlaneGeometry(2,2)),fsS=new T.Scene();fsq.frustumCulled=false;fsS.add(fsq);
const VS='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
const mkp=(u,f,d)=>new T.ShaderMaterial({uniforms:u,vertexShader:VS,fragmentShader:'varying vec2 u;\n'+f,depthTest:false,depthWrite:false,defines:d||{}});
const HF={type:T.HalfFloatType,depthBuffer:false};let R0,RA,RB,RC,RD;
const pBright=mkp({t:{value:null},px:{value:new T.Vector2()}},'uniform sampler2D t;uniform vec2 px;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(float(i%2)*2.-1.,float(i/2)*2.-1.);c+=min(texture2D(t,u+o*px).rgb,vec3(8.));}c*=.25;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.55,1.6,l),1.);}');
const pBlur=mkp({t:{value:null},d:{value:new T.Vector2()}},'uniform sampler2D t;uniform vec2 d;void main(){vec3 c=texture2D(t,u).rgb*.196;c+=(texture2D(t,u+d*1.41).rgb+texture2D(t,u-d*1.41).rgb)*.297;c+=(texture2D(t,u+d*3.29).rgb+texture2D(t,u-d*3.29).rgb)*.094;c+=(texture2D(t,u+d*5.2).rgb+texture2D(t,u-d*5.2).rgb)*.012;gl_FragColor=vec4(c,1.);}');
const pOut=mkp({t:{value:null},z:{value:null},b1:{value:null},b2:{value:null},px:{value:new T.Vector2()},nf:{value:new T.Vector2(.08,60)},foc:{value:10},ap:{value:0},uT:U.uT,asp:{value:.8},mx:{value:.016},fade:{value:0}},`uniform sampler2D t,z,b1,b2;uniform vec2 px,nf;uniform float foc,ap,uT,asp,mx,fade;
 float ld(vec2 q){float d=texture2D(z,q).r;return nf.x*nf.y/(nf.y-d*(nf.y-nf.x));}
 float coc(float d){return clamp((d-foc)/d*ap,-1.,1.);}
 vec3 aces(vec3 x){x*=.92;const mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);x=a*x;x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081);return clamp(b*x,0.,1.);}
 float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
 void main(){float d0=ld(u),c0=abs(coc(d0));vec3 c=texture2D(t,u).rgb;float w=1.;float j=h(gl_FragCoord.xy)*6.283;
  if(ap>.01){for(int i=0;i<TAPS;i++){float f=(float(i)+.5)/float(TAPS),r=sqrt(f),a=float(i)*2.39996+j;vec2 o=vec2(cos(a),sin(a)*asp)*r*mx;float d=ld(u+o),k=abs(coc(d));if(d>d0)k=min(k,c0*1.5);float q=smoothstep(r-.18,r+.18,k)*step(.02,k);c+=min(texture2D(t,u+o).rgb,vec3(6.))*q;w+=q;}c/=w;}
  c+=texture2D(b1,u).rgb*.16+texture2D(b2,u).rgb*.22;vec2 v=(u-.5)*vec2(.92,1.);c*=1.-smoothstep(.32,.86,length(v))*.62;c=aces(c*1.18);c=mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c));c+=(h(gl_FragCoord.xy+fract(uT)*91.)-.5)*.018;gl_FragColor=vec4(c*fade,1.);}`,{TAPS:coarse?14:26});
const pass=(m,rt)=>{fsq.material=m;renderer.setRenderTarget(rt);renderer.render(fsS,fsCam)};
let dpr=Math.min(devicePixelRatio||1,coarse?1.75:2),fw=0,fh=0;
/* The scene fills the screen. Every view was composed in a 4:5 box, so a 4:5 box is placed where the title, menu and
   caption leave room, and the camera shows that view inside it plus whatever lies around it, out to the screen edges.
   COMP is the part of the box that the case takes up in the opening view: left, top, right, bottom. */
const COMP=[.09,.055,.92,.955];let SW=0,SH=0,openBox=[0,0,8,10],closeBox=[0,0,8,10],box=[0,0,8,10];const aim=()=>focus<0?openBox:closeBox;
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
 const z=new T.DepthTexture(w,h,T.UnsignedIntType);R0=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,samples:4,depthTexture:z});const q=Math.ceil(w/4),e=Math.ceil(h/4),q2=Math.ceil(w/12),e2=Math.ceil(h/12);RA=new T.WebGLRenderTarget(q,e,HF);RB=new T.WebGLRenderTarget(q,e,HF);RC=new T.WebGLRenderTarget(q2,e2,HF);RD=new T.WebGLRenderTarget(q2,e2,HF);RT&&RT.dispose();RT=new T.WebGLRenderTarget(Math.ceil(w*(coarse?.42:.6)),Math.ceil(h*(coarse?.42:.6)),{type:T.HalfFloatType,samples:coarse?0:2});pOut.uniforms.asp.value=uAs.value=w/h;project()}
let fr=0;function draw(){fr++;renderer.shadowMap.needsUpdate=!coarse||fr%2===1;if(!coarse||fr%2===0||fr<3){reflect();renderer.shadowMap.needsUpdate=false}renderer.setRenderTarget(R0);renderer.render(scene,cam);const u=pOut.uniforms;pBright.uniforms.t.value=R0.texture;pBright.uniforms.px.value.set(1/fw,1/fh);pass(pBright,RA);
 const bl=(a,b,n)=>{for(let i=0;i<n;i++){pBlur.uniforms.t.value=a.texture;pBlur.uniforms.d.value.set((1+i)/a.width,0);pass(pBlur,b);pBlur.uniforms.t.value=b.texture;pBlur.uniforms.d.value.set(0,(1+i)/a.height);pass(pBlur,a)}};bl(RA,RB,2);pBlur.uniforms.t.value=RA.texture;pBlur.uniforms.d.value.set(1/RA.width,0);pass(pBlur,RC);bl(RC,RD,3);
 u.t.value=R0.texture;u.z.value=R0.depthTexture;u.b1.value=RA.texture;u.b2.value=RC.texture;pass(pOut,null)}

/* ---------- camera ---------- */
const view={target:HOME.target.clone(),sph:new T.Spherical().setFromVector3(HOME.pos.clone().sub(HOME.target)),vt:0,vp:0,min:4,max:15,move:null,idle:0};
const goSph=(o,d)=>new T.Spherical().setFromVector3(o.clone().normalize().multiplyScalar(d));
let focus=-1;const clock={jaguar:1e3,toucan:1e3,macaw:1e3,lily:1e3,kapok:1e3};
function fly(target,sph,sec,min,max){const s=view.sph;let dth=sph.theta-s.theta;dth=((dth+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;view.move={b0:box.slice(),t:0,sec:calm?.6:sec,t0:view.target.clone(),t1:target.clone(),r0:s.radius,r1:sph.radius,p0:s.phi,p1:sph.phi,h0:s.theta,h1:s.theta+dth};view.min=min;view.max=max;view.vt=view.vp=0}
function camStep(dt){const v=view,s=v.sph;if(v.move){const m=v.move;m.t+=dt;const k=clamp(m.t/m.sec,0,1),e=k*k*k*(k*(k*6-15)+10);v.target.lerpVectors(m.t0,m.t1,e);for(let i=0;i<4;i++)box[i]=mix(m.b0[i],aim()[i],e);s.radius=Math.exp(mix(Math.log(m.r0),Math.log(m.r1),e));s.phi=mix(m.p0,m.p1,e);s.theta=mix(m.h0,m.h1,e);if(k>=1)v.move=null}
 else{settle(dt);s.theta+=v.vt*dt;s.phi+=v.vp*dt;const f=Math.exp(-dt*5);v.vt*=f;v.vp*=f;v.idle+=dt;if(!calm&&!ptrs.size){if(focus<0&&v.idle>2.5)s.theta+=dt*.035*ss(2.5,5,v.idle);else if(focus>=0)s.theta+=dt*.016*Math.sin(U.uT.value*.35)}}
 s.phi=clamp(s.phi,.28,focus<0?1.56:1.70);s.radius=clamp(s.radius,v.move?.5:v.min,v.move?20:v.max);cam.position.setFromSpherical(s).add(v.target);if(cam.position.y<.10)cam.position.y=.10;cam.lookAt(v.target);project();
 const near=clamp((9-s.radius)/6,0,1);pOut.uniforms.foc.value=s.radius;pOut.uniforms.ap.value+=((focus<0?mix(.7,1.1,near):[1.15,1.25,1.25,1.2,1.35][focus])-pOut.uniforms.ap.value)*Math.min(1,dt*2.5);if(lamp){lamp.position.copy(cam.position).lerp(v.target,.25).add(V3(.25,.35,0));lamp.intensity=near*(.62-.35*U.uDusk.value)*s.radius*s.radius*.55}}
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
const hit=[];{const add=(i,g,x,y,z)=>{const m=new T.Mesh(g);m.position.set(x,y,z);m.updateMatrixWorld();m.userData.i=i;hit.push(m)};add(0,new T.SphereGeometry(.36,16,12),.12,1.42,.63);add(0,new T.SphereGeometry(.34,16,12),.62,1.28,.33);add(1,new T.SphereGeometry(.30,16,12),-1.06,2.08,.14);add(2,new T.SphereGeometry(.30,16,12),.74,2.42,.19);add(2,new T.CapsuleGeometry(.14,.4,4,12),.62,1.95,.08);add(3,new T.SphereGeometry(.24,16,12),-.24,.12,1.02);add(3,new T.CylinderGeometry(.44,.44,.12,24),-.82,.04,.90);add(3,new T.CylinderGeometry(.35,.35,.12,24),-.02,.04,1.40);add(3,new T.CylinderGeometry(.35,.35,.12,24),.8,.04,1.27);add(4,new T.SphereGeometry(.36,16,12),-.32,2.56,.48);add(4,new T.CylinderGeometry(.24,.4,1.9,12),-.54,.95,-.72)}
const ray=new T.Raycaster();function pick(e){const r=canvas.getBoundingClientRect();ray.setFromCamera(new T.Vector2((e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2),cam);const h=ray.intersectObjects(hit)[0];return h?h.object.userData.i:-1}
let hv=-1;function hover(e){if(e.pointerType!=='mouse')return;const i=pick(e);if(i!==hv){hv=i;canvas.style.cursor=i>=0?'pointer':'grab';navB.forEach((b,k)=>b.classList.toggle('hov',k===i))}}

/* ---------- audio ---------- */
const audio={ctx:null,on:true,buf:{},cur:null,
 init(){if(this.ctx)return;const C=window.AudioContext||window.webkitAudioContext;if(!C)return;try{navigator.audioSession&&(navigator.audioSession.type='playback')}catch{}const c=this.ctx=new C();this.master=c.createGain();this.master.gain.value=this.on?1:0;this.master.connect(c.destination);this.bed=c.createGain();this.bed.gain.value=0;this.bed.connect(this.master);
  const dec=k=>new Promise((r,j)=>c.decodeAudioData(b64(D.audio[k]).buffer,r,j));this.ready=Promise.all(Object.keys(D.audio).map(async k=>{this.buf[k]=await dec(k)})).then(()=>{const s=c.createBufferSource();s.buffer=this.buf.amb;s.loop=true;s.loopStart=.3;s.loopEnd=16.3;s.connect(this.bed);s.start(0,.3);this.bed.gain.linearRampToValueAtTime(.55,c.currentTime+3)}).catch(e=>console.warn('audio',e))},
 unlock(){this.init();if(this.ctx&&this.ctx.state!=='running')this.ctx.resume().catch(()=>{})},
 stop(f=.35){const x=this.cur;this.cur=null;if(!x)return;const t=this.ctx.currentTime;x.g.gain.cancelScheduledValues(t);x.g.gain.setValueAtTime(x.g.gain.value,t);x.g.gain.linearRampToValueAtTime(0,t+f);x.s.stop(t+f+.05)},
 async play(id,since){this.unlock();if(!this.ctx)return;this.stop();const token=this.tok=Symbol();await this.ready;if(this.tok!==token||!this.buf[id])return;const s=this.ctx.createBufferSource(),g=this.ctx.createGain();s.buffer=this.buf[id];s.connect(g);g.connect(this.master);const off=clamp(clock[id],0,s.buffer.duration-.1);s.start(0,off);this.cur={s,g,id,at:this.ctx.currentTime-off}},
 mute(b){this.on=!b;if(this.ctx)this.master.gain.setTargetAtTime(b?0:1,this.ctx.currentTime,.05)}};

/* ---------- interface ---------- */
const nav=$('#nav'),marks=$('#marks'),cap=$('#cap'),row=document.createElement('div');row.className='row';row.style.setProperty('--n',SUBJECTS.length);nav.append(row);const navB=SUBJECTS.map((s,i)=>{const b=document.createElement('button');b.type='button';b.textContent=s.name;b.setAttribute('aria-pressed','false');b.onclick=()=>select(i);row.append(b);
 const m=document.createElement('button');m.type='button';m.className='mark';m.tabIndex=-1;m.setAttribute('aria-hidden','true');m.onclick=()=>select(i);marks.append(m);s.el=m;return b});
function select(i){const s=SUBJECTS[i];audio.unlock();focus=i;for(const k in clock)clock[k]=1e3;clock[s.id]=0;fly(s.target,goSph(s.dir,s.dist),2.6,s.dist*.45,s.dist*2.1);audio.play(s.id);
 navB.forEach((b,k)=>b.setAttribute('aria-pressed',k===i));app.classList.add('focus');cap.classList.remove('show');cap.querySelector('h2').textContent=s.name;cap.querySelector('i').textContent=s.latin;cap.querySelector('p').textContent=s.text;cap.style.setProperty('--len',D.dur[s.id]+'s');void cap.offsetWidth;cap.classList.add('show');layout()}
function reset(){focus=-1;audio.tok=null;audio.ctx&&audio.stop(.6);for(const k in clock)if(clock[k]<900)clock[k]=Math.max(clock[k],60);fly(HOME.target,new T.Spherical().setFromVector3(HOME.pos.clone().sub(HOME.target)),2.2,4,15);navB.forEach(b=>b.setAttribute('aria-pressed','false'));app.classList.remove('focus');cap.classList.remove('show')}
$('#reset').onclick=reset;const bA=$('#audio');bA.onclick=()=>{audio.unlock();audio.mute(audio.on);bA.setAttribute('aria-pressed',!audio.on);bA.setAttribute('aria-label',audio.on?'Turn sound off':'Turn sound on')};
const bF=$('#full'),fsEl=()=>document.fullscreenElement||document.webkitFullscreenElement;bF.hidden=!(document.fullscreenEnabled||document.webkitFullscreenEnabled)/* iPhones have no full screen for pages */;
bF.onclick=()=>{const de=document.documentElement,p=fsEl()?(document.exitFullscreen||document.webkitExitFullscreen).call(document):(de.requestFullscreen||de.webkitRequestFullscreen).call(de);p&&p.catch&&p.catch(()=>{})};
for(const n of['fullscreenchange','webkitfullscreenchange'])document.addEventListener(n,()=>{const b=!!fsEl();document.body.classList.toggle('immersive',b);bF.setAttribute('aria-pressed',b);bF.setAttribute('aria-label',b?'Leave full screen':'Full screen')});
addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey)return;if(e.key>='1'&&e.key<='5')select(+e.key-1);else if(e.key==='0'||e.key==='Escape')reset();else if(e.key==='m')bA.click();else if(e.key==='f')bF.click();else if(e.key.startsWith('Arrow')){e.preventDefault();view.idle=0;const k=e.key;if(k==='ArrowLeft')view.vt-=.9;if(k==='ArrowRight')view.vt+=.9;if(k==='ArrowUp')view.vp-=.6;if(k==='ArrowDown')view.vp+=.6}else if(e.key==='+'||e.key==='=')zoom(.88);else if(e.key==='-')zoom(1.14)});
document.addEventListener('visibilitychange',()=>{if(audio.ctx)document.hidden?audio.ctx.suspend():audio.ctx.resume()});

/* ---------- loop ---------- */
function step(dt){U.uT.value+=dt;const sm=(k,v,r)=>{act[k]+=(v-act[k])*(1-Math.exp(-dt*r))};
 for(const k in clock)clock[k]+=dt;const w=(c,a,b,e,f)=>ss(a,b,c)*(1-ss(e,f,c));sm('jaguar',w(clock.jaguar,.6,1.8,11.5,14.5),5);sm('toucan',w(clock.toucan,.3,.9,11.5,13),7);sm('macaw',w(clock.macaw,.3,.9,11.5,13.5),7);sm('lily',w(clock.lily,.1,1.6,13.2,16.5),5);sm('kapok',w(clock.kapok,.5,1.5,10,13),5);
 for(const f of updaters)f(U.uT.value,dt);camStep(dt);const f=pOut.uniforms.fade;f.value=Math.min(1,f.value+dt/1.1);
 if(clock[SUBJECTS[focus]?.id]>D.dur[SUBJECTS[focus]?.id]+3.5)cap.classList.add('rest');else cap.classList.remove('rest');
 const r=stage.clientWidth,h=stage.clientHeight,v=V3(0,0,0);for(const s of SUBJECTS){v.copy(s.mark).project(cam);const vis=cam.position.clone().sub(view.target).normalize().dot(V3(s.mark.x,0,s.mark.z+.5).normalize())>-.1;s.el.style.transform=`translate(${(v.x*.5+.5)*r}px,${(.5-v.y*.5)*h}px)`;s.el.classList.toggle('off',focus>=0||!vis)}}
let last=0,acc=0,cnt=0,run=true;
function tick(n){if(!run)return;requestAnimationFrame(tick);if(!last){last=n;return}const raw=(n-last)/1000;last=n;resize();for(let r=Math.min(raw,1.5);r>1e-4;r-=.05)step(Math.min(r,.05));draw();
 if(raw<.25){acc+=raw;cnt++;if(cnt>=50){const a=acc/cnt;acc=cnt=0;if(a>.0245&&dpr>.85){dpr=Math.max(.85,dpr*.86)}}}}
window.__diorama={get box(){return box},comp:COMP,step,draw,resize,select,reset,view,act,clock,audio,cam,U,scene,renderer,stop(){run=false},setDpr(d){dpr=d},get focus(){return focus},info:()=>renderer.info.render,hit,pick,start(){if(!run){run=true;last=0;requestAnimationFrame(tick)}},SUBJECTS};
(async()=>{try{await document.fonts.load('500 40px Newsreader');}catch{}
 try{await build();resize();step(.016);draw();document.body.classList.add('ready');requestAnimationFrame(tick)}catch(e){console.error(e);$('#load').innerHTML='<p>This piece needs WebGL 2. Try an up-to-date Chrome, Safari, Edge or Firefox.</p>'}})();

/* the gallery link only makes sense on the site, not in a downloaded copy */
if(location.protocol.startsWith('http'))$('.back').hidden=false;
