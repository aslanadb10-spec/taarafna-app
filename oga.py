# بحث رسمات 2D برخص بتسمح بالتجاري (CC0 / CC-BY / OGA-BY) من OpenGameArt
import re, json, html, io, os, urllib.request, urllib.parse
from PIL import Image, ImageDraw
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) Chrome/120'}), timeout=40).read()
os.makedirs('out', exist_ok=True); R = {}; W = 200
for k in ('badge', 'rank', 'frame', 'ornate frame', 'golden ui', 'wings', 'crown', 'shield', 'gems', 'treasure chest', 'fantasy gui', 'medal', 'avatar frame', 'jewel'):
    u = 'https://opengameart.org/art-search-advanced?' + urllib.parse.urlencode([('keys', k), ('field_art_type_tid[]', 9), ('sort_by', 'count'), ('sort_order', 'DESC'), ('items_per_page', 24)] + [('field_art_licenses_tid[]', x) for x in (2, 4, 17981, 10310)])
    try: h = get(u).decode('utf8', 'ignore')
    except Exception as e: print(k, 'ERR', e); continue
    it = re.findall(r'art-preview-title"><a href="([^"]+)">([^<]*)</a>.*?<img[^>]+src="([^"]+)"', h, re.S); R[k] = [dict(p='https://opengameart.org' + a, n=html.unescape(b), th=html.unescape(c)) for a, b, c in it][:12]; print(k, len(it), len(h))
ks = [k for k in R if R[k]]
for part in range(0, len(ks), 7):
    s = Image.new('RGB', (12 * W, 7 * 180), 'white'); d = ImageDraw.Draw(s)
    for r, k in enumerate(ks[part:part + 7]):
        for c, x in enumerate(R[k]):
            try: im = Image.open(io.BytesIO(get(x['th']))).convert('RGBA'); im.thumbnail((W - 6, 145)); s.paste(im, (c * W + 3, r * 180), im)
            except Exception as e: pass
            d.text((c * W + 3, r * 180 + 150), f'{k}{c}', fill='red'); d.text((c * W + 3, r * 180 + 163), x['n'].encode('ascii', 'ignore').decode()[:32], fill='black')
    s.save(f'out/oga{part // 7}.png')
json.dump(R, open('out/oga.json', 'w'), indent=1)
