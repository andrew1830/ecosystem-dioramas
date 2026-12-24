/* The scene fills the screen. Every view was composed in a 4:5 box, so a 4:5 box is placed where the title, menu and
   caption leave room, and the camera shows that view inside it plus whatever lies around it, out to the screen edges.
   COMP is the part of the box that the case takes up in the opening view: left, top, right, bottom. */
const COMP=[.138,.18,.862,.85];let SW=0,SH=0,openBox=[0,0,8,10],closeBox=[0,0,8,10],box=[0,0,8,10];const aim=()=>focus<0?openBox:closeBox;
function layout(){const W=SW=stage.clientWidth,H=SH=stage.clientHeight,at=e=>{let x=0,y=0;for(let n=e;n;n=n.offsetParent){x+=n.offsetLeft;y+=n.offsetTop}return[x,y,x+e.offsetWidth,y+e.offsetHeight]};
 const head=at($('header>div')),tools=at($('.tools')),menu=at($('#panel')),g=clamp(Math.min(W,H)*.025,8,26),[x0,y0,x1,y1]=COMP,cw=x1-x0,ch=(y1-y0)*1.25,bot=menu[1]-g;
 const fit=(top,half)=>[Math.min((bot-top)/ch,2*half/cw),top];/* beside the title on a wide screen, below it on a narrow one */
 const a=fit(g,Math.min(W/2-head[2],tools[0]-W/2)-g),b=fit(Math.max(head[3],tools[3])+g*.5,W/2-g),[s,top]=a[0]>b[0]?a:b;
 openBox=[W/2-(x0+x1)/2*s,(top+bot)/2-(y0+y1)/2*1.25*s,s,s*1.25];
 if(W>H*1.1&&W>=600){const h=menu[1]*1.12;closeBox=[W*.54-h*.4,menu[1]*.5-h*.5,h*.8,h]}/* caption to the left of the subject */
 else{const c=at(cap)[1],t=head[3]*.6,h=Math.min(W*1.35,(c-t)*1.12);closeBox=[W/2-h*.4,(t+c)/2-h*.5,h*.8,h]}
 if(!view.move){box=aim().slice();project()}}
function settle(dt){const t=aim(),k=1-Math.exp(-dt*6);for(let i=0;i<4;i++)box[i]+=(t[i]-box[i])*k}
function project(){if(!SW)return;const[x,y,w,h]=box;cam.fov=28;cam.setViewOffset(w,h,-x,-y,SW,SH);res.value=h*fh/SH;pOut.uniforms.mx.value=.016*w/SW}
function resize(){const W=stage.clientWidth,H=stage.clientHeight,k=Math.min(dpr,Math.sqrt((coarse?1.9e6:3.7e6)/(W*H)))/* a full screen has far more pixels than the old frame had */,w=Math.max(2,Math.round(W*k)),h=Math.max(2,Math.round(H*k));if(W!==SW||H!==SH)layout();if(w===fw&&h===fh)return;fw=w;fh=h;renderer.setPixelRatio(1);renderer.setSize(w,h,false);[R0,RA,RB,RC,RD].forEach(x=>x&&x.dispose());
 const z=new T.DepthTexture(w,h,T.UnsignedIntType);R0=new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,samples:4,depthTexture:z});const q=Math.ceil(w/4),e=Math.ceil(h/4),q2=Math.ceil(w/12),e2=Math.ceil(h/12);RA=new T.WebGLRenderTarget(q,e,HF);RB=new T.WebGLRenderTarget(q,e,HF);RC=new T.WebGLRenderTarget(q2,e2,HF);RD=new T.WebGLRenderTarget(q2,e2,HF);pOut.uniforms.asp.value=w/h;project()}
let fr=0;function draw(){fr++;renderer.shadowMap.needsUpdate=!coarse||fr%2===1||fr<3;renderer.setRenderTarget(R0);renderer.render(scene,cam);const u=pOut.uniforms;pBright.uniforms.t.value=R0.texture;pBright.uniforms.px.value.set(1/fw,1/fh);pass(pBright,RA);
 const bl=(a,b,n)=>{for(let i=0;i<n;i++){pBlur.uniforms.t.value=a.texture;pBlur.uniforms.d.value.set((1+i)/a.width,0);pass(pBlur,b);pBlur.uniforms.t.value=b.texture;pBlur.uniforms.d.value.set(0,(1+i)/a.height);pass(pBlur,a)}};bl(RA,RB,2);pBlur.uniforms.t.value=RA.texture;pBlur.uniforms.d.value.set(1/RA.width,0);pass(pBlur,RC);bl(RC,RD,3);
 u.t.value=R0.texture;u.z.value=R0.depthTexture;u.b1.value=RA.texture;u.b2.value=RC.texture;pass(pOut,null)}
