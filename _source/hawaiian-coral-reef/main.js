import * as T from 'three';
import {gunzipSync} from 'three/examples/jsm/libs/fflate.module.js';
const D=window.__ASSETS, $=s=>document.querySelector(s);
const b64=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u};
const V3=(x,y,z)=>new T.Vector3(x,y,z), clamp=(x,a,b)=>Math.min(b,Math.max(a,x)), ss=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x)}, mix=(a,b,t)=>a+(b-a)*t;
const coarse=matchMedia('(pointer:coarse)').matches, calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const stage=$('#stage'),canvas=$('#gl'),app=$('#app');

/* ---------- content ---------- */
const SUBJECTS=[
 {id:'humu',nav:'Humuhumu',name:'Reef triggerfish',latin:'Rhinecanthus rectangulus',text:D.text.humu,target:V3(-.925,.575,.40),dir:V3(-.05,.12,1),dist:1.90,mark:V3(-.95,.80,.55)},
 {id:'uhu',nav:'Parrotfish',name:'Spectacled parrotfish',latin:'Chlorurus perspicillatus',text:D.text.uhu,target:V3(-.01,1.12,.30),dir:V3(-.14,.06,1),dist:2.62,mark:V3(.04,1.42,.32)},
 {id:'shark',nav:'Reef shark',name:'Whitetip reef shark',latin:'Triaenodon obesus',text:D.text.shark,target:V3(-.23,.165,1.08),dir:V3(-.26,.14,1),dist:1.86,mark:V3(.42,.52,.98)},
 {id:'honu',nav:'Sea turtle',name:'Green sea turtle',latin:'Chelonia mydas',text:D.text.honu,target:V3(-.15,2.20,.16),dir:V3(.22,.34,1),dist:3.45,mark:V3(-.32,2.66,.15)},
 {id:'idol',nav:'Moorish idol',name:'Moorish idol',latin:'Zanclus cornutus',text:D.text.idol,target:V3(-.58,1.545,.58),dir:V3(.10,.05,1),dist:1.80,mark:V3(-.7,1.9,-.9)},
 {id:'tang',nav:'Yellow tang',name:'Yellow tang',latin:'Zebrasoma flavescens',text:D.text.tang,target:V3(1.00,2.035,.38),dir:V3(.05,.05,1),dist:1.30,mark:V3(1,2.1,.3)},
 {id:'urchin',nav:'Pencil urchin',name:'Slate pencil urchin',latin:'Heterocentrotus mamillatus',text:D.text.urchin,target:V3(-.962,.985,.315),dir:V3(.08,.60,1),dist:1.04,mark:V3(-1.1,1.14,.24)},
 {id:'worm',nav:'Tree worm',name:'Christmas tree worm',latin:'Spirobranchus corniculatus',text:D.text.worm,target:V3(1.300,1.225,.0),dir:V3(.02,.085,1),dist:.70,mark:V3(1.31,1.31,.02)},
 {id:'coral',big:true,nav:'Coral',name:'Cauliflower coral',latin:'Pocillopora meandrina',text:D.text.coral,target:V3(-1.205,.275,1.15),dir:V3(.08,.40,1),dist:.80,mark:V3(-1.2,.36,1.2)},
 {id:'lava',big:true,nav:'Lava rock',name:'Lava rock',latin:'Basalt',text:D.text.lava,target:V3(.04,.76,-.05),dir:V3(.10,.20,1),dist:8.4,mark:V3(.60,.80,.22)}
];
const VOICE=2.6, TOP=3.16, RW=1.945, HOME={target:V3(0,.79,0),pos:V3(0,.79,0).add(V3(-.06,.215,1).normalize().multiplyScalar(14.5))};

/* ---------- renderer ---------- */
const renderer=new T.WebGLRenderer({canvas,antialias:false,powerPreference:'high-performance',alpha:false});
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.shadowMap.autoUpdate=false;renderer.autoClear=true;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(28,.8,.08,60);
scene.fog=new T.Fog(0x2f9fc0,12,24);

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
 if(m.uv!==undefined){const u=cols(m.uv,n,2,2),W=new Uint16Array(n*2);for(let i=0;i<n*2;i++)W[i]=u[i]*2;g.setAttribute('uv',new T.BufferAttribute(W,2,true))}
 const f=m.f/3,b=new Uint8Array(bin,m.i,m.f*3),I=new Uint32Array(m.f),z=(c,i)=>{const o=c*f+i,v=b[o]|b[o+m.f]<<8|b[o+2*m.f]<<16;return(v>>>1)^-(v&1)};let a=0;for(let i=0;i<f;i++){a+=z(0,i);I[i*3]=a;I[i*3+1]=a+z(1,i);I[i*3+2]=a+z(2,i)}
 g.setIndex(new T.BufferAttribute(I,1));return gcache[k]=g}
const M=H.meta,KEY=V3(-3.9,7.6,5.4),U={uT:{value:0},uKey:{value:KEY.clone().normalize()},tC:{value:null},uCa:{value:1},uDk:{value:0},uTn:{value:new T.Vector2(0,0)},uLv:{value:new T.Vector4(0,0,1,0)},uVis:{value:1}}; /* night, tang colours, lava: bare rock, heat, coral growth */
const loadTex=src=>new Promise((r,j)=>{const im=new Image();im.onload=()=>{const t=new T.Texture(im);t.needsUpdate=true;r(t)};im.onerror=j;im.src=src});

/* ---------- materials: every lit surface also catches the moving caustics ---------- */
const NFB=T.ShaderChunk.normal_fragment_begin.replace(/gl_FrontFacing\s*\?\s*1\.0\s*:\s*-\s*1\.0/,'1.0');
const CAUS=`uniform sampler2D tC;uniform vec3 uKey;uniform float uCa;
 float caus(vec3 p){vec2 q=p.xz-uKey.xz/uKey.y*p.y,w=.026*vec2(sin(q.y*6.1+uT*.95)+sin(q.x*3.3-uT*.63),cos(q.x*5.3-uT*.85)+cos(q.y*4.1+uT*.71));float a=texture2D(tC,q*.47+w+vec2(uT*.006,uT*.004)).r,b=texture2D(tC,q*.74-w*.9+vec2(-uT*.005,uT*.008)+.37).g;float c=a*.74+b*.40;return .46+c*c*2.55;}`;
function patch(mat,o={}){mat.onBeforeCompile=s=>{Object.assign(s.uniforms,U,o.uniforms||{});
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 aX;varying vec4 vX;varying vec3 vOP;varying vec3 vON;varying vec3 vWP;uniform float uT;\n'+(o.vpars||''))
   .replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\nvec3 transformedP=position;'+(o.v||'')+'\nvON=objectNormal;')
   .replace('#include <begin_vertex>',(o.depth?'vec3 objectNormal=vec3(0.,1.,0.);vec3 transformedP=position;'+(o.v||''):'')+'vec3 transformed=transformedP;vX=aX;vOP='+(o.rest?'position':'transformed')+';')
   .replace('#include <project_vertex>',`{vec4 w4=vec4(transformed,1.);
    #ifdef USE_INSTANCING
    w4=instanceMatrix*w4;
    #endif
    vWP=(modelMatrix*w4).xyz;}
    #include <project_vertex>`);
  if(!o.depth)s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec4 vX;varying vec3 vOP;varying vec3 vON;varying vec3 vWP;uniform float uT,uVis;\n'+CAUS+(o.fpars||''))
   .replace('#include <normal_fragment_begin>',o.keepFace?'#include <normal_fragment_begin>':NFB)
   .replace('#include <color_fragment>','#include <color_fragment>\n'+(o.an?'if(uVis<.995&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+uT*37.7)>uVis)discard;':'')+(o.color||''))
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n'+(o.rough||''))
   .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+(o.normal||''))
   .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n'+(o.emit||''))
   .replace('#include <aomap_fragment>',`#include <aomap_fragment>
    float bakedAO=${o.noAO?'1.':'vX.w'};vec3 wN=(vec4(normal,0.)*viewMatrix).xyz;float cf=smoothstep(-.15,.55,dot(wN,uKey))*uCa;reflectedLight.directDiffuse*=mix(1.,caus(vWP),cf);
    reflectedLight.indirectDiffuse*=bakedAO;reflectedLight.indirectSpecular*=bakedAO*bakedAO;reflectedLight.directDiffuse*=mix(.45,1.,bakedAO);reflectedLight.directSpecular*=mix(.15,1.,bakedAO);${o.late||''}`)};
 mat.customProgramCacheKey=()=>(o.key||'')+(o.depth?'d':'')+(o.an?'a':'');return mat}
function mesh(g,mat,o,p){const m=new T.Mesh(g,patch(mat,o));m.castShadow=m.receiveShadow=true;if(o.v){m.customDepthMaterial=patch(new T.MeshDepthMaterial({side:T.DoubleSide}),{...o,depth:true});m.frustumCulled=false}(p||scene).add(m);return m}
const updaters=[],act=Object.fromEntries(SUBJECTS.map(s=>[s.id,0]));
const TRI=`uniform sampler2D tD;vec3 gN;float gH;
  void tri(vec3 q,vec3 w,inout vec3 n,inout float h,float k){vec3 a=texture2D(tD,q.zy).rgb,b=texture2D(tD,q.xz+.37).rgb,c=texture2D(tD,q.xy+.71).rgb;
   h+=k*(a.b*w.x+b.b*w.y+c.b*w.z);vec2 p=(a.rg*2.-1.)*w.x,q2=(b.rg*2.-1.)*w.y,r=(c.rg*2.-1.)*w.z;n+=k*(vec3(0.,p.g,p.r)+vec3(q2.r,0.,q2.g)+vec3(r.r,r.g,0.));}`;
/* instances: position and scale, rotation, tint and phase */
const LV='uniform vec4 uLv;attribute vec4 iP,iQ,iT;varying vec4 vT;varying vec3 vL;varying vec3 vLN;vec3 qr(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}';
function planted(k,mat,o={}){if(!H['i_'+k])return;const g0=geo(k),ig=new T.InstancedBufferGeometry();ig.index=g0.index;for(const a in g0.attributes)ig.setAttribute(a,g0.attributes[a]);const I=H['i_'+k],F=new Float32Array(bin,I.o,I.n*12),ib=new T.InstancedInterleavedBuffer(F,12);
 ig.setAttribute('iP',new T.InterleavedBufferAttribute(ib,4,0));ig.setAttribute('iQ',new T.InterleavedBufferAttribute(ib,4,4));ig.setAttribute('iT',new T.InterleavedBufferAttribute(ib,4,8));ig.instanceCount=I.n;
 return mesh(ig,mat,{...o,key:'pl'+(o.key||k),vpars:LV+(o.vpars||''),v:`{vec3 lp=transformedP;vL=lp*iP.w;vLN=objectNormal;${o.move||''}float g0=fract(iT.w*7.31)*.45;transformedP=iP.xyz+qr(iQ,lp*iP.w*smoothstep(g0,g0+.55,uLv.z));objectNormal=normalize(qr(iQ,objectNormal));vT=iT;}`,fpars:'varying vec4 vT;varying vec3 vL;varying vec3 vLN;'+(o.fpars||''),color:'diffuseColor.rgb*=vT.rgb;'+(o.color||'')})}

async function build(){
 const names=['detail','polyp','caustic','puff','heroes','heroes2','fishes','honuT'].filter(k=>D[k]),L=await Promise.all(names.map(k=>loadTex(D[k]))),X={};names.forEach((k,i)=>X[k]=L[i]);
 for(const k of['detail','polyp','caustic']){const t=X[k];t.wrapS=t.wrapT=T.RepeatWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=coarse?2:6}
 for(const k of['heroes','heroes2','fishes','honuT'])if(X[k]){X[k].colorSpace=T.SRGBColorSpace;X[k].anisotropy=coarse?2:8;X[k].flipY=false}X.puff.premultiplyAlpha=false;U.tC.value=X.caustic;
 /* image-based light: bright surface overhead, blue water around, pale sand below */
 {const e=new T.Scene();e.background=new T.Color(0x1b6f8e);const box=(c,i,x,y,z,w,h)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)};
  box(0xf4fdff,7.5,-3.5,6.5,4.5,4.5,3);box(0x9be8ff,2.6,0,8,0,10,10);box(0x45b4d8,1.7,6,2,-4,6,6);box(0x2f93bd,1.4,-6,1.5,-3,5,6);box(0xe9d9b4,1.1,0,-6,0,12,12);
  const p=new T.PMREMGenerator(renderer);scene.environment=p.fromScene(e,.04).texture;scene.environmentIntensity=.50}
 const tD={tD:{value:X.detail}},tP={tD:{value:X.polyp}};
 /* rock, limestone and sand */
 mesh(geo('rock'),new T.MeshStandardMaterial({vertexColors:true,roughness:.9}),{key:'rock',keepFace:true,uniforms:{...tD,uScar:SCAR},fpars:TRI+'uniform vec4 uScar[4],uLv;float lv=0.;vec3 h33(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}vec2 plates(vec3 p){vec3 i=floor(p),f=fract(p);float a=9.,b=9.,id=0.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){vec3 g=vec3(x,y,z),h=h33(i+g),r=g+h-f;float d=dot(r,r);if(d<a){b=a;a=d;id=h.x;}else if(d<b)b=d;}return vec2(sqrt(b)-sqrt(a),id);}float gr(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}vec2 gd(vec2 p){vec2 i=floor(p);float a=gr(i),b=gr(i+17.3);vec2 f=fract(p)-.5-(vec2(b,fract(a*7.7+b))-.5)*.55;return vec2(smoothstep(.52,.22,length(f)),a);}',
  color:`vec3 w3=pow(abs(normalize(vON)),vec3(5.));w3/=w3.x+w3.y+w3.z;vec3 dn=vec3(0.),d2=vec3(0.);float dh=0.,h1=0.,cl=smoothstep(7.,2.2,vViewPosition.z),sd=smoothstep(.35,.65,vX.x);
   tri(vOP*.55,w3,dn,h1,.5);tri(vOP*2.1,w3,dn,dh,.40);tri(vOP*6.1,w3,d2,dh,.60);h1=(h1-.25)*2.;float hh=h1*.45+dh*.55;gH=hh;gN=normalize(normalize(vON)+(dn*1.15+d2*(.50+.35*cl))*mix(1.,.16,sd));
   vec3 bare=mix(vec3(.046,.036,.031),mix(vec3(.25,.195,.150),vec3(.56,.49,.38),vX.y),smoothstep(.27,.64,hh))*mix(.40,1.,smoothstep(.0,.16,vX.y));float rk=1.-max(sd,smoothstep(1.880,1.905,length(vOP.xz)));float m=vX.z+(hh-.5)*1.05-uLv.x*1.35*rk,mk=smoothstep(.46,.53,m);vec3 cr=diffuseColor.rgb*mix(.50,1.32,smoothstep(.28,.70,dh));cr=mix(cr,cr*1.35+.05,smoothstep(.60,.50,m)*mk*.8);bare=mix(bare,vec3(.020,.017,.017)+bare*.30,uLv.x*rk);vec3 ro=mix(bare,cr,max(mk,smoothstep(.93,1.,vX.z)*(1.-uLv.x*rk)));if(uLv.y>.003){float up=smoothstep(-.02,.12,vOP.y)*rk;vec2 pl=plates(vOP*4.3+vec3(h1,dh,hh)*.55);float n0=smoothstep(.30,.62,h1),wd=mix(.026,.135,uLv.y)*mix(.45,1.15,n0),ck=smoothstep(wd,wd*.10,pl.x)*(.35+.60*pl.y+.45*n0);lv=up*uLv.y*(ck+.16*smoothstep(.45,.12,hh)*uLv.y+.05*uLv.y);}
   vec2 gp=mix(vOP.xz,vec2(atan(vOP.z,vOP.x)*1.93,vOP.y),step(1.90,length(vOP.xz))*step(vOP.y,.2));vec2 g1=gd(gp*210.),g3=gd(mat2(.8,.6,-.6,.8)*gp*340.+3.),g2=gd(gp*74.+7.);vec3 sa=diffuseColor.rgb*mix(.90,1.05,smoothstep(.35,.65,h1))*mix(1.,.88+.20*g1.x*(g1.y-.35)+.20*g3.x*(g3.y-.30),cl);sa=mix(sa,mix(sa*vec3(.46,.40,.38),vec3(.95,.90,.84),step(.988,g2.y)),step(.972,g2.y)*g2.x*cl*.8);sa=mix(sa,vec3(.040,.035,.036)*(.75+.6*g1.y),uLv.x*step(-.09,vOP.y));diffuseColor.rgb=mix(ro,sa,sd);for(int i=0;i<4;i++){vec3 q=vOP-uScar[i].xyz;float r=length(q*vec3(.8,1.,1.))+(hh-.5)*.026;float gr2=.5+.5*sin((q.z+q.x*.4)*760.);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.75,.65)*(.62+.42*gr2)*mix(.8,1.1,dh),smoothstep(.0225,.0165,r)*uScar[i].w);}`,
  rough:'roughnessFactor=clamp(.80+(.5-gH)*.35+.1*sd,.45,1.);',normal:'normal=normalize(mat3(viewMatrix)*gN);',emit:'totalEmissiveRadiance+=mix(vec3(1.15,.055,.004),vec3(4.2,1.35,.18),smoothstep(.30,1.05,lv))*lv*(.82+.18*sin(uT*2.7+vOP.x*9.+vOP.y*7.));'});
 /* corals */
 const POLYP=(s,amp,lo=.72)=>({uniforms:tP,fpars:TRI,color:`vec3 w3=pow(abs(normalize(vLN)),vec3(5.));w3/=w3.x+w3.y+w3.z;vec3 dn=vec3(0.);float dh=0.;tri(vL*${s.toFixed(1)},w3,dn,dh,1.);float cl=smoothstep(8.,2.,vViewPosition.z);diffuseColor.rgb*=mix(1.,mix(${lo},1.22,dh*1.05),.35+.65*cl);gN=dn;gH=dh;`,
  normal:`normal=normalize(normal+mat3(viewMatrix)*gN*${amp.toFixed(2)}*cl);`,emit:'totalEmissiveRadiance+=diffuseColor.rgb*(.05+.10*vX.x);'});
 const cm=(r=.62)=>new T.MeshPhysicalMaterial({vertexColors:true,roughness:r,sheen:.35,sheenRoughness:.5,sheenColor:new T.Color(.55,.75,.8)});
 planted('cauli',cm(),POLYP(6.5,.45));planted('cauli2',cm(),POLYP(6.5,.45));planted('antler',cm(),POLYP(6.5,.4));planted('finger',cm(.7),POLYP(8,.55));planted('lobe',cm(.7),POLYP(8,.6));planted('lobe2',cm(.7),POLYP(8,.6));planted('rice',cm(.66),POLYP(7,.5));
 planted('cup',new T.MeshPhysicalMaterial({vertexColors:true,roughness:.35,clearcoat:.3,side:T.DoubleSide}),{move:'lp.xz+=aX.x*aX.x*.035*vec2(sin(uT*1.3+aX.y*20.+aX.z*6.283),cos(uT*1.1+aX.y*31.+aX.z*6.283));',emit:'totalEmissiveRadiance+=diffuseColor.rgb*(.18+.35*vX.x);'});
 planted('urchin',new T.MeshPhysicalMaterial({vertexColors:true,roughness:.38,clearcoat:.25,clearcoatRoughness:.4}),{move:'{float w=aX.x;lp+=w*.030*vec3(sin(uT*.7+aX.y*40.),sin(uT*.5+aX.y*27.),cos(uT*.6+aX.y*33.));}',emit:'totalEmissiveRadiance+=diffuseColor.rgb*.07;'});
 planted('xmas',new T.MeshStandardMaterial({vertexColors:true,roughness:.5,side:T.DoubleSide}),{uniforms:{uDuck:DUCK},vpars:'uniform vec4 uDuck;',move:'{float r=uDuck.w*smoothstep(.75,.35,distance(iP.xyz,uDuck.xyz));lp.xz*=1.-.85*r;lp.y=lp.y*(1.-.8*r)-r*.35;lp.xz+=aX.x*.02*vec2(sin(uT*1.7+aX.y*9.),cos(uT*1.4+aX.y*9.));}',emit:'totalEmissiveRadiance+=diffuseColor.rgb*.12;'});
 planted('limu',new T.MeshPhysicalMaterial({vertexColors:true,roughness:.5,side:T.DoubleSide}),{move:'{float w=aX.x*aX.x;float s=sin(uT*.9+iP.x*2.+iP.z)*.7+sin(uT*1.7+aX.y*9.)*.3;lp.x+=w*.28*s;lp.z+=w*.14*cos(uT*.7+iP.z*3.+aX.y*5.);lp.y-=w*.06*s*s;}',emit:'totalEmissiveRadiance+=diffuseColor.rgb*.10;'});
 planted('rubble',new T.MeshStandardMaterial({vertexColors:true,roughness:.85}),{noAO:true});
 buildAnimals(X);buildMore(X);buildSand(X.puff);buildPlinth();buildWater();buildMotes();buildLights();buildBackdrop();
}
const DUCK={value:new T.Vector4(0,-9,0,0)};
/* ---------- the block of sea: glassy walls, a rippled top, light inside ---------- */
const WAVE='float wave(vec2 p){return .026*sin(p.x*2.6+p.y*1.3+uT*1.1)+.020*sin(-p.x*1.7+p.y*3.4+uT*1.35)+.011*sin(p.x*6.1-p.y*4.3+uT*1.9)+.006*sin(p.x*9.7+p.y*11.3-uT*2.6);}\n';
const NEAR={value:0};
function buildWater(){
 const u={uT:U.uT,tC:U.tC,uKey:U.uKey,uN:NEAR,uDk:U.uDk},hgt=TOP+.61,wall=new T.CylinderGeometry(RW,RW,1,160,24,true);wall.translate(0,.5,0);
 const vs=`uniform float uT;varying vec3 w,n;varying float h;${WAVE}void main(){vec3 p=position;h=p.y;p.y=-.61+p.y*${hgt.toFixed(3)};p.y+=wave(p.xz)*h*h*h*h*h*h*h*h;w=p;n=normal;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
 /* far wall: the glow of the water itself, thicker through the middle of the block */
 const back=new T.Mesh(wall,new T.ShaderMaterial({side:T.BackSide,transparent:true,depthWrite:true,uniforms:u,vertexShader:vs,fragmentShader:`varying vec3 w,n;varying float h;uniform float uT,uN,uDk;uniform sampler2D tC;uniform vec3 uKey;
  void main(){vec3 v=normalize(cameraPosition-w);float th=abs(dot(normalize(v.xz),normalize(n.xz)));float a=1.-exp(-3.6*th);float y=clamp(w.y/${TOP.toFixed(2)},0.,1.);
   vec3 c=mix(vec3(.008,.100,.195),vec3(.012,.285,.430),smoothstep(-.05,.60,y));c=mix(c,vec3(.095,.600,.710),smoothstep(.42,1.05,y));
   float an=atan(w.z,w.x);float r1=texture2D(tC,vec2(an*.34+y*.10+uT*.004,.23+uT*.006)).r,r2=texture2D(tC,vec2(an*.61+y*.16-uT*.006,.71-uT*.004)).g;float ray=(r1*.7+r2*.6);c+=vec3(.10,.34,.38)*ray*smoothstep(.02,.95,y)*(.25+.55*y)*mix(1.,.55,uN);
   c*=1.-.35*smoothstep(.25,-.02,y);c=mix(c,c*vec3(.030,.060,.115)+vec3(.0015,.004,.011),uDk);gl_FragColor=vec4(c,a*.97);}`}));back.renderOrder=-5;scene.add(back);
 const front=new T.Mesh(wall,new T.ShaderMaterial({side:T.FrontSide,transparent:true,depthWrite:false,uniforms:u,vertexShader:vs,fragmentShader:`varying vec3 w,n;varying float h;uniform float uT,uN,uDk;uniform vec3 uKey;uniform sampler2D tC;
  void main(){vec3 d=cameraPosition-w,v=normalize(d);float c0=max(0.,dot(normalize(n),v)),F=pow(1.-c0,3.6);float an=atan(w.x,w.z);float y=w.y;vec3 c=vec3(.42,.86,.98)*F*.55;float st=exp(-pow((an+.70)/.030,2.))*.11+exp(-pow((an+.60)/.008,2.))*.12+exp(-pow((an-.95)/.022,2.))*.07;c+=vec3(.85,.97,1.)*st*smoothstep(-.55,.3,y)*smoothstep(${TOP.toFixed(2)},${(TOP-1.1).toFixed(2)},y)*(.8+.2*sin(y*3.+uT*.3));
   float e=exp(-pow((h-.996)/.0035,2.));c+=vec3(.75,.97,1.)*e*.55;float a=F*.30+e*.4;float k=smoothstep(1.2,3.2,length(d));c*=mix(1.,.30,uDk);gl_FragColor=vec4(c*k,a*k);}`,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor}));front.renderOrder=9;scene.add(front);
 /* the surface */
 const g=new T.CircleGeometry(RW,128,0,6.2832),ring=new T.RingGeometry(.001,RW,144,44);ring.rotateX(-Math.PI/2);
 const top=new T.Mesh(ring,new T.ShaderMaterial({side:T.DoubleSide,transparent:true,depthWrite:true,uniforms:u,vertexShader:`uniform float uT;varying vec3 w;${WAVE}void main(){vec3 p=position;p.y=${TOP.toFixed(2)}+wave(p.xz);w=p;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
  fragmentShader:`varying vec3 w;uniform float uT,uN,uDk;uniform vec3 uKey;uniform sampler2D tC;${WAVE}
  void main(){vec2 e=vec2(.012,0.);vec2 q=w.xz;float a0=texture2D(tC,q*.42+vec2(uT*.017,uT*.011)).r,b0=texture2D(tC,q*.9-vec2(uT*.02,-uT*.013)).g;vec3 n=normalize(vec3(-(wave(q+e.xy)-wave(q-e.xy))/.024-(a0-.45)*.35,1.,-(wave(q+e.yx)-wave(q-e.yx))/.024-(b0-.45)*.35));
   vec3 v=normalize(cameraPosition-w);bool up=v.y>0.;if(!up)n=-n;float c0=max(0.,dot(n,v)),F=.03+.97*pow(1.-c0,up?4.6:2.6);
   vec3 sky=mix(vec3(.46,.82,.92),vec3(.96,1.,1.),smoothstep(.0,.7,reflect(-v,n).y));vec3 deep=vec3(.04,.42,.52);vec3 c;float a;
   if(up){float sp=pow(max(0.,dot(n,normalize(v+uKey))),260.)*3.2;c=mix(deep+vec3(.12,.32,.32)*pow(min(a0,b0+.2),1.6),sky,clamp(F*1.1,0.,1.))+vec3(1.,.98,.92)*sp;a=clamp(.30+F*.75+sp,0.,.96);}
   else{c=mix(vec3(.62,.97,1.),vec3(.03,.30,.40),clamp(F*1.25,0.,1.))+vec3(.5,.6,.6)*pow(min(a0,b0+.15),2.);a=.90;}
   float rim=smoothstep(${(RW-.05).toFixed(3)},${RW.toFixed(3)},length(q));c+=vec3(.30,.45,.46)*rim;c=mix(c,c*vec3(.05,.085,.14),uDk);gl_FragColor=vec4(c,a);}`}));top.renderOrder=8;scene.add(top);updaters.push(()=>{top.renderOrder=cam.position.y>TOP?10:-4});
 /* shafts of sun through the ripples */
 const kd=KEY.clone().normalize();for(const[x,z,r,k,p]of[[-1.15,.35,.24,.075,0],[-.55,-.35,.16,.060,1.7],[.05,.55,.30,.060,3.1],[.62,-.10,.18,.070,4.4],[1.15,.45,.22,.055,5.6],[-.15,-1.0,.26,.050,2.4]]){const L=3.3/kd.y,sg=new T.CylinderGeometry(r*.55,r*1.15,L,28,1,true);sg.translate(0,-L/2,0);
  const sh=new T.Mesh(sg,new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,uniforms:{...u,p:{value:p},k:{value:k}},vertexShader:'varying vec3 n,v,w;varying vec2 q;void main(){q=uv;vec4 m=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;v=-m.xyz;w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*m;}',
   fragmentShader:'varying vec3 n,v,w;varying vec2 q;uniform float uT,p,k,uN,uDk;void main(){float f=pow(abs(dot(normalize(n),normalize(v))),2.2);float s=.55+.45*sin(uT*.55+p*2.)*sin(uT*.31+p);s*=.75+.25*sin(q.x*25.+uT*.5+p)*sin(q.x*12.6-uT*.33);float in_=smoothstep(1.94,1.70,length(w.xz));gl_FragColor=vec4(vec3(.55,.93,1.)*f*s*k*in_*smoothstep(0.,.65,q.y)*smoothstep(1.,.93,q.y)*smoothstep(1.2,3.5,length(v))*mix(1.,.55,uN)*(1.-.94*uDk),1.);}'}));
  const t0=V3(x,.0,z).addScaledVector(kd,TOP/kd.y);sh.position.copy(t0);sh.quaternion.setFromUnitVectors(V3(0,-1,0),kd.clone().negate());sh.renderOrder=7;sh.frustumCulled=false;scene.add(sh)}
}

/* ---------- drifting specks ---------- */
const res={value:900};
function buildMotes(){const n=coarse?200:340,P=new Float32Array(n*3),R=new Float32Array(n*2);for(let i=0;i<n;i++){const a=Math.random()*6.283,r=1.86*Math.sqrt(Math.random());P.set([Math.cos(a)*r,Math.random()*3,Math.sin(a)*r],i*3);R.set([Math.random(),Math.random()],i*2)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('r',new T.BufferAttribute(R,2));
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{uT:U.uT,uH:res,uDk:U.uDk},vertexShader:'attribute vec2 r;uniform float uT,uH,uDk;varying float a;void main(){vec3 p=position;p.y=mod(p.y-uT*(.010+.018*r.x),3.)+.08;p.x+=.09*sin(uT*.23+r.y*40.);p.z+=.09*cos(uT*.19+r.x*40.);vec4 v=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;float s=(.005+.008*r.y*r.y)*uH*2./-v.z;a=(.10+.38*r.x*r.x)*smoothstep(.35,1.2,-v.z)*min(1.,s*.6)*smoothstep(0.,.2,p.y)*(1.-.55*uDk);gl_PointSize=clamp(s,1.2,18.);}',
  fragmentShader:'varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(.70,.95,1.)*a*pow(max(0.,1.-d),1.5),1.);}'});const p=new T.Points(g,m);p.frustumCulled=false;p.renderOrder=6;scene.add(p)}

/* ---------- light ---------- */
let lamp;
function buildLights(){
 const key=new T.SpotLight(0xfff4de,640,0,.30,.6,2);key.position.copy(KEY);key.target.position.set(0,1.0,0);key.castShadow=true;key.shadow.mapSize.setScalar(coarse?1536:2560);key.shadow.camera.near=5;key.shadow.camera.far=15;key.shadow.bias=-.0005;key.shadow.normalBias=.010;key.shadow.radius=3;scene.add(key,key.target);
 const rim=new T.DirectionalLight(0x7fe0ff,2.2);rim.position.set(3.4,3.4,-4.4);scene.add(rim);const rim2=new T.DirectionalLight(0x4fb8e6,1.1);rim2.position.set(-4,1.6,-2.5);scene.add(rim2);const hemi=new T.HemisphereLight(0x8fdcf2,0xb59f78,.92);scene.add(hemi);Object.assign(LT,{key,rim,rim2,hemi});
 lamp=new T.PointLight(0xfff4e2,0,6,2);scene.add(lamp)}
function buildBackdrop(){const m=new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{uDk:U.uDk},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy*2.,.9999,1.);}',fragmentShader:'varying vec2 u;uniform float uDk;void main(){vec2 p=(u-vec2(.50,.56))*vec2(1.05,1.);float d=length(p);vec3 c=mix(vec3(.012,.088,.150),vec3(.0050,.0330,.0640),smoothstep(.10,.80,d));c=mix(c,vec3(.005,.016,.030),smoothstep(.30,0.,u.y)*.7);c*=mix(1.,.34,uDk);gl_FragColor=vec4(c,1.);}'});const q=new T.Mesh(new T.PlaneGeometry(1,1),m);q.frustumCulled=false;q.renderOrder=-10;scene.add(q)}
/* ---------- animals: shared skin, eyes and steering ---------- */
const BUMP=`{vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition);float h0=texture2D(map,vMapUv).a,hx=texture2D(map,vMapUv+dFdx(vMapUv)).a-h0,hy=texture2D(map,vMapUv+dFdy(vMapUv)).a-h0;vec3 r1=cross(sy,normal),r2=cross(normal,sx);float de=dot(sx,r1);if(abs(de)>1e-14)normal=normalize(abs(de)*normal-AMP*sign(de)*(hx*r1+hy*r2));}`;
const bump=a=>BUMP.replace('AMP',a.toFixed(4));
function eye(r,iris,rim,pupil,ia){const m=new T.MeshPhysicalMaterial({color:0xffffff,roughness:.06,clearcoat:1,clearcoatRoughness:.02,envMapIntensity:1.5});m.onBeforeCompile=s=>{Object.assign(s.uniforms,{cI:{value:new T.Color(iris)},cR:{value:new T.Color(rim)}});s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vG;').replace('#include <begin_vertex>','#include <begin_vertex>\nvG=normalize(position);');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vG;uniform vec3 cI,cR;').replace('#include <color_fragment>',`float a=acos(clamp(normalize(vG).z,-1.,1.)),th=atan(vG.y,vG.x);vec3 c=cI*(.78+.22*sin(th*29.)*sin(th*17.+1.))*mix(1.3,.65,smoothstep(${pupil.toFixed(2)},${ia.toFixed(2)},a));c=mix(vec3(.004),c,smoothstep(${(pupil-.04).toFixed(2)},${(pupil+.03).toFixed(2)},a));c=mix(c,cR,smoothstep(${(ia-.10).toFixed(2)},${ia.toFixed(2)},a));diffuseColor.rgb=c;`)};m.customProgramCacheKey=()=>'eye'+pupil+ia;const e=new T.Mesh(new T.SphereGeometry(r,28,20),m);e.castShadow=false;return e}
const look=(o,d)=>o.quaternion.setFromUnitVectors(V3(0,0,1),d.normalize());
const Y=V3(0,1,0),noise1=(t,s=0)=>Math.sin(t+s)*.5+Math.sin(t*1.93+s*2.1)*.3+Math.sin(t*3.07+s*3.7)*.2;
/* a body that is steered: position eases toward a goal, the heading follows */
class Swimmer{constructor(g,scale,mid){this.g=g;this.S=scale;this.mid=mid;this.p=V3(0,0,0);this.v=V3(0,0,0);this.f=V3(1,0,0);this.bank=0;this.turn=0;g.matrixAutoUpdate=false;this.first=true}
 go(goal,face,dt,k,rate){if(this.first){this.p.copy(goal);if(face)this.f.copy(face).normalize();this.first=false}
  this.v.addScaledVector(goal.clone().sub(this.p),k*k*dt).multiplyScalar(Math.exp(-2*k*dt));this.p.addScaledVector(this.v,dt);
  const d=(face||this.v).clone().normalize(),a=Math.atan2(this.f.z,this.f.x),b=Math.atan2(d.z,d.x);let dy=((b-a+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;const w=dy*(1-Math.exp(-dt*rate)),p0=Math.asin(clamp(this.f.y,-1,1)),p1=Math.asin(clamp(d.y,-1,1)),p=p0+(p1-p0)*(1-Math.exp(-dt*rate)),n=a+w;this.turn+=(w/Math.max(dt,1e-4)-this.turn)*Math.min(1,dt*5);
  this.f.set(Math.cos(n)*Math.cos(p),Math.sin(p),Math.sin(n)*Math.cos(p));return this}
 place(roll=0){const x=this.f,z=x.clone().cross(Y).normalize(),y=z.clone().cross(x);if(roll){const c=Math.cos(roll),s=Math.sin(roll),y2=y.clone().multiplyScalar(c).addScaledVector(z,s);z.multiplyScalar(c).addScaledVector(y,-s);y.copy(y2)}const S=this.S;this.g.visible=FLOW.vis>.01;this.g.matrix.makeBasis(x.clone().multiplyScalar(S),y.multiplyScalar(S),z.multiplyScalar(S)).setPosition(this.p);this.g.matrix.multiply(M4.makeTranslation(-this.mid[0],-this.mid[1],0));this.g.updateMatrixWorld(true)}
 at(x,y,z){return V3(x,y,z).applyMatrix4(this.g.matrix)}}
const M4=new T.Matrix4();
const SWIM='uniform float uW,uSw,uBd,uFl;vec3 swim(vec3 p,float fin,float typ){float s=max(0.,-p.x-.24);p.z+=s*s*uBd+s*(.35+s)*uSw*sin(uW-s*4.6);if(typ>.05&&typ<.55)p.z+=fin*uFl*sin(p.x*36.+uW*1.25+typ*7.);if(typ>.9)p.z+=fin*uSw*.30*sin(uW-4.4);if(typ>.65&&typ<.75){float e=max(0.,-p.x-.42);p.y+=e*e*(.075*sin(uW*.37-e*3.1)-.02);p.z+=e*.05*sin(uW*.55-e*4.)-uBd*s*s*.35;}return p;}\n';
const RAYS=(n,c)=>`{float rr=abs(fract(vX.x*${n}.)-.5)*2.;float ry=smoothstep(.25,.75,rr);diffuseColor.a=vX.w*mix(${c},1.,ry);diffuseColor.rgb*=mix(1.12,.72,ry)*(.94+.06*sin(vX.y*90.));}`;
function fishBody(k,u,mat,o,map,G){const sw={uniforms:u,vpars:SWIM,rest:true,noAO:true,an:true};const b=mesh(geo(k),new T.MeshPhysicalMaterial({map,...mat}),{...sw,key:k,v:'transformedP=swim(transformedP,0.,0.);',...o},G);
 const f=mesh(geo(k+'_fins'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.42,side:T.DoubleSide,transparent:true,depthWrite:true}),{...sw,key:k+'f',v:'transformedP=swim(transformedP,aX.y,aX.z);',color:RAYS(o.rays||26,o.web||.45),emit:'totalEmissiveRadiance+=diffuseColor.rgb*.10;'},G);f.renderOrder=2;f.receiveShadow=false;return{b,f}}
function pecs(k,at,mat,G,rays=10){const g=geo(k+'_pec');return[-1,1].map(s=>{const m=new T.Mesh(g,patch(new T.MeshPhysicalMaterial({vertexColors:true,roughness:.4,side:T.DoubleSide,transparent:true,...mat}),{key:k+'p',noAO:true,an:true,color:RAYS(rays,.40),emit:'totalEmissiveRadiance+=diffuseColor.rgb*.10;'}));const h=new T.Group();h.position.set(at[0],at[1],s*at[2]);h.add(m);G.add(h);m.renderOrder=3;m.castShadow=true;h.s=s;return h})}

const IDOLS=[],LOOSE=[];
function follow(){const T=[[0,()=>humuS,V3(0,.17,.04),[0]],[1,()=>uhuS,V3(0,.19,.04),[.16,-.22]],[3,()=>honuS,V3(0,.33,.05),[0,.55]],[4,()=>idolS,V3(0,.16,.03),[.02]],[5,()=>tangS,V3(0,.11,.03),[0]]].map(([i,s,o,f])=>[i,s,o,f,hit.filter(h=>h.userData.i===i)]);
 const hI=hit.filter(h=>h.userData.i===4),hT=hit.filter(h=>h.userData.i===5);updaters.push(()=>{for(const[i,s,o,f,h]of T){const q=s();if(!q)continue;SUBJECTS[i].mark.copy(q.p).add(o);f.forEach((d,j)=>{h[j].position.copy(q.p).addScaledVector(q.f,d);h[j].updateMatrixWorld()})}
  hI.forEach((h,j)=>{if(j&&IDOLS[j]){h.position.copy(IDOLS[j].p);h.updateMatrixWorld()}});hT.forEach((h,j)=>{const o=LOOSE[j-1];if(j&&o){h.position.copy(o.p);h.updateMatrixWorld()}});
  if(urchinG){const u=hit.find(h=>h.userData.i===6);u.position.copy(urchinG.position);u.updateMatrixWorld();SUBJECTS[6].mark.copy(urchinG.position).add(V3(0,.10,.03))}})}
function buildAnimals(X){if(H.humu)buildHumu(X.heroes);if(H.uhu)buildUhu(X.heroes);if(H.shark)buildShark(X);if(H.honu)buildHonu(X);if(H.tang)buildSchool(X.fishes);follow()}

/* ---------- humuhumunukunukuapuaa ---------- */
let humuS;
function buildHumu(map){
 const G=new T.Group();scene.add(G);const q=M.humu,S=.66,s=humuS=new Swimmer(G,S,[-.40,0]),u={uW:{value:0},uSw:{value:.2},uBd:{value:0},uFl:{value:.03}};
 fishBody('humu',u,{roughness:.52,clearcoat:.14,clearcoatRoughness:.40},{normal:bump(.007),emit:'totalEmissiveRadiance+=diffuseColor.rgb*.05;',rays:22,web:'.30'},map,G);
 const P=pecs('humu',q.pec,{},G,11),ey=[-1,1].map(k=>{const e=eye(.0172,0xb07a28,0x15100c,.62,1.02);e.position.set(q.eye[0],q.eye[1],k*(q.eye[2]-.0030));G.add(e);e.k=k;return e});
 /* lips and a few teeth */
 const lip=(y,r,c)=>{const cv=new T.CatmullRomCurve3([V3(-.034,y*.55,-.0215),V3(-.0155,y*.9,-.0170),V3(-.0060,y,-.0085),V3(-.0035,y,0),V3(-.0060,y,.0085),V3(-.0155,y*.9,.0170),V3(-.034,y*.55,.0215)]),m=new T.Mesh(new T.TubeGeometry(cv,30,r,14),new T.MeshPhysicalMaterial({color:c,roughness:.5,clearcoat:.25}));m.position.y=q.mouth[1];G.add(m);return m};lip(.0120,.0128,0xb98a98);lip(-.0118,.0118,0xc6a0ab);
 for(let i=0;i<5;i++){const t=new T.Mesh(new T.BoxGeometry(.004,.0085,.0048),new T.MeshPhysicalMaterial({color:0xf6f3e8,roughness:.3}));const a=(i-2)*.36;t.position.set(.0055-.014*(1-Math.cos(a)),q.mouth[1],Math.sin(a)*.0125);t.rotation.y=-a;G.add(t)}
 /* the locking spines and the membrane between them */
 const sm=()=>patch(new T.MeshPhysicalMaterial({vertexColors:true,roughness:.42,emissive:0xffc27a,emissiveIntensity:0}),{key:'spine',noAO:true,an:true}),a1=new T.Group(),a2=new T.Group(),m1=sm(),m2=sm();a1.position.set(q.sp[0],q.sp[1]-.006,0);a2.position.set(q.sp2[0],q.sp2[1]-.008,0);for(const[a,k,m]of[[a1,'spine1',m1],[a2,'spine2',m2]]){const b=new T.Mesh(geo(k),m);b.castShadow=true;a.add(b);G.add(a)}
 const mg=new T.BufferGeometry(),mp=new Float32Array(18*3);mg.setAttribute('position',new T.BufferAttribute(mp,3).setUsage(T.DynamicDrawUsage));const ix=[];for(let i=0;i<5;i++)for(const o of[0,6]){const a=o+i,b=o+6+i;ix.push(a,b,a+1,b,b+1,a+1)}mg.setIndex(ix);const web=new T.Mesh(mg,new T.MeshStandardMaterial({color:0x5a3f34,roughness:.6,side:T.DoubleSide,transparent:true,opacity:.80}));web.frustumCulled=false;web.renderOrder=2;G.add(web);
 const cr=M.crev,at=(A,x)=>{const k=clamp((x-cr.x0)/(cr.x1-cr.x0),0,.999)*(A.length-1),i=k|0;return mix(A[i],A[i+1],k-i)};
 const xc=-.985,L1=.135,spx=xc+(.40+q.sp[0])*-1*S,roof=at(cr.rf,spx),hole=V3(xc,roof-(q.sp[1]-.006+L1)*S-.004,cr.z-.02),cue=D.cues.humu.map(c=>c+VOICE);let e1=0,e2=0,ph=0;
 updaters.push((t,dt)=>{const c=clock.humu,on=c<16;let goal,face=null,k=2.0,rate=3.2;
  const id=t*.42,home=V3(-.90+.30*Math.sin(id),.80+.05*Math.sin(t*.6),.86+.10*Math.cos(id)+.03*Math.sin(t*.9));
  if(on&&c>.30&&c<14.0){
   if(c<.95){goal=V3(-.30,.92,1.02);face=V3(1,.10,-.10);k=5.5;rate=9}           /* bolts */
   else if(c<1.42){goal=V3(-.62,.74,.84);face=V3(-1,-.10,-.35);k=6;rate=12}      /* doubles back */
   else{goal=hole.clone();goal.x+=.006*Math.sin(t*2.1);face=V3(-1,.015*Math.sin(t*1.3),.10+.05*Math.sin(t*.8));k=c<2.5?7:9;rate=9}}
  else if(focus===0){goal=V3(-.955+.045*Math.sin(t*.5),.665+.022*Math.sin(t*.9),.44+.03*Math.sin(t*.37));face=V3(-1,.05*Math.sin(t*.7),.14*Math.sin(t*.43));k=1.8;rate=2.2}
  else if(act.uhu>.1||act.shark>.1){goal=hole.clone();goal.y-=.03;goal.x+=.03*Math.sin(t*.7);face=V3(-1,.02*Math.sin(t),.10);k=2.2}
  else{goal=home;face=V3(Math.cos(id),.10*Math.sin(t*.5),-.32*Math.sin(id)).multiplyScalar(1);if(on&&c>=14)k=2.6}
  s.go(goal,face,dt,k,rate);const sp=s.v.length();ph+=dt*(5+sp*17);u.uW.value=ph;const inn=(on&&c>1.9&&c<14)||(focus===0&&c>=14);u.uSw.value=(inn?.05:.10)+Math.min(.42,sp*.55);u.uBd.value=clamp(-s.turn*.30,-.9,.9);u.uFl.value=inn?.016:.034;s.place(clamp(-s.turn*.05,-.25,.25)+.03*Math.sin(t*1.1));
  /* the front spine rises on the word, then the small one slides in behind it */
  const g1=on?ss(cue[2]-.95,cue[2]-.62,c)*(1-ss(13.3,13.9,c)):0,g2=on?ss(cue[2]+.72,cue[2]+.98,c)*(1-ss(12.9,13.3,c)):0;e1+=(Math.max(g1,.06+.05*Math.sin(t*.7))-e1)*Math.min(1,dt*22);e2+=(g2-e2)*Math.min(1,dt*26);
  a1.rotation.z=1.42*(1-e1)+(e1>.9?.010*Math.sin(t*17)*(1-g2):0);a2.rotation.z=mix(1.50,.20,e2);m1.emissiveIntensity=.55*Math.exp(-Math.pow((c-cue[2]+.35)/.55,2));m2.emissiveIntensity=.9*Math.exp(-Math.pow((c-cue[2]-1.15)/.55,2));
  const pt=(g,l,f,o)=>{const an=g.rotation.z,y=l*f;mp[o*3]=g.position.x-Math.sin(an)*y;mp[o*3+1]=g.position.y+Math.cos(an)*y;mp[o*3+2]=0};for(let i=0;i<6;i++){const f=i/5;pt(a1,L1,.02+f*.86,i);pt(a2,.080,.02+f*.96,6+i);const o=(12+i)*3;mp[o]=mix(a2.position.x,q.sp3[0],.35+.65*(1-f*.2));mp[o+1]=mix(q.sp3[1],a2.position.y,.3)-.004+f*.012*e1;mp[o+2]=0}mg.attributes.position.needsUpdate=true;
  for(const h of P){h.rotation.set(0,h.s*(-.42-.38*Math.sin(ph*1.5)),h.s*0+.12*Math.sin(ph*1.5+1))}for(const e of ey)look(e,V3(.30+.35*noise1(t*.8,e.k*3),.10+.30*noise1(t*.7,5+e.k),e.k))})
}

/* ---------- uhu, the spectacled parrotfish ---------- */
let uhuS;const BITES=[1.02,1.58,2.12],SCAR={value:[0,1,2,3].map(()=>new T.Vector4(0,-9,0,0))};
function buildUhu(map){
 const G=new T.Group();scene.add(G);const q=M.uhu,S=.80,s=uhuS=new Swimmer(G,S,[-.40,0]),u={uW:{value:0},uSw:{value:.2},uBd:{value:0},uFl:{value:.012}},cue=D.cues.uhu.map(c=>c+VOICE);if(BITES.length<4)BITES.push(cue[1]-.42);
 fishBody('uhu',u,{roughness:.46,clearcoat:.18,clearcoatRoughness:.35},{normal:bump(.016),emit:'totalEmissiveRadiance+=diffuseColor.rgb*.07;',rays:30,web:'.80'},map,G);
 const P=pecs('uhu',q.pec,{},G,14);for(const k of[-1,1]){const e=eye(.0200,0x2b5fae,0x0c1c2c,.66,1.02);e.position.set(q.eye[0],q.eye[1],k*(q.eye[2]-.0075));look(e,V3(.22,.05,k));G.add(e)}
 const bm=()=>patch(new T.MeshPhysicalMaterial({vertexColors:true,roughness:.26,clearcoat:.5,side:T.DoubleSide}),{key:'beak',noAO:true,an:true}),up=new T.Mesh(geo('beak_up'),bm()),lo=new T.Mesh(geo('beak_lo'),bm()),jaw=new T.Group(),mth=new T.Group();mth.position.set(-.0180,-.0262,0);mth.rotation.z=-.44;G.add(mth);up.position.set(0,.0006,0);jaw.position.set(-.032,-.003,0);lo.position.set(.032,.0024,0);jaw.add(lo);mth.add(up,jaw);
 const inside=new T.Mesh(new T.SphereGeometry(.0175,16,12),new T.MeshStandardMaterial({color:0x1c090c,roughness:.8}));inside.scale.set(1.0,.55,1.0);mth.add(inside);
 /* blue lips round the beak */
 const lm=new T.MeshPhysicalMaterial({color:0x1f78e6,roughness:.42,clearcoat:.3}),lp=(s,g,o)=>{const cv=new T.CatmullRomCurve3([-1.5,-1.0,-.5,0,.5,1.,1.5].map(a=>V3(-.0075-.010*(1-Math.cos(a)),s*Math.cos(a)*.0170,Math.sin(a)*.0225))),m=new T.Mesh(new T.TubeGeometry(cv,28,.0050,10),lm);m.position.copy(o);g.add(m)};lp(1,mth,V3(0,.0030,0));lp(-1,jaw,V3(.032,.0010,0));
 const B=V3(...M.bite.p),spots=[[0,0,0],[-.004,.034,.030],[.002,-.030,.026],[-.002,.012,-.034]].map(o=>B.clone().add(V3(...o)));let ph=0,last=-1;
 updaters.push((t,dt)=>{const c=clock.uhu,on=c<16.5;let goal,face,k=1.7,rate=2.4,open=.10+.06*Math.sin(t*1.3),hit=0;
  /* resting pattern: drift near the coral head, with an easy nibble now and then */
  const cyc=(t*.075)%1,peck=on?0:ss(.60,.70,cyc)*(1-ss(.84,.92,cyc)),id=t*.31;const free=V3(-.16+.20*Math.sin(id),1.30+.05*Math.sin(t*.47),.46+.14*Math.cos(id*1.3)),stand=(o,b)=>{const f=V3(.985,-.17,-.06).normalize();return[o.clone().addScaledVector(f,-(.40*S+b)),f]};
  if(on&&c>.15&&c<cue[1]+.25){let i=BITES.findIndex(b=>c<b+.20);if(i<0)i=3;const b=BITES[i],d=c-b,ln=Math.exp(-Math.pow(d/(d<0?.13:.10),2));const[p,f]=stand(spots[i],.105*(1-ln));goal=p;face=f;k=c<.75?5.5:15;rate=9;open=.95*ss(-.42,-.12,d)*(1-ss(-.05,.02,d));hit=Math.exp(-Math.pow((d-.02)/.07,2))}
  else if(on&&c<15){const a=ss(cue[1]+.25,cue[1]+2.2,c);goal=V3(mix(-.12,-.06,a),1.265+.012*Math.sin(t*1.1),mix(.26,.34,a));face=V3(1,mix(-.05,.05,a),mix(-.05,.20,a));k=1.9;rate=2.2;open=.10+.28*Math.max(0,Math.sin(t*7.5))*ss(cue[1]+.6,cue[1]+1.2,c)*(1-ss(cue[2]-1.4,cue[2]-1,c))}
  else if(focus===1){goal=V3(-.06+.04*Math.sin(t*.5),1.262+.018*Math.sin(t*.8),.33+.03*Math.sin(t*.4));face=V3(1,.05*Math.sin(t*.6),.18+.10*Math.sin(t*.35))}
  else if(focus===7){const k0=D.cues.worm[2]+VOICE-.42,cw=clock.worm,x=ss(k0,k0+1.7,cw);goal=V3(mix(-.55,2.0,x),mix(1.91,1.95,x),mix(.60,.57,x));if(cw>k0+2.4)goal=V3(.05,1.60,-.95);face=cw>k0+2.4?V3(-1,0,-.2):V3(1,.03,-.12);k=cw>k0&&cw<k0+2.4?6.5:1.8;rate=5}
  else if(focus===4||focus===6||focus===5){goal=V3(.42+.10*Math.sin(id),1.24+.04*Math.sin(t*.47),.60);face=V3(.96,.05*Math.sin(t*.4),-.25)}
  else if(peck>.02){const n=Math.sin(cyc*6.283*36),[p,f]=stand(spots[1],mix(.24,.075-.05*Math.max(0,n),peck));goal=p;face=f;k=3;open=.25+.5*Math.max(0,-n)}
  else{goal=free;face=V3(.96,.05*Math.sin(t*.4),-.30*Math.sin(id*1.3+.6))}
  s.go(goal,face,dt,k,rate);const sp=s.v.length();ph+=dt*(3.2+sp*9);u.uW.value=ph;u.uSw.value=.045+Math.min(.22,sp*.20)+hit*.10;u.uBd.value=clamp(-s.turn*.28,-.8,.8);s.place(clamp(-s.turn*.05,-.2,.2));jaw.rotation.z=-open*.30;up.rotation.z=open*.10;
  for(const h of P){const f=Math.sin(ph*1.7+.4);h.rotation.set(h.s*(-.25),h.s*(-.55-.50*f),.18+.42*Math.cos(ph*1.7+.4))}
  /* scars and crumbs where it bites */
  if(on)for(let i=0;i<4;i++){if(c>=BITES[i]&&c-dt<BITES[i]){SCAR.value[i].set(spots[i].x,spots[i].y,spots[i].z,1);crumbs(spots[i],26,i)}}else for(const v of SCAR.value)v.w=Math.max(0,v.w-dt*.10);
  if(on)for(let i=0;i<4;i++)if(c<BITES[i])SCAR.value[i].w=Math.max(0,SCAR.value[i].w-dt*2);
  const a=cue[2]-1.75;SANDY.on=on&&c>a&&c<a+2.0;SANDY.p=s.at(q.vent[0]-.02,q.vent[1]-.012,0);SANDY.v=s.f.clone().multiplyScalar(-.13);const mo=s.at(.02,q.mouth[1],0);DUCK.value.set(mo.x,mo.y,mo.z,act.uhu)})
}
let dust=()=>{};
const SANDY={on:false,p:V3(0,0,0),v:V3(0,0,0)};
/* ---------- sand: soft clouds and falling grains ---------- */
let crumbs=()=>{};
function buildSand(puff){
 const n=coarse?56:72,q=new T.PlaneGeometry(1,1),g=new T.InstancedBufferGeometry();g.index=q.index;g.setAttribute('position',q.attributes.position);g.setAttribute('uv',q.attributes.uv);const A=new Float32Array(n*4),B=new Float32Array(n*4),ia=new T.InstancedBufferAttribute(A,4).setUsage(T.DynamicDrawUsage),ib=new T.InstancedBufferAttribute(B,4).setUsage(T.DynamicDrawUsage);g.setAttribute('iA',ia);g.setAttribute('iB',ib);g.instanceCount=n;
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,uniforms:{tP:{value:puff},uKey:U.uKey},vertexShader:'attribute vec4 iA,iB;varying vec2 vU,vL;varying vec4 vB;varying vec3 vK;uniform vec3 uKey;void main(){vB=iB;vL=position.xy*2.;float c=cos(iB.y),s=sin(iB.y);vec4 mv=viewMatrix*vec4(iA.xyz,1.);mv.xy+=mat2(c,s,-s,c)*position.xy*iA.w;gl_Position=projectionMatrix*mv;vU=(uv+vec2(mod(iB.z,2.),floor(iB.z/2.)))*.5;vK=mat3(viewMatrix)*uKey;}',
  fragmentShader:'uniform sampler2D tP;varying vec2 vU,vL;varying vec4 vB;varying vec3 vK;void main(){vec4 t=texture2D(tP,vU);float er=vB.x*.62;float st=step(vB.w,0.);float d=smoothstep(er,er+.55,t.a)*abs(vB.w)*smoothstep(1.,.3,length(vL));if(d<.004)discard;vec2 nn=t.rg*2.-1.;float c=cos(vB.y),s=sin(vB.y);nn=mat2(c,s,-s,c)*nn;vec3 N=normalize(vec3(nn,.8));float k=max(0.,dot(N,normalize(vK))*.7+.3);vec3 o=mix(vec3(.93,.86,.72),vec3(.74,.88,.92),st)*(k*1.25+.28)*mix(.8,1.12,t.b);gl_FragColor=vec4(o*d,d);}'});
 const me=new T.Mesh(g,m);me.frustumCulled=false;me.renderOrder=5;scene.add(me);const md=m.clone();md.uniforms.tP.value=puff;md.uniforms.uKey=U.uKey;md.colorWrite=false;md.depthWrite=true;md.fragmentShader=m.fragmentShader.replace('d<.004','d<.16');const mz=new T.Mesh(g,md);mz.frustumCulled=false;mz.renderOrder=8;scene.add(mz);
 const pf=Array.from({length:n},()=>({a:9,l:1,p:V3(0,-9,0),v:V3(0,0,0),s:.1,k:0,r:0,o:0})),gn=coarse?200:320,gr=Array.from({length:gn},()=>({a:9,l:1,p:V3(0,-9,0),v:V3(0,0,0),s:1}));let pi=0,gi=0,acc=0,ac2=0;const R=Math.random;
 const pu=(p,v,s,l,o,g=.050)=>{const f=pf[pi=(pi+1)%n];f.a=0;f.g=g;f.l=l;f.p.copy(p);f.v.copy(v);f.s=s;f.k=R()*4|0;f.r=R()*6.28;f.o=o},grain=(p,v,l,s)=>{const f=gr[gi=(gi+1)%gn];f.a=0;f.l=l;f.p.copy(p);f.v.copy(v);f.s=s};
 crumbs=(p,k)=>{for(let i=0;i<k;i++)grain(p.clone().add(V3((R()-.7)*.02,(R()-.5)*.03,(R()-.5)*.04)),V3(-.10-.22*R(),.02+.16*(R()-.4),(R()-.35)*.30),1.6+1.6*R(),.7+1.1*R());for(let i=0;i<3;i++)pu(p.clone().add(V3(-.01,-.012,.02)),V3(-.03-.05*R(),-.03,.02+(R()-.3)*.06),.030+.02*R(),1.3,.26)};
 steam=(p,h)=>pu(p.clone(),V3((R()-.5)*.10,.20+.22*R(),(R()-.5)*.08),.050+.045*R(),2.2+1.3*R(),.20*h,-.10);
 dust=(p,k)=>{for(let i=0;i<k;i++)pu(p.clone().add(V3((R()-.5)*.14,.01,(R()-.5)*.10)),V3((R()-.5)*.10,.03+.03*R(),(R()-.3)*.10),.07+.05*R(),2.4+R(),.34)};
 const pg=new T.BufferGeometry(),pp=new Float32Array(gn*3),pa=new Float32Array(gn*2);pg.setAttribute('position',new T.BufferAttribute(pp,3).setUsage(T.DynamicDrawUsage));pg.setAttribute('q',new T.BufferAttribute(pa,2).setUsage(T.DynamicDrawUsage));
 const pm=new T.ShaderMaterial({transparent:true,depthWrite:true,uniforms:{uH:res},vertexShader:'attribute vec2 q;uniform float uH;varying float a;void main(){vec4 v=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*v;a=q.y;gl_PointSize=clamp(q.x*.0050*uH*2./-v.z,1.,14.);}',fragmentShader:'varying float a;void main(){vec2 p=gl_PointCoord*2.-1.;float d=dot(p,p);if(d>1.)discard;gl_FragColor=vec4(vec3(1.,.95,.84)*(1.05-.5*(p.y+p.x*.4)),a*smoothstep(1.,.55,d));}'});const pt=new T.Points(pg,pm);pt.frustumCulled=false;pt.renderOrder=6;scene.add(pt);
 updaters.push((t,dt)=>{if(SANDY.on){acc+=dt*27;ac2+=dt*(coarse?80:120);while(acc>1){acc--;pu(SANDY.p.clone().add(V3((R()-.5)*.016,(R()-.5)*.012,(R()-.5)*.016)),SANDY.v.clone().add(V3((R()-.5)*.09,-.20-.22*R(),(R()-.5)*.08)),.028+.026*R(),3.4+1.8*R(),.34+.20*R())}while(ac2>1){ac2--;grain(SANDY.p.clone(),SANDY.v.clone().multiplyScalar(.5+.8*R()).add(V3((R()-.5)*.07,-.10-.16*R(),(R()-.5)*.07)),3+2*R(),.5+.8*R())}}
  for(let i=0;i<n;i++){const f=pf[i];f.a+=dt;const x=f.a/f.l;if(x<1){f.v.multiplyScalar(Math.exp(-dt*1.25));f.v.y-=dt*(f.g??.05);f.v.x+=dt*.012*Math.sin(t*1.7+i);f.p.addScaledVector(f.v,dt)}A[i*4]=f.p.x;A[i*4+1]=x<1?f.p.y:-9;A[i*4+2]=f.p.z;A[i*4+3]=f.s*(1+5.2*Math.pow(Math.min(1,x),.62));B[i*4]=x;B[i*4+1]=f.r+x*(i%2?1.1:-1.1);B[i*4+2]=f.k;B[i*4+3]=f.o*ss(0,f.g<0?.16:.04,x)*(1-ss(.22,1,x))/(1+.9*x)*(f.g<0?-1:1)}ia.needsUpdate=ib.needsUpdate=true;
  for(let i=0;i<gn;i++){const f=gr[i];f.a+=dt;const x=f.a/f.l;if(x<1){f.v.x*=Math.exp(-dt*1.6);f.v.z*=Math.exp(-dt*1.6);f.v.y+=(-.20-.12*(i%5)/5-f.v.y)*Math.min(1,dt*1.8);f.p.addScaledVector(f.v,dt);f.p.x+=dt*.02*Math.sin(t*2.3+i)}pp[i*3]=f.p.x;pp[i*3+1]=x<1?f.p.y:-9;pp[i*3+2]=f.p.z;pa[i*2]=f.s;pa[i*2+1]=x<1?(1-ss(.7,1,x))*.95:0}pg.attributes.position.needsUpdate=pg.attributes.q.needsUpdate=true})
}
/* ---------- whitetip reef shark, asleep on the sand ---------- */
const sandAt=(x,z)=>{const g=M.sand,u=clamp((x-g.x0)/(g.x1-g.x0),0,.999)*(g.nx-1),v=clamp((z-g.z0)/(g.z1-g.z0),0,.999)*(g.nz-1),i=u|0,j=v|0,a=u-i,b=v-j;return mix(mix(g.h[j][i],g.h[j][i+1],a),mix(g.h[j+1][i],g.h[j+1][i+1],a),b)};
function buildShark(X){
 const G=new T.Group();G.matrixAutoUpdate=false;scene.add(G);const q=M.shark,S=1.80,u={tD:{value:X.detail},uB:{value:0},uJ:{value:0},uBd:{value:.16},uTl:{value:0},uF:{value:V3(-.9,0,.436)},uSp:{value:q.spots.map(s=>new T.Vector4(...s))}};
 const v=`{vec3 p=transformedP;float s=max(0.,-p.x);p.z+=sign(p.z)*aX.z*(.0015+.0072*uB);p.y-=aX.y*uJ*.0105;p.x-=aX.y*uJ*.002;float a=2.*uBd*s+3.*uTl*s*s,c=cos(a),n=sin(a);p.z+=uBd*s*s+uTl*s*s*s;p.x+=.5*uBd*uBd*s*s*s;transformedP=p;objectNormal=vec3(objectNormal.x*c+objectNormal.z*n,objectNormal.y,objectNormal.z*c-objectNormal.x*n);}`;
 mesh(geo('shark'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.50,clearcoat:.22,clearcoatRoughness:.45}),{key:'shark',an:true,uniforms:u,rest:true,vpars:'uniform float uB,uJ,uBd,uTl;',v,fpars:'uniform sampler2D tD;uniform float uB,uJ;uniform vec3 uF;uniform vec4 uSp[16];float gS,gD;',
  color:`{float s=-vOP.x,az=abs(vOP.z);vec2 q0=vOP.z>0.?vOP.xy:vOP.xy+3.3;float n0=texture2D(tD,q0*3.1).b,n1=texture2D(tD,vec2(q0.x*11.,vOP.y*11.+vOP.z*7.)).b;diffuseColor.rgb*=mix(.86,1.12,smoothstep(.3,.7,n0))*mix(.90,1.08,n1);
   for(int i=0;i<16;i++){vec3 d=vec3(vOP.x-uSp[i].x,vOP.y-uSp[i].y,0.);if(vOP.z*uSp[i].w>0.)diffuseColor.rgb*=1.-.55*smoothstep(uSp[i].z,uSp[i].z*.45,length(d)+(n1-.5)*.004);}
   diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.93,.94,.95),smoothstep(.42,.58,vX.x+(n1-.5)*.35));
   float w=.0013+.0019*uB;gS=0.;gD=0.;for(int i=0;i<5;i++){float yy=vOP.y+.0035-.0008*float(i),d=s-(.0990+.0112*float(i)+.12*yy+5.5*yy*yy);float L=smoothstep(.0255-.0011*float(i),.0170-.0011*float(i),abs(yy))*smoothstep(.022,.034,az);gS=max(gS,L*smoothstep(w,w*.3,abs(d)));gD+=L*d/.0035*exp(-d*d/.0000105);}
   diffuseColor.rgb*=1.-.16*clamp(gD,0.,1.);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.034,.011,.011)*(1.+uB*.9),gS);
   float ym=-.0165-.0040*cos((s-.03)*30.)+.10*max(0.,s-.055)-uJ*.0045;float mo=smoothstep(.0205,.0265,s)*smoothstep(.0815,.0760,s)*smoothstep(.0012+uJ*.0042,.0004+uJ*.0030,abs(vOP.y-ym));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.060,.020,.020),mo*.95);
   float no=length(vec3(vOP.x+.0185,vOP.y+.0128,az-.0245));diffuseColor.rgb*=1.-.8*smoothstep(.0036,.0018,no);float ey=length(vec3((vOP.x+.0535)*.85,vOP.y-.0100,(az-.0500)));diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*1.35+.02,smoothstep(.0125,.0100,ey)*smoothstep(.0080,.0095,ey));}`,
  normal:'normal=normalize(normal+mat3(viewMatrix)*uF*gD*.55);float sk=texture2D(tD,vOP.xy*17.+vOP.z*9.).b;normal=normalize(normal+vec3(dFdx(sk),dFdy(sk),0.)*.9);',rough:'roughnessFactor=mix(roughnessFactor,.85,gS);',emit:'totalEmissiveRadiance+=diffuseColor.rgb*.05;'},G);
 const em=new T.MeshPhysicalMaterial({color:0xffffff,roughness:.05,clearcoat:1,envMapIntensity:1.6});em.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vG;').replace('#include <begin_vertex>','#include <begin_vertex>\nvG=normalize(position);');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vG;').replace('#include <color_fragment>','vec3 g=normalize(vG);float r=length(g.xy),pu=length(g.xy*vec2(5.6,1.55));vec3 c=mix(vec3(.52,.56,.42),vec3(.20,.22,.17),smoothstep(.2,.72,r))*(.85+.15*sin(atan(g.y,g.x)*37.));c=mix(vec3(.004),c,smoothstep(.78,.98,pu));c=mix(c,vec3(.02),smoothstep(.70,.80,r));diffuseColor.rgb=c;')};
 for(const k of[-1,1]){const e=new T.Mesh(new T.SphereGeometry(.0083,28,20),em);e.scale.set(1.12,.86,.68);e.position.set(q.eye[0],q.eye[1],k*(q.eye[2]-.0029));{const z=V3(.30,.10,k).normalize(),x=Y.clone().cross(z).normalize();e.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x,z.clone().cross(x),z))}G.add(e)}
 /* where it lies: chin at the front, tail under the arch */
 const f0=V3(-.900,-.018,.436).normalize(),head=V3(-.40,0,1.17),hs=[.10,.25,.40,.55].map(s=>{const p=head.clone().addScaledVector(f0,-s*S);return sandAt(p.x,p.z)}),y0=hs.reduce((a,b)=>a+b)/4+.0490*S;
 /* water drawn in at the mouth and pushed out through the gills */
 const n=coarse?120:170,pp=new Float32Array(n*3),pq=new Float32Array(n*2),pg=new T.BufferGeometry();pg.setAttribute('position',new T.BufferAttribute(pp,3).setUsage(T.DynamicDrawUsage));pg.setAttribute('q',new T.BufferAttribute(pq,2).setUsage(T.DynamicDrawUsage));const W=Array.from({length:n},(_,i)=>({r:Math.random(),a:Math.random(),b:Math.random(),c:Math.random(),i:i%5,s:i%2?1:-1}));
 const pm=new T.ShaderMaterial({transparent:true,depthWrite:true,uniforms:{uH:res},vertexShader:'attribute vec2 q;uniform float uH;varying float a;void main(){vec4 v=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*v;a=q.y;gl_PointSize=clamp(q.x*.0165*uH*2./-v.z,1.,30.);}',fragmentShader:'varying float a;void main(){vec2 p=gl_PointCoord*2.-1.;float d=length(p);if(d>1.)discard;float k=pow(1.-d,1.4),c0=smoothstep(.42,.10,d);float al=a*clamp(k*.60+c0,0.,1.);if(al<.05)discard;gl_FragColor=vec4(mix(vec3(.10,.66,.82),vec3(.92,1.,1.),c0),al);}'}),pt=new T.Points(pg,pm);pt.frustumCulled=false;pt.renderOrder=6;scene.add(pt);let fl=0,br=0,did=false;
 updaters.push((t,dt)=>{const a=act.shark,c=clock.shark;if(c<dt*1.5)br=0;br+=dt*(c<14?2.35:1.25);const b=.5-.5*Math.cos(br*1.0),pu=Math.pow(b,1.4);u.uB.value=pu*mix(.42,1.,a);u.uJ.value=(1-pu)*mix(.22,1.,a);u.uTl.value=.055*Math.sin(t*.37)+.05*a*Math.sin(t*.9);u.uBd.value=.165+.010*Math.sin(t*.23);
  const lift=-.018+a*.024+.004*pu,yaw=.030*Math.sin(t*.31)+a*.05*Math.sin(t*.55),f=V3(f0.x*Math.cos(yaw)-f0.z*Math.sin(yaw),lift*1.1,f0.z*Math.cos(yaw)+f0.x*Math.sin(yaw)).normalize(),z=f.clone().cross(Y).normalize(),y=z.clone().cross(f),S2=S;G.visible=FLOW.vis>.01;G.matrix.makeBasis(f.clone().multiplyScalar(S2),y.multiplyScalar(S2),z.multiplyScalar(S2)).setPosition(head.x,y0+lift*.42*S*.5+.004*pu,head.z);G.updateMatrixWorld(true);
  if(c>.45&&c<2&&!did){did=true;for(const k of[-1,1])dust(V3(-.20,-.052,k*.10).applyMatrix4(G.matrix),5)}if(c>60)did=false;
  fl+=dt*(.16+.22*(.5+.5*Math.sin(br)))*mix(.6,1,a);const p=V3(0,0,0);for(let i=0;i<n;i++){const w=W[i],x=(fl+w.r)%1;let al,sz;
   if(x<.46){const k=x/.46,e=1-Math.pow(k,2.2);p.set(mix(-.030,.075+.15*w.a,e),mix(-.0205,-.020+.120*w.b,e),mix(.012*(w.c*2-1),.17*(w.c-.5),e)+.007*Math.sin(x*22+i)*e);al=ss(0,.18,k)*(1-ss(.93,1,k));sz=.75+.5*w.a}
   else if(x<.54){al=0;sz=1;p.set(0,-9,0)}
   else{const k=(x-.54)/.46,e=1-Math.pow(1-k,1.8);p.set(-.100-.0112*w.i-e*(.10+.16*w.a),-.004+.028*(w.b-.5)+e*(.075*(w.b-.35)+.02),w.s*(.060+e*(.055+.075*w.c))+.008*Math.sin(k*9+i)*e);al=ss(0,.08,k)*(1-ss(.55,1,k));sz=.7+.6*w.a+.4*k}
   p.applyMatrix4(G.matrix);pp[i*3]=p.x;pp[i*3+1]=p.y;pp[i*3+2]=p.z;pq[i*2]=sz;pq[i*2+1]=al*a*.95}pg.attributes.position.needsUpdate=pg.attributes.q.needsUpdate=true;pt.visible=a>.01})
}
/* ---------- honu, the green turtle ---------- */
const honuG=new T.Group();honuG.matrixAutoUpdate=false;let honuS=null;
function buildHonu(X){
 scene.add(honuG);const G=honuG,q=M.honu,S=.90,s=honuS=new Swimmer(G,S,[0,0]),u={tD:{value:X.detail},uF:{value:0},uTw:{value:0},uSp:{value:0},uR:{value:0},uNk:{value:0},uHd:{value:new T.Vector2()},uAl:{value:1}};
 const v=`{vec3 p=transformedP,n=objectNormal;float sd=p.z<0.?-1.:1.;
  if(aX.z>0.){float w=aX.z;vec2 h=uHd*w;vec3 c=vec3(.47,0.,0.),r=p-c;float cy=cos(h.x),sy=sin(h.x),cp=cos(h.y),sp=sin(h.y);r=vec3(r.x*cp-r.y*sp,r.x*sp+r.y*cp,r.z);r=vec3(r.x*cy+r.z*sy,r.y,-r.x*sy+r.z*cy);r.x+=uNk*w;p=c+r;n=vec3(n.x*cp-n.y*sp,n.x*sp+n.y*cp,n.z);n=vec3(n.x*cy+n.z*sy,n.y,-n.x*sy+n.z*cy);}
  float w=max(aX.x,aX.y);if(w>0.){bool fr=aX.x>=aX.y;vec3 c=fr?vec3(.285,-.015,.235):vec3(-.360,-.030,.140);vec3 r=vec3(p.x-c.x,p.y-c.y,p.z*sd-c.z);float e=smoothstep(0.,.22,w),th=(fr?uF*(.50+.75*w):uR*(.6+.6*w))*e,tw=(fr?uTw:uTw*.4)*w,sw=(fr?uSp:-uR*.25)*e;
   float ca=cos(tw),sa=sin(tw);r.xy=vec2(r.x*ca-r.y*sa,r.x*sa+r.y*ca);n.xy=vec2(n.x*ca-n.y*sa,n.x*sa+n.y*ca);ca=cos(sw);sa=sin(sw);float nz=n.z*sd;r.xz=vec2(r.x*ca+r.z*sa,r.z*ca-r.x*sa);vec2 m=vec2(n.x*ca+nz*sa,nz*ca-n.x*sa);n.x=m.x;nz=m.y;ca=cos(th);sa=sin(th);r.yz=vec2(r.y*ca+r.z*sa,r.z*ca-r.y*sa);m=vec2(n.y*ca+nz*sa,nz*ca-n.y*sa);n.y=m.x;n.z=m.y*sd;p=vec3(r.x+c.x,r.y+c.y,(r.z+c.z)*sd);}
  transformedP=p;objectNormal=n;}`;
 mesh(geo('honu'),new T.MeshPhysicalMaterial({map:X.honuT,roughness:.50,clearcoat:.26,clearcoatRoughness:.30}),{key:'honu',an:true,uniforms:u,rest:true,vpars:'uniform float uF,uTw,uSp,uR,uNk;uniform vec2 uHd;',v,fpars:'uniform sampler2D tD;uniform float uAl;float aM;',
  color:'{vec2 q=vOP.xz;float a=texture2D(tD,q*.62+.1).b*.62+texture2D(tD,q*2.3).b*.38,f=texture2D(tD,q*9.).b;float sh=step(vX.x+vX.y+vX.z,.004)*smoothstep(-.02,.03,vOP.y)*smoothstep(-.1,.3,vON.y);aM=sh*smoothstep(-.035,.035,uAl*.66-a);vec3 al=mix(vec3(.050,.058,.014),vec3(.17,.165,.048),smoothstep(.25,.75,f));diffuseColor.rgb=mix(diffuseColor.rgb,al,aM*.93);}',
  rough:'roughnessFactor=mix(roughnessFactor,.95,aM);',normal:bump(.020)+'{float f=texture2D(tD,vOP.xz*9.).b;normal=normalize(normal+vec3(dFdx(f),dFdy(f),0.)*aM*2.2);}',emit:'totalEmissiveRadiance+=diffuseColor.rgb*.07;'},G);
 const hd=new T.Group(),h1=new T.Matrix4(),h2=new T.Matrix4();hd.matrixAutoUpdate=false;G.add(hd);const ey=[-1,1].map(k=>{const e=eye(.0205,0x3a2413,0x0a0604,.74,1.16);e.position.set(q.eye[0],q.eye[1],k*(q.eye[2]-.0010));hd.add(e);e.k=k;return e});let ph=0,yaw=0,pit=0,al=1;
 updaters.push((t,dt)=>{const a=act.honu,c=clock.honu,on=c<16;
  const h=1-a*.85,goal=V3(-.30+h*.09*Math.sin(t*.21),2.33+(.2+.8*h)*.045*Math.sin(t*.33)+a*.03,.10+h*.06*Math.cos(t*.17)),yw=mix(-.36+.16*Math.sin(t*.13),-.46+.05*Math.sin(t*.3),a),face=V3(Math.cos(yw),mix(.05*Math.sin(t*.29),.10,a),-Math.sin(yw));s.go(goal,face,dt,1.0,1.1);
  const kick=on?Math.exp(-Math.pow((c-1.15)/.62,2)):0;ph+=dt*mix(1.15,.55,a);const st=Math.sin(ph);u.uF.value=mix(.05+.34*st,.30+.06*st,a)-kick*.95;u.uTw.value=mix(-.42*Math.cos(ph),.05,a)+kick*.55;u.uSp.value=mix(.06-.16*Math.cos(ph),.24,a);u.uR.value=mix(.14*Math.sin(ph*.8+1),.10,a);u.uNk.value=.030*a;
  yaw+=((mix(.22*noise1(t*.31),-.16+.14*Math.sin(t*.5),a))-yaw)*Math.min(1,dt*2);pit+=((mix(.12*noise1(t*.27,3),.14+.05*Math.sin(t*.7),a))-pit)*Math.min(1,dt*2);u.uHd.value.set(yaw,pit);h1.makeRotationY(yaw).multiply(h2.makeRotationZ(pit));hd.matrix.makeTranslation(.47,0,0).multiply(h2.makeTranslation(0,0,0)).multiply(h1).multiply(h2.makeTranslation(-.47+u.uNk.value,0,0));
  for(const e of ey)look(e,V3(.42+.2*noise1(t*.6,e.k),.10+.18*noise1(t*.5,4),e.k));s.place(mix(.20+.05*Math.sin(t*.27),.32+.03*Math.sin(t*.6),a));
  /* the film of algae clears as the fish graze, then slowly grows back */
  const w=on?1-.94*ss(3.2,12.2,c):1;al+=(w-al)*Math.min(1,dt*(w<al?6:.10));u.uAl.value=al})
}

/* ---------- the cleaners, and everyone else ---------- */
function buildSchool(map){
 const mk=(k,n,amp)=>{const im=new T.InstancedMesh(geo(k),patch(new T.MeshPhysicalMaterial({map,roughness:.42,clearcoat:.35,clearcoatRoughness:.3}),{key:'sch'+k,noAO:true,an:true,...(k==='tang'?{fpars:TNP,color:TNIGHT}:{}),v:`{float s=max(0.,-transformedP.x-.30),h=float(gl_InstanceID)*2.39;transformedP.z+=s*s*${amp.toFixed(2)}*sin(uT*(8.5+fract(h)*3.)+h*3.-s*3.);}`,normal:bump(.010),emit:'totalEmissiveRadiance+=diffuseColor.rgb*.05;'}),n);im.frustumCulled=false;im.castShadow=im.receiveShadow=true;im.instanceMatrix.setUsage(T.DynamicDrawUsage);scene.add(im);return im};
 const m4=new T.Matrix4(),R=i=>{const s=Math.sin(i*127.1+3.7)*43758.5453;return s-Math.floor(s)},put=(im,i,p,f,S,roll=0)=>{im.visible=FLOW.vis>.01;const x=f,z=x.clone().cross(Y).normalize(),y=z.clone().cross(x);if(roll){const c=Math.cos(roll),s=Math.sin(roll),y2=y.clone().multiplyScalar(c).addScaledVector(z,s);z.multiplyScalar(c).addScaledVector(y,-s);y.copy(y2)}m4.makeBasis(x.clone().multiplyScalar(S),y.multiplyScalar(S),z.multiplyScalar(S)).setPosition(p);im.setMatrixAt(i,m4)};
 const nt=coarse?16:20,nm=4,tang=mk('tang',nt,.55),man=mk('manini',nm,.55),sl=M.honu?M.honu.slots:[],F=[];for(let i=0;i<nt+nm;i++){const y=i<nt;F.push({im:y?tang:man,i:y?i:i-nt,S:y?.138+.030*R(i):.120+.02*R(i),home:i%5<2||!y,p:V3(R(i)*2-1,1.9,R(i+50)-.5),v:V3(0,0,0),f:V3(1,0,0),j:(i*7)%Math.max(1,sl.length),nx:R(i+9)*2,pk:R(i+77)*2,a:R(i+31)*6.283,r:i})}
 /* where a few of them wait when the tang has the stage: x y z and heading */
 const ST={2:[1.38,2.30,.02,-1],3:[.70,2.32,-.10,-1],4:[1.44,1.95,.10,-1],7:[.66,1.98,.05,1],8:[1.12,2.44,-.30,1],9:[1.56,1.70,-.12,-1]},wrap=(o,d,k)=>{o.lerp(d,k).normalize();return o};let used=new Set();LOOSE.push(...F.filter(o=>!o.home).slice(0,6));
 updaters.push((t,dt)=>{const a=act.honu,mtx=honuG.matrix,sc=V3(.10+1.12*Math.cos(t*.12),1.92+.16*Math.sin(t*.21),.05+.80*Math.sin(t*.12)),sd=V3(-1.12*Math.sin(t*.12),.12*Math.cos(t*.21),.80*Math.cos(t*.12)).normalize();if(act.idol>.02)sc.lerp(V3(1.15,1.95,-.35),act.idol);if(act.worm>.02)sc.lerp(V3(-.75,2.0,-.30),act.worm);
  for(const o of F){const clean=sl.length&&(o.home||(o.r%4===1&&a>.25+.4*R(o.r+5)));let tgt,face;
   if(clean){o.nx-=dt*(1+a*.8);if(o.nx<0){used.delete(o.j);let b=(o.j+1+Math.floor(R(o.r+Math.floor(t))*(sl.length-1)))%sl.length,k=0;while(used.has(b)&&k++<sl.length)b=(b+1)%sl.length;o.j=b;used.add(b);o.nx=2.2+2.6*R(o.r+t)}
    const q=sl[o.j],P=V3(q[0],q[1],q[2]).applyMatrix4(mtx),N=V3(q[3],q[4],q[5]).transformDirection(mtx);o.pk-=dt*mix(.9,3.1,a);if(o.pk<-1)o.pk=1.0+1.6*R(o.r+t*3);const hitp=o.pk<0?Math.sin(-o.pk*Math.PI):0,far=mix(.20+.10*Math.sin(t*.7+o.r),.050,a),d=mix(far,.004,hitp);const tg=V3(Math.cos(o.a+t*.07),0,Math.sin(o.a+t*.07));tg.addScaledVector(N,-tg.dot(N)).normalize();face=N.clone().multiplyScalar(-.72).addScaledVector(tg,.70).normalize();tgt=P.addScaledVector(N,.004).addScaledVector(face,-d);o.k=mix(2.6,6.5,Math.max(a*.6,hitp))}
   else if(ST[o.r]&&focus===5){const g=ST[o.r];tgt=V3(g[0]+.05*Math.sin(t*.4+o.r),g[1]+.03*Math.sin(t*.55+o.r*2)-.06*U.uDk.value,g[2]+.04*Math.sin(t*.3+o.r));face=V3(g[3],.08*Math.sin(t*.5+o.r),.25*Math.sin(t*.35+o.r)).normalize();o.k=mix(1.9,1.1,U.uDk.value)}
   else{const h=o.a+t*.11;tgt=sc.clone().add(V3(.34*Math.cos(o.a*3+t*.23)+.16*Math.sin(t*.5+o.r),.24*Math.sin(o.a*5+t*.31),.30*Math.sin(o.a*2+t*.27)));face=sd.clone().add(V3(0,.15*Math.sin(t*.8+o.r),.25*Math.sin(t*.6+o.r*2))).normalize();o.k=1.2}
   o.v.addScaledVector(tgt.sub(o.p),o.k*o.k*dt).multiplyScalar(Math.exp(-2*o.k*dt));const vs=o.v.length();if(vs>1.5)o.v.multiplyScalar(1.5/vs);o.p.addScaledVector(o.v,dt);
   const far_=clean?ss(.10,.5,vs):.0,d=face.clone().lerp(vs>.02?o.v.clone().normalize():face,far_).normalize();if(d.dot(o.f)<-.92)d.add(V3(-o.f.z,0,o.f.x).multiplyScalar(.6)).normalize();wrap(o.f,d,1-Math.exp(-dt*7));if(Math.abs(o.f.y)>.93){o.f.y=.93*Math.sign(o.f.y);o.f.normalize()}put(o.im,o.i,o.p,o.f,o.S,.08*Math.sin(t*1.3+o.r))}
  tang.instanceMatrix.needsUpdate=man.instanceMatrix.needsUpdate=true});
 /* small chromis hanging over the coral heads, facing the current, darting now and then */
 if(H.chromis){const n=coarse?24:34,im=mk('chromis',n,.9),C=[...Array(n)].map((_,i)=>{const c=i%2?[-.80,1.30,-.40]:[.62,1.62,-.40];return{c:V3(c[0]+(R(i)-.5)*.75,c[1]+(R(i+40)-.4)*.42,c[2]+(R(i+80)-.5)*.62),s:.052+.026*R(i+120),r:i}}),p=V3(0,0,0),f=V3(0,0,0);updaters.push(t=>{for(const o of C){const i=o.r,g=Math.floor(t*.5+R(i)*9),k=ss(0,.22,(t*.5+R(i)*9)-g),j=m=>[R(i*3+m*7.3)-.5,R(i*5+m*3.1)-.5,R(i*7+m*5.7)-.5],A=j(g),B=j(g+1);p.set(o.c.x+.20*mix(A[0],B[0],k)+.02*Math.sin(t*1.1+i),o.c.y+.12*mix(A[1],B[1],k)+.02*Math.sin(t*1.7+i*2),o.c.z+.20*mix(A[2],B[2],k));f.set(-1,.10*Math.sin(t*.9+i),.45*Math.sin(i*2.3+t*.2)).normalize();put(im,i,p,f,o.s)}im.instanceMatrix.needsUpdate=true})}
}
/* ================= the second set of subjects ================= */
let idolS=null,tangS=null,urchinG=null;
const LT={},FLOW={vis:1};
/* the yellow tang after dark: dull, blotched, with a pale line along the side */
const TNIGHT='{vec2 q=vOP.xy;vec3 ng=diffuseColor.rgb*vec3(.33,.335,.62)+vec3(.050,.046,.036);float bl=smoothstep(.36,.04,length((q-vec2(-.47,.04))*vec2(1.,1.35)));ng=mix(ng,vec3(.150,.104,.070),bl*.66);float ln=smoothstep(.0125,.0050,abs(q.y+.006-.030*sin((q.x+.24)*3.4)))*smoothstep(-.215,-.300,q.x)*smoothstep(-.80,-.66,q.x);ng=mix(ng,vec3(1.,1.02,.97),ln*uTn.y);diffuseColor.rgb=mix(diffuseColor.rgb,ng,uTn.x);}';
const TNP='uniform vec2 uTn;';
function heroFish(k,map,S,o){const G=new T.Group();scene.add(G);const q=M[k],s=new Swimmer(G,S,[-.40,0]),u={uW:{value:0},uSw:{value:.2},uBd:{value:0},uFl:{value:.02}},f=fishBody(k,u,o.mat,{...o.skin},map,G);if(o.fins)patchMore(f.f,o.fins);
 const P=pecs(k,q.pec,{},G,11),E=[-1,1].map(d=>{const e=eye(...o.eye);e.position.set(q.eye[0],q.eye[1],d*(q.eye[2]-o.sink));G.add(e);e.k=d;return e});
 s.beat=(t,dt,sw,bd,fl,pr=1.4,pa=.40)=>{const sp=s.v.length();s.ph=(s.ph||0)+dt*(o.w0+sp*o.w1);u.uW.value=s.ph;u.uSw.value=sw+Math.min(.30,sp*.40);u.uBd.value=clamp(bd-s.turn*.26,-.8,.8);u.uFl.value=fl;for(const h of P)h.rotation.set(0,h.s*(-.45-pa*Math.sin(s.ph*pr)),h.s*0+.16*Math.sin(s.ph*pr+1));for(const e of E){e.visible=FLOW.vis>.5;look(e,V3(.22+.30*noise1(t*.7,e.k*3+S),.06+.26*noise1(t*.6,5+e.k),e.k))}};return s}
/* colour added to a fin after the fact */
function patchMore(m,color){const f=m.material.onBeforeCompile,k=m.material.customProgramCacheKey();m.material.onBeforeCompile=s=>{f(s);s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',color+'\n#include <roughnessmap_fragment>').replace('uniform float uT,uVis;\n','uniform float uT,uVis;\n'+TNP)};m.material.customProgramCacheKey=()=>k+'more'}

/* ---------- Moorish idols: three together, then one ---------- */
function buildIdols(map){
 const opt={mat:{roughness:.50,clearcoat:.12,clearcoatRoughness:.4},skin:{normal:bump(.0045),emit:'totalEmissiveRadiance+=diffuseColor.rgb*.06;',rays:34,web:'.86'},eye:[.0225,0x8a6a3a,0xd8d2c0,.62,.98],sink:.0068,w0:3.0,w1:9},L=[0,1,2].map(i=>heroFish('idolH',map,[.37,.33,.34][i],opt));idolS=L[0];IDOLS.push(...L);
 const cue=D.cues.idol.map(c=>c+VOICE),st=V3(-.62,1.60,.60);
 updaters.push((t,dt)=>{const c=clock.idol,hold=focus===4,go=act.idol,leave=hold?ss(cue[1]+.1,cue[1]+4.2,c):0;
  L.forEach((s,i)=>{const a=t*.10+i*.34+.9,P=q=>V3(.05+1.34*Math.cos(q),1.60+.17*Math.sin(q*2+i)+.09*i,-.98+.38*Math.sin(q)+.06*i);let goal,face,k=1.5,rate=2;
   if(hold){const b=[V3(0,0,0),V3(-.40,.17,-.40),V3(.36,-.17,-.62)][i];goal=st.clone().add(b).add(V3(.050*Math.sin(t*.42+i),.022*Math.sin(t*.63+i*2),.04*Math.sin(t*.31+i)));face=V3(-1,.05*Math.sin(t*.5+i),.12+.16*Math.sin(t*.27+i*1.7));k=1.9;
    if(i){const d=V3(...(i===1?[-1.55,.42,-1.25]:[-1.95,.10,-1.10]));goal.addScaledVector(d,leave);face.lerp(d.clone().normalize(),Math.min(1,leave*3));k=mix(1.9,1.25,leave)}}
   else{goal=P(a);face=P(a+.03).sub(goal).normalize();if(focus===5&&goal.x>-.35){goal.x=-.35-.12*i;goal.z=-1.15;face.set(-1,.05,.25)}face.y+=.05*Math.sin(t*.6+i)}
   s.go(goal,face,dt,k,rate);s.place(.05*Math.sin(t*.9+i)+clamp(-s.turn*.06,-.25,.25));s.beat(t,dt,.050,.10*Math.sin(t*.33+i*2),.014,1.25,.34)})})}

/* ---------- yellow tangs, and the night ---------- */
function buildTang(map){
 const s=tangS=heroFish('tangH',map,.235,{mat:{roughness:.55,clearcoat:.10,clearcoatRoughness:.5},skin:{normal:bump(.0050),emit:'totalEmissiveRadiance+=diffuseColor.rgb*.05;',color:TNIGHT,fpars:TNP,rays:46,web:'.80'},fins:TNIGHT,eye:[.0270,0x2b1a06,0x120b04,.70,1.02],sink:.0090,w0:4.2,w1:14}),cue=D.cues.tang.map(c=>c+VOICE);
 let n=0,c1=0,c2=0;const day=new T.Color(0xfff4de),moon=new T.Color(0x8fb6ff),lampD=new T.Color(0xfff4e2),lampN=new T.Color(0xb9d2ff);
 updaters.push((t,dt)=>{const c=clock.tang,on=focus===5&&c<30,w=(a,b,e,f)=>on?ss(a,b,c)*(1-ss(e,f,c)):0,ap=(v,g,r)=>v+(g-v)*(1-Math.exp(-dt*r));
  n=ap(n,w(cue[1]-.5,cue[1]+1.5,12.6,15.0),6);c1=ap(c1,w(cue[1]+.6,cue[1]+2.9,13.0,15.2),5);c2=ap(c2,w(cue[1]+3.0,cue[1]+4.3,12.8,14.4),5);U.uDk.value=Math.max(n,.58*(FLOW.heat||0));U.uTn.value.set(c1,c2);U.uCa.value=mix(1,.22,n);
  const h=FLOW.heat||0;LT.key.intensity=mix(640,104,n)*(1-.62*h);LT.key.color.copy(day).lerp(moon,n);LT.rim.intensity=mix(2.2,.95,n);LT.rim2.intensity=mix(1.1,.35,n);LT.hemi.intensity=mix(.92,.22,n)*(1-.5*h);scene.environmentIntensity=mix(.50,.15,n)*(1-.55*h);lamp.color.copy(lampD).lerp(lampN,n);if(n>.001)lamp.intensity*=mix(1,1.25,n);scene.fog.color.setHex(0x2f9fc0).multiplyScalar(mix(1,.13,n));
  let goal,face,k=1.4,rate=2.2;const a=t*.12+2.2,sc=V3(.10+1.12*Math.cos(a),2.02+.10*Math.sin(t*.21),.05+.80*Math.sin(a));
  if(focus===5){goal=V3(.98+.035*Math.sin(t*.45),2.13-.055*n+.018*Math.sin(t*.7),.44+.03*Math.sin(t*.33));face=V3(-1,.05*Math.sin(t*.55),.10+mix(.16,.05,n)*Math.sin(t*.36));k=mix(1.9,1.2,n)}
  else{goal=sc;face=V3(-1.12*Math.sin(a),.10*Math.sin(t*.8),.80*Math.cos(a)).normalize()}
  s.go(goal,face,dt,k,rate);s.place(clamp(-s.turn*.06,-.25,.25)+.03*Math.sin(t*.9));s.beat(t,dt,mix(.055,.030,n),.05*Math.sin(t*.4),.020,1.5,mix(.42,.20,n))})}

/* ---------- the slate pencil urchin and its chalk line ---------- */
function buildUrchin(tD){
 const W=M.write,S=W.s,G=urchinG=new T.Group(),cue=D.cues.urchin.map(c=>c+VOICE);scene.add(G);const skin=()=>new T.MeshPhysicalMaterial({vertexColors:true,roughness:.50,clearcoat:.12,clearcoatRoughness:.5,sheen:.2,sheenColor:new T.Color(1,.6,.5)}),grain={uniforms:{tD:{value:tD}},fpars:TRI,normal:'{vec3 w3=pow(abs(normalize(vON)),vec3(4.));w3/=w3.x+w3.y+w3.z;vec3 dn=vec3(0.);float dh=0.;tri(vOP*3.4,w3,dn,dh,1.);normal=normalize(normal+mat3(viewMatrix)*dn*.75);}',emit:'totalEmissiveRadiance+=diffuseColor.rgb*.06;'};
 const um={value:0},b=mesh(geo('urchinH'),skin(),{...grain,key:'urH',rest:true,uniforms:{...grain.uniforms,uM:um},vpars:'uniform float uM;',v:'{float w=aX.x,f=aX.y*6.283;transformedP+=w*(.026+.030*uM)*vec3(sin(uT*(.8+1.5*uM)+f*3.),sin(uT*.6+f*2.),cos(uT*(.7+1.3*uM)+f*2.6));}'},G);b.scale.setScalar(S);
 const pen=mesh(geo('spineW'),skin(),{...grain,key:'pen',rest:true},scene),up={value:0},fade={value:0};
 const ch=new T.Mesh(geo('chalk'),patch(new T.MeshStandardMaterial({vertexColors:true,roughness:.95,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-4}),{key:'chalk',noAO:true,uniforms:{tD:{value:tD},uP:up,uF:fade},vpars:'varying vec2 vQ;',v:'vQ=uv;',fpars:'uniform sampler2D tD;uniform float uP,uF;varying vec2 vQ;',color:'{if(vQ.x>uP)discard;float h=texture2D(tD,vWP.xz*7.3).b,h2=texture2D(tD,vWP.xz*23.).b,e=1.-abs(vQ.y*2.-1.);float h3=texture2D(tD,vWP.xz*61.).b,c=smoothstep(.44,.66,h*.30+h2*.40+h3*.42+e*.20-.10);diffuseColor.a=(.10+.82*c)*smoothstep(0.,.55,e)*uF*smoothstep(uP,uP-.012,vQ.x);}'}));ch.receiveShadow=true;ch.renderOrder=1;scene.add(ch);
 const at=(A,p)=>{p=clamp(p,0,1)*(A.length-1);const i=Math.min(A.length-2,p|0),f=p-i;return V3(mix(A[i][0],A[i+1][0],f),mix(A[i][1],A[i+1][1],f),mix(A[i][2],A[i+1][2],f))};let p=0,pr=0,lift=1;const q=new T.Quaternion();
 updaters.push((t,dt)=>{const c=clock.urchin,on=focus===6||c<16,wr=on?ss(0,1,clamp((c-cue[0]-.25)/(cue[1]+4.9-cue[0]),0,1)):0,go=on?wr*.985:0;pr=p;p+=(go-p)*(1-Math.exp(-dt*(on?9:.9)));if(on)up.value=Math.max(c<1?0:up.value,p);fade.value+=((on?1:0)-fade.value)*(1-Math.exp(-dt*(on?8:.5)));if(!on&&fade.value<.01)up.value=0;
  const v=Math.abs(p-pr)/Math.max(dt,1e-4);um.value+=(Math.min(1,v*5)-um.value)*Math.min(1,dt*4);const B=at(W.body,p),tip=at(W.tip,p);const g=FLOW.g??1;G.visible=pen.visible=g>.02;G.position.set(B.x+.004*Math.sin(t*.5),B.y+S*.24+.0015*Math.sin(t*2.1),B.z);G.rotation.set(.05*Math.sin(t*.4),p*3.2+.05*Math.sin(t*.3),.04*Math.sin(t*.5+1));G.scale.setScalar(g);
  /* the tip rides the line while it writes and lifts away before and after */
  const wl=on&&c>cue[0]-.2&&wr<.999?0:1;lift+=(wl-lift)*(1-Math.exp(-dt*5));const from=G.position.clone().add(V3(.012,-.006,.026)),to=tip.clone().add(V3(.02*lift,.050*lift+.0015,.012*lift)),d=to.sub(from),l=d.length();q.setFromUnitVectors(Y,d.normalize());pen.position.copy(from);pen.quaternion.copy(q);pen.scale.set(S,l*g,S).multiplyScalar(1);if(g<1)pen.scale.multiplyScalar(g);pen.updateMatrixWorld()})}

/* ---------- Christmas tree worms ---------- */
function buildWorms(){
 const ey={value:0},sn={value:new T.Vector3(0,0,0)},fold='float r=gl_InstanceID==0?uSn.x:gl_InstanceID==1?uSn.y:uSn.z;float r1=smoothstep(0.,.55,r),r2=smoothstep(.04,1.,r);vec3 dn=uDn[gl_InstanceID];',dn={value:M.wormN.map(a=>V3(...a))},cue=D.cues.worm.map(c=>c+VOICE);
 const m=new T.MeshStandardMaterial({vertexColors:true,roughness:.55,side:T.DoubleSide});m.alphaToCoverage=true;
 planted('wormH',m,{uniforms:{uSn:sn,uDn:dn},vpars:'uniform vec3 uSn,uDn[3];varying vec2 vQ;',move:fold+'vQ=uv;lp.xz+=aX.x*(.020+.020*aX.y)*vec2(sin(uT*1.6+aX.y*31.+iT.w*20.),cos(uT*1.3+aX.y*27.+iT.w*9.));float ax=lp.x<0.?-.27:.27;lp.x=ax+(lp.x-ax)*mix(1.,.20,r1);lp.z*=mix(1.,.20,r1);lp.y+=aX.x*.10*r1;lp.x*=mix(1.,.40,r1);lp=mix(lp,dn*.36+lp*.03,r2);',fpars:'varying vec2 vQ;',
  /* each branch is itself a feather: a midrib with fine side hairs */
  color:'diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.93,.92,.88),vX.z*.80);{float e=abs(vQ.y*2.-1.),rib=smoothstep(.34,.20,e),hr=abs(fract(vQ.x*15.+e*.9)-.5)*2.;float a=max(rib,smoothstep(.62,.30,hr)*smoothstep(1.02,.80,e));if(vQ.x==.5&&vQ.y==.5)a=1.;a=clamp((a-.45)/max(fwidth(a),.02)+.5,0.,1.);if(a<.04)discard;diffuseColor.a=a;diffuseColor.rgb*=.80+.35*rib;}',emit:'totalEmissiveRadiance+=diffuseColor.rgb*.14;'});
 planted('wormT',new T.MeshStandardMaterial({vertexColors:true,roughness:.8}),{uniforms:{uSn:sn,uDn:dn},vpars:'uniform vec3 uSn,uDn[3];',move:fold+'if(aX.y>.5)lp.y+=mix(-.16,0.,smoothstep(.72,.98,r));',emit:'totalEmissiveRadiance+=diffuseColor.rgb*.04;'});
 planted('wormB',new T.MeshPhysicalMaterial({vertexColors:true,roughness:.42,clearcoat:.35}),{uniforms:{uSn:sn,uEy:ey,uDn:dn},vpars:'uniform vec3 uSn,uDn[3];',fpars:'uniform float uEy;',move:fold+'if(aX.x>.5)lp=mix(lp,dn*.36+lp*.03,r2);',emit:'totalEmissiveRadiance+=diffuseColor.rgb*(.06+(.25+2.2*uEy)*vX.z);'});
 const R=[0,0,0];updaters.push((t,dt)=>{const c=clock.worm,on=c<17,t0=cue[2]+.74;for(let i=0;i<3;i++){const a=t0+[0,.05,.11][i],b=a+[2.5,3.3,2.9][i],idle=!on&&focus!==7?Math.max(0,Math.sin(t*.13+i*2.1)-.985)*66:0,g=on&&c>a&&c<b?1:idle;R[i]+=(g-R[i])*(1-Math.exp(-dt*(g>R[i]?26:1.15)))}sn.value.set(...R);ey.value=on?ss(cue[1]+1.7,cue[1]+2.2,c)*(1-ss(cue[2]-.1,cue[2]+.7,c)):0})}

/* ---------- cauliflower coral, polyps out ---------- */
function buildCoral(tP){
 const op={value:0},al={value:0},cue=D.cues.coral.map(c=>c+VOICE);
 planted('cauliH',new T.MeshPhysicalMaterial({vertexColors:true,roughness:.62,sheen:.35,sheenRoughness:.5,sheenColor:new T.Color(.55,.75,.8)}),{uniforms:{tD:{value:tP},uOp:op,uAl:al},fpars:TRI+'uniform float uOp,uAl;',color:'vec3 w3=pow(abs(normalize(vLN)),vec3(5.));w3/=w3.x+w3.y+w3.z;vec3 dn=vec3(0.);float dh=0.;tri(vL*9.5,w3,dn,dh,1.);float cl=smoothstep(8.,2.,vViewPosition.z);diffuseColor.rgb*=mix(1.,mix(.70,1.22,dh*1.05),.35+.65*cl);gN=dn;gH=dh;',normal:'normal=normalize(normal+mat3(viewMatrix)*gN*.42*cl);',emit:'totalEmissiveRadiance+=diffuseColor.rgb*(.05+.10*vX.x)+vec3(.95,.52,.04)*uAl*smoothstep(.62,.22,gH)*.42;'});
 const p=planted('polyp',new T.MeshPhysicalMaterial({vertexColors:true,roughness:.32,clearcoat:.4,sheen:.5,sheenColor:new T.Color(1,.85,.7)}),{uniforms:{uOp:op,uAl:al},vpars:'uniform float uOp;',move:'{float d=fract(iT.w*3.17)*.42+smoothstep(0.,.5,distance(iP.xyz,vec3(-1.20,.30,1.28)))*.22,o=smoothstep(d,d+.34,uOp);lp=mix(vec3(lp.x*.20,lp.y*.10-.10,lp.z*.20),lp,o);float s=iT.w*6.283;lp.xz+=aX.x*aX.x*(.10+.13*o)*vec2(sin(uT*1.5+iP.x*70.+aX.y*6.283+s),cos(uT*1.25+iP.z*70.+aX.y*6.283));}',fpars:'uniform float uAl;',
  /* golden specks are the algae living in the tissue */
  color:'{float sp=smoothstep(.55,.95,sin(vL.x*3300.+vT.w*9.)*sin(vL.y*2900.)*sin(vL.z*3100.+vT.w*5.)*1.6);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.50,.30,.03),clamp((sp*.55+.30+.55*uAl)*(1.-smoothstep(.45,.95,vX.x)),0.,1.));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.20,.10,.05),vX.z*.75);}',emit:'totalEmissiveRadiance+=diffuseColor.rgb*(.12+.10*vX.x)+vec3(1.10,.62,.05)*uAl*(1.-smoothstep(.1,.85,vX.x));'});
 p.castShadow=false;p.visible=false;const n=H.i_polyp.n;p.geometry.instanceCount=coarse?Math.round(n*.62):n;
 updaters.push((t,dt)=>{const c=clock.coral,on=focus===8,g=on?ss(1.3,5.4,c):0;op.value+=(g-op.value)*(1-Math.exp(-dt*(on?8:2.6)));al.value=on?Math.exp(-Math.pow((c-cue[2]-1.1)/1.25,2))*(.85+.15*Math.sin(t*5)):0;p.visible=op.value>.012||U.uT.value<.1/* drawn once at the start, so the first tap has nothing left to prepare */})}

/* ---------- the lava: twenty years in ten seconds ---------- */
let steam=()=>{};
function buildLava(){
 const cue=D.cues.lava.map(c=>c+VOICE),lat=cap.querySelector('i');let bare=0,heat=0,gr=1,sa=0;const src=[[-1.0,1.0,.30],[-.55,.55,.40],[-1.35,.55,.45],[.45,1.02,.05],[.95,1.45,-.30],[1.45,1.20,-.10],[.12,.60,-.30],[1.62,.70,.15],[.75,.85,.18],[-.80,.40,.62]].map(a=>V3(...a)),hot=new T.Color(0xff6a22),tmp=V3(0,0,0);
 updaters.push((t,dt)=>{const c=clock.lava,on=focus===9&&c<40,ap=(v,g,r)=>v+(g-v)*(1-Math.exp(-dt*r));
  const B=on?ss(.55,1.35,c)*(1-ss(cue[1]+1.2,cue[2]+3.9,c)):0,Hh=on?ss(.7,1.5,c)*(1-ss(cue[1]-.7,cue[1]+1.7,c)):0,G=on?1-ss(.45,1.05,c)+ss(cue[1]+1.1,cue[2]+4.0,c):1;
  bare=ap(bare,B,7);heat=ap(heat,Hh,6);gr=ap(gr,clamp(G,0,1),on?9:3);U.uLv.value.set(bare,heat,gr,0);const v=on?(c<1.2?1-ss(.35,.85,c):ss(cue[2]+2.4,cue[2]+4.2,c)):1;FLOW.vis=ap(FLOW.vis,v,on?10:3);if(FLOW.vis>.995)FLOW.vis=1;U.uVis.value=FLOW.vis;FLOW.g=gr;FLOW.heat=heat;
  if(heat>.01){lamp.color.copy(hot);lamp.position.set(.10+.5*Math.sin(t*1.7),.95,1.55);lamp.intensity=heat*(5.5+.9*Math.sin(t*9.)+.6*Math.sin(t*14.3))}
  if(heat>.10&&c<cue[1]+1.6){sa+=dt*(coarse?16:26)*heat;while(sa>1){sa--;const p=src[Math.random()*src.length|0];steam(tmp.set(p.x+(Math.random()-.5)*.4,p.y+.02,p.z+(Math.random()-.5)*.25),heat);bubble(tmp,2)}}
  if(on&&c>cue[1]-.2){const y=Math.min(20,Math.max(0,Math.round(20*Math.pow(ss(cue[1]+.6,cue[2]+4.0,c),.85))));const s='Basalt, year '+y;if(lat.textContent!==s)lat.textContent=s}})}

/* ---------- bubbles ---------- */
let bubble=()=>{};
function buildBubbles(){const n=coarse?110:180,g=new T.BufferGeometry(),P=new Float32Array(n*3).fill(-9),Q=new Float32Array(n*2),L=Array.from({length:n},()=>({y:9,v:0,s:0,x:0,z:0,f:0}));let k=0;g.setAttribute('position',new T.BufferAttribute(P,3).setUsage(T.DynamicDrawUsage));g.setAttribute('q',new T.BufferAttribute(Q,2).setUsage(T.DynamicDrawUsage));
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{uH:res},vertexShader:'attribute vec2 q;uniform float uH;varying float a;void main(){vec4 v=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*v;gl_PointSize=clamp(q.x*uH*2./-v.z,1.5,40.);a=q.y;}',fragmentShader:'varying float a;void main(){vec2 p=gl_PointCoord*2.-1.;float d=length(p);if(d>1.)discard;float r=smoothstep(.62,.93,d)*smoothstep(1.,.95,d);float h=smoothstep(.34,.0,length(p-vec2(-.34,-.40)));gl_FragColor=vec4(vec3(.80,.97,1.)*(r*.85+h*1.4+.06),a*(r*.75+h*.9+.10));}'}),pt=new T.Points(g,m);pt.frustumCulled=false;pt.renderOrder=6;scene.add(pt);
 bubble=(p,c=1)=>{for(let i=0;i<c;i++){const b=L[k=(k+1)%n];b.x=p.x+(Math.random()-.5)*.03;b.y=p.y;b.z=p.z+(Math.random()-.5)*.03;b.v=.45+.55*Math.random();b.s=.005+.012*Math.pow(Math.random(),2);b.f=Math.random()*6.28}};
 updaters.push((t,dt)=>{for(let i=0;i<n;i++){const b=L[i];if(b.y<TOP){b.y+=b.v*dt;b.x+=dt*.10*Math.sin(t*7+b.f);b.z+=dt*.08*Math.cos(t*6+b.f)}const on=b.y<TOP-.02&&b.v>0&&Math.hypot(b.x,b.z)<RW-.04;P[i*3]=b.x;P[i*3+1]=on?b.y:-9;P[i*3+2]=b.z;Q[i*2]=b.s;Q[i*2+1]=on?.9*ss(TOP,TOP-.25,b.y):0}g.attributes.position.needsUpdate=g.attributes.q.needsUpdate=true})}

function buildMore(X){buildIdols(X.heroes2);buildTang(X.heroes2);buildUrchin(X.detail);buildWorms();buildCoral(X.polyp);buildBubbles();buildLava()}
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
 x.strokeStyle='#4a3515';x.lineWidth=3;x.strokeRect(14,14,996,148);x.fillStyle='#2f210c';x.textAlign='center';x.font='500 62px Newsreader, Georgia, serif';x.fillText('Hawaiian coral reef',512,86);x.font='italic 400 36px Newsreader, Georgia, serif';x.fillText('Kona coast, Hawaiʻi. Not to scale.',512,134);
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
  c+=texture2D(b1,u).rgb*.11+texture2D(b2,u).rgb*.15;vec2 v=(u-.5)*vec2(.92,1.);c*=1.-smoothstep(.36,.90,length(v))*.50;c=aces(c*1.12);{float l=dot(c,vec3(.30,.59,.11));c=max(vec3(0.),mix(vec3(l),c,1.14));}c=mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c));c+=(h(gl_FragCoord.xy+fract(uT)*91.)-.5)*.018;gl_FragColor=vec4(c*fade,1.);}`,{TAPS:coarse?14:26});
const pass=(m,rt)=>{fsq.material=m;renderer.setRenderTarget(rt);renderer.render(fsS,fsCam)};
let dpr=Math.min(devicePixelRatio||1,coarse?1.75:2),fw=0,fh=0;
/* The scene fills the screen. Every view was composed in a 4:5 box, so a 4:5 box is placed where the title, menu and
   caption leave room, and the camera shows that view inside it plus whatever lies around it, out to the screen edges.
   COMP is the part of the box that the case takes up in the opening view: left, top, right, bottom. */
const COMP=[.138,.155,.862,.848];let SW=0,SH=0,openBox=[0,0,8,10],closeBox=[0,0,8,10],box=[0,0,8,10];const aim=()=>focus<0?openBox:closeBox;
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
 const z=new T.DepthTexture(w,h,T.UnsignedIntType);R0=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,samples:4,depthTexture:z});const q=Math.ceil(w/4),e=Math.ceil(h/4),q2=Math.ceil(w/12),e2=Math.ceil(h/12);RA=new T.WebGLRenderTarget(q,e,HF);RB=new T.WebGLRenderTarget(q,e,HF);RC=new T.WebGLRenderTarget(q2,e2,HF);RD=new T.WebGLRenderTarget(q2,e2,HF);pOut.uniforms.asp.value=w/h;project()}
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
 s.phi=clamp(s.phi,.28,focus<0?1.56:1.70);s.radius=clamp(s.radius,v.move?.5:v.min,v.move?20:v.max);cam.position.setFromSpherical(s).add(v.target);{const r=Math.hypot(cam.position.x,cam.position.z),f=r<2.05?.14:-.45;if(cam.position.y<f)cam.position.y=f}cam.lookAt(v.target);project();
 const near=clamp((9-s.radius)/6,0,1);NEAR.value=near;pOut.uniforms.foc.value=s.radius;pOut.uniforms.ap.value+=((focus<0?mix(.55,1.1,near):SUBJECTS[focus].ap||1.15)-pOut.uniforms.ap.value)*Math.min(1,dt*2.5);scene.fog.near=s.radius-.7;scene.fog.far=s.radius+mix(14,9,near);if(lamp){lamp.position.copy(cam.position).lerp(v.target,.25).add(V3(.25,.35,0));lamp.intensity=near*.30*s.radius*s.radius*.55}}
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
const hit=[];{const ball=new T.IcosahedronGeometry(1,2),add=(i,r,x,y,z,ry=r,rz=r)=>{const m=new T.Mesh(ball);m.position.set(x,y,z);m.scale.set(r,ry,rz);m.updateMatrixWorld();m.userData.i=i;hit.push(m)},F=k=>{const I=H['i_'+k];return I?[...Array(I.n)].map((_,j)=>new Float32Array(bin,I.o+j*48,12)):[]};
 add(0,.27,-.95,.62,.46);add(1,.26,.06,1.22,.30);add(1,.24,-.25,1.22,.30);add(2,.30,.02,.20,.98);add(2,.26,.45,.20,.78);add(2,.26,.88,.20,.58);add(3,.50,-.30,2.36,.12);add(3,.28,.22,2.46,.30);for(let i=0;i<3;i++)add(4,.21,-.7,1.7,-.9);for(let i=0;i<7;i++)add(5,i?.105:.15,1,2.1,.4);add(6,.13,-1.1,1.1,.24);
 {const w=M.worms;add(7,.15,(w[0][0]+w[1][0]+w[2][0])/3,w[0][1]+.05,.02)}
 {const c=M.coral.p;add(8,c[3]*.98,c[0],c[1]+c[3]*.42,c[2],c[3]*.72)}
 /* any urchin leads to the urchin, any coral to the coral, and bare rock to the lava */
 for(const q of F('urchin'))add(6,q[3]*.92,q[0],q[1]+q[3]*.15,q[2]);for(const k of['cauli','cauli2','finger','lobe','lobe2','rice','antler'])for(const q of F(k))add(8,q[3]*.92,q[0],q[1]+q[3]*(k==='antler'?.58:.36),q[2],q[3]*(k==='antler'?.62:.58));
 for(const[x,y,z,a,b,c]of[[.42,.80,.02,.24,.17,.22],[1.05,.80,-.58,.72,.36,.50],[.86,1.08,-.62,.50,.38,.40],[1.34,.92,-.42,.36,.36,.38],[1.64,.26,-.12,.21,.48,.30],[.20,.26,-.62,.28,.42,.32],[-1.02,.26,-.42,.68,.52,.50],[-.80,.66,-.58,.43,.36,.36],[-1.50,.28,-.10,.30,.40,.38],[-1.02,.92,.02,.52,.10,.38],[-1.02,.20,.22,.56,.22,.38],[-.52,.30,.02,.18,.40,.27]])add(9,a,x,y,z,b,c)}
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
function step(dt){U.uT.value+=dt;const sm=(k,v,r)=>{act[k]+=(v-act[k])*(1-Math.exp(-dt*r))};
 for(const k in clock)clock[k]+=dt;const w=(c,a,b,e,f)=>ss(a,b,c)*(1-ss(e,f,c));sm('humu',w(clock.humu,.3,1.0,13.2,15.5),6);sm('uhu',w(clock.uhu,.2,.9,13.0,15),6);sm('shark',w(clock.shark,.4,1.6,12.5,15.5),4);sm('honu',w(clock.honu,.3,1.8,13,16.5),3);for(const k of['idol','tang','urchin','worm','coral','lava'])sm(k,SUBJECTS[focus]?.id===k?1:0,3);
 for(const f of updaters)f(U.uT.value,dt);camStep(dt);const f=pOut.uniforms.fade;f.value=Math.min(1,f.value+dt/1.1);
 if(clock[SUBJECTS[focus]?.id]>D.dur[SUBJECTS[focus]?.id]+3.5)cap.classList.add('rest');else cap.classList.remove('rest');
 const r=stage.clientWidth,h=stage.clientHeight,v=V3(0,0,0);for(const s of SUBJECTS){v.copy(s.mark).project(cam);const vis=cam.position.clone().sub(view.target).normalize().dot(V3(s.mark.x,0,s.mark.z+.5).normalize())>-.1;const px=(v.x*.5+.5)*r,py=(.5-v.y*.5)*h;s.xy=focus<0&&vis?[px,py]:null;s.el.style.transform=`translate(${px}px,${py}px)`;s.el.classList.toggle('off',focus>=0||!vis)}}
let last=0,acc=0,cnt=0,run=true;
function tick(n){if(!run)return;requestAnimationFrame(tick);if(!last){last=n;return}const raw=(n-last)/1000;last=n;resize();for(let r=Math.min(raw,1.5);r>1e-4;r-=.05)step(Math.min(r,.05));draw();
 if(raw<.25){acc+=raw;cnt++;if(cnt>=50){const a=acc/cnt;acc=cnt=0;if(a>.0245&&dpr>.85){dpr=Math.max(.85,dpr*.86)}}}}
window.__diorama={get box(){return box},comp:COMP,step,draw,resize,select,reset,view,act,clock,audio,cam,U,scene,renderer,stop(){run=false},start(){if(!run){run=true;last=0;requestAnimationFrame(tick)}},setDpr(d){dpr=d},get focus(){return focus},info:()=>renderer.info.render,hit,pick,SUBJECTS};
(async()=>{try{await Promise.all([document.fonts.load('500 40px Newsreader'),document.fonts.load('italic 400 36px Newsreader','Hawaiʻi āō')]);}catch{}
 try{await build();resize();step(.016);draw();document.body.classList.add('ready');requestAnimationFrame(tick)}catch(e){console.error(e);$('#load').innerHTML='<p>This piece needs WebGL 2. Try an up-to-date Chrome, Safari, Edge or Firefox.</p>'}})();

/* the gallery link only makes sense on the site, not in a downloaded copy */
if(location.protocol.startsWith('http'))$('.back').hidden=false;
