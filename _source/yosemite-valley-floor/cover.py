"""The gallery cover: the opening view without title, markers or controls.  python3 cover.py cover.webp"""
import sys,os,cv2
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport=dict(width=800,height=1000));pg.goto('file://'+os.path.abspath('index.html'));pg.wait_for_selector('body.ready',timeout=120000);pg.evaluate("__diorama.stop()")
    pg.add_style_tag(content='header,footer,#marks,#load{display:none!important}')
    pg.evaluate("()=>{const d=__diorama,b=d.box;for(let i=0;i<60;i++)d.step(.05);d.view.idle=0;d.resize();const W=1064,H=1330;d.cam.setViewOffset(W,H,(W-800)/2,H*.512-500,800,1000);d.cam.updateMatrixWorld();d.draw()}");pg.wait_for_timeout(1200);pg.screenshot(path='/tmp/cover.png');b.close()
cv2.imwrite(sys.argv[1],cv2.imread('/tmp/cover.png'),[cv2.IMWRITE_WEBP_QUALITY,86])
