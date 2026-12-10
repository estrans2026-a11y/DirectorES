"""EN carousel «Moldova 2026» (7 x 1080x1350, dark glass). Hook stat: UN Tourism World Tourism Barometer — Moldova international arrivals
+25% Jan–Jun 2026, fastest in Europe (Europe +3%); reported by bne IntelliNews / Radio Moldova (checked 2026-12-09). CTA: book transfers for 2027."""
import json, os, subprocess, sys
VAR = sys.argv[1] if len(sys.argv) > 1 else 'ig'   # ig | li (LinkedIn PDF)
ROOT = '/home/user/DirectorES'
CL = f'{ROOT}/assets/clients-2026-12-tours'
OUT = f'{ROOT}/assets/carousel-2026-12-09-moldova-2026-en' + ('/linkedin' if VAR == 'li' else '')
WORK = '/home/user/footage/tours/html_car_' + VAR; os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True)
MAN = f'{ROOT}/assets/brand/fonts/Manrope-VariableFont_wght.ttf'
BEB = f'{ROOT}/assets/brand/fonts/BebasNeue-Regular.ttf'
SYM = f'{ROOT}/assets/brand/symbol-light-2026-12-07.png'
AIR = f'{ROOT}/assets/stock/chisinau-airport_own-C106_hq.png'
ST = f'{ROOT}/assets/stock'
N = 7
CSS = f"""@font-face{{font-family:'Manrope';src:url('file://{MAN}');font-weight:200 800}}
@font-face{{font-family:'Bebas';src:url('file://{BEB}')}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1350px;overflow:hidden;background:#000}}
body{{font-family:'Manrope',sans-serif;color:#F6F4F2;-webkit-font-smoothing:antialiased;position:relative}}
.bg{{position:absolute;inset:-120px;width:1320px;height:1590px;object-fit:cover;filter:blur(56px) brightness(.4) saturate(.8)}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.3),rgba(0,0,0,.15) 40%,rgba(0,0,0,.55))}}
.frame{{position:absolute;left:40px;right:40px;top:40px;height:780px;border-radius:40px;overflow:hidden;border:1px solid rgba(246,244,242,.2)}}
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
.wa{{display:inline-block;margin-top:22px;max-width:760px;background:#202c33;border-radius:22px;padding:18px 26px 12px;font-family:'Liberation Sans',Arial,'Noto Color Emoji',sans-serif;color:#e9edef;font-size:32px;line-height:1.35;border:1px solid rgba(246,244,242,.12)}}
.wa span{{display:block;text-align:right;font-size:22px;color:#8696a0;margin-top:2px}}
.bub{{display:block;margin-top:20px;width:600px;border-radius:22px;border:1px solid rgba(246,244,242,.15)}}
.row{{display:flex;align-items:baseline;gap:22px;padding:19px 0;border-top:1px solid rgba(246,244,242,.18);font-size:33px;font-weight:600;letter-spacing:-.02em;line-height:1.25}}
.row b{{font-family:'Bebas',sans-serif;font-weight:400;font-size:44px;color:#D6D0C4;min-width:56px}}
.pill{{display:inline-block;margin-top:30px;background:#D6D0C4;color:#141417;font-weight:700;font-size:31px;padding:20px 36px;border-radius:999px}}
"""
BUB1 = '<div class="wa"><p>Un magnífico chófer-guía.Un tour fantástico 👍😘🎄🎄🎄🎄🎄</p><span>17:47</span></div>'
BUB2 = '<div class="wa"><p>La visita de hoy ha estado muy bien, y nos ha gustado mucho👍😘🎄</p><span>17:50</span></div>'
def bg(img): return f'<img class="bg" src="file://{img}"><div class="shade"></div>'
def head(i, lbl): return f'<div class="head"><span class="lbl">{lbl}</span><span>{i:02d} / {N:02d}</span></div>'
def photo_slide(i, img, pos, lbl, t, l, extra=''):
    return (bg(img) + f'<div class="frame"><img src="file://{img}" style="object-position:{pos}"></div>'
            f'<div class="glass" style="top:742px;left:40px;right:40px;padding:34px 48px 40px">{head(i, lbl)}<p class="t">{t}</p><p class="l">{l}</p>{extra}</div>')
S = []
S.append(('hook', bg(AIR) + f'<div class="frame" style="height:760px"><img src="file://{AIR}" style="object-position:50% 40%"></div>'
          f'<div class="glass" style="bottom:40px;left:40px;right:40px;padding:34px 48px 40px">{head(1, "[ Moldova, 2026 ]")}'
          '<p class="t" style="font-size:190px;line-height:.85;margin-top:14px"><span class="a">+25%</span></p>'
          '<p class="t" style="font-size:80px;margin-top:4px">Europe’s fastest-growing<br>destination this year</p>'
          '<p class="l" style="font-size:28px">International arrivals, January–June&nbsp;2026. Europe overall: +3%.</p>'
          '<p class="src">Source: UN Tourism, World Tourism Barometer</p></div>'))
S.append(('why', bg(f'{ST}/wine-cellar_unsplash-cqnsDIh7QtA.jpg') +
          f'<div class="frame" style="right:auto;width:560px"><img src="file://{ST}/wine-cellar_unsplash-cqnsDIh7QtA.jpg" style="object-position:50% 60%"></div>'
          f'<div class="frame" style="left:616px;height:380px"><img src="file://{ST}/grapes_unsplash-aR_4KHCeqE4.jpg" style="object-position:50% 45%"></div>'
          f'<div class="frame" style="left:616px;top:436px;height:384px"><img src="file://{CL}/13_hq.png" style="object-position:50% 55%"></div>'
          f'<div class="glass" style="top:742px;left:40px;right:40px;padding:34px 48px 40px">{head(2, "[ why people come ]")}'
          '<p class="t">Wine cellars, monasteries,<br><span class="a">old villages</span></p>'
          '<p class="l">Underground cellars like Cricova, Old&nbsp;Orhei and&nbsp;village houses, a&nbsp;short drive from Chișinău.</p></div>'))
S.append(('guests', photo_slide(3, f'{CL}/11_hq.png', '50% 50%', '[ who came with us ]', 'Guests from Spain<br><span class="a">and Cyprus</span>',
          'Both groups had airport transfers both ways and&nbsp;tours: Cricova, Old&nbsp;Orhei and&nbsp;more.')))
S.append(('reviews', bg(f'{CL}/13_hq.png') +
          f'<div class="glass" style="top:84px">{head(4, "[ what they told us ]")}'
          '<p class="q">“A magnificent chauffeur-guide.<br><span class="a">A fantastic tour.</span>”</p>'
          + BUB1 + f'</div>'
          f'<div class="glass" style="top:700px"><p class="q" style="margin-top:0">“Today’s visit was great,<br><span class="a">we loved it.</span>”</p>'
          + BUB2 + f'<p class="src" style="margin-top:22px">GUESTS FROM SPAIN · TRANSLATED FROM SPANISH</p></div>'))
S.append(('included', bg(f'{CL}/11_hq.png') +
          f'<div class="glass" style="top:190px">{head(5, "[ we take care of ]")}'
          '<p class="t" style="margin-bottom:26px">More than<br><span class="a">a ride</span></p>'
          '<div class="row"><b>01</b>Airport pickup and&nbsp;drop-off</div>'
          '<div class="row"><b>02</b>Private Mercedes V-Class</div>'
          '<div class="row"><b>03</b>Tours booked for you: Cricova, Old&nbsp;Orhei and&nbsp;more</div>'
          '<div class="row"><b>04</b>A table booked at&nbsp;the&nbsp;restaurant</div>'
          '<div class="row"><b>05</b>Route and stops planned with&nbsp;you</div></div>'))
S.append(('cyprus', photo_slide(6, f'{CL}/14_hq.png', '50% 55%', '[ from the plane to the vineyard ]', 'No taxis,<br><span class="a">no guesswork</span>',
          'We meet you at Chișinău airport and&nbsp;take care of&nbsp;the&nbsp;rest of&nbsp;the&nbsp;trip.')))
S.append(('cta', bg(AIR) +
          f'<div class="glass" style="top:200px;padding:52px 52px 56px">'
          f'<div class="head"><img src="file://{SYM}" style="height:76px"><span>07 / 07</span></div>'
          '<span class="lbl" style="margin-top:34px">[ planning Moldova in 2027? ]</span>'
          '<p class="t" style="font-size:150px">Book your<br>transfer <span class="a">now</span></p>'
          '<p class="l">Send us your dates and&nbsp;group size. We’ll plan the&nbsp;route, book tours and&nbsp;a&nbsp;restaurant, and&nbsp;send you the&nbsp;price.</p>'
          + ('<span class="pill">Message ES TRANS in Direct</span></div>' if VAR == 'ig' else '<span class="pill">Send us a message · estranss.com</span></div>')))
pages = []
for i, (key, body) in enumerate(S):
    h = f'{WORK}/c{i+1:02d}.html'
    open(h, 'w').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>')
    pages.append((h, f'{WORK}/c{i+1:02d}.png', key))
js = f'{WORK}/shoot.js'
open(js, 'w').write("""const { chromium } = require(process.argv[2]); const jobs = JSON.parse(process.argv[3]);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
for (const [html, png] of jobs) { await p.goto('file://' + html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
await p.screenshot({ path: png }); } await b.close(); })();""")
pw = subprocess.run(['node', '-e', "console.log(require.resolve('playwright'))"], capture_output=True, text=True).stdout.strip()
subprocess.run(['node', js, pw, json.dumps([p[:2] for p in pages])], check=True)
for i, (_, png, key) in enumerate(pages):
    subprocess.run(['convert', png, '-filter', 'Lanczos', '-resize', '50%', '-sampling-factor', '4:4:4', '-quality', '95', f'{OUT}/{i+1:02d}_{key}.jpg'], check=True)
if VAR == 'li':
    jpgs = [f'{OUT}/{i+1:02d}_{k}.jpg' for i, (_, _, k) in enumerate(pages)]
    subprocess.run(['convert', *jpgs, '-quality', '90', f'{OUT}/ES-TRANS_Moldova-2026_LinkedIn.pdf'], check=True)
print('done', OUT)
