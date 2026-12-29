# أصوات البنات: مرجع الصوت مولّد بـKokoro (Apache-2.0، أصوات اصطناعية)، والكلام بـChatterbox Multilingual (MIT). بلا تقليد صوت حدا حقيقي
import os, sys, json, soundfile as sf, torch, numpy as np
V = sys.argv[1]; os.makedirs('out', exist_ok=True); torch.set_num_threads(4)
from kokoro import KPipeline
p = KPipeline(lang_code='a' if V[0] == 'a' else 'b'); txt = "Hello everyone, and welcome! I am so happy to see you here today. Come on in, have a seat, and let's have some fun together. You are going to love it, I promise!"
a = np.concatenate([np.asarray(x[2]) for x in p(txt, voice=V, speed=1.0)]); sf.write('ref.wav', a, 24000); sf.write(f'out/{V}_ref.wav', a, 24000)
_l = torch.load; torch.load = lambda *a, **k: _l(*a, **{**k, 'map_location': 'cpu'})
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
import inspect; print(inspect.signature(ChatterboxMultilingualTTS.from_pretrained), inspect.signature(ChatterboxMultilingualTTS.generate), flush=True)
m = None
for kw in ({'t3_model': 'v3'}, {}):
    try: m = ChatterboxMultilingualTTS.from_pretrained(device='cpu' if 0 else torch.device('cpu'), **kw); print('model', kw, flush=True); break
    except Exception as e: print(kw, repr(e)[:300], flush=True)
for k, (t, l) in json.load(open('voice.json')).items():
    try:
        torch.manual_seed(7); w = m.generate(t, language_id=l, audio_prompt_path='ref.wav', exaggeration=.6, cfg_weight=.4); sf.write(f'out/{V}_{k}.wav', w.squeeze(0).cpu().numpy(), m.sr); print(k, w.shape[-1] / m.sr, flush=True)
    except Exception as e: print(k, repr(e)[:400], flush=True)
