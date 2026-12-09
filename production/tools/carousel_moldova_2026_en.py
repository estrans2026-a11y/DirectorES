"""EN carousel «Moldova 2026» (7 x 1080x1350, dark glass). Hook stat: UN Tourism World Tourism Barometer — Moldova international arrivals
+25% Jan–Jun 2026, fastest in Europe (Europe +3%); reported by bne IntelliNews / Radio Moldova (checked 2026-12-09). CTA: book transfers for 2027."""
import json, os, subprocess
ROOT = '/home/user/DirectorES'
CL = f'{ROOT}/assets/clients-2026-12-tours'
OUT = f'{ROOT}/assets/carousel-2026-12-09-moldova-2026-en'
WORK = '/home/user/footage/tours/html_car'; os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True)
MAN = f'{ROOT}/assets/brand/fonts/Manrope-VariableFont_wght.ttf'
BEB = f'{ROOT}/assets/brand/fonts/BebasNeue-Regular.ttf'
SYM = f'{ROOT}/assets/brand/symbol-light-2026-12-07.png'
AIR = f'{ROOT}/assets/stock/chisinau-airport_own-C106.jpg'
N = 7
CSS = f"""@font-face{{font-family:'Manrope';src:url('file://{MAN}');font-weight:200 800}}
@font-face{{font-family:'Bebas';src:url('file://{BEB}')}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;background:#000}}
body{{font-family:'Manrope',sans-serif;color:#F6F4F2;-webkit-font-smoothing:antialiased;position:relative}}
.bg{{position:absolute;inset:-120px;width:1320px;height:1590px;object-fit:cover;filter:blur(56px) brightness(.4) saturate(.8)}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.3),rgba(0,0,0,.15) 40%,rgba(0,0,0,.55))}}
.frame{{position:absolute;left:84px;right:84px;top:84px;height:560px;border-radius:40px;overflow:hidden;border:1px solid rgba(246,244,242,.2)}}
.frame img{{width:100%;height:100%;object-fit:cover}}
.glass{{position:absolute;left:84px;right:84px;background:rgba(20,20,23,.58);-webkit-backdrop-filter:blur(30px);backdrop-filter:blur(30px);
border:1px solid rgba(246,244,242,.2);border-radius:40px;padding:36px 44px 40px}}
.head{{display:flex;justify-content:space-between;align-items:center;font-size:24px;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:rgba(246,244,242,.6)}}
.head img{{height:40px}}
.lbl{{display:inline-block;background:#D6D0C4;color:#141417;font-weight:600;font-size:28px;letter-spacing:-.01em;padding:5px 18px 9px;text-transform:none}}
.t{{font-family:'Bebas',sans-serif;font-size:100px;line-height:.92;letter-spacing:.005em;margin-top:22px}}
.a{{color:#D6D0C4}}
.l{{margin-top:18px;font-size:31px;line-height:1.32;font-weight:500;letter-spacing:-.01em;color:rgba(246,244,242,.8)}}
.src{{margin-top:18px;font-size:20px;font-weight:600;letter-spacing:.08em;color:rgba(246,244,242,.5)}}
.q{{font-family:'Bebas',sans-serif;font-size:76px;line-height:.95;margin-top:20px}}
.bub{{display:block;margin-top:20px;width:600px;border-radius:22px;border:1px solid rgba(246,244,242,.15)}}
.row{{display:flex;align-items:baseline;gap:22px;padding:19px 0;border-top:1px solid rgba(246,244,242,.18);font-size:33px;font-weight:600;letter-spacing:-.02em;line-height:1.25}}
.row b{{font-family:'Bebas',sans-serif;font-weight:400;font-size:44px;color:#D6D0C4;min-width:56px}}
.pill{{display:inline-block;margin-top:30px;background:#D6D0C4;color:#141417;font-weight:700;font-size:31px;padding:20px 36px;border-radius:999px}}
"""
def bg(img): return f'<img class="bg" src="file://{img}"><div class="shade"></div>'
def head(i, lbl): return f'<div class="head"><span class="lbl">{lbl}</span><span>{i:02d} / {N:02d}</span></div>'
def photo_slide(i, img, pos, lbl, t, l, extra=''):
    return (bg(img) + f'<div class="frame"><img src="file://{img}" style="object-position:{pos}"></div>'
            f'<div class="glass" style="top:676px">{head(i, lbl)}<p class="t">{t}</p><p class="l">{l}</p>{extra}</div>')
S = []
S.append(('hook', bg(AIR) + f'<div class="frame" style="height:470px"><img src="file://{AIR}" style="object-position:50% 40%"></div>'
          f'<div class="glass" style="top:586px">{head(1, "[ Moldova, 2026 ]")}'
          '<p class="t" style="font-size:210px;line-height:.85;margin-top:18px" class="a"><span class="a">+25%</span></p>'
          '<p class="t" style="font-size:84px;margin-top:4px">Europe’s fastest-growing<br>destination this year</p>'
          '<p class="l" style="font-size:28px">International arrivals, January–June&nbsp;2026. Europe overall: +3%.</p>'
          '<p class="src">Source: UN Tourism, World Tourism Barometer</p></div>'))
S.append(('why', photo_slide(2, f'{CL}/13.png', '50% 60%', '[ why people come ]', 'Wine, monasteries,<br><span class="a">old villages</span>',
          'Cricova’s wine cellars, Old&nbsp;Orhei and&nbsp;village houses, all a&nbsp;short drive from Chișinău.')))
S.append(('guests', photo_slide(3, f'{CL}/11.png', '50% 50%', '[ who came with us ]', 'Guests from Spain<br><span class="a">and Cyprus</span>',
          'Both groups had airport transfers both ways and&nbsp;tours: Cricova, Old&nbsp;Orhei and&nbsp;more.')))
S.append(('reviews', bg(f'{CL}/13.png') +
          f'<div class="glass" style="top:84px">{head(4, "[ what they told us ]")}'
          '<p class="q">“A magnificent chauffeur-guide.<br><span class="a">A fantastic tour.</span>”</p>'
          f'<img class="bub" src="file://{CL}/rev1.png"></div>'
          f'<div class="glass" style="top:700px"><p class="q" style="margin-top:0">“Today’s visit was great,<br><span class="a">we loved it.</span>”</p>'
          f'<img class="bub" src="file://{CL}/rev2.png"><p class="src" style="margin-top:22px">GUESTS FROM SPAIN · TRANSLATED FROM SPANISH</p></div>'))
S.append(('included', bg(f'{CL}/11.png') +
          f'<div class="glass" style="top:190px">{head(5, "[ we take care of ]")}'
          '<p class="t" style="margin-bottom:26px">More than<br><span class="a">a ride</span></p>'
          '<div class="row"><b>01</b>Airport pickup and&nbsp;drop-off</div>'
          '<div class="row"><b>02</b>Private Mercedes V-Class</div>'
          '<div class="row"><b>03</b>Tours booked for you: Cricova, Old&nbsp;Orhei and&nbsp;more</div>'
          '<div class="row"><b>04</b>A table booked at&nbsp;the&nbsp;restaurant</div>'
          '<div class="row"><b>05</b>Route and stops planned with&nbsp;you</div></div>'))
S.append(('cyprus', photo_slide(6, f'{CL}/14.png', '50% 55%', '[ from the plane to the vineyard ]', 'No taxis,<br><span class="a">no guesswork</span>',
          'We meet you at Chișinău airport and&nbsp;take care of&nbsp;the&nbsp;rest of&nbsp;the&nbsp;trip.')))
S.append(('cta', bg(AIR) +
          f'<div class="glass" style="top:200px;padding:52px 52px 56px">'
          f'<div class="head"><img src="file://{SYM}" style="height:76px"><span>07 / 07</span></div>'
          '<span class="lbl" style="margin-top:34px">[ planning Moldova in 2027? ]</span>'
          '<p class="t" style="font-size:150px">Book your<br>transfer <span class="a">now</span></p>'
          '<p class="l">Send us your dates and&nbsp;group size. We’ll plan the&nbsp;route, book tours and&nbsp;a&nbsp;restaurant, and&nbsp;send you the&nbsp;price.</p>'
          '<span class="pill">Message ES TRANS in Direct</span></div>'))
pages = []
for i, (key, body) in enumerate(S):
    h = f'{WORK}/c{i+1:02d}.html'
    open(h, 'w').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>')
    pages.append((h, f'{WORK}/c{i+1:02d}.png', key))
js = f'{WORK}/shoot.js'
open(js, 'w').write("""const { chromium } = require(process.argv[2]); const jobs = JSON.parse(process.argv[3]);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
for (const [html, png] of jobs) { await p.goto('file://' + html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
await p.screenshot({ path: png }); } await b.close(); })();""")
pw = subprocess.run(['node', '-e', "console.log(require.resolve('playwright'))"], capture_output=True, text=True).stdout.strip()
subprocess.run(['node', js, pw, json.dumps([p[:2] for p in pages])], check=True)
for i, (_, png, key) in enumerate(pages):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', png, '-q:v', '2', f'{OUT}/{i+1:02d}_{key}.jpg'], check=True, stdin=subprocess.DEVNULL)
print('done', OUT)
