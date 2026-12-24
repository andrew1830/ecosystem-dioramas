"""The gallery cover: the opening view alone, 800 x 1000, without controls."""
import os,cv2
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport=dict(width=800,height=1000));pg.goto('file://'+os.path.abspath('index.html'));pg.wait_for_selector('body.ready',timeout=120000);pg.add_style_tag(content='header,footer,#marks{visibility:hidden!important}')
    pg.evaluate("""()=>{const d=__diorama;d.stop();d.setDpr(2);d.reset();d.setTime(2);for(let i=0;i<70;i++)d.step(.05);d.resize();const s=1080;d.box.splice(0,4,400-s*.5,500-s*1.25*.515,s,s*1.25);d.project();d.draw()}""");pg.wait_for_timeout(500);pg.screenshot(path='/tmp/cover.png');b.close()
cv2.imwrite('cover.webp',cv2.imread('/tmp/cover.png'),[cv2.IMWRITE_WEBP_QUALITY,88])
