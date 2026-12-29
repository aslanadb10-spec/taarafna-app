# رسم بموديل مفتوح (Z-Image-Turbo، Apache-2.0) على المعالج عن طريق stable-diffusion.cpp
import json, os, re, sys, subprocess, urllib.request, zipfile, glob, time
def api(u): return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'x', **({'Authorization': 'Bearer ' + os.environ['GT']} if 'api.github.com' in u and os.environ.get('GT') else {})}), timeout=60).read())
def files(r): return [x['rfilename'] for x in api('https://huggingface.co/api/models/' + r)['siblings']]
def lic(r): d = api('https://huggingface.co/api/models/' + r); return d.get('cardData', {}).get('license'), d.get('gated')
def dl(r, f, o): subprocess.run(['curl', '-fsSL', '--retry', '3', '-o', o, f'https://huggingface.co/{r}/resolve/main/{f}'], check=True); print(r, f, os.path.getsize(o) >> 20, 'MB', flush=True)
os.makedirs('out', exist_ok=True); os.makedirs('w', exist_ok=True)
for r in ('Tongyi-MAI/Z-Image-Turbo', 'Qwen/Qwen3-4B', 'black-forest-labs/FLUX.1-schnell'):
    try: print('LICENSE', r, lic(r), flush=True)
    except Exception as e: print(r, e)
def pick(repos, pats):
    for r in repos:
        try: F = files(r)
        except Exception as e: print(r, e); continue
        print(r, [f for f in F if f.endswith(('gguf', 'safetensors'))][:14], flush=True)
        for p in pats:
            m = [f for f in F if re.search(p, f, re.I)]
            if m: return r, m[0]
    raise SystemExit('no file ' + str(pats))
dl(*pick(['leejet/Z-Image-Turbo-GGUF', 'unsloth/Z-Image-Turbo-GGUF', 'jayn7/Z-Image-Turbo-GGUF'], [r'q6_k.*gguf', r'q5.*gguf', r'q4.*gguf']), 'w/m.gguf')
dl(*pick(['unsloth/Qwen3-4B-GGUF', 'Qwen/Qwen3-4B-GGUF'], [r'q4_k_m\.gguf']), 'w/t.gguf')
dl(*pick(['Comfy-Org/z_image_turbo'], [r'vae/ae\.safetensors', r'ae\.safetensors']), 'w/v.safetensors')
rel = api('https://api.github.com/repos/leejet/stable-diffusion.cpp/releases?per_page=5'); A = [a for r in rel for a in r['assets']]; print([a['name'] for a in A][:14], flush=True)
a = next(a for a in A if re.search(r'linux.*x86_64', a['name'], re.I) and not re.search('vulkan|rocm|cuda', a['name'], re.I)); subprocess.run(['curl', '-fsSL', '-o', 'w/s.zip', a['browser_download_url']], check=True); zipfile.ZipFile('w/s.zip').extractall('w/s')
B = next(p for p in glob.glob('w/s/**/*', recursive=True) if os.path.basename(p) in ('sd-cli', 'sd')); os.chmod(B, 0o755); env = dict(os.environ, LD_LIBRARY_PATH=os.path.abspath(os.path.dirname(B)))
it = json.load(open('gen.json'))[sys.argv[1]]; X = []
if 'init' in it:
    from PIL import Image, ImageDraw, ImageFilter
    subprocess.run(['tar', 'xzf', it['src'], '-C', 'w'], check=True); U = it.get('up', 1); im = Image.open('w/' + it['init']).convert('RGB').crop(it['crop']); im = im.resize((im.width * U, im.height * U), 3); im.save('w/i.png'); m = Image.new('L', im.size); x0, y0 = it['crop'][:2]; ImageDraw.Draw(m).ellipse([(v - o) * U for v, o in zip(it['mask'], (x0, y0, x0, y0))], fill=255); m.save('w/k.png'); X = ['--init-img', 'w/i.png', '--mask', 'w/k.png', '--strength', str(it['s'])]
t = time.time(); r = subprocess.run([B, '--diffusion-model', 'w/m.gguf', '--vae', 'w/v.safetensors', '--llm', 'w/t.gguf', '-p', it['p'], '--cfg-scale', '1.0', '--steps', '12' if X else '8', '-W', str(it['w']), '-H', str(it['h']), '-s', str(it.get('seed', 11)), '--diffusion-fa', '--vae-tiling', '-t', '4', '-o', f'out/{sys.argv[1]}_0.png'] + X, env=env, capture_output=True, text=True); print(r.returncode, round(time.time() - t), 's', (r.stdout + r.stderr)[-900:], flush=True)
