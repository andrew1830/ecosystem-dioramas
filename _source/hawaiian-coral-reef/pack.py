"""Joins the parts into scene.json and scene.bin.gz. Vertices are put in a space-filling order and stored as
differences, one byte plane at a time, which makes the file about a third smaller."""
import numpy as np, json, gzip, os
MODS=['reef','corals','fish','fish2','shark','turtle','macro'];blob=bytearray();hd={};meta={};tot=0
def put(a):
    while len(blob)%4:blob.append(0)
    o=len(blob);blob.extend(a.tobytes());return o
def planes(a,nb):
    """columns of integers -> differences -> zigzag -> byte planes"""
    a=np.asarray(a,np.int64);d=np.diff(a,axis=0,prepend=0);d=((d<<1)^(d>>63));return np.concatenate([((d>>(8*b))&255).astype(np.uint8).T.ravel() for b in range(nb)])
def morton(q):
    q=q.astype(np.uint64)>>np.uint64(6);r=np.zeros(len(q),np.uint64)
    for b in range(10):
        for c in range(3):r|=((q[:,c]>>np.uint64(b))&np.uint64(1))<<np.uint64(3*b+c)
    return r
# close-up models replace a few of the ordinary corals and worms: those are left out here
CLEAR=json.load(open('parts/macro.json'))['meta']['clear'] if os.path.exists('parts/macro.json') else []
for mod in MODS:
    if not os.path.exists(f'parts/{mod}.npz'):print('missing',mod);continue
    Z=np.load(f'parts/{mod}.npz');J=json.load(open(f'parts/{mod}.json'));meta.update(J['meta']);names=list(dict.fromkeys(k.split('|')[0] for k in Z.files))
    for k in names:
        g=lambda q:Z[f'{k}|{q}'];V=g('V').astype(float);lo=V.min(0);hi=V.max(0);F=np.asarray(g('F'),np.int64);n=len(V)
        q=np.round((V-lo)/(hi-lo+1e-9)*16383).astype(np.int64);od=np.argsort(morton(q*4),kind='stable');inv=np.empty(n,np.int64);inv[od]=np.arange(n);F=inv[F];r=np.argmin(F,1);F=np.stack([F[np.arange(len(F)),(r+i)%3] for i in range(3)],1);F=F[np.lexsort((F[:,1],F[:,0]))]
        d=dict(n=n,f=len(F)*3,lo=np.round(lo,6).tolist(),hi=np.round(hi,6).tolist(),p=put(planes(q[od],2)),nr=put(planes(np.round(np.clip(g('N'),-1,1)*63)[od],1)),c=put(planes(np.round(np.clip(g('C'),0,1)*127)[od],1)),x=put(planes(np.round(np.clip(g('X'),0,1)*127)[od],1)))
        I=np.stack([F[:,0],F[:,1]-F[:,0],F[:,2]-F[:,0]],1);I[1:,0]=np.diff(F[:,0]);zz=lambda a:(a<<1)^(a>>63);I=zz(I);d['i']=put(np.concatenate([((I>>(8*b))&255).astype(np.uint8).T.ravel() for b in range(3)]))
        if f'{k}|uv' in Z.files:d['uv']=put(planes(np.round(np.clip(g('uv'),0,1)*32767)[od],2))
        hd[k]=d
    for k,v in J['inst'].items():
        m=len(v);v=[q for q in v if mod=='macro' or not any(c[0]==k and np.linalg.norm(np.array(q[:3])-c[1:4])<c[4] for c in CLEAR)]
        if len(v)<m:print('left out',m-len(v),k)
        a=np.round(np.array(v,np.float32)*4096)/4096;hd['i_'+k]=dict(n=len(a),o=put(a.astype(np.float32)))
        if k in hd:tot+=hd[k]['f']//3*len(a)
tot+=sum(v['f']//3 for k,v in hd.items() if 'f' in v and 'i_'+k not in hd)
meta.pop('clear',None);hd['meta']=meta;open('scene.json','w').write(json.dumps(hd,separators=(',',':')));z=gzip.compress(bytes(blob),9);open('scene.bin.gz','wb').write(z);print('MB',round(len(z)/1e6,2),'raw',round(len(blob)/1e6,1),'triangles drawn',tot)
