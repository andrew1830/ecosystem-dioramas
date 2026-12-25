"""Joins the parts into scene.json and scene.bin.gz. Vertices are put in a space-filling order and stored as
differences, one byte plane at a time, which makes the file about a third smaller."""
import numpy as np, json, gzip, os
MODS=['land','trees','birds','creatures'];blob=bytearray();hd={};meta={};tot=0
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
# the two animals with bones
class Box(dict):
    @property
    def files(s):return list(s)
BZ=Box();RG={}
for n in('bear','deer'):
    Z=np.load(f'beasts/{n}.npz');RG[n]=json.load(open(f'beasts/{n}.json'))
    for q in Z.files:BZ[f'b_{n}|{q}']=Z[q]
for mod in MODS+['beasts']:
    Z=np.load(f'parts/{mod}.npz') if mod!='beasts' else BZ;J=json.load(open(f'parts/{mod}.json')) if mod!='beasts' else dict(meta=dict(rigs=RG),inst={});meta.update(J['meta']);names=list(dict.fromkeys(k.split('|')[0] for k in Z.files))
    for k in names:
        g=lambda q:Z[f'{k}|{q}'];V=g('V').astype(float);lo=V.min(0);hi=V.max(0);F=np.asarray(g('F'),np.int64);n=len(V)
        q=np.round((V-lo)/(hi-lo+1e-9)*16383).astype(np.int64);od=np.argsort(morton(q*4),kind='stable');inv=np.empty(n,np.int64);inv[od]=np.arange(n);F=inv[F];r=np.argmin(F,1);F=np.stack([F[np.arange(len(F)),(r+i)%3] for i in range(3)],1);F=F[np.lexsort((F[:,1],F[:,0]))]
        d=dict(n=n,f=len(F)*3,lo=np.round(lo,6).tolist(),hi=np.round(hi,6).tolist(),p=put(planes(q[od],2)),nr=put(planes(np.round(np.clip(g('N'),-1,1)*63)[od],1)),c=put(planes(np.round(np.clip(g('C'),0,1)*127)[od],1)),x=put(planes(np.round(np.clip(g('X'),0,1)*127)[od],1)))
        I=np.stack([F[:,0],F[:,1]-F[:,0],F[:,2]-F[:,0]],1);I[1:,0]=np.diff(F[:,0]);zz=lambda a:(a<<1)^(a>>63);I=zz(I);d['i']=put(np.concatenate([((I>>(8*b))&255).astype(np.uint8).T.ravel() for b in range(3)]))
        if f'{k}|uv' in Z.files:d['uv']=put(planes(np.round(np.clip(g('uv'),0,1)*32767)[od],2))
        if f'{k}|I' in Z.files:d['bi']=put(planes(g('I')[od],1));d['bw']=put(planes(g('W')[od],1))
        hd[k]=d
    for k,v in J['inst'].items():
        a=np.round(np.array(v,np.float32)*4096)/4096;hd['i_'+k]=dict(n=len(a),o=put(a.astype(np.float32)))
        if k in hd:tot+=hd[k]['f']//3*len(a)
tot+=sum(v['f']//3 for k,v in hd.items() if 'f' in v and 'i_'+k not in hd)
meta['at']=json.load(open('parts/marks.json'));hd['meta']=meta;open('scene.json','w').write(json.dumps(hd,separators=(',',':')));z=gzip.compress(bytes(blob),9);open('scene.bin.gz','wb').write(z);print('MB',round(len(z)/1e6,2),'raw',round(len(blob)/1e6,1),'triangles drawn',tot)
