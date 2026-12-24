from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np
k=Kokoro('tts/kokoro.onnx','tts/voices.bin')
S=dict(smoker="Water can leave these vents at four hundred degrees Celsius. Yet it never boils. The crushing pressure of the deep ocean won't allow it.",
tubeworm="The giant tube worm has no mouth, and no gut. Billions of bacteria, living inside its body, make its food.",
crab="A young vent crab has eyes that form images. As it settles at the vents, it trades them for bare retinas, tuned to the dimmest light.",
pompeii="That pale fleece is alive. It is a coat of bacteria, and the Pompeii worm feeds it, with mucus from glands along its back.")
for n,t in S.items():
    a,sr=k.create(t,voice='bm_george',speed=.96,lang='en-gb');sf.write(f'tts/{n}.wav',a,sr);print(n,sr,round(len(a)/sr,2),float(abs(a).max()))
