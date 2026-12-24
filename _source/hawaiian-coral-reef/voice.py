"""Narration with Kokoro. Sentences are spoken one at a time so the animation knows when each begins."""
from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np, json, sys
k=Kokoro('tts/kokoro.onnx','tts/voices.bin')
# caption text, one entry per sentence; a second string is what the voice reads when spelling alone would mislead it
NAME='hˌuːmuhˌuːmunˌuːkunˌuːkuˌɑːpuˈɑːʔɑː' # said slowly, every vowel sounded
S=dict(
humu=[("The humuhumunukunukuāpuaʻa is Hawaii’s state fish.",'ðə '+NAME+' ɪz həwˈaɪiz stˈeɪt fˈɪʃ.'),("Chased into a crevice, it raises a spine.",None),("A smaller one locks it upright, like a trigger.",None)],
uhu=[("Hear that crunch?",None),("Parrotfish scrape algae off dead coral, grind up the rock, and pass it as sand.",None),("Hawaii’s white beaches are partly their work.",None)],
shark=[("Many sharks must swim to breathe.",None),("The whitetip reef shark can lie still, pumping water over its gills.",None),("It rests by day, and hunts at night.",None)],
honu=[("This turtle has come to be cleaned.",None),("It holds still while yellow tangs graze the algae off its shell.",None),("A smoother shell makes for easier swimming.",None)],
idol=[("The Moorish idol is the last of its family.",None),("The others are known only from fossils, found in Italian rock about fifty million years old.",None)],
tang=[("By day, a yellow tang is hard to miss.",None),("After dark, the yellow turns dull and gray, and a white line appears along its side.",None)],
urchin=[("This urchin’s spines work like chalk.",None),("In Hawaii, people once wrote with them, on slate and on black lava.",None),("Hence the name, slate pencil urchin.",None)],
worm=[("Each pair of little trees is a single worm.",None),("The trees are its gills, and they carry eyes.",None),("When a shadow passes, the worm is gone.",None)],
coral=[("Coral is not a plant.",None),("It is thousands of tiny animals, each with a ring of stinging tentacles.",None),("Algae inside them make most of their food.",None)],
lava=[("This reef grows on lava.",None),("After a flow cools, young corals drift in and settle.",None),("On open coasts, the coral can return in about twenty years.",None)])
GAP=dict(humu=[.24,.24],uhu=[.35,.28],shark=[.28,.28],honu=[.28,.28],idol=[.40],tang=[.45],urchin=[.35,.40],worm=[.32,.40],coral=[.35,.35],lava=[.40,.40])
# python3 voice.py            speaks everything;  python3 voice.py worm lava  only those
old=json.load(open('script.json')) if sys.argv[1:] else dict(text={},cues={});text,cues=old['text'],old['cues']
for n,L in S.items():
    if sys.argv[1:] and n not in sys.argv[1:]:continue
    out=[];t=0;c=[]
    for i,(cap,say) in enumerate(L):
        a,sr=k.create((say or cap).replace('’',"'"),voice='bm_george',speed=.98 if not say else 1.04,lang='en-gb',is_phonemes=bool(say));a=np.asarray(a,np.float32)
        q=np.where(np.abs(a)>.012)[0];a=a[max(0,q[0]-int(.03*sr)):q[-1]+int(.09*sr)];a[-int(.05*sr):]*=np.linspace(1,0,int(.05*sr));c.append(round(t,2));g=GAP[n][i] if i<len(L)-1 else 0;out+=[a,np.zeros(int(g*sr),np.float32)];t+=len(a)/sr+g
    a=np.concatenate(out);sf.write(f'tts/{n}.wav',a,sr);text[n]=' '.join(q[0] for q in L);cues[n]=c+[round(t,2)];print(n,len(text[n].split()),'words',round(t,2),'s',c)
json.dump(dict(text=text,cues=cues),open('script.json','w'),ensure_ascii=False,indent=1)
