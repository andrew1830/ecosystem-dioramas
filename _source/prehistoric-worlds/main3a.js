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
  c+=texture2D(b1,u).rgb*.11+texture2D(b2,u).rgb*.15;vec2 v=(u-.5)*vec2(.92,1.);c*=1.-smoothstep(.36,.90,length(v))*.50;c=aces(c*1.12);{float l=dot(c,vec3(.30,.59,.11));c=max(vec3(0.),mix(vec3(l),c,1.07));}c=mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c));c+=(h(gl_FragCoord.xy+fract(uT)*91.)-.5)*.018;gl_FragColor=vec4(c*fade,1.);}`,{TAPS:coarse?14:26});
const pass=(m,rt)=>{fsq.material=m;renderer.setRenderTarget(rt);renderer.render(fsS,fsCam)};
let dpr=Math.min(devicePixelRatio||1,coarse?1.6:2),fw=0,fh=0;
