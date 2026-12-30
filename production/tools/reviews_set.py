"""Відгуки клієнтів: карусель 4:5 (9 слайдів, 04 і 09 — відео) + сторіз 9:16 (3 шт.). Стиль за референсом власника (2026-12-30):
темне фото авто на весь кадр, «бульбашки» повідомлень, підпис ES TRANS. Відгуки UA і RU — дослівно (власник: RU не перекладати); EN/ES — переклад українською з позначкою.
Render: python3 reviews_set.py"""
import json, os, re, subprocess
ROOT = '/home/user/DirectorES'
BG = f'{ROOT}/assets/photos-reviews-bg'
OUT_C = f'{ROOT}/assets/carousel-2026-12-30-vidguky'
OUT_S = f'{ROOT}/assets/stories-2026-12-30-vidguky'
WORK = '/home/user/footage/reviews/html'
for d in (OUT_C, OUT_S, WORK): os.makedirs(d, exist_ok=True)
MAN = f'{ROOT}/assets/brand/fonts/Manrope-VariableFont_wght.ttf'
LOGO = f'{ROOT}/assets/brand/logo-lockup-light-nodesc.png'
SYM = f'{ROOT}/assets/brand/symbol-light-2026-12-07.png'

def nb(t):  # no hanging short words: glue 1–2-letter words and «і/й/та/що» to the next word
    t = re.sub(r'(?<![\w’\'])(\w{1,2}|та|що|не|на|до|за|по|від)\s+', lambda m: m.group(1) + '&nbsp;', t)
    t = re.sub(r'\s+(?=[\U0001F300-\U0001FAFF\u2600-\u27BF\u2764])', '&nbsp;', t)  # emoji never alone on a line
    return re.sub(r'\s+(\S+)$', r'&nbsp;\1', t)  # last word never alone on the last line

R = {
 'kids':  dict(t='Наша поїздка з Кишинева до Києва пройшла чудово! Водій погодився поїхати на кордон, який обрали ми, мав надзвичайне терпіння з нашими дітьми 😅 дякуємо вам за професіоналізм!', time='13:48'),
 'border':dict(t='Ви просто супер! Дуже швидко пройшли кордон, і загалом доїхали. Водій справжній профі, буду рекомендувати друзям вас 🫶', time='12:06'),
 'sleep': dict(t='Доброго дня! Аж зараз відіспалась після поїздки, хочу подякувати вам. Все було дуже швидко і організовано, рекомендую 🫶', time='16:13'),
 'odesa': dict(t='Спасибо за максимально быстрый трансфер до Одессы. Водитель внимательный и человечный, мы с семьей остались очень довольны 😊', time='14:43'),
 'long':  dict(t='Добрый вечер, да😊 Спасибо Вам за трансфер❤️ Всё прошло просто супер! Отдельная благодарность водителю за внимательное, вежливое и человеческое отношение. Очень приятно, когда к пассажирам относятся с такой заботой и уважением. Поездка прошла быстро, максимально комфортно и спокойно, несмотря на достаточно длинную дорогу. Остались только самые положительные впечатления! Обязательно будем обращаться к вам ещё и с удовольствием рекомендовать знакомым. Спасибо вам за ваш сервис и профессионализм! 🥰', time='15:50'),
 'long_ex': dict(t='…Отдельная благодарность водителю за внимательное, вежливое и человеческое отношение. Поездка прошла быстро, максимально комфортно и спокойно, несмотря на достаточно длинную дорогу…', time='15:50', note='уривок'),
 'es1':   dict(t='Чудовий водій-гід. Фантастичний тур 👍😘🎄🎄🎄', time='17:47', note='переклад з іспанської'),
 'es2':   dict(t='Сьогоднішня екскурсія пройшла дуже добре, нам дуже сподобалось 👍😘🎄', time='17:50', note='переклад з іспанської'),
 'en':    dict(t='Дякую за трансфер! Водій добре говорить англійською і зміг порадити, що подивитися в Кишиневі. Дуже вдячні', time='14:45', note='переклад з англійської'),
}
def bubble(key, w=912, fs=42):
    r = R[key]
    note = f'<em>{r["note"]}</em>' if r.get('note') else '<em></em>'
    return (f'<div class="bub" style="max-width:{w}px;font-size:{fs}px"><p>{nb(r["t"])}</p><span>{note}<i>{r["time"]}</i></span></div>')

def css(W, H):
    return f"""@font-face{{font-family:'Manrope';src:url('file://{MAN}');font-weight:200 800}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:#000}}
body{{font-family:'Manrope','Noto Color Emoji',sans-serif;color:#F6F4F2;-webkit-font-smoothing:antialiased;position:relative}}
.bg{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(.62) saturate(.85) contrast(1.05)}}
.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.55) 0%,rgba(0,0,0,.05) 38%,rgba(0,0,0,.1) 62%,rgba(0,0,0,.7) 100%)}}
.kicker{{font-size:26px;font-weight:600;letter-spacing:.24em;text-transform:uppercase;color:rgba(246,244,242,.82)}}
.t{{font-weight:800;text-transform:uppercase;letter-spacing:-.04em;word-spacing:.1em;line-height:.98}}
.l{{font-size:34px;line-height:1.32;font-weight:500;color:rgba(246,244,242,.86)}}
.bub{{position:relative;background:#F6F4F2;color:#141417;border-radius:34px;padding:26px 32px 14px;line-height:1.36;font-weight:500;letter-spacing:-.01em;
box-shadow:0 18px 50px rgba(0,0,0,.35)}}
.bub span{{display:flex;justify-content:space-between;gap:24px;font-size:22px;font-weight:500;color:#8a8378;margin-top:6px}} .bub span em{{font-style:normal;font-weight:600;letter-spacing:.08em;text-transform:uppercase}} .bub span i{{font-style:normal}}
.bub:after{{content:'';position:absolute;left:-8px;bottom:0;width:26px;height:26px;background:#F6F4F2;border-bottom-right-radius:22px;clip-path:polygon(100% 0,100% 100%,0 100%)}}
.note{{margin-top:14px;font-size:22px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:rgba(246,244,242,.6)}}
.foot{{position:absolute;display:flex;justify-content:space-between;align-items:center}}
.foot img{{height:44px}} .foot span{{font-size:22px;font-weight:600;letter-spacing:.2em;color:rgba(246,244,242,.6)}}
.box{{background:rgba(0,0,0,.38);border-radius:40px;padding:40px 36px 44px}}
.pill{{display:inline-block;margin-top:34px;background:#D6D0C4;color:#141417;font-weight:700;font-size:32px;padding:20px 38px;border-radius:999px}}
"""
def page(W, H, bgfile, pos, body, foot, video=False):
    bg = '' if video else f'<img class="bg" src="file://{BG}/{bgfile}" style="object-position:{pos}">'
    extra = '<style>html,body{background:transparent}</style>' if video else ''
    body = body.replace('<div style="position:absolute;', '<div class="box" style="position:absolute;', 1)
    return (f'<!doctype html><html lang="uk"><head><meta charset="utf-8"><style>{css(W,H)}</style>{extra}</head><body>'
            f'{bg}<div class="shade"></div>{body}{foot}</body></html>')

# video slides: key -> (source clip, start s, duration s). Footage: Drive (owner's own clips), local copy in /home/user/footage/vid
VID = {'sleep': ('/home/user/footage/vid/IMG_7990.MOV', 0.0, 4.2), 'cta': ('/home/user/footage/vid/C0092.MP4', 2.2, 7.3)}

# ---------- carousel 1080x1350 (margins 84) ----------
CW, CH, N = 1080, 1350, 9
def cfoot(i): return f'<div class="foot" style="left:84px;right:84px;bottom:70px"><img src="file://{LOGO}"><span>{i:02d} / {N:02d}</span></div>'
C = []
C.append(('cover', 'B_0199.jpg', '50% 25%',
  '<div style="position:absolute;left:84px;right:84px;top:130px"><div class="kicker">Ваші відгуки</div>'
  f'<p class="t" style="font-size:104px;margin-top:26px">{nb("Що кажуть після поїздки")}</p>'
  f'<p class="l" style="margin-top:24px;max-width:780px">{nb("Справжні повідомлення наших клієнтів. Гортайте →")}</p></div>'))
C.append(('kids', 'B_0194.jpg', '50% 60%', f'<div style="position:absolute;left:84px;right:84px;top:130px"><div class="kicker">Кишинів → Київ</div><div style="margin-top:30px">{bubble("kids")}</div></div>'))
C.append(('border', 'B_0154.jpg', '50% 60%', f'<div style="position:absolute;left:84px;right:84px;top:130px"><div class="kicker">Швидко через кордон</div><div style="margin-top:30px">{bubble("border")}</div></div>'))
C.append(('sleep', 'B_0157.jpg', '50% 55%', f'<div style="position:absolute;left:84px;right:84px;top:130px"><div class="kicker">Можна поспати</div><div style="margin-top:30px">{bubble("sleep")}</div></div>'))
C.append(('odesa', 'B_0153.jpg', '50% 65%', f'<div style="position:absolute;left:84px;right:84px;top:130px"><div class="kicker">До Одеси з родиною</div><div style="margin-top:30px">{bubble("odesa")}</div></div>'))
C.append(('dovha-doroga', 'B_0202.jpg', '50% 20%', f'<div style="position:absolute;left:84px;right:84px;top:130px"><div class="kicker">Довга дорога, спокійно</div><div style="margin-top:30px">{bubble("long_ex")}</div></div>'))
C.append(('english', 'B_0152.jpg', '50% 60%', f'<div style="position:absolute;left:84px;right:84px;top:130px"><div class="kicker">Гості з-за кордону</div><div style="margin-top:30px">{bubble("en")}</div></div>'))
C.append(('tur', 'B_0159.jpg', '50% 70%', f'<div style="position:absolute;left:84px;right:84px;top:130px"><div class="kicker">Тур Молдовою</div><div style="margin-top:30px">{bubble("es1", w=760, fs=40)}</div><div style="margin-top:22px">{bubble("es2", w=820, fs=40)}</div></div>'))
C.append(('cta', 'B_0190.jpg', '50% 40%',
  '<div style="position:absolute;left:84px;right:84px;top:130px">'
  f'<p class="t" style="font-size:96px">{nb("Наступний відгук — ваш")}</p>'
  f'<p class="l" style="margin-top:22px;max-width:820px">{nb("Напишіть у Direct дату й маршрут. Скажемо ціну і як краще поїхати.")}</p>'
  '<span class="pill">Написати в Direct</span></div>'))

# ---------- stories 1080x1920 (safe y 250–1580, sides 64) ----------
SW, SH = 1080, 1920
SFOOT = f'<div class="foot" style="left:64px;right:64px;top:1500px"><img src="file://{LOGO}"><span>ВІДГУКИ</span></div>'
S = []
S.append(('dovha-doroga', 'B_0198.jpg', '50% 50%;transform:translateY(170px) scale(1.2)', f'<div style="position:absolute;left:64px;right:64px;top:270px"><div class="kicker">Ваші відгуки</div><div style="margin-top:30px">{bubble("long", w=952, fs=31)}</div></div>'))
S.append(('english', 'B_0193.jpg', '40% 50%', f'<div style="position:absolute;left:64px;right:64px;top:300px"><div class="kicker">Гості з-за кордону</div><div style="margin-top:30px">{bubble("en", w=952, fs=44)}</div></div>'))
S.append(('cta', 'B_0151.jpg', '50% 60%',
  '<div style="position:absolute;left:64px;right:64px;top:300px"><div class="kicker">Ваші відгуки</div>'
  f'<p class="t" style="font-size:112px;margin-top:26px">{nb("Наступний відгук — ваш")}</p>'
  f'<p class="l" style="margin-top:24px;max-width:860px">{nb("Напишіть у Direct дату й маршрут. Скажемо ціну і як краще поїхати.")}</p>'
  '<span class="pill">Написати в Direct</span></div>'))

pages = []
for i, (k, b, pos, body) in enumerate(C):
    h = f'{WORK}/c{i+1:02d}.html'; open(h, 'w').write(page(CW, CH, b, pos, body, cfoot(i + 1), video=k in VID))
    pages.append((h, f'{WORK}/c{i+1:02d}.png', CW, CH, f'{OUT_C}/{i+1:02d}_{k}.' + ('mp4' if k in VID else 'jpg'), k))
for i, (k, b, pos, body) in enumerate(S):
    h = f'{WORK}/s{i+1:02d}.html'; open(h, 'w').write(page(SW, SH, b, pos, body, SFOOT))
    pages.append((h, f'{WORK}/s{i+1:02d}.png', SW, SH, f'{OUT_S}/{i+1:02d}_{k}.jpg', None))
js = f'{WORK}/shoot.js'
open(js, 'w').write("""const { chromium } = require(process.argv[2]); const jobs = JSON.parse(process.argv[3]);
(async () => { const b = await chromium.launch();
for (const [html, png, w, h] of jobs) { const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 });
await p.goto('file://' + html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250); await p.screenshot({ path: png, omitBackground: true }); await p.close(); }
await b.close(); })();""")
pw = subprocess.run(['node', '-e', "console.log(require.resolve('playwright'))"], capture_output=True, text=True).stdout.strip()
subprocess.run(['node', js, pw, json.dumps([p[:4] for p in pages])], check=True)
for _, png, w, h, out, k in pages:
    if out.endswith('.mp4'):
        src, ss, dur = VID[k]
        # crop to 4:5, natural grade matching photo slides (brightness .62, saturation .85, contrast 1.05), overlay text layer
        vf = (f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},fps=30,"
              f"colorchannelmixer=rr=.62:gg=.62:bb=.62,eq=saturation=.85:contrast=1.05[v];"
              f"[1:v]scale={w}:{h}:flags=lanczos[o];[v][o]overlay=0:0,format=yuv420p")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(dur), '-i', src, '-loop', '1', '-i', png,
                        '-filter_complex', vf, '-t', str(dur), '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
                        '-profile:v', 'high', '-movflags', '+faststart', out], check=True)
        stale = out[:-4] + '.jpg'
        if os.path.exists(stale): os.remove(stale)
    else:
        subprocess.run(['convert', png, '-background', '#000', '-flatten', '-filter', 'Lanczos', '-resize', f'{w}x{h}', '-sampling-factor', '4:4:4', '-quality', '95', out], check=True)
print('done')
