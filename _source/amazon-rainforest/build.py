import base64,json,subprocess
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
subprocess.run('npx esbuild main.js --bundle --minify --format=iife --target=es2021 --outfile=out.js --log-level=error',shell=True,check=True)
k=['jaguar','toucan','macaw','lily','kapok']
dur={n:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',n+'.mp3'])) for n in k}
A=dict(scene=json.load(open('scene.json')),bin=b('scene.bin.gz'),detail='data:image/jpeg;base64,'+b('detail.jpg'),fluff='data:image/webp;base64,'+b('fluff.webp'),coat='data:image/webp;base64,'+b('jaguar.webp'),audio={n:b(n+'.mp3') for n in k+['amb']},dur=dur)
f='node_modules/@fontsource-variable/newsreader/files/newsreader-latin-wght-'
h=open('shell.html').read()
for a,v in(('%%F0%%',b(f+'normal.woff2')),('%%F1%%',b(f+'italic.woff2')),('%%A%%',json.dumps(A,separators=(',',':'))),('%%JS%%',open('out.js').read().replace('</script','<\\/script'))):h=h.replace(a,v)
open('index.html','w').write(h);print('MB',len(h)/1e6,dur)
