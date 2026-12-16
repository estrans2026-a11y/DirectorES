# Static ad creatives 4:5 (1080x1350), 2026-12-16, agent 02. Brand kit v2: black/graphite, #F6F4F2, accent #D6D0C4, Manrope.
# Usage: python3 statics_dec16.py  -> html in production/statics-2026-12-16/html, then node render (see bottom).
import os
R = '/home/user/DirectorES'
IMG = 'file://' + R + '/production/website/site/img/'
BR = 'file://' + R + '/assets/brand/'
OUT = R + '/production/statics-2026-12-16'
os.makedirs(OUT + '/html', exist_ok=True)
W, H, M = 1080, 1350, 84

CSS = f"""
@font-face{{font-family:'Manrope';src:url('{BR}fonts/Manrope-VariableFont_wght.ttf');font-weight:200 800}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;background:#000;font-family:'Manrope',sans-serif;color:#F6F4F2;position:relative;-webkit-font-smoothing:antialiased}}
.ph{{position:absolute;overflow:hidden}} .ph img{{width:100%;height:100%;object-fit:cover}}
.h{{font-weight:800;text-transform:uppercase;letter-spacing:-.04em;word-spacing:.12em;line-height:.96}}
.a{{color:#D6D0C4}}
.cap{{font-weight:600;text-transform:uppercase;letter-spacing:.22em;font-size:22px}}
.sub{{font-weight:400;font-size:34px;line-height:1.32;letter-spacing:-.01em;color:rgba(246,244,242,.9)}}
.sh{{text-shadow:0 2px 18px rgba(0,0,0,.55)}}
.meta{{position:absolute;left:{M}px;right:{M}px;display:flex;justify-content:space-between;border-bottom:1px solid rgba(246,244,242,.35);padding-bottom:18px}}
.pill{{display:inline-block;border:2px solid #F6F4F2;border-radius:999px;padding:14px 30px;font-weight:600;font-size:28px;letter-spacing:-.01em;margin-right:14px}}
.pill.f{{background:#D6D0C4;border-color:#D6D0C4;color:#000}}
.glass{{position:absolute;background:rgba(20,20,23,.6);backdrop-filter:blur(30px);-webkit-backdrop-filter:blur(30px);border:1px solid rgba(246,244,242,.2);border-radius:40px}}
.row{{display:flex;justify-content:space-between;align-items:center;border-top:1px solid rgba(246,244,242,.25);padding:20px 0;font-size:31px;font-weight:500;letter-spacing:-.01em}}
.foot{{position:absolute;left:{M}px;right:{M}px;bottom:52px;display:flex;justify-content:space-between;align-items:center}}
"""
CHECK = '<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#F6F4F2" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5l5 5L20 6.5"/></svg>'
CROSS = '<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="rgba(246,244,242,.55)" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>'

def ph(n, x, y, w, h, pos='50% 50%'):
    return f'<div class="ph" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img src="{IMG}{n}.jpg" style="object-position:{pos}"></div>'
def meta(top, l, r):
    return f'<div class="meta sh" style="top:{top}px"><span class="cap">{l}</span><span class="cap">{r}</span></div>'
def foot(cta):
    return f'<div class="foot"><span class="cap" style="color:rgba(246,244,242,.75)">{cta}</span><img src="{BR}symbol-light-2026-12-07.png" style="height:42px"></div>'
import re
_NB = re.compile(r'(?<=[\s>«(])(в|у|з|із|зі|до|на|за|від|по|під|над|без|для|про|через|біля|о|об|при|між|й|і|та|а|але|чи|ні|не|що|як|щоб|—) ', re.I)
def nb(html):  # brand rule: prepositions/conjunctions never end a line
    return _NB.sub(lambda m: m.group(1) + '\u00a0', html)
def page(name, body):
    open(f'{OUT}/html/{name}.html', 'w').write(nb(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'))

PRICE = 'від $500 · залежно від міста'

# S1 — UA→MD, family / pickup from home (kids at the window, car with a bow)
page('S1_UA-MD_dity-chekayut',
     ph('kids_window', 0, 0, W, 740, '50% 40%') +
     meta(770, 'ES TRANS', 'Україна → аеропорт Кишинева') +
     f'<div class="h" style="position:absolute;left:{M}px;top:840px;font-size:84px">Машина вже<br><span class="a">біля вашого дому</span></div>'
     f'<p class="sub" style="position:absolute;left:{M}px;top:1024px;width:900px">Заберемо з будь-якого міста України й довеземо до аеропорту Кишинева. У салоні — тільки ваша сім\'я.</p>'
     f'<div style="position:absolute;left:{M}px;top:1170px"><span class="pill f">{PRICE}</span></div>' +
     foot('Напишіть дату й місто в Direct'))

# S2 — MD→UA, flying in with kids, child seat ready, no prepayment (no price for MD)
page('S2_MD-UA_z-ditmy',
     ph('girl_seat', 0, 0, W, 740, '50% 22%') +
     meta(770, 'ES TRANS', 'Аеропорт Кишинева → Україна') +
     f'<div class="h" style="position:absolute;left:{M}px;top:840px;font-size:84px">Летите з дітьми<br><span class="a">у Кишинів?</span></div>'
     f'<p class="sub" style="position:absolute;left:{M}px;top:1024px;width:900px">Зустрінемо в аеропорту — дитяче крісло вже в машині. Довеземо до дверей в Україні.</p>'
     f'<div style="position:absolute;left:{M}px;top:1170px"><span class="pill f">Без передоплати</span><span class="pill">Дитяче крісло безкоштовно</span></div>' +
     foot('Напишіть дату рейсу в Direct'))

# S3 — comfort: sleep the whole way (photo: Valeriia, consent ⚠️)
page('S3_UA-MD_prospaty',
     ph('sleep_pillow', 0, 0, W, H, '50% 45%') +
     meta(48, 'ES TRANS', 'Україна ⇄ Кишинів') +
     f'<div class="glass" style="left:{M}px;right:{M}px;top:700px;padding:30px 44px 18px">'
     f'<div class="h" style="font-size:68px;padding-bottom:20px">Дорогу можна<br><span class="a">просто проспати</span></div>'
     + ''.join(f'<div class="row"><span>{t}</span>{CHECK}</div>' for t in ['Плед, подушка й вода', 'Тільки ваша компанія', 'Зупинки — коли скажете', 'Від дверей до дверей']) +
     '</div>' + foot('Напишіть маршрут у Direct'))

# S4 — remake of the best-CTR static (Oct, 3.41%): bus vs private transfer
rows = [('Пересадки й вокзали', 'Від дверей до дверей'), ('Чужі люди поруч', "Тільки ваша сім'я"),
        ('Розклад автобуса', 'Ваш час виїзду'), ('Валізи — самі', 'Допоможемо з валізами')]
page('S4_UA-MD_avtobus-vs-transfer',
     ph('vclass_road', 0, 0, W, H, '62% 50%') +
     meta(48, 'ES TRANS', 'Київ ⇄ Кишинів') +
     f'<div class="h sh" style="position:absolute;left:{M}px;top:120px;font-size:88px">Як вам<br><span class="a">зручніше?</span></div>'
     f'<div class="glass" style="left:{M-24}px;right:{M-24}px;top:610px;padding:26px 40px 14px">'
     '<div style="display:flex;justify-content:space-between;padding-bottom:16px"><span class="cap" style="color:rgba(246,244,242,.6)">Автобус</span><span class="cap a">ES TRANS</span></div>'
     + ''.join(f'<div class="row" style="font-size:28px"><span style="display:flex;gap:12px;align-items:center;color:rgba(246,244,242,.6)">{CROSS}{a}</span><span style="display:flex;gap:12px;align-items:center">{b}{CHECK}</span></div>' for a, b in rows) +
     '</div>'
     f'<div style="position:absolute;left:{M}px;top:330px"><span class="pill f">{PRICE}</span></div>' +
     foot('Напишіть дату в Direct'))
print('ok')
