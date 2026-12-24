"""Stills: python3 shot.py name:subject:seconds[:width:height]   subject is its place in SUBJECTS from 0; e0..e4 for a whole period; t2.5 for partway between two"""
import sys,time,os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    pg=None;size=None
    for a in sys.argv[1:]:
        q=a.split(':');w,h=(int(q[3]),int(q[4])) if len(q)>4 else (720,880)
        if size!=(w,h):
            if pg:pg.close()
            pg=b.new_page(viewport=dict(width=w,height=h));pg.on('console',lambda m:print(m.type,m.text[:900]) if m.type in('error','warning') and 'GPU stall' not in m.text and 'KHR_par' not in m.text and not m.text.startswith('audio') else None);pg.on('pageerror',lambda e:print('ERR',str(e)[:600]))
            pg.goto(os.environ.get('URL') or 'file://'+os.path.abspath('index.html'));pg.wait_for_function("document.body.classList.contains('ready')||/WebGL/.test(document.querySelector('#load').textContent)",timeout=180000);pg.add_style_tag(content='*,*::before,*::after{transition:none!important}');pg.evaluate("__diorama.stop()");size=(w,h)
        t=time.time()
        pg.evaluate("""([s,t])=>{const d=__diorama,E=/^[et]/.test(s);d.reset();const g=E?+s.slice(1):d.SUBJECTS[+s].era;d.setTime(Math.round(g));for(let i=0;i<70;i++)d.step(.05);if(!E){d.select(+s)}else if(s[0]==='t'){d.time.hold=true;d.time.want=g;d.time.s=g;for(let i=0;i<8;i++)d.step(.02)}d.view.idle=0;for(let i=0;i<t*30;i++){d.step(1/30);if(E)d.view.idle=0}d.resize();d.draw();const c=document.querySelector('#cap');c.style.animation='none';if(!E){c.style.cssText+='opacity:1;transform:none'}else c.style.opacity=0}""",[q[1],float(q[2])])
        pg.wait_for_timeout(900);pg.screenshot(path=f'/tmp/{q[0]}.png');print(q[0],round(time.time()-t,1),pg.evaluate("JSON.stringify(__diorama.info())"))
    b.close()
