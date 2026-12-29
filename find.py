import json, gzip, re, urllib.request, concurrent.futures as F, io, math
from PIL import Image, ImageDraw
B = 'https://huggingface.co/datasets/allenai/objaverse/resolve/main/'
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read()
paths = json.loads(gzip.decompress(get(B + 'object-paths.json.gz')))
Q = {'wings': r'\bwings?\b', 'crown': r'\bcrown\b|\btiara|diadem', 'shield': r'\bshield\b', 'badge': r'\bbadge|\bemblem|\bmedal(lion)?\b|\brank\b|insignia', 'frame': r'(ornate|gold(en)?|baroque|picture|mirror|royal|fantasy) ?frame|ornate mirror|baroque mirror|\bmirror\b', 'ornament': r'\bornament|baroque|rococo|filigree|\bmolding|acanthus|\bcartouche', 'chest': r'treasure ?(chest|box)|loot ?(chest|box)|fantasy chest|magic chest', 'gem': r'\bgems?\b|\bruby\b|sapphire|emerald|heart (gem|crystal|jewel)', 'dragon': r'(gold(en)?|chinese) dragon|dragon (head|statue|ornament)', 'eagle': r'\beagle\b|falcon', 'laurel': r'laurel|\bwreath', 'jewelry': r'\bbrooch|\bnecklace|\bpendant|amulet', 'lionhead': r'lion ?(head|crest|relief)', 'throne': r'\bthrone', 'star': r'(gold(en)?|3d|glowing) star\b|star (badge|trophy|award)'}
R = {k: re.compile(v, re.I) for k, v in Q.items()}; BAD = re.compile(r'zelda|captain america|police|navy|army|nazi|soviet|ww2|aircraft|plane|chicken|buffalo|red bull|ferrari|lambo|bugatti|porsche|bmw|mercedes|audi|disney|marvel|game of thrones|pokemon|zelda|skyrim|warcraft|minecraft|roblox|gta|fortnite|harley|ducati|yamaha|kawasaki|honda|suzuki|rolex|voxel|skull|scan|nissan|toyota|mclaren|ford|dodge|chevrolet|simba|gundam|lego|star wars|horror|zombie|broken|ruin|wreck|iphone|quran|elden|souls|witcher', re.I)
hit = {k: [] for k in Q}
def one(i):
    try: d = json.loads(gzip.decompress(get(B + f'metadata/000-{i:03d}.json.gz')))
    except Exception as e: print(i, e); return []
    o = []
    for u, a in d.items():
        if a.get('license') not in ('by', 'cc0'): continue
        n = a.get('name', '')
        if BAD.search(n + ' ' + ' '.join(t['name'] for t in a.get('tags', []))): continue
        for k, r in R.items():
            if r.search(n):
                th = sorted(a['thumbnails']['images'], key=lambda x: abs(x['width'] - 256)); o.append((k, dict(uid=u, n=n, like=a.get('likeCount', 0), view=a.get('viewCount', 0), lic=a['license'], by=a['user']['displayName'], url=a.get('viewerUrl'), faces=a.get('faceCount'), th=th[0]['url'] if th else '', path=paths.get(u), anim=a.get('animationCount'))))
    return o
with F.ThreadPoolExecutor(8) as ex:
    for o in ex.map(one, range(160)):
        for k, x in o: hit[k].append(x)
out = {}; W = 190
import os; os.makedirs('out', exist_ok=True)
rows = []
for k, l in hit.items():
    l = [x for x in l if x['path']]; l.sort(key=lambda x: -x['like']); out[k] = l[:12]; print(k, len(l))
ks = list(out)
for part in range(0, len(ks), 7):
    s = Image.new('RGB', (12 * W, 7 * (W - 20)), 'white'); d = ImageDraw.Draw(s)
    for r, k in enumerate(ks[part:part + 7]):
        for c, x in enumerate(out[k]):
            try: im = Image.open(io.BytesIO(get(x['th']))).convert('RGB'); im.thumbnail((W - 6, 140)); s.paste(im, (c * W + 3, r * (W - 20)))
            except Exception as e: pass
            d.text((c * W + 3, r * (W - 20) + 141), f"{k}{c} {x['lic']} L{x['like']} F{(x['faces'] or 0)//1000}k", fill='red'); d.text((c * W + 3, r * (W - 20) + 154), x['n'].encode('ascii', 'ignore').decode()[:30], fill='black')
    s.save(f'out/sheet{part // 7}.png')
json.dump(out, open('out/pick.json', 'w'), ensure_ascii=False, indent=1)
