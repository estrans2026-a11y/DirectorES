"""English storytelling stories «Tours in Moldova» — dark glass style (v2, 2026-12-09).
6 x 1080x1920. Real guests: group from Spain, team from Cyprus. Headlines Bebas Neue (Latin), body Manrope.
Glass per brand kit: graphite #141417 @58 %, blur 30 px, 1 px warm-white edge @20 %, radius 40. Run: python3 stories_tours_moldova.py"""
import json, os, subprocess
ROOT = '/home/user/DirectorES'
SRC = f'{ROOT}/assets/clients-2026-12-tours'
OUT = f'{ROOT}/assets/stories-2026-12-09-tours-moldova'
WORK = '/home/user/footage/tours/html'; os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True)
MAN = f'{ROOT}/assets/brand/fonts/Manrope-VariableFont_wght.ttf'
BEB = f'{ROOT}/assets/brand/fonts/BebasNeue-Regular.ttf'
SYM = f'{ROOT}/assets/brand/symbol-light-2026-12-07.png'
CSS = f"""@font-face{{font-family:'Manrope';src:url('file://{MAN}');font-weight:200 800}}
@font-face{{font-family:'Bebas';src:url('file://{BEB}')}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
body{{font-family:'Manrope',sans-serif;color:#F6F4F2;-webkit-font-smoothing:antialiased;position:relative}}
.bg{{position:absolute;inset:-120px;width:1320px;height:2160px;object-fit:cover;filter:blur(56px) brightness(.4) saturate(.8)}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.35),rgba(0,0,0,.15) 40%,rgba(0,0,0,.55))}}
.frame{{position:absolute;left:64px;right:64px;top:250px;height:760px;border-radius:40px;overflow:hidden;border:1px solid rgba(246,244,242,.2)}}
.frame img{{width:100%;height:100%;object-fit:cover}}
.glass{{position:absolute;left:64px;right:64px;background:rgba(20,20,23,.58);-webkit-backdrop-filter:blur(30px);backdrop-filter:blur(30px);
border:1px solid rgba(246,244,242,.2);border-radius:40px;padding:40px 48px 46px}}
.head{{display:flex;justify-content:space-between;align-items:center}} .head img{{height:46px}}
.lbl{{display:inline-block;background:#D6D0C4;color:#141417;font-weight:600;font-size:32px;letter-spacing:-.01em;padding:6px 20px 10px}}
.t{{font-family:'Bebas',sans-serif;font-size:124px;line-height:.9;letter-spacing:.005em;margin-top:24px}}
.a{{color:#D6D0C4}}
.l{{margin-top:20px;font-size:35px;line-height:1.3;font-weight:500;letter-spacing:-.01em;color:rgba(246,244,242,.8)}}
.q{{font-family:'Bebas',sans-serif;font-size:92px;line-height:.95;margin-top:24px}}
.wa{{display:inline-block;margin-top:22px;max-width:760px;background:#202c33;border-radius:22px;padding:18px 26px 12px;font-family:'Liberation Sans',Arial,'Noto Color Emoji',sans-serif;color:#e9edef;font-size:32px;line-height:1.35;border:1px solid rgba(246,244,242,.12)}}
.wa span{{display:block;text-align:right;font-size:22px;color:#8696a0;margin-top:2px}}
.bub{{display:block;margin-top:24px;width:700px;border-radius:24px;border:1px solid rgba(246,244,242,.15)}}
.src{{font-size:26px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:rgba(246,244,242,.6)}}
.row{{display:flex;align-items:baseline;gap:24px;padding:22px 0;border-top:1px solid rgba(246,244,242,.18);font-size:38px;font-weight:600;letter-spacing:-.02em;line-height:1.25}}
.row b{{font-family:'Bebas',sans-serif;font-weight:400;font-size:50px;color:#D6D0C4;min-width:64px}}
.pill{{display:inline-block;margin-top:34px;background:#D6D0C4;color:#141417;font-weight:700;font-size:34px;padding:22px 40px;border-radius:999px}}
"""
BUB1 = '<div class="wa"><p>Un magnífico chófer-guía.Un tour fantástico 👍😘🎄🎄🎄🎄🎄</p><span>17:47</span></div>'
BUB2 = '<div class="wa"><p>La visita de hoy ha estado muy bien, y nos ha gustado mucho👍😘🎄</p><span>17:50</span></div>'
def bg(img): return f'<img class="bg" src="file://{SRC}/{img}"><div class="shade"></div>'
def head(lbl): return f'<div class="head"><span class="lbl">{lbl}</span><img src="file://{SYM}"></div>'
def photo_story(img, pos, lbl, t, l):
    return (bg(img) + f'<div class="frame"><img src="file://{SRC}/{img}" style="object-position:{pos}"></div>'
            f'<div class="glass" style="top:1050px">{head(lbl)}<p class="t">{t}</p><p class="l">{l}</p></div>')
S = []
S.append(('cover', photo_story('11_hq.png', '50% 50%', '[ real guests, real trips ]', 'Moldova, shown<br>by <span class="a">locals</span>',
          'Private tours for guests from abroad: wineries, monasteries, old&nbsp;villages and&nbsp;good&nbsp;food.')))
S.append(('spain', photo_story('13_hq.png', '50% 60%', '[ 01 · guests from Spain ]', 'A group<br>from <span class="a">Spain</span>',
          'Airport pickup, Cricova winery, Old&nbsp;Orhei and&nbsp;more, then back to&nbsp;the&nbsp;airport.')))
S.append(('reviews', bg('13_hq.png') +
          f'<div class="glass" style="top:250px">{head("[ what they told us ]")}'
          '<p class="q">“A magnificent<br>chauffeur-guide.<br><span class="a">A fantastic tour.</span>”</p>'
          + BUB1 + f'</div>'
          f'<div class="glass" style="top:915px"><p class="q" style="margin-top:0">“Today’s visit was<br><span class="a">great, we loved it.</span>”</p>'
          + BUB2 + f''
          '<p class="src" style="margin-top:28px">Guests from Spain · translated from Spanish</p></div>'))
S.append(('cyprus', photo_story('14_hq.png', '50% 55%', '[ 02 · guests from Cyprus ]', 'A team<br>from <span class="a">Cyprus</span>',
          'Their own plan: airport transfers both ways, Cricova, Old&nbsp;Orhei and&nbsp;more.')))
S.append(('included', bg('11_hq.png') +
          f'<div class="glass" style="top:250px">{head("[ we take care of ]")}'
          '<p class="t" style="margin-bottom:34px">More than<br><span class="a">a ride</span></p>'
          '<div class="row"><b>01</b>Airport pickup and&nbsp;drop-off</div>'
          '<div class="row"><b>02</b>Private Mercedes V-Class</div>'
          '<div class="row"><b>03</b>Tours booked for you: Cricova, Old&nbsp;Orhei and&nbsp;more</div>'
          '<div class="row"><b>04</b>A table booked at&nbsp;the&nbsp;restaurant</div>'
          '<div class="row"><b>05</b>Route and stops planned with&nbsp;you</div></div>'))
S.append(('cta', bg('14_hq.png') +
          f'<div class="glass" style="top:560px;padding:56px 56px 60px">'
          f'<img src="file://{SYM}" style="height:80px;margin-bottom:34px;display:block">'
          '<span class="lbl">[ coming to Moldova? ]</span>'
          '<p class="t" style="font-size:170px">Tell us<br><span class="a">your dates</span></p>'
          '<p class="l">Send the dates and how many of&nbsp;you are coming. We’ll plan the&nbsp;route, book tours and&nbsp;a&nbsp;restaurant, and&nbsp;send you the&nbsp;price.</p>'
          '<span class="pill">Message us in Direct</span></div>'))
pages = []
for i, (key, body) in enumerate(S):
    h = f'{WORK}/t{i+1:02d}.html'
    open(h, 'w').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>')
    pages.append((h, f'{WORK}/t{i+1:02d}.png', key))
js = f'{WORK}/shoot.js'
open(js, 'w').write("""const { chromium } = require(process.argv[2]); const jobs = JSON.parse(process.argv[3]);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 2 });
for (const [html, png] of jobs) { await p.goto('file://' + html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
await p.screenshot({ path: png }); } await b.close(); })();""")
pw = subprocess.run(['node', '-e', "console.log(require.resolve('playwright'))"], capture_output=True, text=True).stdout.strip()
subprocess.run(['node', js, pw, json.dumps([p[:2] for p in pages])], check=True)
for i, (_, png, key) in enumerate(pages):
    subprocess.run(['convert', png, '-filter', 'Lanczos', '-resize', '50%', '-sampling-factor', '4:4:4', '-quality', '95', f'{OUT}/{i+1:02d}_{key}.jpg'], check=True)
print('done', OUT)
