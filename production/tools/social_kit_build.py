import os
K = os.path.dirname(os.path.abspath(__file__))
IMG = 'file://' + K + '/img/'
BR = 'file:///home/user/DirectorES/assets/brand/'
os.makedirs(K + '/html', exist_ok=True)

CSS = """
@font-face{font-family:'Manrope';src:url('%sfonts/Manrope-VariableFont_wght.ttf');font-weight:200 800}
*{margin:0;padding:0;box-sizing:border-box}
:root{--w:#F6F4F2;--b:#D6D0C4;--k:#000}
body{width:%dpx;height:%dpx;overflow:hidden;background:var(--k);font-family:'Manrope',sans-serif;color:var(--w);position:relative;-webkit-font-smoothing:antialiased}
.ph{position:absolute;overflow:hidden}
.ph img{width:100%%;height:100%%;object-fit:cover;filter:saturate(.7) contrast(1.08) brightness(.9) sepia(.06)}
.grain{position:absolute;inset:0;opacity:.09;mix-blend-mode:overlay;pointer-events:none}
.h{font-weight:800;text-transform:uppercase;letter-spacing:-.04em;word-spacing:.12em;line-height:.94}
.a{color:var(--b)}
.cap{font-weight:600;text-transform:uppercase;letter-spacing:.22em;font-size:24px}
.sub{font-weight:400;font-size:38px;line-height:1.3;letter-spacing:-.01em}
.meta{position:absolute;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(246,244,242,.35);padding-bottom:20px}
.pill{display:inline-block;border:2px solid var(--w);border-radius:999px;padding:16px 32px;font-weight:600;font-size:30px;letter-spacing:-.01em}
.pill.f{background:var(--b);border-color:var(--b);color:var(--k)}
.row{display:flex;justify-content:space-between;align-items:center;border-top:1px solid rgba(246,244,242,.28);padding:20px 0;font-size:32px;font-weight:500;letter-spacing:-.01em}
.row .n{font-size:24px;font-weight:600;letter-spacing:.2em;color:rgba(246,244,242,.6)}
"""
GRAIN = '<svg class="grain" viewBox="0 0 400 400" preserveAspectRatio="none"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter><rect width="400" height="400" filter="url(#n)"/></svg>'
CHECK = '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#F6F4F2" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5l5 5L20 6.5"/></svg>'

def ph(name, x, y, w, h, pos='50% 50%', extra=''):
    return f'<div class="ph" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img src="{IMG}{name}.jpg" style="object-position:{pos};{extra}"></div>'

def grad(css):
    return f'<div style="position:absolute;inset:0;background:{css}"></div>'

def page(fname, w, h, body):
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS % (BR, w, h)}</style></head><body>{body}{GRAIN}</body></html>'
    open(f'{K}/html/{fname}.html', 'w').write(html)

SW, SH = 1080, 1920
PW, PH = 1080, 1350
M = 84  # side margin

# ---------- STORIES (safe zone: y 250..1580) ----------
page('story-01', SW, SH,
     ph('0966', 0, 0, SW, SH, '55% 60%') +
     grad('linear-gradient(180deg,rgba(0,0,0,.82) 0%,rgba(0,0,0,.35) 38%,rgba(0,0,0,0) 55%,rgba(0,0,0,.55) 100%)') +
     f'<div class="meta" style="left:{M}px;right:{M}px;top:250px"><span class="cap">ES TRANS</span><span class="cap">Приватний трансфер</span></div>'
     f'<div class="h" style="position:absolute;left:{M}px;top:330px;font-size:136px">Тільки ви<br>і ваші<br><span class="a">люди</span></div>'
     f'<p class="sub" style="position:absolute;left:{M}px;top:780px;width:820px">Без попутників і пересадок.<br>Від дверей до дверей.</p>'
     f'<div style="position:absolute;left:{M}px;top:1480px"><span class="pill">Україна — Молдова</span></div>')

page('story-02', SW, SH,
     ph('0991', 0, 0, SW, SH, '40% 50%') +
     grad('linear-gradient(180deg,rgba(0,0,0,.85) 0%,rgba(0,0,0,.2) 40%,rgba(0,0,0,.1) 60%,rgba(0,0,0,.6) 100%)') +
     f'<div class="meta" style="left:{M}px;right:{M}px;top:250px"><span class="cap">ES TRANS</span><span class="cap">Комфорт у дорозі</span></div>'
     f'<div class="h" style="position:absolute;left:{M}px;top:330px;font-size:120px">Салон<br>готовий<br><span class="a">до дороги</span></div>'
     f'<div style="position:absolute;left:{M}px;right:{M}px;top:960px;background:rgba(20,20,23,.62);backdrop-filter:blur(28px);-webkit-backdrop-filter:blur(28px);border:1px solid rgba(246,244,242,.18);border-radius:40px;padding:20px 44px">'
     '<p class="cap" style="padding:24px 0 20px;color:rgba(246,244,242,.7)">Що підготувати?</p>'
     + ''.join(f'<div class="row" style="font-size:38px;padding:26px 0"><span>{t}</span>{CHECK}</div>' for t in ['Вода в дорогу', 'Плед і подушка', 'Столик і USB', 'Дитяче крісло']) +
     '<p style="font-size:26px;color:rgba(246,244,242,.7);padding:6px 0 22px">Дитяче крісло — безкоштовно, на запит</p></div>')

page('story-03', SW, SH,
     ph('1015', 0, 380, SW, SH, '50% 50%') +
     grad('linear-gradient(180deg,rgba(0,0,0,1) 0%,rgba(0,0,0,1) 20%,rgba(0,0,0,.4) 42%,rgba(0,0,0,0) 58%)') +
     f'<div class="meta" style="left:{M}px;right:{M}px;top:250px"><span class="cap">ES TRANS</span><span class="cap">Як ми їдемо</span></div>'
     f'<div class="h" style="position:absolute;left:{M}px;top:330px;font-size:104px">Паспорт<br>у руці.<br><span class="a">Маршрут<br>погоджено.</span></div>'
     f'<p class="sub" style="position:absolute;left:{M}px;top:790px;width:820px">Зупинки й час виїзду обговорюємо заздалегідь.</p>')

page('story-04', SW, SH,
     ph('0983', 0, 0, SW, SH, '50% 62%') +
     grad('linear-gradient(180deg,rgba(0,0,0,.7) 0%,rgba(0,0,0,0) 40%)') +
     f'<div class="meta" style="left:{M}px;right:{M}px;top:250px"><span class="cap">ES TRANS</span><span class="cap">Аеропорт</span></div>'
     f'<div class="h" style="position:absolute;left:{M}px;top:330px;font-size:150px">Рейс<br><span class="a">затримали?</span></div>'
     f'<p class="sub" style="position:absolute;left:{M}px;top:650px;width:860px">Ми відстежуємо рейс і чекаємо без доплати.</p>'
     f'<p class="cap" style="position:absolute;left:{M}px;top:1530px;color:rgba(246,244,242,.75)">Lux chauffeur service</p>')

page('story-05', SW, SH,
     ph('0971', 0, -330, SW, SH + 330, '30% 60%') +
     grad('linear-gradient(180deg,rgba(0,0,0,.75) 0%,rgba(0,0,0,.35) 30%,rgba(0,0,0,0) 45%,rgba(0,0,0,.2) 65%,rgba(0,0,0,.95) 80%)') +
     f'<img src="{BR}logo-lockup-light-nodesc.png" style="position:absolute;left:50%;top:260px;transform:translateX(-50%);width:420px">'
     f'<div class="h" style="position:absolute;left:{M}px;top:420px;font-size:106px">Напишіть нам.<br><span class="a">Погодимо<br>маршрут.</span></div>'
     f'<div style="position:absolute;left:{M}px;top:1480px"><span class="pill f">Написати в Direct</span></div>')

# ---------- FEED POSTS 4:5 ----------
def feed_meta(right):
    return f'<div class="meta" style="left:{M}px;right:{M}px;top:64px"><span class="cap">ES TRANS</span><span class="cap">{right}</span></div>'
def feed_foot(n):
    return f'<div style="position:absolute;left:{M}px;right:{M}px;bottom:56px;display:flex;justify-content:space-between;align-items:center"><span class="cap" style="color:rgba(246,244,242,.6)">{n} / 06</span><img src="{BR}symbol-light-2026-12-07.png" style="height:40px"></div>'

page('post-01', PW, PH,
     ph('0971', 0, 0, PW, PH, '35% 62%') +
     grad('linear-gradient(180deg,rgba(0,0,0,.6) 0%,rgba(0,0,0,0) 28%,rgba(0,0,0,0) 45%,rgba(0,0,0,.92) 82%)') +
     feed_meta('Приватний трансфер') +
     f'<p class="cap" style="position:absolute;left:{M}px;top:880px;color:var(--b)">— Україна · Молдова · Європа</p>'
     f'<div class="h" style="position:absolute;left:{M}px;top:930px;font-size:104px">Ваша дорога.<br><span class="a">Ваша компанія.</span></div>' + feed_foot('01'))

rows2 = ['Вода в дорогу', 'Пледи й подушки', 'Столик і USB', 'Дитяче крісло — безкоштовно']
page('post-02', PW, PH,
     ph('0990', 0, 0, PW, 640, '50% 55%') +
     grad('linear-gradient(180deg,rgba(0,0,0,.55) 0%,rgba(0,0,0,0) 25%,rgba(0,0,0,0) 38%,rgba(0,0,0,1) 47.5%)') +
     feed_meta('Комфорт у дорозі') +
     f'<div class="h" style="position:absolute;left:{M}px;top:560px;font-size:96px">Що є <span class="a">в салоні</span></div>'
     f'<div style="position:absolute;left:{M}px;right:{M}px;top:700px">' +
     ''.join(f'<div class="row"><span>{t}</span><span class="n">0{i+1}</span></div>' for i, t in enumerate(rows2)) +
     '</div>' + feed_foot('02'))

page('post-03', PW, PH,
     ph('0944', 0, 0, PW // 2, PH, '62% 50%', 'filter:saturate(.35) contrast(1.1) brightness(.75)') +
     ph('0988', PW // 2, 0, PW // 2, PH, '40% 70%') +
     grad('rgba(0,0,0,.25)') +
     '<div style="position:absolute;left:0;right:0;top:120px;text-align:center">'
     '<p style="font-weight:800;font-size:64px;letter-spacing:.34em;text-indent:.34em">ES TRANS</p>'
     '<p class="cap" style="margin-top:28px;line-height:1.7">Lux chauffeur service<br>Україна · Молдова · Європа</p></div>')

page('post-04', PW, PH,
     ph('0971', 0, 0, PW, PH // 2, '35% 45%') +
     ph('0991', 0, PH // 2, PW, PH // 2, '40% 50%') +
     '<div style="position:absolute;left:0;right:0;top:675px;height:1px;background:rgba(246,244,242,.5)"></div>'
     '<p style="position:absolute;left:0;right:0;top:70px;text-align:center;font-weight:300;font-size:92px;letter-spacing:.06em;text-transform:uppercase">Дорога</p>'
     '<p style="position:absolute;left:0;right:0;top:1180px;text-align:center;font-weight:300;font-size:92px;letter-spacing:.06em;text-transform:uppercase">Салон</p>'
     '')

rows5 = ['Відстежуємо рейс', 'Чекаємо без доплати', 'Місце для всього багажу']
page('post-05', PW, PH,
     ph('0985', 0, 0, PW, 760, '50% 62%') +
     grad('linear-gradient(180deg,rgba(0,0,0,.5) 0%,rgba(0,0,0,0) 22%,rgba(0,0,0,0) 45%,rgba(0,0,0,1) 57%)') +
     feed_meta('Аеропорт') +
     f'<div class="h" style="position:absolute;left:{M}px;top:650px;font-size:104px">Рейс<br><span class="a">затримали?</span></div>'
     f'<div style="position:absolute;left:{M}px;right:{M}px;top:880px">' +
     ''.join(f'<div class="row"><span>{t}</span>{CHECK}</div>' for t in rows5) +
     '</div>' + feed_foot('05'))

steps = [('01', 'Напишіть маршрут, дату й кількість пасажирів'),
         ('02', 'Погоджуємо деталі, зупинки й час виїзду'),
         ('03', 'Молдова → Україна — без передоплати.<br>Україна → Кишинів — передоплата 20%')]
page('post-06', PW, PH,
     ph('0982', 540, 0, 540, 520, '55% 55%') +
     grad('linear-gradient(90deg,rgba(0,0,0,1) 50%,rgba(0,0,0,0) 75%)') +
     grad('linear-gradient(180deg,rgba(0,0,0,0) 25%,rgba(0,0,0,1) 39%)') +
     feed_meta('Бронювання') +
     f'<div class="h" style="position:absolute;left:{M}px;top:200px;font-size:104px">Як<br><span class="a">забронювати</span></div>'
     f'<div style="position:absolute;left:{M}px;right:{M}px;top:560px">' +
     ''.join(f'<div class="row" style="align-items:flex-start;gap:40px;padding:30px 0"><span class="n" style="padding-top:8px">{n}</span><span style="flex:1;font-size:34px;line-height:1.3">{t}</span></div>' for n, t in steps) +
     '</div>' + feed_foot('06'))

# ---------- HIGHLIGHT COVERS ----------
covers = [('cover-01', None), ('cover-02', 'Маршрути'), ('cover-03', 'Салон'), ('cover-04', 'Бронь'), ('cover-05', 'FAQ')]
for name, word in covers:
    inner = (f'<img src="{BR}symbol-light-2026-12-07.png" style="width:440px">' if word is None else
             f'<span style="font-weight:800;font-size:{190 if len(word) < 6 else 140}px;letter-spacing:-.03em;text-transform:uppercase">{word}</span>')
    page(name, 1080, 1080, f'<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center">{inner}</div>'
         '<div style="position:absolute;inset:60px;border:3px solid rgba(246,244,242,.85);border-radius:50%"></div>')
# ---------- DON'T example: headline across the car ----------
page('dont-01', SW, SH,
     ph('0971', 0, 0, SW, SH, '30% 60%') +
     f'<div class="h" style="position:absolute;left:{M}px;top:1020px;font-size:150px">Напишіть нам.<br><span class="a">Погодимо маршрут.</span></div>')
print('ok')

# ---------- GLASS examples ----------
GLASS = 'background:rgba(20,20,23,.55);backdrop-filter:blur(30px) saturate(1.1);-webkit-backdrop-filter:blur(30px) saturate(1.1);border:1px solid rgba(246,244,242,.2);border-radius:40px'
page('glass-01', PW, PH,
     ph('0957', 0, 260, PW, PH - 260, '50% 60%') +
     grad('linear-gradient(180deg,rgba(0,0,0,1) 20%,rgba(0,0,0,0) 38%,rgba(0,0,0,0) 80%,rgba(0,0,0,.4) 100%)') +
     f'<div style="position:absolute;left:{M}px;right:{M}px;top:84px;{GLASS};padding:36px 44px">'
     '<div style="display:flex;justify-content:space-between"><span class="cap">ES TRANS</span><span class="cap" style="color:rgba(246,244,242,.7)">Приватний трансфер</span></div>'
     '<div class="h" style="font-size:80px;margin-top:34px">Україна — Молдова<br><span class="a">Європа</span></div>'
     '<p class="sub" style="font-size:32px;margin-top:22px;color:rgba(246,244,242,.85)">Від дверей до дверей. Без попутників.</p></div>')
opts = [('Україна → Кишинів', 'аеропорт', True), ('Молдова → Україна', 'без передоплати', False), ('Європа', 'за договором', False)]
CHK = '<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#F6F4F2" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5l5 5L20 6.5"/></svg>'
page('glass-02', SW, SH,
     ph('0967', 0, 520, SW, SH - 520, '40% 40%') +
     grad('linear-gradient(180deg,rgba(0,0,0,1) 28%,rgba(0,0,0,0) 44%,rgba(0,0,0,0) 80%,rgba(0,0,0,.5) 100%)') +
     f'<div class="meta" style="left:{M}px;right:{M}px;top:250px"><span class="cap">ES TRANS</span><span class="cap">Маршрути</span></div>'
     f'<div style="position:absolute;left:{M}px;width:700px;top:340px;{GLASS};overflow:hidden">' +
     ''.join(f'<div style="display:flex;align-items:center;gap:26px;padding:26px 40px;{"border-top:1px solid rgba(246,244,242,.16);" if i else ""}"><div style="width:34px">{CHK if on else ""}</div><div><p style="font-size:44px;font-weight:600;letter-spacing:-.02em">{t}</p><p style="font-size:32px;color:rgba(246,244,242,.6);margin-top:4px">{s}</p></div></div>' for i, (t, s, on) in enumerate(opts)) +
     '</div>')
print('glass ok')
