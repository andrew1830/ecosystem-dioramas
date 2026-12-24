from kokoro_onnx import Kokoro
import soundfile as sf
k=Kokoro('tts/kokoro.onnx','tts/voices.bin')
S=dict(jaguar="When the river floods this forest, jaguars don't leave. They climb. For up to four months they live in the treetops, hunting, mating, and raising their young.",
toucan="A toucan's bill is also a radiator. Tests on the toco toucan showed that it sheds body heat, by sending warm blood into its bill.",
macaw="Look at the bare white cheek. Captive blue and yellow macaws have been seen to blush, and ruffle their head feathers, when a familiar keeper talks to them.",
lily="The giant water lily opens white at dusk, then closes, with beetles trapped inside. By the next evening it has turned pink, and lets them go.",
kapok="Kapok pods burst into silky fluff, light and water resistant. It helps the seeds ride the wind, and float across the flooded forest.")
for n,t in S.items():
    a,sr=k.create(t,voice='bm_george',speed=.97,lang='en-gb');sf.write(f'tts/{n}.wav',a,sr);print(n,round(len(a)/sr,2))
