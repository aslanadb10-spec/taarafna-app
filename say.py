# كل جملة بكذا كتابة وكذا بذرة، وWhisper بيسمعهن وبيختار الأوضح (المالك 30/12 01:32: «في كلمات ما عم تطلع نظامية متل مبروك»)
import os, sys, json, re, difflib, soundfile as sf, torch, numpy as np
K = sys.argv[1]; L = json.load(open('say.json'))[K]; os.makedirs('out', exist_ok=True); torch.set_num_threads(4); V = 'af_bella'
from kokoro import KPipeline
p = KPipeline(lang_code='a'); txt = "Hello everyone, and welcome! I am so happy to see you here today. Come on in, have a seat, and let's have some fun together. You are going to love it, I promise!"
sf.write('ref.wav', np.concatenate([np.asarray(x[2]) for x in p(txt, voice=V, speed=1.0)]), 24000)
_l = torch.load; torch.load = lambda *a, **k: _l(*a, **{**k, 'map_location': 'cpu'})
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
try: m = ChatterboxMultilingualTTS.from_pretrained(device=torch.device('cpu'), t3_model='v3')
except Exception as e: print(repr(e)[:200]); m = ChatterboxMultilingualTTS.from_pretrained(device=torch.device('cpu'))
from faster_whisper import WhisperModel
W = WhisperModel('large-v3', device='cpu', compute_type='int8', cpu_threads=4)
nz = lambda s: re.sub(r'\s+', ' ', re.sub(r'[^\w\s]', '', re.sub(r'[\u064B-\u0652\u0640]', '', s.lower())).translate(str.maketrans('أإآةى', 'اااهي'))).strip(); R = []
for ti, t in enumerate(L['t']):
    for sd in L.get('s', [1, 2, 3, 4]):
        for ex, cf in ((.5, .5), (.65, .35)):
            try:
                torch.manual_seed(sd); w = m.generate(t, language_id=L['l'], audio_prompt_path='ref.wav', exaggeration=ex, cfg_weight=cf).squeeze(0).cpu().numpy(); f = f'out/{K}_{ti}{sd}{int(ex * 100)}.wav'; sf.write(f, w, m.sr); sg, _ = W.transcribe(f, language=L['l'], beam_size=5); sg = list(sg); h = ' '.join(x.text for x in sg); lp = float(np.mean([x.avg_logprob for x in sg])) if sg else -9; q = max(difflib.SequenceMatcher(None, nz(h), nz(x)).ratio() for x in L['ok']); R.append((round(q + .15 * lp - .03 * max(0, len(w) / m.sr - L.get('d', 3)), 3), round(q, 2), round(lp, 2), round(len(w) / m.sr, 2), f, h)); print(*R[-1], flush=True)
            except Exception as e: print(repr(e)[:200], flush=True)
R.sort(reverse=True); keep = {r[4] for r in R[:4]}; [os.remove(r[4]) for r in R if r[4] not in keep]; json.dump(R, open(f'out/{K}.json', 'w'), ensure_ascii=False, indent=0)
