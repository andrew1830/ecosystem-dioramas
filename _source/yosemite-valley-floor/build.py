"""Bundles main.js, shell.html, the models, textures, fonts and sound into one index.html."""
import base64,json,subprocess,re,os
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
open('main.js','w').write(''.join(open(f'm{i}.js').read()+'\n' for i in(1,2,3,4)));subprocess.run('npx esbuild main.js --bundle --minify --format=iife --target=es2021 --outfile=out.js --log-level=error',shell=True,check=True)
S=json.load(open('script.json'));k=[n for n in S['text'] if os.path.exists(n+'.mp3')]
dur={n:round(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',n+'.mp3'])),2) for n in k}
dur=dur or {n:15. for n in S['text']}
im=lambda p:f'data:image/{"jpeg" if p.endswith("jpg") else "webp"};base64,'+b(p)
A=dict(scene=json.load(open('scene.json')),bin=b('scene.bin.gz'),audio={n:b(n+'.mp3') for n in k+['amb'] if os.path.exists(n+'.mp3')},dur=dur,text=S['text'],cues=S['cues'])
for n,p in dict(detail='detail.jpg',puff='puff.webp').items():
    if os.path.exists(p):A[n]=im(p)
f='node_modules/@fontsource-variable/newsreader/files/newsreader-latin-'
h=open('shell.html').read()
# the assets go in as many small scripts, so the loading bar can follow the download; the last tenth of the bar is for building the scene
def parts(A,size=250_000):
    s=re.sub(r'(?<=[\[:,])(-?)Infinity(?=[,\]}])',r'\g<1>1e999',json.dumps(A,separators=(',',':'),ensure_ascii=False)) # JSON has no Infinity, but 1e999 reads back as it
    json.loads(s,parse_constant=lambda c:1/0);n=range(0,len(s),size)
    return '\n'.join('<script>__part(%s,%.3f)</script>'%(json.dumps(s[i:i+size]).replace('<','\\u003c'),.88*min(1,(i+size)/len(s))) for i in n)
for a,v in(('%%F0%%',b(f+'wght-normal.woff2')),('%%F1%%',b(f+'wght-italic.woff2')),('%%A%%',parts(A)),('%%JS%%',open('out.js').read().replace('</script','<\\/script'))):h=h.replace(a,v)
open('index.html','w').write(h);print('MB',round(len(h.encode())/1e6,2),dur)
