"""Narration with Kokoro. Sentences are spoken one at a time so the animation knows when each begins."""
from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np, json, sys
k=Kokoro('tts/kokoro.onnx','tts/voices.bin')
# caption text, one entry per sentence; a second string is what the voice reads when spelling alone would mislead it
S=dict(
bear=[("Most of Yosemite’s black bears are not black.",None),("About nine in ten are brown.",None),("Others are cinnamon, or even blond. All are one species.",None)],
deer=[("A buck sheds his antlers each winter, then grows a new pair.",None),("They are living bone, fed by velvet.",None),("They can add a quarter inch a day.",None)],
wood=[("This is a pantry.",None),("Acorn woodpeckers drill a hole for every acorn.",None),("One tree can hold fifty thousand, and a family may use it for generations.",None)],
jay=[("That was not a hawk.",None),("It was this jay.",None),("Steller’s jays can copy the scream of a red-tailed hawk, a trick that may scare rivals away.","Steller's jays can copy the scream of a red tailed hawk, a trick that may scare rivals away.")],
dipper=[("This songbird hunts underwater.",None),("The dipper walks along the riverbed, picking insects from the stones.",None),("A clear third eyelid works like goggles.",None)],
trout=[("Rainbow trout swam up the Merced as far as this valley.",None),("Waterfalls stopped them here.",None),("Most lakes above had no fish, until people brought them.",None)],
frog=[("You know this call from the movies.",None),("Hollywood used local treefrogs, close kin of this one, for night scenes everywhere.","Hollywood used local tree frogs, close kin of this one, for night scenes everywhere."),("So screen jungles say ribbit.",None)],
oak=[("A black oak’s acorn takes two years to ripen.",None),("It starts one spring, waits out winter, and drops in its second fall.",None),("Bears, deer and woodpeckers are waiting.",None)],
pine=[("This bark comes apart like a jigsaw puzzle.",None),("That is armor.",None),("When fire comes through, the pieces pop off, and carry the heat away from the ponderosa.",None)],
snow=[("Look for green on this plant. There is none.",None),("The snow plant cannot live on sunlight.",None),("It takes its food from fungi, which get theirs from the roots of pines.",None)],
dog=[("These petals are not petals.",None),("They are leaves, turned white.",None),("The real dogwood flowers are the tiny ones packed in the middle, thirty or more to a head.",None)],
dome=[("Half Dome never lost half.",None),("About four fifths of that side may still be there.",None),("The rest split away along cracks in the granite, and left this wall.",None)],
falls=[("Yosemite Falls drops 2,425 feet.","Yosemite Falls drops two thousand, four hundred and twenty-five feet."),("It runs on melting snow.",None),("By August it is often a trickle, or dry.",None)])
GAP=dict(bear=[.40,.30],deer=[.30,.35],wood=[.40,.30],jay=[.25,.45],dipper=[.35,.35],trout=[.28,.35],frog=[.35,.30],oak=[.35,.35],pine=[.35,.40],snow=[.40,.32],dog=[.35,.40],dome=[.45,.30],falls=[.35,.40])
# python3 voice.py            speaks everything;  python3 voice.py frog oak  only those
old=json.load(open('script.json')) if sys.argv[1:] else dict(text={},cues={});text,cues=old['text'],old['cues']
for n,L in S.items():
    if sys.argv[1:] and n not in sys.argv[1:]:continue
    out=[];t=0;c=[]
    for i,(cap,say) in enumerate(L):
        ph=k.tokenizer.phonemize((say or cap).replace('’',"'"),lang='en-gb').replace('mˈɜːst','mɜːsˈɛd');a,sr=k.create(ph,voice='bm_george',speed=1.0,lang='en-gb',is_phonemes=True);a=np.asarray(a,np.float32)
        q=np.where(np.abs(a)>.012)[0];a=a[max(0,q[0]-int(.03*sr)):q[-1]+int(.09*sr)];a[-int(.05*sr):]*=np.linspace(1,0,int(.05*sr));c.append(round(t,2));g=GAP[n][i] if i<len(L)-1 else 0;out+=[a,np.zeros(int(g*sr),np.float32)];t+=len(a)/sr+g
    a=np.concatenate(out);sf.write(f'tts/{n}.wav',a,sr);text[n]=' '.join(q[0] for q in L);cues[n]=c+[round(t,2)];print(n,len(text[n].split()),'words',round(t,2),'s',c)
json.dump(dict(text=text,cues=cues),open('script.json','w'),ensure_ascii=False,indent=1)
