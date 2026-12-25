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
