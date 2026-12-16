# 9:16 versions (1080x1920) of statics S1-S8, 2026-12-16, agent 02.
# Safe zone = Stories ∩ Reels: all text/logo within y 250..1480, left 84 px, right 120 px (Reels buttons).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import statics_dec16 as A
from statics_dec16 import CHECK, CROSS, PRICE, IMG, BR, OUT, R, nb

W, H, L, RR = 1080, 1920, 84, 120
TOP, BOT = 250, 1480
CSS = A.CSS.replace(f'width:{A.W}px;height:{A.H}px', f'width:{W}px;height:{H}px')
STOCK = 'file://' + R + '/assets/stock/'
SAFE_DEBUG = os.environ.get('SAFE') == '1'

def img(src, x, y, w, h, pos):
    return f'<div class="ph" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img src="{src}" style="object-position:{pos}"></div>'
def meta(top, l, r):
    return (f'<div class="sh" style="position:absolute;left:{L}px;right:{RR}px;top:{top}px;display:flex;justify-content:space-between;'
            f'border-bottom:1px solid rgba(246,244,242,.35);padding-bottom:16px"><span class="cap">{l}</span><span class="cap">{r}</span></div>')
def foot(top, cta):
    return (f'<div class="sh" style="position:absolute;left:{L}px;right:{RR}px;top:{top}px;display:flex;justify-content:space-between;align-items:center">'
            f'<span class="cap" style="color:rgba(246,244,242,.8)">{cta}</span><img src="{BR}symbol-light-2026-12-07.png" style="height:40px"></div>')
def pills(top, items):
    return f'<div style="position:absolute;left:{L}px;top:{top}px">' + ''.join(f'<span class="pill{" f" if i == 0 else ""}">{t}</span>' for i, t in enumerate(items)) + '</div>'
def safe():
    return (f'<div style="position:absolute;left:{L}px;right:{RR}px;top:{TOP}px;height:{BOT-TOP}px;outline:3px dashed #f0f;z-index:99"></div>' if SAFE_DEBUG else '')
def page(name, body):
    open(f'{OUT}/html/{name}_9x16.html', 'w').write(nb(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}{safe()}</body></html>'))

# Panel layout: photo on top (no text on it), black panel with all text inside the safe zone.
def panel(name, src, pos, direction, h1, h2, sub, pill_items, cta, ph_h=930, hsize=84):
    page(name,
         img(src, 0, 0, W, ph_h, pos) +
         meta(ph_h + 24, 'ES TRANS', direction) +
         f'<div class="h" style="position:absolute;left:{L}px;top:{ph_h + 92}px;font-size:{hsize}px">{h1}<br><span class="a">{h2}</span></div>'
         f'<p class="sub" style="position:absolute;left:{L}px;top:{ph_h + 276}px;width:{W-L-RR}px;font-size:32px">{sub}</p>' +
         pills(1352, pill_items) + foot(1440, cta))

panel('S1_UA-MD_dity-chekayut', IMG + 'kids_window.jpg', '50% 40%', 'Україна → аеропорт Кишинева',
      'Машина вже', 'біля вашого дому',
      "Заберемо з будь-якого міста України й довеземо до аеропорту Кишинева. У салоні — тільки ваша сім'я.",
      [PRICE], 'Напишіть дату й місто в Direct')
panel('S2_MD-UA_z-ditmy', IMG + 'girl_seat.jpg', '50% 22%', 'Аеропорт Кишинева → Україна',
      'Летите з дітьми', 'у Кишинів?',
      'Зустрінемо в аеропорту — дитяче крісло вже в машині. Довеземо до дверей в Україні.',
      ['Без передоплати', 'Дитяче крісло безкоштовно'], 'Напишіть дату рейсу в Direct')
panel('S5_MD-UA_reis-zatrymaly', STOCK + 'chisinau-airport_own-C106_hq.png', '62% 40%', 'Аеропорт Кишинева → Україна',
      'Рейс затримали?', 'Ми чекаємо',
      'Відстежуємо рейс і чекаємо без доплати. Зустрінемо в аеропорту й довеземо до дверей в Україні.',
      ['Без передоплати', 'До 6 пасажирів'], 'Напишіть номер рейсу в Direct')
panel('S8_MD-UA_dodomu-na-rizdvo', IMG + 'boy_car.jpg', '50% 30%', 'Молдова → Україна',
      'Додому', 'на Різдво',
      'Заберемо в аеропорту Кишинева чи з будь-якого міста Молдови й довеземо до дверей в Україні.',
      ['Без передоплати', "Тільки ваша сім'я"], 'Напишіть дату в Direct')

# S7 — panel + checklist
rows7 = ['До 6 пасажирів у V-Class', 'Місце для валіз', 'Дитяче крісло — безкоштовно', 'Розкладний столик у салоні']
page('S7_UA-MD_za-mashynu',
     img(IMG + 'v_salon.jpg', 0, 0, W, 820, '50% 55%') +
     meta(846, 'ES TRANS', 'Україна → Кишинів') +
     f'<div class="h" style="position:absolute;left:{L}px;top:910px;font-size:70px">Платите за машину,<br><span class="a">а не за кожне місце</span></div>'
     f'<div style="position:absolute;left:{L}px;right:{RR}px;top:1080px">' +
     ''.join(f'<div class="row" style="padding:14px 0;font-size:30px"><span>{t}</span>{CHECK}</div>' for t in rows7) +
     '</div>' + pills(1352, [PRICE]) + foot(1440, 'Напишіть дату в Direct'))

# S3 — full-bleed photo + glass checklist (face stays above the glass)
rows3 = ['Плед, подушка й вода', 'Тільки ваша компанія', 'Зупинки — коли скажете', 'Від дверей до дверей']
page('S3_UA-MD_prospaty',
     img(IMG + 'sleep_pillow.jpg', 0, 0, W, H, '50% 40%') +
     f'<div class="glass" style="left:{L-20}px;right:{RR-20}px;top:900px;padding:26px 40px 12px">'
     '<div style="display:flex;justify-content:space-between;border-bottom:1px solid rgba(246,244,242,.25);padding-bottom:14px;margin-bottom:20px"><span class="cap">ES TRANS</span><span class="cap">Україна ⇄ Кишинів</span></div>'
     '<div class="h" style="font-size:64px;padding-bottom:18px">Дорогу можна<br><span class="a">просто проспати</span></div>'
     + ''.join(f'<div class="row" style="padding:16px 0;font-size:30px"><span>{t}</span>{CHECK}</div>' for t in rows3) +
     '</div>' + foot(1440, 'Напишіть маршрут у Direct'))

# S4 — bus vs transfer, glass over the road photo, headline in the sky
rows4 = [('Пересадки й вокзали', 'Від дверей до дверей'), ('Чужі люди поруч', "Тільки ваша сім'я"),
         ('Розклад автобуса', 'Ваш час виїзду'), ('Валізи — самі', 'Допоможемо з валізами')]
page('S4_UA-MD_avtobus-vs-transfer',
     img(IMG + 'vclass_road.jpg', 0, 0, W, H, '58% 50%') +
     meta(TOP, 'ES TRANS', 'Київ ⇄ Кишинів') +
     f'<div class="h sh" style="position:absolute;left:{L}px;top:330px;font-size:96px">Як вам<br><span class="a">зручніше?</span></div>' +
     pills(545, [PRICE]) +
     f'<div class="glass" style="left:{L-24}px;right:{RR-24}px;top:1010px;padding:24px 36px 10px">'
     '<div style="display:flex;justify-content:space-between;padding-bottom:14px"><span class="cap" style="color:rgba(246,244,242,.6)">Автобус</span><span class="cap a">ES TRANS</span></div>'
     + ''.join(f'<div class="row" style="font-size:26px;padding:16px 0"><span style="display:flex;gap:10px;align-items:center;color:rgba(246,244,242,.6)">{CROSS}{a}</span><span style="display:flex;gap:10px;align-items:center">{b}{CHECK}</span></div>' for a, b in rows4) +
     '</div>' + foot(1440, 'Напишіть дату в Direct'))

# S6 — review quote in glass at the bottom of the safe zone
page('S6_UA-MD_vidguk-valerii',
     img(IMG + 'rug_water.jpg', 0, 0, W, H, '50% 30%') +
     f'<div class="glass" style="left:{L-20}px;right:{RR-20}px;top:960px;padding:30px 40px 26px">'
     '<div style="display:flex;justify-content:space-between;border-bottom:1px solid rgba(246,244,242,.25);padding-bottom:14px"><span class="cap">Відгук клієнтки</span><span class="cap">Україна → Кишинів</span></div>'
     '<p style="font-weight:800;font-size:52px;line-height:1.05;letter-spacing:-.04em;padding:22px 0 16px">«У Кишинів я приїхала <span class="a">свіжою, а не втомленою</span>»</p>'
     '<p class="sub" style="font-size:29px">Забрали від дому, у салоні — тільки я. Кордон пройшли швидко.</p>'
     '<p class="cap" style="padding-top:16px;color:rgba(246,244,242,.7)">— Валерія, поїздка 05.12</p></div>' +
     foot(1440, 'Напишіть дату й місто в Direct'))
print('ok 916')
