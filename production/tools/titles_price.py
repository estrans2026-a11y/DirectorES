"""Price series VO (від $400): video with per-recording hook text + word-for-word captions + outro price line; mux voice+music mix.
Usage: titles_price.py V1A|V2B [hook ids...]"""
import sys, json, subprocess, os, glob
sys.path.insert(0, '/home/user/footage/tools')
import titles as T
import titles_v2b as B
v = sys.argv[1]
if v == 'V1A':
    import titles_v1a
    B.KEY = 'V1A_story_vo'; B.OUTRO_DIR = 'Україна 🇺🇦 → Молдова 🇲🇩'; pref = 'ES_Dec2026_V1A_Story-valizy'
else:
    B.KEY = 'V2B_tato_family_vo'; B.OUTRO_DIR = 'Молдова 🇲🇩 → Україна 🇺🇦'; pref = 'ES_Dec2026_V2B_Tato-chekaie'
B.SRC = T.SRC.format(B.KEY)
spec = json.load(open('/home/user/footage/tools/spec5.json'))[B.KEY]
t = 0
for x in spec[:-1]: t += x['b']-x['a']-x.get('td', 0)
B.OUTRO_T = round(t+spec[-1]['outro_at'], 2)
B.OUTRO_PRICE = 'від $500 — залежно від міста'
from PIL import Image as _I
B.HEADER_PRICE = 'від $500 · залежно від міста'
B.HEADER_LOGO = _I.open('/home/user/DirectorES/assets/brand/symbol-light-2026-12-07.png').convert('RGBA')
B.FORCE = {'Приватна машина приїде прямо до вашого дому.': (1110, 0.66)}   # QC 07.12: off the mum's hair, onto the dark dress
B.NAME = pref + '_{}_VO-500_9x16'
B.OUT = '/home/user/footage/final12_price500/_video'
D = os.environ.get('VO_DIR', '/home/user/footage/vo/price400')
hooks = sys.argv[2:] or sorted(os.path.basename(p)[4:-14] for p in glob.glob(f'{D}/{v}_*_captions.json'))
for h in hooks:
    C = json.load(open(f'{D}/{v}_{h}_captions.json'))
    B.HOOKS[h] = C['hook_text']; B.HOOK_END = C['hook_end']
    B.BODY = []; B.SUBS = C['subs']                        # one fixed place, word by word (owner 07.12)
    B.build(h)
    name = B.NAME.format(h)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{B.OUT}/{name}.mp4', '-i', f'{D}/{v}_{h}_mix.wav', '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', f'/home/user/footage/final12_price500/{name}.mp4'], check=True)
    print('muxed', name, flush=True)
