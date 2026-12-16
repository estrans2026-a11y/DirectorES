# Static ad creatives 4:5, batch 2 (S5-S8), 2026-12-16, agent 02. Reuses helpers/styles from statics_dec16.py.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from statics_dec16 import ph, meta, foot, page, CHECK, PRICE, W, H, M, R

STOCK = 'file://' + R + '/assets/stock/'
def ph_stock(n, x, y, w, h, pos='50% 50%'):
    return f'<div class="ph" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"><img src="{STOCK}{n}" style="object-position:{pos}"></div>'

# S5 — MD→UA: arrival at Chisinau airport, flight delay -> we wait free (confirmed), no price for MD
page('S5_MD-UA_reis-zatrymaly',
     ph_stock('chisinau-airport_own-C106_hq.png', 0, 0, W, 740, '70% 40%') +
     meta(770, 'ES TRANS', 'Аеропорт Кишинева → Україна') +
     f'<div class="h" style="position:absolute;left:{M}px;top:840px;font-size:84px">Рейс затримали?<br><span class="a">Ми чекаємо</span></div>'
     f'<p class="sub" style="position:absolute;left:{M}px;top:1024px;width:900px">Відстежуємо рейс і чекаємо без доплати. Зустрінемо в аеропорту й довеземо до дверей в Україні.</p>'
     f'<div style="position:absolute;left:{M}px;top:1170px"><span class="pill f">Без передоплати</span><span class="pill">До 6 пасажирів</span></div>' +
     foot('Напишіть номер рейсу в Direct'))

# S6 — UA→MD: real client review (Valeriia, trip confirmed by owner 10.12; consent ⚠️)
page('S6_UA-MD_vidguk-valerii',
     ph('rug_water', 0, 0, W, H, '50% 30%') +
     f'<div class="glass" style="left:{M}px;right:{M}px;top:760px;padding:34px 44px 30px">'
     '<div style="display:flex;justify-content:space-between;border-bottom:1px solid rgba(246,244,242,.25);padding-bottom:16px"><span class="cap">Відгук клієнтки</span><span class="cap">Україна → Кишинів</span></div>'
     '<p style="font-weight:800;font-size:56px;line-height:1.05;letter-spacing:-.04em;padding:26px 0 18px">«У Кишинів я приїхала <span class="a">свіжою, а не втомленою</span>»</p>'
     '<p class="sub" style="font-size:30px">Забрали від дому, у салоні — тільки я. Кордон пройшли швидко.</p>'
     '<p class="cap" style="padding-top:18px;color:rgba(246,244,242,.7)">— Валерія, поїздка 05.12</p></div>' +
     foot('Напишіть дату й місто в Direct'))

# S7 — UA→MD: price for the whole car, not per seat (confirmed rule), V-Class up to 6
rows = ['До 6 пасажирів у V-Class', 'Місце для валіз', 'Дитяче крісло — безкоштовно', 'Розкладний столик у салоні']
page('S7_UA-MD_za-mashynu',
     ph('v_salon', 0, 0, W, 580, '50% 55%') +
     meta(606, 'ES TRANS', 'Україна → Кишинів') +
     f'<div class="h" style="position:absolute;left:{M}px;top:668px;font-size:74px">Платите за машину,<br><span class="a">а не за кожне місце</span></div>'
     f'<div style="position:absolute;left:{M}px;right:{M}px;top:852px">' +
     ''.join(f'<div class="row" style="padding:16px 0"><span>{t}</span>{CHECK}</div>' for t in rows) +
     f'</div><div style="position:absolute;left:{M}px;top:1178px"><span class="pill f">{PRICE}</span></div>' +
     foot('Напишіть дату в Direct'))

# S8 — MD→UA: home for Christmas (boy at the window, car with a bow), no price
page('S8_MD-UA_dodomu-na-rizdvo',
     ph('boy_car', 0, 0, W, 740, '50% 30%') +
     meta(770, 'ES TRANS', 'Молдова → Україна') +
     f'<div class="h" style="position:absolute;left:{M}px;top:840px;font-size:84px">Додому<br><span class="a">на Різдво</span></div>'
     f'<p class="sub" style="position:absolute;left:{M}px;top:1024px;width:900px">Заберемо в аеропорту Кишинева чи з будь-якого міста Молдови й довеземо до дверей в Україні.</p>'
     f'<div style="position:absolute;left:{M}px;top:1170px"><span class="pill f">Без передоплати</span><span class="pill">Тільки ваша сім\'я</span></div>' +
     foot('Напишіть дату в Direct'))
print('ok b')
