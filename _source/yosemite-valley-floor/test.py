"""Clicks through everything, at desktop and phone sizes.  python3 test.py            both;  python3 test.py phone  just one"""
import sys
from playwright.sync_api import sync_playwright
ok=lambda n,c,x='':print('PASS' if c else 'FAIL',n,x)
args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=args)
    for label,opt in(('desktop',dict(viewport=dict(width=760,height=640))),('phone',dict(viewport=dict(width=390,height=844),has_touch=True,is_mobile=True,device_scale_factor=1))):
        if sys.argv[1:] and label not in sys.argv[1:]:continue
        c=b.new_context(**opt);pg=c.new_page();er=[];net=[]
        pg.on('pageerror',lambda e:er.append(str(e)));pg.on('console',lambda m:er.append(m.text) if m.type=='error' else None);pg.on('request',lambda r:net.append(r.url[:60]) if r.url.startswith('http') else None)
        pg.goto(__import__('os').environ.get('URL') or 'file://'+__import__('os').path.abspath('index.html'));pg.wait_for_selector('body.ready',timeout=90000)
        pg.evaluate("__diorama.setDpr(.28)");J=pg.evaluate;N=J('__diorama.SUBJECTS.length');print('--',label,N,'subjects')
        r=J("(()=>{const r=document.querySelector('#stage').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()");W,H=J('[innerWidth,innerHeight]');ok('fills the screen, no frame',r==[0,0,W,H] and J("getComputedStyle(document.querySelector('#stage')).boxShadow")=='none',r)
        ok('no overflow',J("document.documentElement.scrollWidth<=innerWidth"))
        for w,h in(((320,568),(360,740),(360,640),(375,553),(390,664),(390,844),(430,932),(844,390),(667,330),(1194,790),(820,1100)) if label=='phone' else((760,640),(1024,768),(1440,900),(820,1180),(1920,1080),(2560,1300))):
            pg.set_viewport_size(dict(width=w,height=h));pg.wait_for_timeout(250);bad=J('''()=>{const R=s=>document.querySelector(s).getBoundingClientRect(),o=[],d=__diorama,play=d.audio.play,row=document.querySelector('#nav .row')||document.querySelector('#nav'),strip=row.scrollWidth>row.clientWidth+2,cap=document.querySelector('#cap');d.audio.play=()=>{};
             for(let i=0;i<d.SUBJECTS.length;i++){d.select(i);const id=d.SUBJECTS[i].id;for(const e of document.querySelectorAll('.tools button,nav button,h1,#cap')){const r=e.getBoundingClientRect(),inStrip=strip&&row.contains(e);if((!inStrip&&(r.left<0||r.right>innerWidth))||r.top<0||r.bottom>innerHeight+.5||e.scrollWidth>e.clientWidth+1)o.push(id+' '+(e.id||e.textContent)+Math.round(r.bottom))}
              if(R('#cap').bottom>R('#nav').top+.5)o.push(id+' cap/nav');if(R('#cap').top<R('header>div').bottom)o.push(id+' cap/title')}
             if(R('h1').right>R('.tools').left)o.push('title/tools');const s=R('#stage');if(s.width!==innerWidth||s.height!==innerHeight)o.push('stage');d.audio.play=play;d.reset();d.view.move=null;d.resize();dispatchEvent(new Event('resize'));for(let i=0;i<60;i++)d.step(.05);const b=d.box,c=d.comp,x0=b[0]+c[0]*b[2],x1=b[0]+c[2]*b[2],y0=b[1]+c[1]*b[3],y1=b[1]+c[3]*b[3];if(x0<0||x1>innerWidth||y0<0||y1>R('#nav').top)o.push('case cut off '+[x0,y0,x1,y1].map(Math.round));if(x0<R('header>div').right&&y0<R('header>div').bottom-1)o.push('case/title');if(b[2]*(c[2]-c[0])<innerWidth*.5&&b[3]*(c[3]-c[1])<innerHeight*.5)o.push('case too small');return o}''');ok(f'layout {w}x{h}',not bad,bad)
        pg.set_viewport_size(dict(width=390 if label=='phone' else 760,height=844 if label=='phone' else 640));pg.wait_for_timeout(300)
        act=(lambda s:pg.locator(s).tap()) if label=='phone' else (lambda s:pg.locator(s).click())
        for i in range(N):
            act(f'#nav button:nth-child({i+1})');pg.wait_for_timeout(500)
            pg.wait_for_function("(i)=>{const a=__diorama.audio;return a.cur&&a.cur.id===__diorama.SUBJECTS[i].id}",arg=i,timeout=15000)
            pg.wait_for_function("!__diorama.view.move",timeout=60000)
            d=J("(()=>{const d=__diorama,s=d.SUBJECTS[d.focus];return [d.view.target.distanceTo(s.target),d.view.sph.radius-s.dist,d.audio.ctx.state,d.audio.cur.s.buffer.duration,document.querySelector('#cap h2').textContent,+getComputedStyle(document.querySelector('#cap')).opacity,d.audio.ctx.currentTime-d.audio.cur.at-d.clock[s.id],d.act[s.id]]})()")
            ok('nav '+d[4],(d[0]<.01 and abs(d[1])<.05 or J('__diorama.nearer')==1) and d[2]=='running' and d[3]<15,[round(x,2) if isinstance(x,float) else x for x in d])
            bx=J("(()=>{const a=document.querySelector('#cap').getBoundingClientRect(),n=document.querySelector('#nav').getBoundingClientRect(),s=document.querySelector('#stage').getBoundingClientRect();return [a.top,a.bottom,n.top,n.bottom,innerHeight,s.bottom]})()");ok(' caption clear of controls',bx[1]<=bx[2] and bx[3]<=bx[4] ,[round(x) for x in bx])
            pg.wait_for_timeout(350);st=J("(()=>{const b=document.querySelector('#nav button[aria-pressed=true]').getBoundingClientRect(),n=document.querySelector('#nav').getBoundingClientRect();return [n.left,b.left,b.right,n.right]})()");ok(' its button is in view',st[0]<=st[1] and st[2]<=st[3],[round(x) for x in st])
        act('#reset');pg.wait_for_timeout(200);pg.wait_for_function("!__diorama.view.move",timeout=60000);d=J("[__diorama.focus,__diorama.view.sph.radius,!!__diorama.audio.cur]");ok('reset',d[0]==-1 and d[1]>12 and not d[2],d)
        # how much of the opening view leads to each subject: corals, urchins and bare rock count too
        cov=J("(()=>{const d=__diorama,r=document.querySelector('#gl').getBoundingClientRect(),n={};if(!d.pick)return null;for(let i=0;i<60;i++)for(let j=0;j<75;j++){const k=d.pick({clientX:r.left+(i+.5)/60*r.width,clientY:r.top+(j+.5)/75*r.height});if(k>=0)n[d.SUBJECTS[k].id]=(n[d.SUBJECTS[k].id]||0)+1}return n})()")
        if cov is not None:ok('every subject can be tapped in the scene',len(cov)==N,cov)
        # click each subject in 3D
        for i in range(N):
            # hold the scene still while aiming (this browser draws slowly and fish move), at whichever of its shapes is in plain view
            J('__diorama.start&&__diorama.stop()')
            q=J("""(i)=>{const d=__diorama,r=document.querySelector('#gl').getBoundingClientRect(),see=()=>{const L=d.hit.filter(h=>h.userData.i===i).map(h=>{const v=h.position.clone();v.project(d.cam);return [r.left+(v.x*.5+.5)*r.width,r.top+(.5-v.y*.5)*r.height]});return d.pick?L.find(([x,y])=>d.pick({clientX:x,clientY:y})===i):L[0]};
             let q=see();for(let n=0;n<160&&!q;n++){d.view.idle=0;d.step(.05);if(n%4==0)q=see()}d.view.idle=0;return q||[0,0]}""",i) # if it is behind the reef, let it swim into view
            (pg.touchscreen.tap if label=='phone' else pg.mouse.click)(*q);pg.wait_for_timeout(300);ok('click object',J("__diorama.focus")==i,i);J('__diorama.start&&__diorama.start()');J("__diorama.reset()");pg.wait_for_function("!__diorama.view.move",timeout=60000)
        cx,cy=r[0]+r[2]*.12,r[1]+r[3]*.45
        if label=='desktop':
            th=J("__diorama.view.sph.theta");pg.mouse.move(cx,cy);pg.mouse.down();pg.mouse.move(cx+60,cy+10,steps=5);pg.mouse.up();pg.wait_for_timeout(200);ok('drag rotates',abs(J("__diorama.view.sph.theta")-th)>.2);ok('drag is not a click',J("__diorama.focus")==-1)
            a=J("__diorama.view.sph.radius");pg.mouse.wheel(0,-300);pg.wait_for_timeout(300);ok('wheel zoom',J("__diorama.view.sph.radius")<a-.5)
            pg.keyboard.press('3');pg.wait_for_timeout(200);ok('key 3',J("__diorama.focus")==2);pg.keyboard.press('Escape');pg.wait_for_timeout(200);ok('key Esc',J("__diorama.focus")==-1)
            if N>9:pg.keyboard.press('0');pg.wait_for_timeout(200);ok('key 0',J("__diorama.focus")==9);pg.keyboard.press('Escape');pg.wait_for_timeout(200)
        else:
            cd=c.new_cdp_session(pg);t=lambda k,pts:cd.send('Input.dispatchTouchEvent',dict(type=k,touchPoints=[dict(x=x,y=y,id=i) for i,(x,y) in enumerate(pts)]))
            th=J("__diorama.view.sph.theta");t('touchStart',[(cx,cy)]);[t('touchMove',[(cx+12*k,cy)]) for k in range(1,7)];t('touchEnd',[]);pg.wait_for_timeout(200);ok('swipe rotates',abs(J("__diorama.view.sph.theta")-th)>.2)
            a=J("__diorama.view.sph.radius");t('touchStart',[(150,cy),(230,cy)]);[t('touchMove',[(150-10*k,cy),(230+10*k,cy)]) for k in range(1,8)];t('touchEnd',[]);pg.wait_for_timeout(200);ok('pinch zoom',J("__diorama.view.sph.radius")<a-.5,[a,J("__diorama.view.sph.radius")])
        act('#audio');pg.wait_for_timeout(600);ok('mute',J("__diorama.audio.master.gain.value")<.01 and J("document.querySelector('#audio').getAttribute('aria-pressed')")=='true');act('#audio');pg.wait_for_timeout(600);ok('unmute',J("__diorama.audio.master.gain.value")>.98)
        act('#full');pg.wait_for_timeout(900);q=J("[!!document.fullscreenElement,document.body.classList.contains('immersive')]");ok('fullscreen on',q[1],q);act('#full');pg.wait_for_timeout(900);q=J("[!!document.fullscreenElement,document.body.classList.contains('immersive')]");ok('fullscreen off',not any(q),q)
        ok('no errors',not er,er[:3]);ok('no network requests',not net,net[:3]);c.close()
    b.close()
