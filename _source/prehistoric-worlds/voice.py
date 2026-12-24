"""Narration with Kokoro. Sentences are spoken one at a time so the animation knows when each begins."""
from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np, json, sys
k=Kokoro('tts/kokoro.onnx','tts/voices.bin')
# one entry per sentence. Names the voice would stumble over are given as sounds in PH
S=dict(
dime=["This is not a dinosaur.","Dimetrodon died out tens of millions of years before the first one.","It is closer kin to you than to any reptile."],
eryops=["Eryops could not chew.","It thrust its head forward instead, forcing each catch back past rows of hooked teeth in the roof of its mouth."],
diplo=["Diplocaulus curled up in mud burrows to wait out the dry season.","It was not always safe there.","Chewed bones show that Dimetrodon dug it up and ate it."],
cala=["These trees are horsetails.","Their trunks were hollow, and some stood over thirty feet tall.","Their small cousins still grow beside streams today."],
coelo=["Coelophysis was built light, with hollow bones.","In 1998, one skull flew on a space shuttle, all the way to the Mir space station."],
desma=["Desmatosuchus wore armor plates, and long spikes on its shoulders.","It ate plants, and it was no dinosaur.","Its closest living relatives are crocodiles."],
placer=["Placerias may have weighed two tons.","It tore up tough plants and roots with its beak.","It may look like a reptile, but it sits on our side of the family tree."],
arau=["These conifers stood nearly two hundred feet tall.","Floods buried the fallen trunks, and minerals turned them to stone.","Today, this is Arizona’s Petrified Forest."],
brach=["Brachiosaurus may have needed hundreds of pounds of leaves a day.","Pockets of air inside its neck bones kept that long reach light enough to lift."],
stego=["Those spikes were weapons.","One Allosaurus tail bone has a hole punched into it.","A Stegosaurus spike fits the hole."],
allo=["Allosaurus had a weak bite for its size, but its jaws could open almost eighty degrees.","It may have swung its upper teeth down like an axe."],
flora=["There is no grass here, and there are no flowers.","Neither had appeared yet.","Ferns, cycads and conifers fed some of the largest animals ever to walk the Earth."],
spino=["Spinosaurus had a tail like a paddle.","In water tests, a model of it pushed about eight times harder than the tails of dinosaurs that lived on land."],
carch=["Carcharodontosaurus means shark-toothed lizard.","Its teeth had saw edges, and grew six inches long.","The skull alone was over five feet long."],
alan=["Alanqa was a flying reptile, not a dinosaur.","Its wings may have spanned twenty feet.","It had no teeth, and probably hunted on foot, stalking small prey."],
weich=["This is a fern.","Weichselia grew like a small tree.","Along these warm shores, it may have filled the place that mangroves fill today."],
rex=["T. rex bit down with about eight thousand pounds of force.","One Triceratops hip bone still carries nearly eighty of its tooth marks."],
trice=["These horns were probably used on other Triceratops.","Healed wounds on their frills sit just where a rival’s horns would strike.","The frill may have been a shield."],
anky=["The end of this tail is a club made of bone.","In close relatives, a large club could swing hard enough to break bones.","The target may have been a rival."],
magn=["Flowers were newcomers to the age of dinosaurs.","The ancestors of magnolias appeared before there were bees.","Beetles may have carried their pollen instead."])
PH={'Dimetrodon':'daɪmˈɛtɹədɒn','Eryops':'ˈɛɹiɒps','Diplocaulus':'dˌɪpləkˈɔːləs','Coelophysis':'sˌiːləfˈaɪsɪs','Desmatosuchus':'dˌɛzmætəsˈuːkəs','Placerias':'pləsˈɪəɹiəs','Brachiosaurus':'bɹˌækiəsˈɔːɹəs','Allosaurus':'ˌæləsˈɔːɹəs','Stegosaurus':'stˌɛɡəsˈɔːɹəs','Spinosaurus':'spˌaɪnəsˈɔːɹəs','Carcharodontosaurus':'kɑːkˌæɹədˌɒntəsˈɔːɹəs','Alanqa':'ɐlˈaŋkə','Weichselia':'vaɪksˈiːliə','Triceratops':'tɹaɪsˈɛɹətˌɒps','cycads':'sˈaɪkædz','T. rex':'tˈiː ɹˈɛks','Mir':'mˈɪə'}
def phon(t):
    """speak the text, but swap in the given sounds for the hard names"""
    import re
    keys=sorted(PH,key=len,reverse=True);parts=re.split('('+'|'.join(re.escape(q) for q in keys)+')',t);o=''
    for p in parts:
        if not p:continue
        if p in PH:o+=(' ' if o and not o.endswith(' ') else '')+PH[p]
        else:
            q=k.tokenizer.phonemize(p.strip(),'en-gb');m=re.match(r'^[,.!?;:]+',p.strip());o+=q if m or not o else ' '+q
            if p.endswith(' '):o+=' '
    return re.sub(r'\s+([,.!?;:])',r'\1',re.sub(r'\s+',' ',o)).strip()
old=json.load(open('script.json')) if sys.argv[1:] else dict(text={},cues={});text,cues=old['text'],old['cues']
for n,L in S.items():
    if sys.argv[1:] and n not in sys.argv[1:]:continue
    out=[];t=0;c=[];g=.34
    for i,cap in enumerate(L):
        q=phon(cap.replace('’',"'"));a,sr=k.create(q,voice='bm_george',speed=1.0,lang='en-gb',is_phonemes=True);a=np.asarray(a,np.float32);z=np.where(np.abs(a)>.012)[0];a=a[max(0,z[0]-int(.03*sr)):z[-1]+int(.09*sr)].copy();a[-int(.05*sr):]*=np.linspace(1,0,int(.05*sr));c.append(round(t,2));h=g if i<len(L)-1 else 0;out+=[a,np.zeros(int(h*sr),np.float32)];t+=len(a)/sr+h
        if '-v' in sys.argv or i==0:print('   ',q[:110])
    a=np.concatenate(out);sf.write(f'tts/{n}.wav',a,sr);text[n]=' '.join(L);cues[n]=c+[round(t,2)];print(n,len(text[n].split()),'words',round(t,2),'s',c)
json.dump(dict(text=text,cues=cues,ambLen=16),open('script.json','w'),ensure_ascii=False,indent=1)
