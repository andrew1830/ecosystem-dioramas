"""Bundles main.js, shell.html, the models, textures, fonts and sound into one index.html."""
import base64,json,subprocess,re,os
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
subprocess.run('npx esbuild main.js --bundle --minify --format=iife --target=es2021 --outfile=out.js --log-level=error',shell=True,check=True)
k=['humu','uhu','shark','honu','idol','tang','urchin','worm','coral','lava'];S=json.load(open('script.json'))
dur={n:round(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',n+'.mp3'])),2) for n in k}
im=lambda p:f'data:image/{"jpeg" if p.endswith("jpg") else "webp"};base64,'+b(p)
A=dict(scene=json.load(open('scene.json')),bin=b('scene.bin.gz'),audio={n:b(n+'.mp3') for n in k+['amb']},dur=dur,text=S['text'],cues=S['cues'])
for n,p in dict(detail='detail.jpg',polyp='polyp.jpg',caustic='caustic.webp',puff='puff.webp',heroes='heroes.webp',heroes2='heroes2.webp',fishes='fishes.webp',honuT='honu.webp').items():
    if os.path.exists(p):A[n]=im(p)
# Newsreader, plus only the few letters Hawaiian adds
f='node_modules/@fontsource-variable/newsreader/files/newsreader-latin-'
for s in('normal','italic'):
    if not os.path.exists(f'mac-{s}.woff2'):subprocess.run(['pyftsubset',f+f'ext-wght-{s}.woff2','--unicodes=U+0100,U+0101,U+0112,U+0113,U+012A,U+012B,U+014C,U+014D,U+016A,U+016B','--flavor=woff2',f'--output-file=mac-{s}.woff2'],check=True)
    if not os.path.exists(f'oki-{s}.woff2'):
        subprocess.run(['pyftsubset',f+f'wght-{s}.woff2','--unicodes=U+2018','--flavor=woff2',f'--output-file=oki-{s}.woff2'],check=True)
        from fontTools.ttLib import TTFont
        t=TTFont(f'oki-{s}.woff2')
        for c in t['cmap'].tables:c.cmap={0x2BB:c.cmap[0x2018]} if 0x2018 in c.cmap else c.cmap
        t.flavor='woff2';t.save(f'oki-{s}.woff2')
h=open('shell.html').read()
# the assets go in as many small scripts, so the loading bar can follow the download; the last tenth of the bar is for building the scene
def parts(A,size=250_000):
    s=re.sub(r'(?<=[\[:,])(-?)Infinity(?=[,\]}])',r'\g<1>1e999',json.dumps(A,separators=(',',':'),ensure_ascii=False)) # JSON has no Infinity, but 1e999 reads back as it
    json.loads(s,parse_constant=lambda c:1/0);n=range(0,len(s),size)
    return '\n'.join('<script>__part(%s,%.3f)</script>'%(json.dumps(s[i:i+size]).replace('<','\\u003c'),.88*min(1,(i+size)/len(s))) for i in n)
for a,v in(('%%F0%%',b(f+'wght-normal.woff2')),('%%F1%%',b(f+'wght-italic.woff2')),('%%F2%%',b('mac-normal.woff2')),('%%F3%%',b('mac-italic.woff2')),('%%F4%%',b('oki-normal.woff2')),('%%F5%%',b('oki-italic.woff2')),('%%A%%',parts(A)),('%%JS%%',open('out.js').read().replace('</script','<\\/script'))):h=h.replace(a,v)
open('index.html','w').write(h);print('MB',round(len(h.encode())/1e6,2),dur)
