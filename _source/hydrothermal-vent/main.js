import * as T from 'three';
import {gunzipSync} from 'three/examples/jsm/libs/fflate.module.js';
const D=window.__ASSETS, $=s=>document.querySelector(s);
const b64=s=>{const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u};
const V3=(x,y,z)=>new T.Vector3(x,y,z), clamp=(x,a,b)=>Math.min(b,Math.max(a,x)), ss=(a,b,x)=>{x=clamp((x-a)/(b-a),0,1);return x*x*(3-2*x)}, mix=(a,b,t)=>a+(b-a)*t;
const coarse=matchMedia('(pointer:coarse)').matches, calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const stage=$('#stage'),canvas=$('#gl'),app=$('#app');

/* ---------- content ---------- */
const SUBJECTS=[
 {id:'smoker',name:'Black smoker',latin:'Sulfide chimney',text:'Water can leave these vents at four hundred degrees Celsius. Yet it never boils. The crushing pressure of the deep ocean won’t allow it.',target:V3(.40,2.86,-.28),dir:V3(-.42,.10,1),dist:3.5,mark:V3(.45,2.75,-.12)},
 {id:'tubeworm',name:'Tube worms',latin:'Riftia pachyptila',text:'The giant tube worm has no mouth, and no gut. Billions of bacteria, living inside its body, make its food.',target:V3(-.96,1.12,.62),dir:V3(-.30,.34,1),dist:2.75,mark:V3(-.98,1.35,.7)},
 {id:'crab',name:'Vent crab',latin:'Bythograea thermydron',text:'A young vent crab has eyes that form images. As it settles at the vents, it trades them for bare retinas, tuned to the dimmest light.',target:V3(1.02,.45,1.0),dir:V3(-.26,.60,1),dist:1.8,mark:V3(1.02,.6,1.05)},
 {id:'pompeii',name:'Pompeii worm',latin:'Alvinella pompejana',text:'That pale fleece is alive. It is a coat of bacteria, and the Pompeii worm feeds it, with mucus from glands along its back.',target:V3(.30,1.62,.66),dir:V3(-.92,.46,.52),dist:1.72,mark:V3(.47,1.6,.6)}
];
const VOICE=2.6, HOME={target:V3(0,1.20,0),pos:V3(0,1.20,0).add(V3(-.10,.18,1).normalize().multiplyScalar(13.0))};

/* ---------- renderer ---------- */
const renderer=new T.WebGLRenderer({canvas,antialias:false,powerPreference:'high-performance',alpha:false});
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;renderer.autoClear=true;
const scene=new T.Scene(),cam=new T.PerspectiveCamera(28,.8,.08,60);
scene.fog=new T.FogExp2(0x0d2733,.022);

/* ---------- decode geometry ---------- */
const H=D.scene,bin=gunzipSync(b64(D.bin)).buffer,LUT=new Uint16Array(256);
for(let i=0;i<256;i++){const c=i/255;LUT[i]=65535*(c<=.04045?c/12.92:Math.pow((c+.055)/1.055,2.4))}
function geo(k){const m=H[k],n=m.n,q=new Uint16Array(bin,m.p,n*3),P=new Float32Array(n*3);for(let i=0;i<n*3;i++)P[i]=m.lo[i%3]+q[i]/65535*(m.hi[i%3]-m.lo[i%3]);
 const cb=new Uint8Array(bin,m.c,n*3),C=new Uint16Array(n*3);for(let i=0;i<n*3;i++)C[i]=LUT[cb[i]];
 const nb=new Int8Array(bin,m.nr,n*3),N=new Int8Array(n*4);for(let i=0;i<n;i++){N[i*4]=nb[i*3];N[i*4+1]=nb[i*3+1];N[i*4+2]=nb[i*3+2]}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));
 const ib=new T.InterleavedBuffer(N,4);g.setAttribute('normal',new T.InterleavedBufferAttribute(ib,3,0,true));
 g.setAttribute('color',new T.BufferAttribute(C,3,true));g.setAttribute('aX',new T.BufferAttribute(new Uint8Array(bin,m.x,n*4),4,true));
 g.setIndex(new T.BufferAttribute(new Uint32Array(bin,m.i,m.f),1));return g}
const M=H.meta,U={uT:{value:0},uR:{value:1e3},uHeat:{value:0}};
const loadTex=(src,srgb)=>new Promise((r,j)=>{const im=new Image();im.onload=()=>{const t=new T.Texture(im);t.needsUpdate=true;r(t)};im.onerror=j;im.src=src});

/* ---------- materials ---------- */
const NFB=T.ShaderChunk.normal_fragment_begin.replace(/gl_FrontFacing\s*\?\s*1\.0\s*:\s*-\s*1\.0/,'1.0');
function patch(mat,o={}){mat.onBeforeCompile=s=>{Object.assign(s.uniforms,U,o.uniforms||{});
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 aX;varying vec4 vX;varying vec3 vOP;varying vec3 vON;uniform float uT,uR;\n'+(o.vpars||''))
   .replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\nvec3 transformedP=position;'+(o.v||'')+'\nvON=objectNormal;')
   .replace('#include <begin_vertex>',(o.depth?'vec3 objectNormal=vec3(0.,1.,0.);vec3 transformedP=position;'+(o.v||''):'')+'vec3 transformed=transformedP;vX=aX;vOP=transformed;');
  if(!o.depth)s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec4 vX;varying vec3 vOP;varying vec3 vON;uniform float uT,uHeat;\n'+(o.fpars||''))
   .replace('#include <normal_fragment_begin>',o.keepFace?'#include <normal_fragment_begin>':NFB)
   .replace('#include <color_fragment>','#include <color_fragment>\n'+(o.color||''))
   .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n'+(o.rough||''))
   .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+(o.normal||''))
   .replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n'+(o.emit||''))
   .replace('#include <aomap_fragment>','#include <aomap_fragment>\nfloat bakedAO=vX.w;reflectedLight.indirectDiffuse*=bakedAO;reflectedLight.indirectSpecular*=bakedAO*bakedAO;reflectedLight.directDiffuse*=mix(.4,1.,bakedAO);reflectedLight.directSpecular*=mix(.15,1.,bakedAO);')};
 mat.customProgramCacheKey=()=>(o.key||'')+(o.depth?'d':'');return mat}
function mesh(g,mat,o){const m=new T.Mesh(g,patch(mat,o));m.castShadow=m.receiveShadow=true;if(o.v)m.customDepthMaterial=patch(new T.MeshDepthMaterial({side:T.DoubleSide}),{...o,depth:true});if(o.v)m.frustumCulled=false;return m}
const SWAY='vec3 swayAt(float ph){return vec3(sin(uT*.62+ph*6.283)*.018+sin(uT*1.7+ph*19.)*.005,0.,cos(uT*.51+ph*9.)*.013);}\n';

async function build(){
 const [det,puff]=await Promise.all([loadTex(D.detail),loadTex(D.puff)]);
 det.wrapS=det.wrapT=T.RepeatWrapping;det.minFilter=T.LinearMipmapLinearFilter;det.generateMipmaps=true;det.anisotropy=coarse?2:6;puff.premultiplyAlpha=false;
 /* image-based light: a few soft boxes in dark water */
 {const e=new T.Scene();e.background=new T.Color(0x0a1c26);const box=(c,i,x,y,z,w,h)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(i),side:T.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)};
  box(0xdfeeff,7,-4,6,4,5,3);box(0x4f9fc4,3,5,2,-5,5,6);box(0xffb070,1.6,3,-2,4,4,2);box(0x2c6d88,1.6,-6,1,-3,4,6);
  const p=new T.PMREMGenerator(renderer);scene.environment=p.fromScene(e,.04).texture;scene.environmentIntensity=.72}
 /* rock */
 const rock=mesh(geo('rock'),new T.MeshStandardMaterial({vertexColors:true,roughness:.86,metalness:0}),{key:'rock',keepFace:true,uniforms:{tD:{value:det}},
  fpars:`uniform sampler2D tD;vec3 gN;float gH;
  void tri(float s,vec3 w,inout vec3 n,inout float h,float k){vec3 a=texture2D(tD,vOP.zy*s).rgb,b=texture2D(tD,vOP.xz*s+.37).rgb,c=texture2D(tD,vOP.xy*s+.71).rgb;
   h+=k*(a.b*w.x+b.b*w.y+c.b*w.z);vec2 p=(a.rg*2.-1.)*w.x,q=(b.rg*2.-1.)*w.y,r=(c.rg*2.-1.)*w.z;n+=k*(vec3(0.,p.g,p.r)+vec3(q.r,0.,q.g)+vec3(r.r,r.g,0.));}`,
  color:`vec3 w3=pow(abs(normalize(vON)),vec3(5.));w3/=w3.x+w3.y+w3.z;vec3 dn=vec3(0.);float dh=0.;tri(.55,w3,dn,dh,.36);tri(1.9,w3,dn,dh,.40);float cl=smoothstep(7.,2.5,vViewPosition.z);tri(5.3,w3,dn,dh,.24+.12*cl);gN=normalize(normalize(vON)+dn*(1.05+.35*cl));gH=dh;
   diffuseColor.rgb=mix(diffuseColor.rgb*.30+vec3(.004,.0035,.003),diffuseColor.rgb*1.45,smoothstep(.36,.64,dh));diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.12,.95,.8),smoothstep(.55,.75,dh)*.5);`,
  rough:'roughnessFactor=clamp(mix(.95,.42,vX.y)+(.5-gH)*.35,.25,1.);',
  normal:'normal=normalize(mat3(viewMatrix)*gN);',
  emit:`float ev=vX.x;if(ev>.004){float fl=.8+.2*sin(uT*1.3+vOP.y*7.+vOP.x*5.)*sin(uT*.7+vOP.x*3.);float cr=smoothstep(.62,.30,gH)*.75+.35;totalEmissiveRadiance+=mix(vec3(1.,.12,.01),vec3(1.,.48,.12),ev*ev)*pow(ev,1.5)*cr*fl*(3.4+uHeat*4.);diffuseColor.rgb*=1.-ev*.8;}`});
 scene.add(rock);
 /* tube worms */
 scene.add(mesh(geo('tubes'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.52,side:T.DoubleSide,sheen:.25,sheenRoughness:.5}),{key:'tube',uniforms:{tD:{value:det}},fpars:'uniform sampler2D tD;',color:'float hgt=vX.x,ax=atan(vON.z,vON.x);float tn=texture2D(tD,vec2(ax*.32,vOP.y*1.1+vX.y)).b,t2=texture2D(tD,vec2(ax*.16+vX.y,vOP.y*.35)).b;float rg=.5+.5*sin(vOP.y*150.+tn*7.+vX.y*20.);diffuseColor.rgb*=mix(.70,1.08,tn)*mix(.86,1.03,rg);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.20,.085,.03)*(.5+tn),smoothstep(.52,.72,t2+.22*(1.-hgt))*.62*(1.-smoothstep(.55,1.,hgt)));',normal:'{float r2=cos(vOP.y*150.+vX.y*20.);normal=normalize(normal+mat3(viewMatrix)*vec3(0.,-r2*.07,0.));}',vpars:SWAY,v:'transformedP+=swayAt(aX.y)*aX.x*step(.001,aX.x);',emit:'totalEmissiveRadiance+=diffuseColor.rgb*.035;'}));
 const pg=geo('plume'),ig=new T.InstancedBufferGeometry();ig.index=pg.index;for(const k in pg.attributes)ig.setAttribute(k,pg.attributes[k]);
 const W=M.worms,A=new Float32Array(W.length*4),B=new Float32Array(W.length*4),src=V3(-.9,1.2,1.6);W.forEach((w,i)=>{A.set([...w.p,w.s],i*4);B.set([...w.d,w.ph],i*4)});
 ig.setAttribute('iA',new T.InstancedBufferAttribute(A,4));ig.setAttribute('iB',new T.InstancedBufferAttribute(B,4));ig.instanceCount=W.length;
 scene.add(mesh(ig,new T.MeshPhysicalMaterial({vertexColors:true,roughness:.46,side:T.DoubleSide,sheen:.7,sheenRoughness:.35,sheenColor:new T.Color(.7,.12,.08)}),{key:'plume',vpars:SWAY+'attribute vec4 iA,iB;',
  v:`{float q=uR-.95-fract(iB.w*7.3)*.34-distance(iA.xyz,vec3(-.9,1.2,1.3))*.12;float hold=2.2+fract(iB.w*13.7)*2.6;float r=smoothstep(0.,.10,q)*(1.-smoothstep(hold,hold+1.9,q));
   vec3 yy=normalize(iB.xyz),xx=normalize(cross(yy,vec3(0.,.3,1.))),zz=cross(xx,yy);mat3 R=mat3(xx,yy,zz);float an=iB.w*40.;mat2 rt=mat2(cos(an),-sin(an),sin(an),cos(an));
   vec3 p=transformedP;float sq=mix(1.,.40,r);p.xz=rt*p.xz*sq;vec3 nn=objectNormal;nn.xz=rt*nn.xz;p.y=p.y*mix(1.,.86,r)-r*.42;if(p.y<0.){p.xz*=min(1.,.024/max(length(p.xz),.001));p.y=max(p.y,-.11);}
   float f=aX.x*aX.x*(1.-r);p.x+=f*(.016*sin(uT*1.1+iB.w*30.+aX.y*2.)+.004*sin(uT*3.1+aX.y*40.));p.z+=f*(.014*cos(uT*.9+iB.w*50.)+.004*cos(uT*2.7+aX.y*30.));
   transformedP=iA.xyz+R*(p*iA.w)+swayAt(iB.w);objectNormal=normalize(R*nn);}`,emit:'totalEmissiveRadiance+=diffuseColor.rgb*vec3(.13,.09,.09);'}));
 /* pompeii worms */
 scene.add(mesh(geo('ptubes'),new T.MeshStandardMaterial({vertexColors:true,roughness:.82,side:T.DoubleSide}),{key:'pt',uniforms:{tD:{value:det}},fpars:'uniform sampler2D tD;',color:'float pn=texture2D(tD,vOP.xy*3.1).b*.5+texture2D(tD,vOP.zy*4.3+.3).b*.5;diffuseColor.rgb*=mix(.45,1.35,smoothstep(.28,.72,pn));',emit:'totalEmissiveRadiance+=diffuseColor.rgb*.03;'}));
 const NS=26,SP={uC:{value:Array.from({length:NS},()=>V3(0,0,0))},uV:{value:Array.from({length:NS},()=>V3(0,1,0))}};
 const pom=mesh(geo('pompeii'),new T.MeshPhysicalMaterial({vertexColors:true,roughness:.48,side:T.DoubleSide,sheen:.4,sheenRoughness:.6}),{key:'pom',uniforms:SP,vpars:`uniform vec3 uC[${NS}];uniform vec3 uV[${NS}];`,
  v:`{float s=clamp(transformedP.z/.86,0.,.9999)*${NS-1}.;int i=int(s);float f=s-float(i);vec3 a=uC[i],b=uC[i+1];vec3 tg=normalize(b-a);if(i<${NS-2})tg=normalize(mix(tg,normalize(uC[i+2]-b),f));vec3 up=mix(uV[i],uV[i+1],f);up=normalize(up-tg*dot(up,tg));vec3 rt=cross(up,tg);
   vec2 o=transformedP.xy;o.x+=aX.x*.007*sin(uT*2.3+aX.y*9.+transformedP.z*16.);transformedP=mix(a,b,f)+rt*o.x+up*o.y;objectNormal=normalize(rt*objectNormal.x+up*objectNormal.y+tg*objectNormal.z);}`,emit:'totalEmissiveRadiance+=diffuseColor.rgb*.06;'});scene.add(pom);
 const hp=V3(...M.hero.p),hd=V3(...M.hero.d).normalize(),LL=.74,right=V3().crossVectors(V3(0,1,0),hd).normalize();
 updaters.push(t=>{const a=act.pompeii,ext=.50+.018*Math.sin(t*.5)+a*.15;let p=hp.clone(),s=0;const n0=NS;
  const f=s=>{const k=ss(0,.22,s),pitch=-.35*ss(0,.12,s)+1.25*ss(.14,.62,s)*(1+.25*a)+.12*Math.sin(t*.8+s*5)*k,yaw=-.34*k+(.20+.26*a)*Math.sin(t*(.9+.0*a)-s*8)*k;
   return hd.clone().multiplyScalar(Math.cos(yaw)*Math.cos(pitch)).addScaledVector(right,Math.sin(yaw)*Math.cos(pitch)).addScaledVector(V3(0,1,0),Math.sin(pitch)).normalize()};
  const step=.86/(n0-1),s0=ext-LL;for(let i=0;i<n0;i++){const si=s0+i*step;if(si<=0)SP.uC.value[i].copy(hp).addScaledVector(hd,si);else{const pr=Math.max(0,si-step),q=f((pr+si)/2);if(si-step<=0)p.copy(hp);p.addScaledVector(q,si-pr);SP.uC.value[i].copy(p)}
   const tg=si<=0?hd:f(si);SP.uV.value[i].set(0,1,0).addScaledVector(tg,-tg.y).normalize()}});
 /* mussels */
 {const g=geo('mussel'),im=new T.InstancedMesh(g,patch(new T.MeshPhysicalMaterial({vertexColors:true,roughness:.36,clearcoat:.35,clearcoatRoughness:.35,side:T.DoubleSide}),{key:'mus'}),M.mus.length),m4=new T.Matrix4(),c=new T.Color();
  M.mus.forEach((q,i)=>{const r=q.m;m4.set(r[0],r[3],r[6],q.p[0],r[1],r[4],r[7],q.p[1],r[2],r[5],r[8],q.p[2],0,0,0,1);im.setMatrixAt(i,m4);im.setColorAt(i,c.setScalar(q.c))});im.castShadow=im.receiveShadow=true;scene.add(im)}
 buildCrab(det);buildPlinth();buildSmoke(puff);buildSnow();buildLights();buildBackdrop();
}
const updaters=[],act={smoker:0,tubeworm:0,crab:0,pompeii:0};

/* ---------- crab ---------- */
function buildCrab(det){const crabU={tD:{value:det}};
 const mk=()=>patch(new T.MeshPhysicalMaterial({vertexColors:true,roughness:.42,clearcoat:.3,clearcoatRoughness:.4,side:T.DoubleSide}),{key:'crab',uniforms:crabU,fpars:'uniform sampler2D tD;',color:'float cn=texture2D(tD,vOP.xz*.55+.2).b*.6+texture2D(tD,vOP.xy*.9).b*.4;diffuseColor.rgb*=mix(.74,1.12,smoothstep(.25,.7,cn));',rough:'roughnessFactor=clamp(.62-.35*cn,.2,1.);',emit:'totalEmissiveRadiance+=diffuseColor.rgb*vec3(.05,.045,.04);'}),mat=mk();
 const G={};for(const k of['carapace','merus','tibia','palm','dactyl'])G[k]=geo(k);
 const add=(g,p)=>{const m=new T.Mesh(g,mat);m.castShadow=m.receiveShadow=true;(p||scene).add(m);return m};
 const S=.168,g=M.ground,hAt=(x,z)=>{const u=clamp((x-g.x0)/(g.x1-g.x0),0,.999)*(g.n-1),v=clamp((z-g.z0)/(g.z1-g.z0),0,.999)*(g.n-1),i=u|0,j=v|0,a=u-i,b=v-j;return mix(mix(g.h[j][i],g.h[j][i+1],a),mix(g.h[j+1][i],g.h[j+1][i+1],a),b)};
 const body=new T.Group();scene.add(body);add(G.carapace,body).scale.setScalar(S);
 const em=new T.MeshPhysicalMaterial({color:0x7a2f12,roughness:.18,clearcoat:1,emissive:0x2a0c02});for(const s of[-1,1]){const e=new T.Mesh(new T.SphereGeometry(.0135,20,14),em);e.position.set(s*.33*S,.075*S,.71*S);body.add(e);e.castShadow=true}
 const place=(m,a,b,up,len,th)=>{const x=b.clone().sub(a);const l=x.length();x.divideScalar(l||1);const z=x.clone().cross(up).normalize(),y=z.clone().cross(x);m.matrixAutoUpdate=false;m.matrix.makeBasis(x.multiplyScalar(l),y.multiplyScalar(len*th),z.multiplyScalar(len*th)).setPosition(a)};
 const legs=[],L1=.140,L2=.185,zi=[.30,.06,-.18,-.40],fz=[.23,.08,-.09,-.24],fx=[.285,.335,.33,.275];
 for(const s of[-1,1])for(let i=0;i<4;i++)legs.push({s,i,hip:V3(s*.80*S,-.12*S,zi[i]*S),rest:V3(s*fx[i],0,fz[i]),a:add(G.merus),b:add(G.tibia),cur:null,from:V3(0,0,0),to:V3(0,0,0),k:1,grp:(i+(s>0?1:0))%2});
 const claws=[-1,1].map(s=>({s,arm:add(G.merus),wrist:add(G.merus),palm:new T.Group(),big:s>0?1.1:.98}));claws.forEach(c=>{scene.add(c.palm);add(G.palm,c.palm);c.dac=add(G.dactyl,c.palm);c.dac.position.set(.82,.16,0)});
 const c0=V3(1.02,0,.98),q=new T.Quaternion(),up=V3(0,1,0),tmp=V3(0,0,0);let last=0;
 updaters.push((t,dt)=>{const a=act.crab,ct=clock.crab;
  const run=ct<12?Math.sin(ss(.5,2.6,ct)*Math.PI*2)*.075+Math.sin(ss(5,8,ct)*Math.PI)*-.05:0,yaw=-.18+.10*Math.sin(t*.23)+run*1.2;
  const bx=c0.x+run+.008*Math.sin(t*.31),bz=c0.z+.006*Math.sin(t*.43);let gy=0;for(const l of legs)gy+=hAt(bx+l.rest.x*.6,bz+l.rest.z*.6);gy=gy/8*.55+hAt(bx,bz)*.45;
  body.position.set(bx,gy+.098+.004*Math.sin(t*1.4)+.018*a,bz);body.rotation.set(-.10-.10*a,yaw,run*.5);body.updateMatrixWorld();
  for(const l of legs){tmp.copy(l.rest).applyAxisAngle(up,yaw);tmp.x+=bx;tmp.z+=bz;tmp.y=hAt(tmp.x,tmp.z);if(!l.cur)l.cur=tmp.clone();
   if(l.k>=1&&l.cur.distanceTo(tmp)>.022&&!legs.some(o=>o.grp!==l.grp&&o.k<1)){l.k=0;l.from.copy(l.cur);l.to.copy(tmp).add(tmp.clone().sub(l.cur).multiplyScalar(.5));l.to.y=hAt(l.to.x,l.to.z)}
   if(l.k<1){l.k=Math.min(1,l.k+dt/.13);l.cur.lerpVectors(l.from,l.to,l.k);l.cur.y+=Math.sin(l.k*Math.PI)*.030}
   const h=l.hip.clone().applyMatrix4(body.matrixWorld),d=l.cur.clone().sub(h),L=clamp(d.length(),.05,(L1+L2)*.995);d.normalize();const ca=clamp((L1*L1+L*L-L2*L2)/(2*L1*L),-1,1),sa=Math.sqrt(1-ca*ca),pu=up.clone().addScaledVector(d,-d.y).normalize(),kn=h.clone().addScaledVector(d,L1*ca).addScaledVector(pu,L1*sa);
   place(l.a,h,kn,pu,L1,1.25);place(l.b,kn,l.cur,pu,L2,1.05)}
  for(const c of claws){const s=c.s,w=a*(.75+.25*Math.sin(t*2.1+s)),sh=V3(s*.66*S,-.10*S,.50*S).applyMatrix4(body.matrixWorld),dir=(x,y,z)=>V3(x,y,z).normalize().applyQuaternion(body.quaternion);
   const el=sh.clone().add(dir(s*(.95),.10+.65*w,.55).multiplyScalar(.098)),wr=el.clone().add(dir(s*(-.05+.25*w),.05+.7*w,1).multiplyScalar(.055));place(c.arm,sh,el,up,.12,1.45);place(c.wrist,el,wr,up,.10,1.8);
   const x=dir(s*(-.80+.62*w),-.12+.85*w+.03*Math.sin(t*.9+s),.62),z=x.clone().cross(up).normalize(),y=z.clone().cross(x);c.palm.matrixAutoUpdate=false;const k=.150*c.big;c.palm.matrix.makeBasis(x.multiplyScalar(k),y.multiplyScalar(k),z.multiplyScalar(k)).setPosition(wr);
   const sn=ct=>Math.exp(-Math.pow((ct-1.9)/.06,2))+Math.exp(-Math.pow((ct-2.32)/.06,2));c.dac.rotation.z=.10+.07*Math.sin(t*.7+s*2)+.42*a*(1-Math.min(1,sn(ct)))}
 })}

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
 x.strokeStyle='#4a3515';x.lineWidth=3;x.strokeRect(14,14,996,148);x.fillStyle='#2f210c';x.textAlign='center';x.font='500 62px Newsreader, Georgia, serif';x.fillText('Hydrothermal vent',512,86);x.font='italic 400 36px Newsreader, Georgia, serif';x.fillText('East Pacific Rise. Not to scale.',512,134);
 const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4;const w=.50,pl=new T.Mesh(new T.CylinderGeometry(2.121,2.121,.175,40,1,true,-w/2,w),new T.MeshStandardMaterial({map:tx,metalness:.55,roughness:.4}));pl.position.y=-.825;scene.add(pl)}

/* ---------- smoke ---------- */
function buildSmoke(puff){
 const P=[],em=[[0,coarse?105:140,1],[1,coarse?36:46,.62],[2,coarse?28:36,.5]];for(const[e,n,s]of em)for(let i=0;i<n;i++)P.push({e,s,off:(i+Math.random()*1.6)/n,a:Math.random()*6.28,r:Math.random(),v:(Math.random()*4)|0,rot:Math.random()*6.28,q:Math.random()});
 const n=P.length,q=new T.PlaneGeometry(1,1),g=new T.InstancedBufferGeometry();g.index=q.index;g.setAttribute('position',q.attributes.position);g.setAttribute('uv',q.attributes.uv);const A=new Float32Array(n*4),B=new Float32Array(n*4);const ia=new T.InstancedBufferAttribute(A,4).setUsage(T.DynamicDrawUsage),ib=new T.InstancedBufferAttribute(B,4).setUsage(T.DynamicDrawUsage);g.setAttribute('iA',ia);g.setAttribute('iB',ib);g.instanceCount=n;
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,uniforms:{tP:{value:puff},uKey:{value:V3(-.45,.75,.5)},uHeat:U.uHeat},
  vertexShader:`attribute vec4 iA,iB;varying vec2 vU;varying vec4 vB;varying vec3 vK,vR;varying float vRot,vH;varying vec2 vL;uniform vec3 uKey;void main(){vB=iB;vL=position.xy*2.;float c=cos(iB.y),s=sin(iB.y);vRot=iB.y;vec2 p=mat2(c,s,-s,c)*position.xy*iA.w;vec4 mv=viewMatrix*vec4(iA.xyz,1.);mv.xy+=p;vH=3.08*(1.-exp(-1.75*iB.x))+p.y;gl_Position=projectionMatrix*mv;vU=(uv+vec2(mod(iB.z,2.),floor(iB.z/2.)))*.5;vK=mat3(viewMatrix)*normalize(uKey);vR=mat3(viewMatrix)*normalize(vec3(.5,.5,-.8));}`,
  fragmentShader:`uniform sampler2D tP;uniform float uHeat;varying vec2 vU;varying vec4 vB;varying vec3 vK,vR;varying float vRot,vH;varying vec2 vL;void main(){vec4 t=texture2D(tP,vU);float age=vB.x;float er=age*.42;float d=smoothstep(er,er+.55,t.a)*vB.w*smoothstep(1.,.30,length(vL));if(d<.004)discard;
   vec2 nn=t.rg*2.-1.;float c=cos(vRot),s=sin(vRot);nn=mat2(c,s,-s,c)*nn;vec3 n=normalize(vec3(nn,.80));float k=max(0.,dot(n,normalize(vK))*.75+.25),r=pow(max(0.,dot(n,normalize(vR))*.6+.4),2.);
   vec3 col=vec3(.030,.029,.031)*mix(1.,2.1,age);vec3 L=vec3(.9,1.05,1.2)*k*3.1+vec3(.18,.62,.85)*r*2.5+vec3(.10,.2,.26);vec3 o=col*L*mix(.65,1.25,t.b);o+=vec3(1.,.30,.05)*exp(-max(vH,0.)*9.)*smoothstep(.2,0.,age)*(.55+uHeat*.9)*t.b;gl_FragColor=vec4(o*d,d);}`});
 const me=new T.Mesh(g,m);me.frustumCulled=false;me.renderOrder=5;scene.add(me);const md=m.clone();md.uniforms.tP.value=puff;md.colorWrite=false;md.depthWrite=true;md.transparent=true;md.fragmentShader=m.fragmentShader.replace('d<.004','d<.30');const mz=new T.Mesh(g,md);mz.frustumCulled=false;mz.renderOrder=8;scene.add(mz);const O=M.ori;let ph=0;
 updaters.push((t,dt)=>{ph+=dt*(.135+.085*act.smoker);const cx=cam.position;for(const p of P){const o=O[p.e],u=(p.off+ph*(p.e?1.1:1))%1,h=2.55*p.s*(1-Math.exp(-u*1.75))/(1-Math.exp(-1.75)),sp=.012+.46*Math.pow(u,1.1)*p.s;
   const tu=t*.55,wob=.30*Math.pow(u,1.2)*p.s;p.x=o[0]+Math.cos(p.a)*sp*p.r+Math.sin(h*2.3-tu*2+p.e)*wob+.22*u*u*p.s;p.y=o[1]-.06+h;p.z=o[2]+Math.sin(p.a)*sp*p.r+Math.cos(h*1.9-tu*1.7)*wob*.8;
   p.sz=(.13+1.02*Math.pow(u,.80)*(.45+.95*p.q))*(p.e?p.s*.95:1);p.u=u;p.al=(p.e?.62:.72)*ss(0,.03,u)*(1-ss(.42,1,u))*(1+.2*act.smoker);p.d=(p.x-cx.x)**2+(p.y-cx.y)**2+(p.z-cx.z)**2}
  P.sort((a,b)=>b.d-a.d);for(let i=0;i<n;i++){const p=P[i];A[i*4]=p.x;A[i*4+1]=p.y;A[i*4+2]=p.z;A[i*4+3]=p.sz;B[i*4]=p.u;B[i*4+1]=p.rot+p.u*(p.q-.5)*3.2;B[i*4+2]=p.v;B[i*4+3]=p.al}ia.needsUpdate=ib.needsUpdate=true})}

/* ---------- marine snow ---------- */
function buildSnow(){const n=coarse?300:460,P=new Float32Array(n*3),R=new Float32Array(n*2);for(let i=0;i<n;i++){const a=Math.random()*6.283,r=2.5*Math.sqrt(Math.random());P.set([Math.cos(a)*r,Math.random()*5.2,Math.sin(a)*r],i*3);R.set([Math.random(),Math.random()],i*2)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('r',new T.BufferAttribute(R,2));
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{uT:U.uT,uH:res},vertexShader:`attribute vec2 r;uniform float uT,uH;varying float a;void main(){vec3 p=position;p.y=mod(p.y-uT*(.025+.04*r.x),5.2)-.3;p.x+=.10*sin(uT*.21+r.y*40.);p.z+=.10*cos(uT*.17+r.x*40.);vec4 v=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;float s=(.010+.016*r.y*r.y)*uH*2./-v.z;a=(.10+.42*r.x*r.x)*smoothstep(.35,1.2,-v.z)*min(1.,s*.6)*smoothstep(-.3,.2,p.y)*smoothstep(4.9,4.,p.y);gl_PointSize=clamp(s,1.2,26.);}`,
  fragmentShader:`varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(.62,.80,.86)*a*pow(max(0.,1.-d),1.6),1.);}`});const p=new T.Points(g,m);p.frustumCulled=false;p.renderOrder=6;scene.add(p)}

/* ---------- light ---------- */
let lamp;
function buildLights(){
 const key=new T.SpotLight(0xe6f1ff,285,0,.36,.65,2);key.position.set(-3.6,7.2,5.2);key.target.position.set(0,1.0,0);key.castShadow=true;key.shadow.mapSize.setScalar(coarse?1536:2560);key.shadow.camera.near=4;key.shadow.camera.far=15;key.shadow.bias=-.0006;key.shadow.normalBias=.012;key.shadow.radius=4.5;scene.add(key,key.target);
 const rim=new T.DirectionalLight(0x4fb0d8,2.5);rim.position.set(3.2,3.2,-4.2);scene.add(rim);const rim2=new T.DirectionalLight(0x2f7f9f,1.0);rim2.position.set(-4,1.2,-2.5);scene.add(rim2);
 const v=M.ori.map((o,i)=>{const l=new T.PointLight(0xff7a2c,i?.5:1.3,2.2,2);l.position.set(o[0],o[1]+.12,o[2]+.02);scene.add(l);return l});
 const ground=new T.PointLight(0xff5a18,1.5,2.4,2);ground.position.set(.35,-.30,2.25);scene.add(ground);
 lamp=new T.PointLight(0xfff0dc,0,6,2);scene.add(lamp);
 updaters.push(t=>{const f=.86+.14*Math.sin(t*2.1)*Math.sin(t*3.7+1);v.forEach((l,i)=>l.intensity=(i?.5:1.3)*f*(1+act.smoker*2.2*(i?0:1)));ground.intensity=1.5*f;U.uHeat.value=act.smoker});
 /* soft lamp shaft */
 const L=9.6,g=new T.CylinderGeometry(.12,2.3,L,48,1,true);g.translate(0,-L/2,0);const sh=new T.Mesh(g,new T.ShaderMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,uniforms:{uT:U.uT},vertexShader:'varying vec3 n,v;varying vec2 u;void main(){u=uv;vec4 m=modelViewMatrix*vec4(position,1.);n=normalMatrix*normal;v=-m.xyz;gl_Position=projectionMatrix*m;}',fragmentShader:'varying vec3 n,v;varying vec2 u;uniform float uT;void main(){float f=pow(abs(dot(normalize(n),normalize(v))),2.2);float s=.75+.25*sin(u.x*44.+uT*.12)*sin(u.x*19.-uT*.09);gl_FragColor=vec4(vec3(.42,.72,.86)*f*s*smoothstep(.02,.6,u.y)*smoothstep(1.,.8,u.y)*.028,1.);}'}));
 sh.position.copy(key.position);sh.quaternion.setFromUnitVectors(V3(0,-1,0),V3(0,1,0).sub(key.position).normalize());sh.renderOrder=7;sh.frustumCulled=false;scene.add(sh)}
const res={value:900};
function buildBackdrop(){const m=new T.ShaderMaterial({depthTest:false,depthWrite:false,vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy*2.,.9999,1.);}',fragmentShader:'varying vec2 u;void main(){vec2 p=(u-vec2(.55,.60))*vec2(1.,1.12);float d=length(p);vec3 c=mix(vec3(.030,.118,.150),vec3(.0085,.0310,.0420),smoothstep(0.,.80,d));c=mix(c,vec3(.010,.012,.012),smoothstep(.30,0.,u.y)*.65);gl_FragColor=vec4(c,1.);}'});const q=new T.Mesh(new T.PlaneGeometry(1,1),m);q.frustumCulled=false;q.renderOrder=-10;scene.add(q)}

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
const COMP=[.08,.195,.92,.95];let SW=0,SH=0,openBox=[0,0,8,10],closeBox=[0,0,8,10],box=[0,0,8,10];const aim=()=>focus<0?openBox:closeBox;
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
function draw(){renderer.setRenderTarget(R0);renderer.render(scene,cam);const u=pOut.uniforms;pBright.uniforms.t.value=R0.texture;pBright.uniforms.px.value.set(1/fw,1/fh);pass(pBright,RA);
 const bl=(a,b,n)=>{for(let i=0;i<n;i++){pBlur.uniforms.t.value=a.texture;pBlur.uniforms.d.value.set((1+i)/a.width,0);pass(pBlur,b);pBlur.uniforms.t.value=b.texture;pBlur.uniforms.d.value.set(0,(1+i)/a.height);pass(pBlur,a)}};bl(RA,RB,2);pBlur.uniforms.t.value=RA.texture;pBlur.uniforms.d.value.set(1/RA.width,0);pass(pBlur,RC);bl(RC,RD,3);
 u.t.value=R0.texture;u.z.value=R0.depthTexture;u.b1.value=RA.texture;u.b2.value=RC.texture;pass(pOut,null)}

/* ---------- camera ---------- */
const view={target:HOME.target.clone(),sph:new T.Spherical().setFromVector3(HOME.pos.clone().sub(HOME.target)),vt:0,vp:0,min:4,max:15,move:null,idle:0};
const goSph=(o,d)=>new T.Spherical().setFromVector3(o.clone().normalize().multiplyScalar(d));
let focus=-1;const clock={smoker:1e3,tubeworm:1e3,crab:1e3,pompeii:1e3};
function fly(target,sph,sec,min,max){const s=view.sph;let dth=sph.theta-s.theta;dth=((dth+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;view.move={b0:box.slice(),t:0,sec:calm?.6:sec,t0:view.target.clone(),t1:target.clone(),r0:s.radius,r1:sph.radius,p0:s.phi,p1:sph.phi,h0:s.theta,h1:s.theta+dth};view.min=min;view.max=max;view.vt=view.vp=0}
function camStep(dt){const v=view,s=v.sph;if(v.move){const m=v.move;m.t+=dt;const k=clamp(m.t/m.sec,0,1),e=k*k*k*(k*(k*6-15)+10);v.target.lerpVectors(m.t0,m.t1,e);for(let i=0;i<4;i++)box[i]=mix(m.b0[i],aim()[i],e);s.radius=Math.exp(mix(Math.log(m.r0),Math.log(m.r1),e));s.phi=mix(m.p0,m.p1,e);s.theta=mix(m.h0,m.h1,e);if(k>=1)v.move=null}
 else{settle(dt);s.theta+=v.vt*dt;s.phi+=v.vp*dt;const f=Math.exp(-dt*5);v.vt*=f;v.vp*=f;v.idle+=dt;if(!calm&&!ptrs.size){if(focus<0&&v.idle>2.5)s.theta+=dt*.035*ss(2.5,5,v.idle);else if(focus>=0)s.theta+=dt*.016*Math.sin(U.uT.value*.35)}}
 s.phi=clamp(s.phi,.28,focus<0?1.60:1.72);s.radius=clamp(s.radius,v.move?.5:v.min,v.move?20:v.max);cam.position.setFromSpherical(s).add(v.target);if(cam.position.y<-.5)cam.position.y=-.5;cam.lookAt(v.target);project();
 const near=clamp((9-s.radius)/6,0,1);pOut.uniforms.foc.value=s.radius;pOut.uniforms.ap.value+=((focus<0?mix(.8,1.2,near):focus===2?1.3:1.8)-pOut.uniforms.ap.value)*Math.min(1,dt*2.5);if(lamp){lamp.position.copy(cam.position).lerp(v.target,.25).add(V3(.25,.35,0));lamp.intensity=near*1.35*s.radius*s.radius*.55}}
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
const hit=[];{const add=(i,g,x,y,z)=>{const m=new T.Mesh(g);m.position.set(x,y,z);m.updateMatrixWorld();m.userData.i=i;hit.push(m)};add(0,new T.CapsuleGeometry(.36,1.5,4,12),.36,2.5,-.34);add(0,new T.CapsuleGeometry(.5,.9,4,12),.33,.9,-.4);add(0,new T.CapsuleGeometry(.36,1.4,4,12),-.48,1.2,-.86);add(1,new T.SphereGeometry(.72,16,12),-.95,.85,.55);add(2,new T.SphereGeometry(.36,16,12),1.02,.42,.98);add(3,new T.SphereGeometry(.34,16,12),.47,1.6,.52)}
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
function select(i){const s=SUBJECTS[i];audio.unlock();focus=i;for(const k in clock)clock[k]=1e3;clock[s.id]=0;fly(s.target,goSph(s.dir,s.dist),2.6,s.dist*.45,s.dist*2.1);if(s.id==='tubeworm')U.uR.value=0;audio.play(s.id);
 navB.forEach((b,k)=>b.setAttribute('aria-pressed',k===i));app.classList.add('focus');cap.classList.remove('show');cap.querySelector('h2').textContent=s.name;cap.querySelector('i').textContent=s.latin;cap.querySelector('p').textContent=s.text;cap.style.setProperty('--len',D.dur[s.id]+'s');void cap.offsetWidth;cap.classList.add('show');layout()}
function reset(){focus=-1;audio.tok=null;audio.ctx&&audio.stop(.6);for(const k in clock)if(clock[k]<900)clock[k]=Math.max(clock[k],60);fly(HOME.target,new T.Spherical().setFromVector3(HOME.pos.clone().sub(HOME.target)),2.2,4,15);navB.forEach(b=>b.setAttribute('aria-pressed','false'));app.classList.remove('focus');cap.classList.remove('show')}
$('#reset').onclick=reset;const bA=$('#audio');bA.onclick=()=>{audio.unlock();audio.mute(audio.on);bA.setAttribute('aria-pressed',!audio.on);bA.setAttribute('aria-label',audio.on?'Turn sound off':'Turn sound on')};
const bF=$('#full'),fsEl=()=>document.fullscreenElement||document.webkitFullscreenElement;bF.hidden=!(document.fullscreenEnabled||document.webkitFullscreenEnabled)/* iPhones have no full screen for pages */;
bF.onclick=()=>{const de=document.documentElement,p=fsEl()?(document.exitFullscreen||document.webkitExitFullscreen).call(document):(de.requestFullscreen||de.webkitRequestFullscreen).call(de);p&&p.catch&&p.catch(()=>{})};
for(const n of['fullscreenchange','webkitfullscreenchange'])document.addEventListener(n,()=>{const b=!!fsEl();document.body.classList.toggle('immersive',b);bF.setAttribute('aria-pressed',b);bF.setAttribute('aria-label',b?'Leave full screen':'Full screen')});
addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey)return;if(e.key>='1'&&e.key<='4')select(+e.key-1);else if(e.key==='0'||e.key==='Escape')reset();else if(e.key==='m')bA.click();else if(e.key==='f')bF.click();else if(e.key.startsWith('Arrow')){e.preventDefault();view.idle=0;const k=e.key;if(k==='ArrowLeft')view.vt-=.9;if(k==='ArrowRight')view.vt+=.9;if(k==='ArrowUp')view.vp-=.6;if(k==='ArrowDown')view.vp+=.6}else if(e.key==='+'||e.key==='=')zoom(.88);else if(e.key==='-')zoom(1.14)});
document.addEventListener('visibilitychange',()=>{if(audio.ctx)document.hidden?audio.ctx.suspend():audio.ctx.resume()});

/* ---------- loop ---------- */
function step(dt){U.uT.value+=dt;U.uR.value+=dt;const sm=(k,v,r)=>{act[k]+=(v-act[k])*(1-Math.exp(-dt*r))};
 for(const k in clock)clock[k]+=dt;const w=(c,a,b,e,f)=>ss(a,b,c)*(1-ss(e,f,c));sm('smoker',w(clock.smoker,.2,1.6,9,12),6);sm('crab',w(clock.crab,1.1,1.8,6.5,8.5),9);sm('pompeii',w(clock.pompeii,.5,2.4,10,13),6);
 for(const f of updaters)f(U.uT.value,dt);camStep(dt);const f=pOut.uniforms.fade;f.value=Math.min(1,f.value+dt/1.1);
 if(clock[SUBJECTS[focus]?.id]>D.dur[SUBJECTS[focus]?.id]+3.5)cap.classList.add('rest');else cap.classList.remove('rest');
 const r=stage.clientWidth,h=stage.clientHeight,v=V3(0,0,0);for(const s of SUBJECTS){v.copy(s.mark).project(cam);const vis=cam.position.clone().sub(view.target).normalize().dot(V3(s.mark.x,0,s.mark.z+.5).normalize())>-.1;s.el.style.transform=`translate(${(v.x*.5+.5)*r}px,${(.5-v.y*.5)*h}px)`;s.el.classList.toggle('off',focus>=0||!vis)}}
let last=0,acc=0,cnt=0,run=true;
function tick(n){if(!run)return;requestAnimationFrame(tick);if(!last){last=n;return}const raw=(n-last)/1000;last=n;resize();for(let r=Math.min(raw,1.5);r>1e-4;r-=.05)step(Math.min(r,.05));draw();
 if(raw<.25){acc+=raw;cnt++;if(cnt>=50){const a=acc/cnt;acc=cnt=0;if(a>.0245&&dpr>.85){dpr=Math.max(.85,dpr*.86)}}}}
window.__diorama={get box(){return box},comp:COMP,step,draw,resize,select,reset,view,act,clock,audio,cam,U,stop(){run=false},setDpr(d){dpr=d},get focus(){return focus},info:()=>renderer.info.render,hit,pick,start(){if(!run){run=true;last=0;requestAnimationFrame(tick)}},SUBJECTS};
(async()=>{try{await document.fonts.load('500 40px Newsreader');}catch{}
 try{await build();resize();step(.016);draw();document.body.classList.add('ready');requestAnimationFrame(tick)}catch(e){console.error(e);$('#load').innerHTML='<p>This piece needs WebGL 2. Try an up-to-date Chrome, Safari, Edge or Firefox.</p>'}})();

/* the gallery link only makes sense on the site, not in a downloaded copy */
if(location.protocol.startsWith('http'))$('.back').hidden=false;
