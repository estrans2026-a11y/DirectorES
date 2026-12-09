"""Storytelling stories «Дорога до Кишинева» (6 x 1080x1920, light editorial design).
Story 1 = «набір у дорогу» (starter-pack layout, owner reference 2026-12-08). Run: python3 stories_kyshyniv.py"""
import json, os, subprocess
ROOT = '/home/user/DirectorES'
FR = '/home/user/footage/stories_kyshyniv'
OUT = f'{ROOT}/assets/stories-2026-12-08-kyshyniv'
WORK = f'{FR}/html'; os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True)
FONT = f'{ROOT}/assets/brand/fonts/Manrope-VariableFont_wght.ttf'
SYMBOL = f'{ROOT}/assets/brand/symbol-dark.png'
N = 6
CSS = f"""@font-face{{font-family:'Manrope';src:url('file://{FONT}');font-weight:200 800}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden}}
body{{font-family:'Manrope',sans-serif;color:#141417;-webkit-font-smoothing:antialiased;position:relative;background:#F6F4F2;
background-image:linear-gradient(rgba(214,208,196,.55) 2px,transparent 2px),linear-gradient(90deg,rgba(214,208,196,.55) 2px,transparent 2px);background-size:120px 120px;background-position:-1px -1px}}
.lbl{{display:inline-block;background:#D6D0C4;color:#141417;font-weight:600;font-size:38px;letter-spacing:-.01em;padding:8px 22px 12px}}
.t{{font-weight:800;text-transform:uppercase;letter-spacing:-.045em;line-height:.92;word-spacing:.08em}}
.foot{{position:absolute;left:64px;right:64px;top:1536px;display:flex;justify-content:space-between;align-items:center;font-size:24px;font-weight:600;letter-spacing:.2em;text-transform:uppercase;color:rgba(20,20,23,.55)}}
.foot img{{height:42px}}
.frame{{position:absolute;left:64px;right:64px;top:250px;height:820px;border-radius:40px;overflow:hidden;background:#141417}}
.frame img{{width:100%;height:100%;object-fit:cover}}
.txt{{position:absolute;left:64px;right:64px;top:1105px}}
.txt .t{{font-size:104px;margin-top:26px}}
.txt .l{{margin-top:24px;font-size:38px;line-height:1.3;font-weight:500;letter-spacing:-.01em;color:rgba(20,20,23,.78);max-width:900px}}
.pill{{position:absolute;right:64px;top:1105px;background:#141417;color:#F6F4F2;font-weight:600;font-size:30px;padding:16px 30px;border-radius:999px}}
.st{{position:absolute;background:#fff;padding:12px;box-shadow:0 18px 40px rgba(20,20,23,.18);border-radius:28px}}
.st img,.st .ic{{display:block;border-radius:18px;object-fit:cover}}
.ic{{background:#D6D0C4;display:flex!important;align-items:center;justify-content:center}}
.cap{{position:absolute;font-size:34px;font-weight:500;letter-spacing:-.02em;white-space:nowrap}}
"""
FOOT = f'<div class="foot"><span>ES TRANS</span><img src="file://{SYMBOL}"></div>'
USB = '<svg width="130" height="130" viewBox="0 0 64 64" fill="none" stroke="#141417" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><rect x="22" y="6" width="20" height="16" rx="2"/><path d="M27 12h2M35 12h2"/><path d="M18 22h28v14a8 8 0 0 1-8 8H26a8 8 0 0 1-8-8z"/><path d="M32 44v14"/></svg>'
SEAT = '<svg width="140" height="140" viewBox="0 0 64 64" fill="none" stroke="#141417" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 8h16a4 4 0 0 1 4 4v22H18V12a4 4 0 0 1 4-4z"/><path d="M14 34h36v8a10 10 0 0 1-10 10H24a10 10 0 0 1-10-10z"/><path d="M26 18v16M38 18v16"/><path d="M20 52l-4 6M44 52l4 6"/></svg>'

def sticker(x, y, w, h, rot, inner, cap, cx, cy):
    return (f'<div class="st" style="left:{x}px;top:{y}px;transform:rotate({rot}deg)">{inner.format(w=w, h=h)}</div>'
            f'<div class="cap" style="left:{cx}px;top:{cy}px">({cap})</div>')
def img(name): return f'<img src="file://{FR}/items/{name}.png" style="width:{{w}}px;height:{{h}}px">'
def icon(svg): return f'<div class="ic" style="width:{{w}}px;height:{{h}}px">{svg}</div>'

s1 = (sticker(78, 270, 300, 300, -4, img('pillows'), 'подушки', 120, 600)
      + sticker(470, 300, 200, 200, 3, img('usb_stock'), 'USB-зарядка', 470, 530)
      + sticker(762, 262, 240, 350, 5, img('water'), 'вода', 840, 640)
      + '<div style="position:absolute;left:0;right:0;top:660px;text-align:center"><img src="file://' + SYMBOL + '" style="height:64px;margin-bottom:26px"><p class="t" style="font-size:160px">Набір<br>у&nbsp;дорогу</p>'
        '<span class="lbl" style="margin-top:30px;font-size:46px;transform:rotate(-1.5deg)">[ уже в салоні ]</span></div>'
      + sticker(70, 1200, 280, 280, 4, img('plaid'), 'плед', 150, 1512)
      + sticker(440, 1225, 200, 200, -3, img('seat_stock'), 'дитяче крісло*', 405, 1455)
      + sticker(725, 1200, 280, 280, -4, img('table_brand'), 'столик', 800, 1512)
      + '<p style="position:absolute;left:64px;right:64px;top:1572px;text-align:center;font-size:28px;font-weight:500;color:rgba(20,20,23,.6)">*Безкоштовно, на&nbsp;запит при бронюванні</p>'
      '<p style="position:absolute;left:64px;right:64px;top:1612px;text-align:center;font-size:18px;font-weight:500;color:rgba(20,20,23,.45)">Фото крісла й&nbsp;USB: Shixart1985 / Wikimedia Commons, CC&nbsp;BY&nbsp;2.0</p>')

STORIES = [
    ('starter', s1),
    ('C377_0.8', ('[ 01 · старт ]', 'Забираємо<br>від дверей', 'Без вокзалів і&nbsp;пересадок. У&nbsp;салоні тільки ви і&nbsp;ваші&nbsp;люди.', '50% 62%')),
    ('C383_3.0', ('[ 02 · справи ]', 'Встигнути<br>попрацювати', 'Ноутбук на&nbsp;коліна, телефон на&nbsp;зарядку. <span style="white-space:nowrap">USB-зарядка</span> є&nbsp;в&nbsp;салоні.', '50% 55%')),
    ('C388_2.9', ('[ 03 · відпочинок ]', 'А&nbsp;потім<br>поспати', 'Плед і&nbsp;подушки вже чекають у&nbsp;салоні. Брати свої&nbsp;не&nbsp;треба.', '50% 62%')),
    ('C378_6.5', ('[ 04 · зупинки ]', 'Зупинки,<br>коли треба', 'Кава, перекус чи&nbsp;прогулянка. Маршрут і&nbsp;зупинки погоджуємо заздалегідь.', '50% 40%')),
    ('C106_2.9', ('[ 05 · на місці ]', 'Аеропорт<br>Кишинева', 'Від ваших дверей до&nbsp;терміналу. Напишіть дату й&nbsp;місто, скажемо ціну.', '50% 38%')),
]
pages = []
for i, (key, data) in enumerate(STORIES):
    if key == 'starter': body = data; foot = ''
    else:
        lbl, t, l, pos = data
        pill = '<span class="pill">Написати в Direct</span>' if i == N - 1 else ''
        foot = FOOT
        body = (f'<div class="frame"><img src="file://{FR}/fr/{key}.png" style="object-position:{pos}"></div>{pill}'
                f'<div class="txt"><span class="lbl">{lbl}</span><p class="t">{t}</p><p class="l">{l}</p></div>')
    h = f'{WORK}/s{i+1:02d}.html'
    open(h, 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}{foot}</body></html>')
    pages.append((h, f'{WORK}/s{i+1:02d}.png'))
js = f'{WORK}/shoot.js'
open(js, 'w').write("""const { chromium } = require(process.argv[2]); const jobs = JSON.parse(process.argv[3]);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
for (const [html, png] of jobs) { await p.goto('file://' + html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
await p.screenshot({ path: png }); } await b.close(); })();""")
pw = subprocess.run(['node', '-e', "console.log(require.resolve('playwright'))"], capture_output=True, text=True).stdout.strip()
subprocess.run(['node', js, pw, json.dumps(pages)], check=True)
names = ['nabir-u-dorogu', 'start', 'spravy', 'vidpochynok', 'zupynky', 'aeroport-cta']
for i, (_, png) in enumerate(pages):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', png, '-q:v', '2', f'{OUT}/{i+1:02d}_{names[i]}.jpg'], check=True, stdin=subprocess.DEVNULL)
print('done', OUT)
