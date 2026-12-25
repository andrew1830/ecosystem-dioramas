"""python3 close.py out subject seconds tx,ty,tz dx,dy,dz dist   a still from any viewpoint"""
import sys
from playwright.sync_api import sync_playwright
o,s,t,a,d,r=sys.argv[1:7]
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport=dict(width=800,height=800));pg.add_init_script("window.__rq=window.requestAnimationFrame;");pg.goto('file://'+__import__('os').path.abspath('index.html')+'');pg.wait_for_selector('body.ready',timeout=120000);pg.evaluate("__diorama.stop()")
    pg.evaluate("""([s,t,a,d,r])=>{const D=__diorama;for(let i=0;i<40;i++)D.step(.05);if(s>=0)D.select(s);for(let i=0;i<t*30;i++)D.step(1/30);const v=D.view,q=v.target.clone();v.move=null;v.min=.05;v.target.set(...a);q.set(...d).normalize().multiplyScalar(r);v.sph.setFromVector3(q);v.vt=v.vp=0;D.step(1e-4);for(const e of document.querySelectorAll('header,footer'))e.style.display='none';D.resize();D.draw()}""",[int(s),float(t),eval('['+a+']'),eval('['+d+']'),float(r)]);pg.wait_for_timeout(700);pg.screenshot(path=o);b.close()
