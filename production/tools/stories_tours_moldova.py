"""English storytelling stories «Tours in Moldova» (6 x 1080x1920). Real guests: group from Spain, team from Cyprus (photos/reviews from owner, 2026-12-09).
Headlines Bebas Neue (Latin only, per brand kit), body Manrope. Run: python3 stories_tours_moldova.py"""
import json, os, subprocess
ROOT = '/home/user/DirectorES'
SRC = f'{ROOT}/assets/clients-2026-12-tours'
OUT = f'{ROOT}/assets/stories-2026-12-09-tours-moldova'
WORK = '/home/user/footage/tours/html'; os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True)
MAN = f'{ROOT}/assets/brand/fonts/Manrope-VariableFont_wght.ttf'
BEB = f'{ROOT}/assets/brand/fonts/BebasNeue-Regular.ttf'
SYMBOL = f'{ROOT}/assets/brand/symbol-dark.png'
CSS = f"""@font-face{{font-family:'Manrope';src:url('file://{MAN}');font-weight:200 800}}
@font-face{{font-family:'Bebas';src:url('file://{BEB}')}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden}}
body{{font-family:'Manrope',sans-serif;color:#141417;-webkit-font-smoothing:antialiased;position:relative;background:#F6F4F2;
background-image:linear-gradient(rgba(214,208,196,.55) 2px,transparent 2px),linear-gradient(90deg,rgba(214,208,196,.55) 2px,transparent 2px);background-size:120px 120px;background-position:-1px -1px}}
.lbl{{display:inline-block;background:#D6D0C4;color:#141417;font-weight:600;font-size:36px;letter-spacing:-.01em;padding:8px 22px 12px}}
.t{{font-family:'Bebas',sans-serif;font-size:140px;line-height:.9;letter-spacing:.005em;margin-top:26px}}
.l{{margin-top:22px;font-size:38px;line-height:1.3;font-weight:500;letter-spacing:-.01em;color:rgba(20,20,23,.78);max-width:920px}}
.frame{{position:absolute;left:64px;right:64px;top:250px;height:780px;border-radius:40px;overflow:hidden;background:#141417}}
.frame img{{width:100%;height:100%;object-fit:cover}}
.txt{{position:absolute;left:64px;right:64px;top:1072px}}
.head{{display:flex;justify-content:space-between;align-items:center}} .head img{{height:46px}}
.foot{{position:absolute;left:64px;right:64px;top:1536px;display:flex;justify-content:space-between;align-items:center;font-size:24px;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:rgba(20,20,23,.55)}}
.foot img{{height:42px}}
.pill{{display:inline-block;margin-top:40px;background:#141417;color:#F6F4F2;font-weight:600;font-size:34px;padding:22px 40px;border-radius:999px}}
.q{{font-family:'Bebas',sans-serif;font-size:104px;line-height:.95;letter-spacing:.005em}}
.src{{margin-top:18px;font-size:28px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:rgba(20,20,23,.55)}}
.bub{{display:block;margin-top:26px;width:760px;border-radius:26px;box-shadow:0 18px 40px rgba(20,20,23,.18)}}
.row{{display:flex;align-items:center;gap:26px;padding:26px 0;border-top:2px solid rgba(20,20,23,.12);font-size:44px;font-weight:600;letter-spacing:-.02em}}
.row:last-child{{border-bottom:2px solid rgba(20,20,23,.12)}}
.row b{{font-family:'Bebas',sans-serif;font-weight:400;font-size:56px;color:#8a8378;width:70px}}
"""
FOOT = f'<div class="foot"><span>ES TRANS</span><img src="file://{SYMBOL}"></div>'
def photo_story(img, pos, lbl, t, l, extra=''):
    return (f'<div class="frame"><img src="file://{SRC}/{img}" style="object-position:{pos}"></div>'
            f'<div class="txt"><div class="head"><span class="lbl">{lbl}</span><img src="file://{SYMBOL}"></div><p class="t">{t}</p><p class="l">{l}</p>{extra}</div>')
S = []
S.append(('cover', photo_story('11.png', '50% 50%', '[ real guests, real trips ]', 'Moldova, shown<br>by locals',
          'We organise private tours for guests from abroad: wineries, monasteries and old&nbsp;villages.')))
S.append(('spain', photo_story('13.png', '50% 60%', '[ 01 · guests from Spain ]', 'A group<br>from Spain',
          'Airport pickup, Cricova winery, Old&nbsp;Orhei and&nbsp;more, then back to&nbsp;the&nbsp;airport.')))
S.append(('reviews', '<div style="position:absolute;left:64px;right:64px;top:270px">'
          f'<div class="head"><span class="lbl">[ what they told us ]</span><img src="file://{SYMBOL}"></div>'
          '<p class="q" style="margin-top:44px">“A magnificent<br>chauffeur-guide.<br>A fantastic tour.”</p>'
          f'<img class="bub" src="file://{SRC}/rev1.png">'
          '<p class="q" style="margin-top:70px">“Today’s visit was<br>great, we loved it.”</p>'
          f'<img class="bub" src="file://{SRC}/rev2.png">'
          '<p class="src" style="margin-top:34px">Guests from Spain · translated from Spanish</p></div>'))
S.append(('cyprus', photo_story('14.png', '50% 55%', '[ 02 · guests from Cyprus ]', 'A team<br>from Cyprus',
          'Same plan, their own pace: airport transfers both ways, Cricova, Old&nbsp;Orhei and&nbsp;more.')))
S.append(('included', '<div style="position:absolute;left:64px;right:64px;top:270px">'
          f'<div class="head"><span class="lbl">[ we take care of ]</span><img src="file://{SYMBOL}"></div>'
          '<p class="t" style="margin-bottom:46px">The whole<br>trip, not just<br>the ride</p>'
          '<div class="row"><b>01</b>Airport pickup and&nbsp;drop-off</div>'
          '<div class="row"><b>02</b>Private Mercedes V-Class</div>'
          '<div class="row"><b>03</b>Cricova winery</div>'
          '<div class="row"><b>04</b>Old Orhei</div>'
          '<div class="row"><b>05</b>Route and stops planned with&nbsp;you</div></div>'))
S.append(('cta', '<div style="position:absolute;left:64px;right:64px;top:560px">'
          f'<img src="file://{SYMBOL}" style="height:84px;margin-bottom:40px">'
          '<span class="lbl" style="display:block;width:max-content">[ coming to Moldova? ]</span>'
          '<p class="t" style="font-size:190px">Tell us<br>your dates</p>'
          '<p class="l">Send the dates and how many of&nbsp;you are coming. We’ll plan the&nbsp;route and&nbsp;give you the&nbsp;price.</p>'
          '<span class="pill">Message us in Direct</span></div>'))
pages = []
for i, (key, body) in enumerate(S):
    foot = ''
    h = f'{WORK}/t{i+1:02d}.html'
    open(h, 'w').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}{foot}</body></html>')
    pages.append((h, f'{WORK}/t{i+1:02d}.png', key))
js = f'{WORK}/shoot.js'
open(js, 'w').write("""const { chromium } = require(process.argv[2]); const jobs = JSON.parse(process.argv[3]);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
for (const [html, png] of jobs) { await p.goto('file://' + html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
await p.screenshot({ path: png }); } await b.close(); })();""")
pw = subprocess.run(['node', '-e', "console.log(require.resolve('playwright'))"], capture_output=True, text=True).stdout.strip()
subprocess.run(['node', js, pw, json.dumps([p[:2] for p in pages])], check=True)
for i, (_, png, key) in enumerate(pages):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', png, '-q:v', '2', f'{OUT}/{i+1:02d}_{key}.jpg'], check=True, stdin=subprocess.DEVNULL)
print('done', OUT)
