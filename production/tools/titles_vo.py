"""VO versions: hook text (H1–H6) + word-for-word captions of the voice-over, logo outro synced to 'ES Trans'.
Usage: titles_vo.py V1A|V2B [hook ids...]"""
import sys, json, subprocess
sys.path.insert(0, '/home/user/footage/tools')
import titles as T
import titles_v2b as B

v = sys.argv[1]
C = json.load(open(f'/home/user/footage/vo/captions_{v}.json'))
if v == 'V1A':
    import titles_v1a  # sets V1A hooks
    B.KEY = 'V1A_story_vo'; B.OUTRO_DIR = 'Україна 🇺🇦 → Молдова 🇲🇩'
    B.NAME = 'ES_Dec2026_V1A_Story-valizy_{}_VO_9x16'
else:
    B.KEY = 'V2B_tato_family_vo'; B.OUTRO_DIR = 'Молдова 🇲🇩 → Україна 🇺🇦'
    B.NAME = 'ES_Dec2026_V2B_Tato-chekaie_{}_VO_9x16'
B.SRC = T.SRC.format(B.KEY)
spec = json.load(open('/home/user/footage/tools/spec5.json'))[B.KEY]
t = 0
for x in spec[:-1]: t += x['b']-x['a']-x.get('td', 0)
B.OUTRO_T = round(t+spec[-1]['outro_at'], 2)
B.BODY = [(a, b, 'title', txt) for a, b, txt in C['caps']]
B.OUT = '/home/user/footage/final10/_vo_video'
hooks = sys.argv[2:] or list(B.HOOKS)
import os
for h in hooks:
    pc = f'/home/user/footage/vo/captions_{v}_{h}.json'
    if os.path.exists(pc):                       # own recorded voice hook
        Ch = json.load(open(pc)); B.BODY = [(a, b, 'title', txt) for a, b, txt in Ch['caps']]; B.HOOK_END = Ch['hook_end']
    else:
        B.BODY = [(a, b, 'title', txt) for a, b, txt in C['caps']]; B.HOOK_END = 1.75
    B.build(h)
    name = B.NAME.format(h)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{B.OUT}/{name}.mp4', '-i', f'/home/user/footage/vo/mix_vo_{v}.wav' if not os.path.exists(pc) else f'/home/user/footage/vo/vomix_{v}_{h}.wav',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart',
                    f'/home/user/footage/final10/{name}.mp4'], check=True)
    print('muxed', name, flush=True)
