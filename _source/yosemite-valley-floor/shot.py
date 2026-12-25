import sys,time
from playwright.sync_api import sync_playwright
# args: list of name:subject:time[:w:h]
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    pg=None;size=None
    for a in sys.argv[1:]:
        q=a.split(':');w,h=(int(q[3]),int(q[4])) if len(q)>4 else (720,880)
        if size!=(w,h):
            if pg:pg.close()
            pg=b.new_page(viewport=dict(width=w,height=h));pg.on('console',lambda m:print(m.type,'\n'.join(l for l in m.text.split('\n') if 'ERROR' in l or l.startswith('>') or 'Error' in l)[:900] or m.text[:200]) if m.type in('error','warning') and 'GPU stall' not in m.text else None);pg.on('pageerror',lambda e:print('ERR',str(e)[:400]))
            pg.add_init_script("window.__rq=window.requestAnimationFrame;window.requestAnimationFrame=f=>window.__hold?0:window.__rq(f);")
            pg.goto(__import__('os').environ.get('URL') or 'file://'+__import__('os').path.abspath('index.html'));pg.wait_for_function("document.body.classList.contains('ready')||/WebGL/.test(document.querySelector('#load').textContent)",timeout=120000);pg.add_style_tag(content='*,*::before,*::after{transition:none!important}');pg.evaluate("__diorama.stop()");size=(w,h)
        t=time.time()
        pg.evaluate("""([s,t])=>{const d=__diorama;d.reset();for(let i=0;i<80;i++)d.step(.05);if(s>=0)d.select(+s);for(let i=0;i<t*30;i++)d.step(1/30);d.resize();d.draw();document.querySelector('#cap').style.animation='none';if(s>=0){document.querySelector('#cap').style.cssText+='opacity:1;transform:none'}else document.querySelector('#cap').style.opacity=0}""",[int(q[1]),float(q[2])])
        pg.wait_for_timeout(1300);pg.screenshot(path=f'/tmp/{q[0]}.png');print(q[0],round(time.time()-t,1),pg.evaluate("JSON.stringify(__diorama.info())"))
    b.close()
