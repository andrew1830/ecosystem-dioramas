import base64,json,subprocess,re
b=lambda p:base64.b64encode(open(p,'rb').read()).decode()
subprocess.run('npx esbuild main.js --bundle --minify --format=iife --target=es2021 --outfile=out.js --log-level=error',shell=True,check=True)
k=['jaguar','toucan','macaw','lily','kapok']
dur={n:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',n+'.mp3'])) for n in k}
A=dict(scene=json.load(open('scene.json')),bin=b('scene.bin.gz'),detail='data:image/jpeg;base64,'+b('detail.jpg'),fluff='data:image/webp;base64,'+b('fluff.webp'),coat='data:image/webp;base64,'+b('jaguar.webp'),audio={n:b(n+'.mp3') for n in k+['amb']},dur=dur)
f='node_modules/@fontsource-variable/newsreader/files/newsreader-latin-wght-'
h=open('shell.html').read()
# the assets go in as many small scripts, so the loading bar can follow the download; the last tenth of the bar is for building the scene
def parts(A,size=250_000):
    s=re.sub(r'(?<=[\[:,])(-?)Infinity(?=[,\]}])',r'\g<1>1e999',json.dumps(A,separators=(',',':'),ensure_ascii=False)) # JSON has no Infinity, but 1e999 reads back as it
    json.loads(s,parse_constant=lambda c:1/0);n=range(0,len(s),size)
    return '\n'.join('<script>__part(%s,%.3f)</script>'%(json.dumps(s[i:i+size]).replace('<','\\u003c'),.88*min(1,(i+size)/len(s))) for i in n)
for a,v in(('%%F0%%',b(f+'normal.woff2')),('%%F1%%',b(f+'italic.woff2')),('%%A%%',parts(A)),('%%JS%%',open('out.js').read().replace('</script','<\\/script'))):h=h.replace(a,v)
open('index.html','w').write(h);print('MB',len(h)/1e6,dur)
