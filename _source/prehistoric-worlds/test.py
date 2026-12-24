"""Clicks through everything, at desktop and phone sizes.  python3 test.py            both;  python3 test.py phone  just one"""
import sys,os
from playwright.sync_api import sync_playwright
ok=lambda n,c,x='':print('PASS' if c else 'FAIL',n,x,flush=True)
args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=args)
    for label,opt in(('desktop',dict(viewport=dict(width=760,height=640))),('phone',dict(viewport=dict(width=390,height=844),has_touch=True,is_mobile=True,device_scale_factor=1))):
        if {'phone','desktop'}&set(sys.argv) and label not in sys.argv:continue
        c=b.new_context(**opt);pg=c.new_page();er=[];net=[];ph=label=='phone';pg.set_default_timeout(150000)
        pg.on('pageerror',lambda e:er.append(str(e)));pg.on('console',lambda m:er.append(m.text) if m.type=='error' or 'Shader' in m.text else None);pg.on('request',lambda r:net.append(r.url[:60]) if r.url.startswith('http') else None)
        pg.goto(os.environ.get('URL') or 'file://'+os.path.abspath('index.html'));pg.wait_for_selector('body.ready',timeout=120000)
        pg.evaluate("__diorama.setDpr(.22)");J=pg.evaluate;q=J("(()=>{const d=__diorama,b=d.box,c=d.comp;return [b[1]+c[3]*b[3],document.querySelector('#panel').getBoundingClientRect().top]})()");ok('first view clears the panel',q[0]<=q[1],q);N=J('__diorama.SUBJECTS.length');NE=J('__diorama.ERAS.length');print('--',label,N,'subjects',NE,'periods')
        r=J("(()=>{const r=document.querySelector('#stage').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()");W,H=J('[innerWidth,innerHeight]');ok('fills the screen, no frame',r==[0,0,W,H] and J("getComputedStyle(document.querySelector('#stage')).boxShadow")=='none',r)
        for w,h in(((320,568),(360,740),(360,640),(375,553),(390,664),(390,844),(430,932),(844,390),(667,330),(1194,790),(820,1100)) if ph else((760,640),(1024,768),(1440,900),(820,1180),(1920,1080),(2560,1300))):
            pg.set_viewport_size(dict(width=w,height=h));pg.wait_for_timeout(250);bad=J('''()=>{const R=s=>document.querySelector(s).getBoundingClientRect(),o=[],d=__diorama,play=d.audio.play;d.audio.play=()=>{};d.stop();
             for(let i=0;i<d.SUBJECTS.length;i++){const s=d.SUBJECTS[i];d.setTime(s.era);d.select(i);const id=s.id;for(const e of document.querySelectorAll('.tools button,nav .row:not([hidden]) button,h1,#cap,#now b,#now>span,#names span,#place')){if(!e.offsetParent)continue;const r=e.getBoundingClientRect();if(r.left<0||r.right>innerWidth||r.top<0||r.bottom>innerHeight+.5||(e.tagName==='BUTTON'&&e.scrollWidth>e.clientWidth+1))o.push(id+' '+(e.id||e.textContent)+' '+Math.round(r.left)+'-'+Math.round(r.right)+' '+Math.round(r.bottom))}
              const bs=[...document.querySelectorAll('nav .row:not([hidden]) button')].map(e=>e.getBoundingClientRect());for(let k=1;k<bs.length;k++)if(bs[k].left<bs[k-1].right-1)o.push(id+' buttons overlap');if(bs.length!==4||bs.at(-1).right>R('#panel').right||bs[0].left<R('#panel').left)o.push(id+' buttons outside');
              if(R('#cap').bottom>R('#panel').top+.5)o.push(id+' cap/panel');if(R('#cap').top<R('header>div').bottom)o.push(id+' cap/title');if(R('#en').right>R('#ma').left)o.push(id+' era/years')}
             if(R('h1').right>R('.tools').left)o.push('title/tools');const n=[...document.querySelectorAll('#names span')].filter(e=>e.offsetParent).map(e=>e.getBoundingClientRect());for(let k=1;k<n.length;k++)if(n[k].left<n[k-1].right+3)o.push('period names overlap');const s=R('#stage');if(s.width!==innerWidth||s.height!==innerHeight)o.push('stage');if(R('#rail').right>R('nav .row:not([hidden]) button').left&&R('#rail').bottom>R('nav .row:not([hidden]) button').top+6)o.push('rail/menu');if(document.documentElement.scrollWidth>innerWidth)o.push('overflow');d.audio.play=play;d.reset();d.view.move=null;d.resize();dispatchEvent(new Event('resize'));for(let e=0;e<5;e++){d.setTime(e);for(let i=0;i<40;i++)d.step(.05);const b=d.box,c=d.comp,x0=b[0]+c[0]*b[2],x1=b[0]+c[2]*b[2],y0=b[1]+c[1]*b[3],y1=b[1]+c[3]*b[3];if(x0<0||x1>innerWidth||y0<0||y1>R('#panel').top)o.push('case cut off '+e+[x0,y0,x1,y1].map(Math.round));if(x0<R('header>div').right&&y0<R('header>div').bottom-1)o.push('case/title '+e);if(b[2]*(c[2]-c[0])<innerWidth*.5&&b[3]*(c[3]-c[1])<innerHeight*.45)o.push('case too small')}d.setTime(2);d.start();return o}''');ok(f'layout {w}x{h}',not bad,bad[:6])
        if 'layout' in sys.argv:c.close();continue
        pg.set_viewport_size(dict(width=390 if ph else 760,height=844 if ph else 640));pg.wait_for_timeout(300);J("__diorama.setDpr(.15)")
        act=(lambda s:pg.locator(s).tap()) if ph else (lambda s:pg.locator(s).click());still="!__diorama.view.move";rest="!__diorama.time.move&&!__diorama.time.hold&&__diorama.U.uFr.value.w===0"
        # the slider: drag it across all of time, watch the front pass, let go between two marks
        q=J("(()=>{const r=document.querySelector('#range').getBoundingClientRect();return [r.left+15,r.right-15,(r.top+r.bottom)/2]})()");X=lambda f:q[0]+(q[1]-q[0])*f;y=q[2];J("window.__log=[];(()=>{const f=__diorama.step;let n=0;window.__iv=setInterval(()=>{const d=__diorama;__log.push([+d.time.s.toFixed(3),d.U.uFr.value.w,+document.querySelector('#ma').textContent])},60)})()")
        if ph:
            cd=c.new_cdp_session(pg);t=lambda k,pts:cd.send('Input.dispatchTouchEvent',dict(type=k,touchPoints=[dict(x=x,y=yy,id=i) for i,(x,yy) in enumerate(pts)]))
            t('touchStart',[(X(.607),y)]);[ (t('touchMove',[(X(.607-.607*k/12),y)]),pg.wait_for_timeout(120)) for k in range(1,13)];pg.wait_for_timeout(1500);a=J("__diorama.time.s");[ (t('touchMove',[(X(k/14*.80),y)]),pg.wait_for_timeout(120)) for k in range(1,15)];pg.wait_for_timeout(1500);mid=J("__diorama.time.s");t('touchEnd',[])
        else:
            pg.mouse.move(X(.607),y);pg.mouse.down();pg.mouse.move(X(0),y,steps=14);pg.wait_for_timeout(1500);a=J("__diorama.time.s");pg.mouse.move(X(.80),y,steps=16);pg.wait_for_timeout(1500);mid=J("__diorama.time.s");pg.mouse.up()
        pg.wait_for_function(rest,timeout=60000);e=J("[__diorama.time.s,document.querySelector('#en').textContent,document.querySelector('#ma').textContent,+document.querySelector('#range').value]");L=J("(clearInterval(__iv),__log)")
        ok('slider reaches the first period',a<.05,a);ok('slider holds between two periods',2.4<mid<2.95,mid);ok('and settles on the nearest',e[0]==3 and e[1]=='Mid-Cretaceous' and e[2]=='95' and abs(e[3]-.864)<.01,e)
        ok('time moves in small steps, not jumps',max(abs(L[i+1][0]-L[i][0]) for i in range(len(L)-1))<1.2 and any(v[1] for v in L) and len({v[2] for v in L})>12,[len(L),len({v[2] for v in L})])
        pg.locator('#range').focus();pg.keyboard.press('ArrowRight');pg.wait_for_timeout(300);pg.wait_for_function(rest,timeout=60000);ok('arrow key moves one period',J("__diorama.time.s")==4);pg.keyboard.press('Home');pg.wait_for_timeout(300);pg.wait_for_function(rest,timeout=90000);ok('Home goes to the first',J("__diorama.time.s")==0)
        for i in range(N):
            era=J(f'__diorama.SUBJECTS[{i}].era')
            if J('__diorama.time.k')!=era:J(f'__diorama.goEra({era})');pg.wait_for_function(rest,timeout=60000);pg.wait_for_timeout(200)
            act(f'#nav .row:not([hidden]) button:nth-child({i%4+1})');pg.wait_for_function("(i)=>{const a=__diorama.audio;return a.cur&&a.cur.id===__diorama.SUBJECTS[i].id}",arg=i,timeout=20000);pg.wait_for_function(still,timeout=60000)
            d=J("(()=>{const d=__diorama,s=d.SUBJECTS[d.focus];return [document.querySelector('#cap h2').textContent,d.view.sph.radius-s.dist,d.audio.ctx.state,d.audio.cur.s.buffer.duration,+getComputedStyle(document.querySelector('#cap')).opacity,d.audio.ctx.currentTime-d.audio.cur.at-d.clock[s.id],s.text===document.querySelector('#cap p').textContent]})()")
            ok('close-up '+d[0],abs(d[1])<.05 and d[2]=='running' and d[3]<15 and d[6],[round(x,2) if isinstance(x,float) else x for x in d[1:]])
        act('#reset');pg.wait_for_timeout(200);pg.wait_for_function(still,timeout=60000);d=J("[__diorama.focus,__diorama.view.sph.radius,!!__diorama.audio.cur]");ok('reset',d[0]==-1 and d[1]>12 and not d[2],d)
        for era in range(NE):
            J(f'__diorama.goEra({era})');pg.wait_for_function(rest,timeout=60000);pg.wait_for_function(still,timeout=60000)
            cov=J("(()=>{const d=__diorama,r=document.querySelector('#gl').getBoundingClientRect(),n={};for(let i=0;i<60;i++)for(let j=0;j<75;j++){const k=d.pick({clientX:r.left+(i+.5)/60*r.width,clientY:r.top+(j+.5)/75*r.height});if(k>=0)n[d.SUBJECTS[k].id]=(n[d.SUBJECTS[k].id]||0)+1}return n})()");ok(f'period {era}: all four can be tapped in the scene',len(cov)==4,cov)
            for i in range(era*4,era*4+4):
                J('__diorama.stop()');q=J("""(i)=>{const d=__diorama,r=document.querySelector('#gl').getBoundingClientRect(),see=()=>{const L=d.hit.filter(h=>h.userData.i===i).map(h=>{const v=h.position.clone();v.project(d.cam);return [r.left+(v.x*.5+.5)*r.width,r.top+(.5-v.y*.5)*r.height]});return L.find(([x,y])=>d.pick({clientX:x,clientY:y})===i&&document.elementFromPoint(x,y)===document.querySelector('#gl'))};
                 let q=see();for(let n=0;n<200&&!q;n++){d.view.idle=0;d.step(.05);if(n%4==0)q=see()}d.view.idle=0;return q||[0,0]}""",i)
                (pg.touchscreen.tap if ph else pg.mouse.click)(*q);pg.wait_for_timeout(250);ok('  click in scene',J("__diorama.focus")==i,J(f"__diorama.SUBJECTS[{i}].id"));J('__diorama.start()');J("__diorama.reset()");pg.wait_for_function(still,timeout=60000)
        # moving through time from a close-up lets go of the subject first
        J("__diorama.goEra(4)");pg.wait_for_function(rest,timeout=60000);J("__diorama.select(16)");pg.wait_for_timeout(500);J("__diorama.goEra(2)");pg.wait_for_function(rest,timeout=60000);ok('leaving a close-up through time',J("__diorama.focus")==-1 and not J("document.querySelector('#app').classList.contains('focus')"));pg.wait_for_function(still,timeout=60000)
        J("__diorama.setDpr(.22)");cx,cy=r[0]+r[2]*.08,r[1]+r[3]*.42
        if not ph:
            th=J("__diorama.view.sph.theta");pg.mouse.move(cx,cy);pg.mouse.down();pg.mouse.move(cx+60,cy+10,steps=5);pg.mouse.up();pg.wait_for_timeout(200);ok('drag rotates',abs(J("__diorama.view.sph.theta")-th)>.2);ok('drag is not a click',J("__diorama.focus")==-1)
            a=J("__diorama.view.sph.radius");pg.mouse.wheel(0,-300);pg.wait_for_timeout(300);ok('wheel zoom',J("__diorama.view.sph.radius")<a-.5);J("document.activeElement.blur()")
            pg.keyboard.press('3');pg.wait_for_timeout(200);ok('key 3',J("__diorama.focus")==10);pg.keyboard.press('Escape');pg.wait_for_timeout(200);ok('key Esc',J("__diorama.focus")==-1);pg.keyboard.press('.');pg.wait_for_timeout(300);pg.wait_for_function(rest,timeout=60000);ok('key . goes forward',J("__diorama.time.s")==3)
        else:
            th=J("__diorama.view.sph.theta");t('touchStart',[(cx,cy)]);[t('touchMove',[(cx+12*k,cy)]) for k in range(1,7)];t('touchEnd',[]);pg.wait_for_timeout(200);ok('swipe rotates',abs(J("__diorama.view.sph.theta")-th)>.2)
            a=J("__diorama.view.sph.radius");t('touchStart',[(150,cy),(230,cy)]);[t('touchMove',[(150-10*k,cy),(230+10*k,cy)]) for k in range(1,8)];t('touchEnd',[]);pg.wait_for_timeout(200);ok('pinch zoom',J("__diorama.view.sph.radius")<a-.5,[a,J("__diorama.view.sph.radius")])
        act('#audio');pg.wait_for_timeout(600);ok('mute',J("__diorama.audio.master.gain.value")<.01 and J("document.querySelector('#audio').getAttribute('aria-pressed')")=='true');act('#audio');pg.wait_for_timeout(600);ok('unmute',J("__diorama.audio.master.gain.value")>.98)
        act('#full');pg.wait_for_timeout(900);q=J("[!!document.fullscreenElement,document.body.classList.contains('immersive')]");ok('fullscreen on',all(q),q);act('#full');pg.wait_for_timeout(900);q=J("[!!document.fullscreenElement,document.body.classList.contains('immersive')]");ok('fullscreen off',not any(q),q)
        ok('no errors',not er,er[:3]);ok('no network requests',not net,net[:3]);c.close()
    b.close()
