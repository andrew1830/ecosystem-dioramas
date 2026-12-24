"""Joins animals, plants and land into scene.json and scene.bin.gz. Vertices are put in a space-filling order and stored as
differences, one byte plane at a time, which makes the file about a third smaller."""
import numpy as np, json, gzip, os, glob
blob=bytearray();hd={};meta={}
def put(a):
    while len(blob)%4:blob.append(0)
    o=len(blob);blob.extend(a.tobytes());return o
def planes(a,nb):
    a=np.asarray(a,np.int64);d=np.diff(a,axis=0,prepend=0);d=((d<<1)^(d>>63));return np.concatenate([((d>>(8*b))&255).astype(np.uint8).T.ravel() for b in range(nb)])
def morton(q):
    q=q.astype(np.uint64)>>np.uint64(6);r=np.zeros(len(q),np.uint64)
    for b in range(10):
        for c in range(3):r|=((q[:,c]>>np.uint64(b))&np.uint64(1))<<np.uint64(3*b+c)
    return r
def add(k,Z,bits=14):
    V=Z['V'].astype(float);F=np.asarray(Z['F'],np.int64);lo=V.min(0);hi=V.max(0);n=len(V);mx=(1<<bits)-1
    q=np.round((V-lo)/(hi-lo+1e-9)*mx).astype(np.int64);od=np.argsort(morton(q<<(16-bits)),kind='stable') if k.startswith('b_') else np.arange(n);inv=np.empty(n,np.int64);inv[od]=np.arange(n);F=inv[F];r=np.argmin(F,1);F=np.stack([F[np.arange(len(F)),(r+i)%3] for i in range(3)],1);F=F[np.lexsort((F[:,1],F[:,0]))]
    d=dict(n=n,f=len(F)*3,q=mx,lo=np.round(lo,6).tolist(),hi=np.round(hi,6).tolist(),p=put(planes(q[od],2)),nr=put(planes(np.round(np.clip(Z['N'],-1,1)*63)[od],1)),c=put(planes(np.round(np.clip(Z['C'],0,1)*63)[od],1)),x=put(planes(np.round(np.clip(Z['X'],0,1)*127)[od],1)))
    I=np.stack([F[:,0],F[:,1]-F[:,0],F[:,2]-F[:,0]],1);I[1:,0]=np.diff(F[:,0]);I=(I<<1)^(I>>63);d['i']=put(np.concatenate([((I>>(8*b))&255).astype(np.uint8).T.ravel() for b in range(3)]))
    if 'I' in Z:d['bi']=put(planes(Z['I'][od],1));d['bw']=put(planes(Z['W'][od],1))
    hd[k]=d
sz=lambda:len(gzip.compress(bytes(blob),6))/1e6
Z=np.load('parts/plants.npz')
for k in dict.fromkeys(q.split('|')[0] for q in Z.files):add(k,{q:Z[f'{k}|{q}'] for q in'VNCFX'},12)
print('plants MB',round(sz(),2))
R={}
for p in sorted(glob.glob('beasts/*.npz')):n=os.path.basename(p)[:-4];Z=np.load(p);add('b_'+n,{q:Z[q] for q in Z.files});R[n]=json.load(open(p[:-4]+'.json'))
print('+ animals MB',round(sz(),2))
J=json.load(open('parts/land.json'));meta.update(J['meta']);meta['rigs']=R
for k,v in J['inst'].items():a=np.round(np.array(v,np.float32)*4096)/4096;hd['i_'+k]=dict(n=len(a),o=put(a.astype(np.float32)))
H=np.load('parts/heights.npy').astype(np.int64);d=np.diff(H,axis=2,prepend=0);d[:,1:,0]-=0;d=((d<<1)^(d>>63));hd['heights']=dict(o=put(np.concatenate([((d>>(8*b))&255).astype(np.uint8).ravel() for b in range(3)])))
hd['meta']=meta;open('scene.json','w').write(json.dumps(hd,separators=(',',':')));z=gzip.compress(bytes(blob),9);open('scene.bin.gz','wb').write(z);print('all MB',round(len(z)/1e6,2),'raw',round(len(blob)/1e6,1))
for e in range(5):print('era',e,'plant triangles',sum(hd[k.split('_',2)[2]]['f']//3*v['n'] for k,v in hd.items() if k.startswith(f'i_{e}_')))
