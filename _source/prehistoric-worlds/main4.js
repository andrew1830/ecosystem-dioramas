/* ---------- camera ---------- */
const view={target:HOME.target.clone(),sph:new T.Spherical().setFromVector3(HOME.pos.clone().sub(HOME.target)),vt:0,vp:0,min:4,max:16,move:null,idle:0};
const goSph=(o,d)=>new T.Spherical().setFromVector3(o.clone().normalize().multiplyScalar(d));
let focus=-1;const clock=Object.fromEntries(SUBJECTS.map(s=>[s.id,1e3]));
function fly(target,sph,sec,min,max){const s=view.sph;let dth=sph.theta-s.theta;dth=((dth+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;view.move={b0:box.slice(),t:0,sec:calm?.6:sec,t0:view.target.clone(),t1:target.clone(),r0:s.radius,r1:sph.radius,p0:s.phi,p1:sph.phi,h0:s.theta,h1:s.theta+dth};view.min=min;view.max=max;view.vt=view.vp=0}
/* a few subjects move, or are too tall for one view: the camera follows */
const GO={coelo(o){const b=BE.coelo;return o.set(mix(LA.coelo.p[0],b.pos.x,.55),.30,mix(LA.coelo.p[1],b.pos.z,.55))},alan(o){const b=BE.alan;return o.copy(b.pos).add(V3(Math.cos(b.yaw)*.13,.02,-Math.sin(b.yaw)*.13))},spino(o){const b=BE.spino;return o.set(b.pos.x+.10,.0,b.pos.z)},
 arau(o){const c=clock.arau,k=ss(1.0,6.2,c)*(1-ss(7.0,9.4,c)*.86);return o.set(mix(-.16,-.02,k),mix(.66,2.02,k),-1.30)},cala(o){const k=ss(2.4,8.5,clock.cala);return o.set(-.98,mix(.55,1.45,k),-.70)},brach(o){const c=clock.brach,l=ss(6.6,9.2,c);return o.copy(SUBJECTS.find(s=>s.id==='brach').target).add(V3(.22*l,-.26*l,0))}};
const tv=V3(0,0,0);
function camStep(dt){const v=view,s=v.sph,F=focus>=0?SUBJECTS[focus]:null,go=F&&GO[F.id];if(go)go(tv);if(v.move){const m=v.move;if(go)m.t1.copy(tv);m.t+=dt;const k=clamp(m.t/m.sec,0,1),e=k*k*k*(k*(k*6-15)+10);v.target.lerpVectors(m.t0,m.t1,e);for(let i=0;i<4;i++)box[i]=mix(m.b0[i],aim()[i],e);s.radius=Math.exp(mix(Math.log(m.r0),Math.log(m.r1),e));s.phi=mix(m.p0,m.p1,e);s.theta=mix(m.h0,m.h1,e);if(k>=1)v.move=null}
 else{settle(dt);if(go)v.target.lerp(tv,1-Math.exp(-dt*6));s.theta+=v.vt*dt;s.phi+=v.vp*dt;const f=Math.exp(-dt*5);v.vt*=f;v.vp*=f;v.idle+=dt;if(!calm&&!ptrs.size){if(focus<0&&v.idle>2.5&&!time.hold&&!time.move)s.theta+=dt*.035*ss(2.5,5,v.idle);else if(focus>=0)s.theta+=dt*.016*Math.sin(U.uT.value*.35)}}
 s.phi=clamp(s.phi,.28,focus<0?1.54:1.66);s.radius=clamp(s.radius,v.move?.3:v.min,v.move?20:v.max);cam.position.setFromSpherical(s).add(v.target);{const r=Math.hypot(cam.position.x,cam.position.z),f=r<2.05?ground(time.k,clamp(cam.position.x,-1.9,1.9),clamp(cam.position.z,-1.9,1.9))+.10:-.35;if(cam.position.y<f)cam.position.y=f}cam.lookAt(v.target);project();
 const near=clamp((9-s.radius)/6,0,1);pOut.uniforms.foc.value=s.radius;pOut.uniforms.ap.value+=((focus<0?mix(.45,1.0,near):SUBJECTS[focus].ap||1.05)-pOut.uniforms.ap.value)*Math.min(1,dt*2.5);scene.fog.near=s.radius+.4;scene.fog.far=s.radius+mix(17,10,near);U.uCut.value=focus>=0?s.radius*.66*near:0;for(const k in BE)BE[k].nk.value=focus>=0&&(k===F.id||k.startsWith(F.id))?0:1.3;
 if(lamp){lamp.position.copy(cam.position).lerp(v.target,.25).add(V3(.25,.35,0));lamp.intensity=near*.30*s.radius*s.radius*.62}
 {const d=v.target.clone().sub(cam.position);BD.uAz.value=Math.atan2(d.x,-d.z);const el=Math.atan2(d.y,Math.hypot(d.x,d.z)),k=Math.tan(cam.fov*Math.PI/360);BD.uHz.value=mix(clamp(.5+.5*Math.tan(-el)/k,.38,.60),.585,1-near);BD.uBx.value.set(box[0]/SW,1-(box[1]+box[3])/SH,box[2]/SW,box[3]/SH);BD.uDim.value=mix(.80,1.05,near)}}
const ptrs=new Map();let drag=0,pinch=0;
canvas.addEventListener('pointerdown',e=>{try{canvas.setPointerCapture(e.pointerId)}catch{}ptrs.set(e.pointerId,[e.clientX,e.clientY]);drag=ptrs.size>1?99:0;pinch=0;view.idle=0;audio.unlock()});
canvas.addEventListener('pointermove',e=>{const p=ptrs.get(e.pointerId);if(!p){hover(e);return}const dx=e.clientX-p[0],dy=e.clientY-p[1];p[0]=e.clientX;p[1]=e.clientY;drag+=Math.hypot(dx,dy);view.idle=0;const k=Math.PI*1.15/stage.clientHeight;
 if(ptrs.size===1){if(drag>7){if(view.move&&view.move.t>.4)view.move=null;if(!view.move){view.sph.theta-=dx*k;view.sph.phi-=dy*k;view.vt=mix(view.vt,-dx*k*60,.35);view.vp=mix(view.vp,-dy*k*60,.35)}}}
 else{const[a,b]=[...ptrs.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(pinch)zoom(pinch/d);pinch=d}});
const up=e=>{if(!ptrs.has(e.pointerId))return;ptrs.delete(e.pointerId);pinch=0;if(e.type==='pointerup'&&drag<=7){const i=pick(e);if(i>=0)select(i)}};
canvas.addEventListener('pointerup',up);canvas.addEventListener('pointercancel',up);
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(clamp(e.deltaY,-120,120)*.0012))},{passive:false});
function zoom(f){view.idle=0;if(view.move)view.move=null;view.sph.radius=clamp(view.sph.radius*f,view.min,view.max)}
/* picking against simple hit volumes, those of the period on show */
const hit=[],IDX=Object.fromEntries(SUBJECTS.map((s,i)=>[s.id,i])),ball=new T.IcosahedronGeometry(1,2);
function buildHits(){const add=(i,x,y,z,r,ry=r,rz=r)=>{const m=new T.Mesh(ball);m.position.set(x,y,z);m.scale.set(r,ry,rz);m.updateMatrixWorld();m.userData.i=i;hit.push(m);return m};
 for(const k in BE){const b=BE[k],i=IDX[b.id];for(const h of b.hits)h.m=add(i,0,0,0,h.r*b.S)}
 const F=(e,k)=>{const I=H[`i_${e}_${k}`];return I?[...Array(I.n)].map((_,j)=>new Float32Array(bin,I.o+j*48,12)):[]},col=(i,q,a,b,r)=>{for(let y=a;y<=b;y+=r*1.3)add(i,q[0],q[1]+y*q[3],q[2],r*q[3])};
 for(const q of F(0,'cala1'))col(IDX.cala,q,.12,.85,.17);for(const q of F(1,'arau1')){col(IDX.arau,q,.08,.62,.075);add(IDX.arau,q[0],q[1]+.84*q[3],q[2],.19*q[3])}for(const q of F(1,'log1'))add(IDX.arau,q[0],q[1]+.05,q[2],.45,.10,.18);
 for(const k of['cycad1','cycad2','fernh','tfern'])for(const q of F(2,k))add(IDX.flora,q[0],q[1]+q[3]*(k==='tfern'?.55:.22),q[2],q[3]*(k==='fernh'?.7:.34),q[3]*.26);
 for(const q of F(3,'weich')){add(IDX.weich,q[0],q[1]+.60*q[3],q[2],.36*q[3],.18*q[3]);col(IDX.weich,q,.08,.45,.07)}
 for(const q of F(4,'magn'))add(IDX.magn,q[0],q[1]+.72*q[3],q[2],.32*q[3],.30*q[3]);add(IDX.magn,BL.x,BL.y,BL.z,.15)}
const ray=new T.Raycaster(),settled=()=>U.uFr.value.w===0;
function pick(e){if(!settled())return -1;const r=canvas.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;ray.setFromCamera(new T.Vector2(x/r.width*2-1,1-y/r.height*2),cam);const h=ray.intersectObjects(hit.filter(m=>SUBJECTS[m.userData.i].era===time.k))[0],i=h?h.object.userData.i:-1;if(i>=0&&!SUBJECTS[i].big)return i;
 if(focus<0){let b=-1,bd=e.pointerType==='mouse'?15:23;SUBJECTS.forEach((s,k)=>{if(!s.xy)return;const d=Math.hypot(s.xy[0]-x,s.xy[1]-y);if(d<bd){bd=d;b=k}});if(b>=0)return b}else if(i!==focus)return -1;return i}
let hv=-1;function hover(e){if(e.pointerType!=='mouse')return;const i=pick(e);if(i!==hv){hv=i;canvas.style.cursor=i>=0?'pointer':'grab';SUBJECTS.forEach((s,k)=>{s.b.classList.toggle('hov',k===i);s.el.classList.toggle('hov',k===i)})}}
/* ---------- audio ---------- */
const audio={ctx:null,on:true,buf:{},cur:null,bed:[],
 init(){if(this.ctx)return;const C=window.AudioContext||window.webkitAudioContext;if(!C)return;try{navigator.audioSession&&(navigator.audioSession.type='playback')}catch{}const c=this.ctx=new C();this.master=c.createGain();this.master.gain.value=this.on?1:0;this.master.connect(c.destination);
  this.dec=k=>this.buf[k]||(this.buf[k]=new Promise((r,j)=>c.decodeAudioData(b64(D.audio[k]).buffer,r,j)));
  ERAS.forEach((E,i)=>{const g=c.createGain();g.gain.value=0;g.connect(this.master);this.bed[i]=g;this.dec('amb'+i).then(a=>{const s=c.createBufferSource();s.buffer=a;s.loop=true;s.loopStart=.3;s.loopEnd=D.ambLen+.3;s.connect(g);s.start(0,.3)}).catch(e=>console.warn('audio',e))});
  /* the rush of time passing is made here, so that it follows the hand on the slider */
  const n=c.sampleRate*2,b=c.createBuffer(1,n,c.sampleRate),d=b.getChannelData(0);let p=0;for(let i=0;i<n;i++){p=p*.96+(Math.random()*2-1)*.28;d[i]=p}for(let i=0;i<2000;i++){const k=i/2000;d[i]=d[i]*k+d[n-2000+i]*(1-k)}
  const w=this.wh={g:c.createGain(),f:c.createBiquadFilter(),f2:c.createBiquadFilter(),g2:c.createGain(),o:c.createOscillator(),p:c.createStereoPanner?c.createStereoPanner():null},s=c.createBufferSource();s.buffer=b;s.loop=true;s.loopEnd=(n-2000)/c.sampleRate;w.f.type='bandpass';w.f.Q.value=.8;w.f2.type='lowpass';w.f2.frequency.value=160;w.g.gain.value=0;w.g2.gain.value=0;s.connect(w.f);w.f.connect(w.g);s.connect(w.f2);w.f2.connect(w.g2);const out=w.p||this.master;if(w.p)w.p.connect(this.master);w.g.connect(out);w.g2.connect(out);s.start()},
 unlock(){this.init();if(this.ctx&&this.ctx.state!=='running')this.ctx.resume().catch(()=>{})},
 stop(f=.35){const x=this.cur;this.cur=null;if(!x)return;const t=this.ctx.currentTime;x.g.gain.cancelScheduledValues(t);x.g.gain.setValueAtTime(x.g.gain.value,t);x.g.gain.linearRampToValueAtTime(0,t+f);x.s.stop(t+f+.05)},
 async play(id){this.unlock();if(!this.ctx)return;this.stop();const token=this.tok=Symbol();let b;try{b=await this.dec(id)}catch(e){console.warn('audio',e)}for(const k in this.buf)if(!k.startsWith('amb')&&k!==id)delete this.buf[k];if(this.tok!==token||!b)return;const s=this.ctx.createBufferSource(),g=this.ctx.createGain();s.buffer=b;s.connect(g);g.connect(this.master);const off=clamp(clock[id],0,s.buffer.duration-.1);s.start(0,off);this.cur={s,g,id,at:this.ctx.currentTime-off}},
 mute(b){this.on=!b;if(this.ctx)this.master.gain.setTargetAtTime(b?0:1,this.ctx.currentTime,.05)},
 mix(){if(!this.ctx||this.ctx.state!=='running')return;const t=this.ctx.currentTime,v=Math.min(1,Math.abs(time.vel)/1.3)*(U.uFr.value.w?1:0);ERAS.forEach((E,i)=>this.bed[i].gain.setTargetAtTime(.60*clamp(1-Math.abs(time.s-i)*1.15,0,1)*(this.cur?.62:1),t,.25));const w=this.wh;w.g.gain.setTargetAtTime(.52*v,t,.09);w.g2.gain.setTargetAtTime(.75*v,t,.12);w.f.frequency.setTargetAtTime(260+1500*v*(.5+.5*Math.sin(Math.PI*time.f)),t,.08);if(w.p)w.p.pan.setTargetAtTime(clamp(time.f*1.6-.8,-1,1),t,.08)}};
/* ---------- interface ---------- */
const nav=$('#nav'),marks=$('#marks'),cap=$('#cap'),range=$('#range'),rail=$('#rail'),maEl=$('#ma'),enEl=$('#en'),plEl=$('#place');
const POS=ERAS.map(E=>(MA0-E.ma)/(MA0-MA1)),s2p=s=>{const a=Math.floor(clamp(s,0,NE-1-1e-6));return mix(POS[a],POS[a+1],s-a)},p2s=p=>{let a=0;while(a<NE-2&&p>POS[a+1])a++;return a+clamp((p-POS[a])/(POS[a+1]-POS[a]),0,1)};
const rows=ERAS.map(()=>{const r=document.createElement('div');r.className='row';r.hidden=true;nav.append(r);return r});
SUBJECTS.forEach((s,i)=>{const b=document.createElement('button');b.type='button';b.textContent=s.nav;b.setAttribute('aria-pressed','false');b.onclick=()=>select(i);rows[s.era].append(b);s.b=b;const m=document.createElement('button');m.type='button';m.className='mark';m.tabIndex=-1;m.setAttribute('aria-hidden','true');m.onclick=()=>select(i);marks.append(m);s.el=m});
ERAS.forEach((E,i)=>{const t=document.createElement('i');t.style.left=POS[i]*100+'%';rail.append(t);E.tick=t});
let shown=-1;function showEra(i){if(i===shown)return;shown=i;rows.forEach((r,k)=>r.hidden=k!==i);const E=ERAS[i];enEl.textContent=E.name;plEl.textContent=E.place;range.setAttribute('aria-valuetext',`${E.name}, ${E.ma} million years ago`);ERAS.forEach((q,k)=>q.tick.classList.toggle('on',k===i));document.querySelectorAll('#names span').forEach(n=>n.classList.toggle('on',n.dataset.e.includes(i)));PLATE.draw(i)}
let lastMa='';function readout(){const p=s2p(time.s);rail.style.setProperty('--p',p);if(!time.hold)range.value=p;const m=String(Math.round(mix(MA0,MA1,p)));if(m!==lastMa){lastMa=m;maEl.textContent=m}showEra(clamp(Math.round(time.s),0,NE-1))}
function leaveFocus(){if(focus>=0)reset()}
function goEra(i,then){i=clamp(i,0,NE-1);leaveFocus();time.hold=false;const d=Math.abs(i-time.s);time.then=then||null;if(d<1e-4){time.move=null;then&&then();return}time.move={t:0,a:time.s,b:i,sec:calm?.5:Math.max(.55,1.55+d*1.15)*(d<.5?.62:1)}}
range.addEventListener('pointerdown',()=>{audio.unlock();leaveFocus();time.hold=true;time.move=null;time.want=time.s});
range.addEventListener('input',()=>{audio.unlock();if(!time.hold){goEra(Math.round(p2s(+range.value)));return}time.want=p2s(+range.value);time.move=null});
const letGo=()=>{if(!time.hold)return;time.hold=false;goEra(Math.round(time.want??time.s))};range.addEventListener('pointerup',letGo);range.addEventListener('pointercancel',letGo);range.addEventListener('change',letGo);range.addEventListener('blur',letGo);
range.addEventListener('keydown',e=>{const c=Math.round(time.move?time.move.b:time.s),k={ArrowRight:c+1,ArrowUp:c+1,PageUp:c+1,ArrowLeft:c-1,ArrowDown:c-1,PageDown:c-1,Home:0,End:NE-1}[e.key];if(k===undefined)return;e.preventDefault();e.stopPropagation();audio.unlock();goEra(k)});
/* where the front is, given the time */
function timeStep(dt){const s0=time.s;if(time.move){const m=time.move;m.t+=dt;const k=clamp(m.t/m.sec,0,1);time.s=mix(m.a,m.b,k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2);if(k>=1){time.s=m.b;time.move=null;const f=time.then;time.then=null;f&&f()}}
 else if(time.hold&&time.want!==null){const d=time.want-time.s;time.s+=clamp(d*(1-Math.exp(-dt*9)),-dt*4.5,dt*4.5)}
 time.vel=mix(time.vel,(time.s-s0)/Math.max(dt,1e-3),1-Math.exp(-dt*10));const s=clamp(time.s,0,NE-1),n=Math.round(s),rest=Math.abs(s-n)<.0012,F=U.uFr.value,was=F.w;
 if(rest){F.w=0;F.z=-9;time.k=n;time.f=0;U.uK.value=n;for(let e=0;e<NE;e++){VIS[e]=e===n;SGN[e].value=1}}
 else{if(!was){const c=Math.cos(view.sph.theta),q=Math.sin(view.sph.theta);F.x=c;F.y=-q}const k=Math.min(NE-2,Math.floor(s));time.f=s-k;time.k=time.f<.5?k:k+1;F.z=mix(-FM,FM,time.f);F.w=1;U.uK.value=k;for(let e=0;e<NE;e++){VIS[e]=e===k||e===k+1;SGN[e].value=e===k?1:-1}}
 for(let e=0;e<NE;e++)EG[e].visible=VIS[e];SNOW.value=s;VELO.value=time.vel;if(F.w){front.l.position.set(F.x*F.z,1.05,F.y*F.z);front.l.intensity=5.5*ss(FM,RW-.3,Math.abs(F.z));front.l.color.copy(U.uGl.value)}else front.l.intensity=0;
 /* soft shade on the ground under whoever stands there */
 let i=0;for(const k in BE){const b=BE[k],e=b.L.era;if(!VIS[e]||b.id==='alan'||b.id==='spino'||i>=10)continue;const q=F.w?ss(-.1,.5,SGN[e].value*(b.pos.x*F.x+b.pos.z*F.y-F.z)-.3):1;BLOB.value[i].set(b.pos.x,b.pos.z,b.S*.62,.55*q);BLOBD.value[i].set(Math.cos(b.yaw),-Math.sin(b.yaw));i++}for(;i<10;i++)BLOB.value[i].w=0;
 mood();readout()}
function select(i){const s=SUBJECTS[i];if(s.era!==time.k||!settled()){goEra(s.era,()=>select(i));return}audio.unlock();focus=i;for(const k in clock)clock[k]=1e3;clock[s.id]=0;const go=GO[s.id];if(go)go(tv);fly(go?tv:s.target,goSph(s.dir,s.dist),2.6,s.dist*.45,s.dist*2.1);audio.play(s.id);
 SUBJECTS.forEach((q,k)=>q.b.setAttribute('aria-pressed',k===i));app.classList.add('focus');cap.classList.remove('show');cap.querySelector('h2').textContent=s.name;cap.querySelector('i').textContent=s.latin;cap.querySelector('p').textContent=s.text;void cap.offsetWidth;cap.classList.add('show');layout()}
function reset(){focus=-1;audio.tok=null;audio.ctx&&audio.stop(.6);for(const k in clock)if(clock[k]<900)clock[k]=Math.max(clock[k],60);fly(HOME.target,new T.Spherical().setFromVector3(HOME.pos.clone().sub(HOME.target)),2.0,4,16);SUBJECTS.forEach(s=>s.b.setAttribute('aria-pressed','false'));app.classList.remove('focus');cap.classList.remove('show')}
$('#reset').onclick=reset;const bA=$('#audio');bA.onclick=()=>{audio.unlock();audio.mute(audio.on);bA.setAttribute('aria-pressed',!audio.on);bA.setAttribute('aria-label',audio.on?'Turn sound off':'Turn sound on')};
const bF=$('#full'),fsEl=()=>document.fullscreenElement||document.webkitFullscreenElement;bF.hidden=!(document.fullscreenEnabled||document.webkitFullscreenEnabled)/* iPhones have no full screen for pages */;
bF.onclick=()=>{const de=document.documentElement,p=fsEl()?(document.exitFullscreen||document.webkitExitFullscreen).call(document):(de.requestFullscreen||de.webkitRequestFullscreen).call(de);p&&p.catch&&p.catch(()=>{})};
for(const n of['fullscreenchange','webkitfullscreenchange'])document.addEventListener(n,()=>{const b=!!fsEl();document.body.classList.toggle('immersive',b);bF.setAttribute('aria-pressed',b);bF.setAttribute('aria-label',b?'Leave full screen':'Full screen')});
addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey)return;const L=SUBJECTS.filter(s=>s.era===time.k),c=Math.round(time.move?time.move.b:time.s);if(e.key>='1'&&e.key<='9'&&L[+e.key-1])select(IDX[L[+e.key-1].id]);else if(e.key==='.'||e.key==='PageUp'){e.preventDefault();audio.unlock();goEra(c+1)}else if(e.key===','||e.key==='PageDown'){e.preventDefault();audio.unlock();goEra(c-1)}else if(e.key==='0'||e.key==='Escape')reset();else if(e.key==='m')bA.click();else if(e.key==='f')bF.click();else if(e.key.startsWith('Arrow')){e.preventDefault();view.idle=0;const k=e.key;if(k==='ArrowLeft')view.vt-=.9;if(k==='ArrowRight')view.vt+=.9;if(k==='ArrowUp')view.vp-=.6;if(k==='ArrowDown')view.vp+=.6}else if(e.key==='+'||e.key==='=')zoom(.88);else if(e.key==='-')zoom(1.14)});
document.addEventListener('visibilitychange',()=>{if(audio.ctx)document.hidden?audio.ctx.suspend():audio.ctx.resume()});

/* ---------- loop ---------- */
function step(dt){U.uT.value+=dt;DT.v=dt;for(const k in clock)clock[k]+=dt;for(const s of SUBJECTS){const c=clock[s.id],on=c<14.5||(focus>=0&&SUBJECTS[focus]===s)?1:0;act[s.id]+=(on*(1-ss(14,16.5,c)*.7)-act[s.id])*(1-Math.exp(-dt*3))}
 STONE.value+=((clock.arau<900?ss(CUE.arau[1]+VOICE+1.0,CUE.arau[1]+VOICE+3.2,clock.arau)*(focus===IDX.arau?1:0):0)-STONE.value)*(1-Math.exp(-dt*2.5));WIND.value+=((focus>=0&&SUBJECTS[focus].big?1.7:1)-WIND.value)*Math.min(1,dt);
 timeStep(dt);for(const[e,f]of updaters)if(e<0||VIS[e])f(U.uT.value,dt);camStep(dt);audio.mix();const f=pOut.uniforms.fade;f.value=Math.min(1,f.value+dt/1.1);
 const r=stage.clientWidth,h=stage.clientHeight,v=V3(0,0,0),ok=settled()&&focus<0;for(const s of SUBJECTS){const mine=ok&&s.era===time.k;if(s.live&&BE[s.id]){s.mark.copy(BE[s.id].pos);s.mark.y+=s.id==='alan'?.22:s.id==='spino'?.98:.62}v.copy(s.mark).project(cam);const vis=mine&&cam.position.clone().sub(view.target).normalize().dot(V3(s.mark.x,0,s.mark.z+.5).normalize())>-.45;const px=(v.x*.5+.5)*r,py=(.5-v.y*.5)*h;s.xy=vis?[px,py]:null;s.el.style.transform=`translate(${px}px,${py}px)`;s.el.classList.toggle('off',!vis)}}
let last=0,acc=0,cnt=0,run=true;
function tick(n){if(!run)return;requestAnimationFrame(tick);if(!last){last=n;return}const raw=(n-last)/1000;last=n;resize();for(let r=Math.min(raw,1.5);r>1e-4;r-=.05)step(Math.min(r,.05));draw();
 if(raw<.25){acc+=raw;cnt++;if(cnt>=50){const a=acc/cnt;acc=cnt=0;if(a>.0245&&dpr>.75){dpr=Math.max(.75,dpr*.86)}}}}
window.__diorama={get box(){return box},comp:COMP,project,step,draw,resize,select,reset,goEra,view,act,clock,audio,cam,U,scene,renderer,time,BE,stop(){run=false},start(){if(!run){run=true;last=0;requestAnimationFrame(tick)}},setDpr(d){dpr=d},setTime(s){time.move=null;time.hold=false;time.s=s;timeStep(1e-3)},get focus(){return focus},info:()=>renderer.info.render,hit,pick,SUBJECTS,ERAS};
(async()=>{try{await Promise.all([document.fonts.load('500 40px Newsreader'),document.fonts.load('italic 400 36px Newsreader')])}catch{}
 try{await build();buildHits();showEra(time.s);resize();new ResizeObserver(()=>{if(SW)layout()}).observe($('#panel'));step(.016);draw();document.body.classList.add('ready');requestAnimationFrame(tick);
  /* warm the other periods up in idle moments, so the first slide is smooth */
  (async()=>{for(const e of[3,1,4,0]){await new Promise(r=>setTimeout(r,350));EG[e].visible=true;try{await renderer.compileAsync(scene,cam)}catch{}EG[e].visible=VIS[e]}})()
 }catch(e){console.error(e);$('#load').innerHTML='<p>This piece needs WebGL 2. Try an up-to-date Chrome, Safari, Edge or Firefox.</p>'}})();
/* the gallery link only makes sense on the site, not in a downloaded copy */
if(location.protocol.startsWith('http'))$('.back').hidden=false;
