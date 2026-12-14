#!/usr/bin/env python3
"""ES TRANS — static site prototype generator (UK version).
Usage: python3 build.py <images_dir> <out_dir>
Generates flat HTML pages + assets. Content facts: see knowledge/00-company-brief.md."""
import sys, os, json, shutil, html
from PIL import Image

IMG_SRC, OUT = sys.argv[1], sys.argv[2]
SRC = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://estranss.com'
WA = 'https://wa.me/380733024813'
TEL_MD, TEL_UA = '+37368969977', '+380733024813'
E = html.escape

# ---------------- prices (same formula as site.js) ----------------
P = dict(dMD=30.38, bMD=27.89, dUA=94.64, bUA=80.25, rMD=18.63, rUA=45.16)
def fuel(L, tank, md, ua): return min(L, tank) * md / P['rMD'] + max(0, L - tank) * ua / P['rUA']
SAL = [(150, 50), (250, 90), (400, 150), (550, 200), (700, 250), (850, 300), (10**9, 350)]
def price(km, cls, east=False):
    # Owner's calculator (v. 2026-12-14): distance counted both ways (internal only).
    tot = km * 2
    if cls == 'comfort':
        cost = fuel(tot * 6.75 / 100, 45, P['bMD'], P['bUA']) + (70 if km >= 300 else 40)
        sal = next(v for lim, v in SAL if km <= lim) * (1.5 if east else 1)
        return round(cost + sal + 50)
    v = (fuel(tot * 9.5 / 100, 70, P['dMD'], P['dUA']) + 100) * (2.55 if east else 2)
    return round(v * 1.1 if cls == 'premium' else v)

EXTRA = [('odesa', 'Одеса', 197, 0), ('chernivtsi', 'Чернівці', 343, 0), ('zaporizhzhia', 'Запоріжжя', 707, 1), ('kharkiv', 'Харків', 864, 1), ('sumy', 'Суми', 979, 1)]
ROUTES = {
  'kyiv': dict(city='Київ', gen='Києва', loc='Києві', km=640, border='Паланка', bslug='palanca', img='vclass_road.jpg', file='route-chisinau-kyiv.html', en='Kyiv'),
  'dnipro': dict(city='Дніпро', gen='Дніпра', loc='Дніпрі', km=660, border='Паланка', bslug='palanca', img='both_front_wide.jpg', file='route-chisinau-dnipro.html', en='Dnipro'),
  'vinnytsia': dict(city='Вінниця', gen='Вінниці', loc='Вінниці', km=330, border='Могилів-Подільський', bslug='mohyliv', img='sclass_wide.jpg', file='route-chisinau-vinnytsia.html', en='Vinnytsia'),
}
for r in ROUTES.values():
    r['p'] = {c: price(r['km'], c) for c in ('comfort', 'business', 'premium')}
BORDERS = {
  'palanca': dict(name='Паланка', md='Паланка', file='border-palanca.html', p=dict(comfort=100, business=150, premium=165), img='night_24_7.jpg', note='Найчастіший пункт на дорозі з Києва, Дніпра й Одеси.', en='Palanca'),
  'starokozache': dict(name='Старокозаче', md='Бесарабка / Старокозаче', file='border-starokozache.html', p=dict(comfort=100, business=150, premium=165), img='vclass_road.jpg', note='Альтернатива Паланці на півдні.', en='Starokozache'),
  'mohyliv': dict(name='Могилів-Подільський', md='Отач', file='border-mohyliv-podilskyi.html', p=dict(comfort=300, business=300, premium=330), img='sclass_wide.jpg', note='Пункт на дорозі з Вінниці та заходу України.', en='Mohyliv-Podilskyi'),
}

# ---------------- shared pieces ----------------
NAV = [
  ('dd', 'Трансфери', [('ukraine-moldova.html', 'Україна ↔ Молдова', 'Київ, Дніпро, Вінниця та інші міста'), ('borders.html', 'З кордону в аеропорт', 'Паланка, Старокозаче, Могилів-Подільський'), ('airport.html', 'Аеропорт Кишинева', 'Зустріч і трансфер по місту')]),
  ('dd', 'Послуги', [('family.html', 'Сім\'ям', 'Діти й тварини без доплати'), ('business.html', 'Бізнесу', 'V-Class і S-Class'), ('tourists.html', 'Туристам у Молдові', 'Трансфер і поради від місцевих'), ('wedding.html', 'Весілля в Молдові', 'Пакети від $300')]),
  ('a', 'Автопарк і ціни', 'prices.html'),
  ('dd', 'Про нас', [('about.html', 'Про компанію', 'Сімейна компанія UA · MD · EU'), ('about.html#reviews', 'Відгуки', 'Пасажири й Google'), ('faq.html', 'Питання й відповіді', 'Кордони, ціни, оплата'), ('guides.html', 'Гіди', 'Поради перед поїздкою')]),
  ('a', 'Контакти', 'contacts.html'),
]
def header(cur):
    items = []
    for i, n in enumerate(NAV):
        if n[0] == 'a':
            ac = ' aria-current="page"' if n[2] == cur else ''
            items.append(f'<a href="{n[2]}"{ac}>{n[1]}</a>')
        else:
            links = ''.join(f'<a href="{h}">{E(t)}<small>{E(d)}</small></a>' for h, t, d in n[2])
            items.append(f'<div class="dd"><button type="button" aria-expanded="false" aria-controls="m{i}">{n[1]}</button><div class="menu" id="m{i}" hidden>{links}</div></div>')
    items.append(f'<a class="btn primary mobile-only" href="{WA}">Написати в WhatsApp</a>')
    return f'''<a class="skip" href="#main">Перейти до змісту</a>
<header class="hdr"><div class="wrap">
<a class="logo" href="./"><img src="img/logo.png" alt="ES TRANS — на головну" width="153" height="30"></a>
<button class="burger" type="button" aria-expanded="false" aria-controls="nav">Меню</button>
<nav class="nav" id="nav" aria-label="Головне меню">{''.join(items)}</nav>
<div class="hdr-cta"><div class="lang" aria-label="Мова"><a href="#" title="Переклад у роботі">EN</a><a href="#" title="Переклад у роботі">RO</a><span aria-current="true">UK</span><a href="#" title="Переклад у роботі">RU</a></div><a class="btn primary" href="{WA}">WhatsApp</a></div>
</div></header>'''

ICONS = {
 'Instagram': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6"/>',
 'Facebook': '<path d="M14 8h3V4h-3a4 4 0 0 0-4 4v3H7v4h3v6h4v-6h3l1-4h-4V8z"/>',
 'TikTok': '<path d="M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5"/><path d="M14 3c.5 2.8 2.3 4.6 5 5"/>',
 'Telegram': '<path d="M21 4 3 11l6 2 2 6 3-4 5 4 2-15z"/><path d="M9 13l9-7"/>',
 'WhatsApp': '<path d="M4 20l1.3-4A8 8 0 1 1 8 18.7L4 20z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1-1.5-2-1-1 1c-1-.5-2-1.5-2.5-2.5l1-1-1-2L9 9.5z"/>',
}
SOC = [('Instagram', 'https://www.instagram.com/estransfers'), ('Facebook', 'https://www.facebook.com/people/Estransfers/61590966390600/'), ('TikTok', 'https://vt.tiktok.com/ZSQtg8gSv/'), ('Telegram', 'https://t.me/estransfers'), ('WhatsApp', WA)]
def socials(): return '<div class="soc">' + ''.join(f'<a href="{u}" aria-label="{n}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[n]}</svg></a>' for n, u in SOC) + '</div>'

def footer():
    return f'''<footer class="ftr"><div class="wrap">
<div class="cols">
<div class="stack"><img src="img/logo.png" alt="ES TRANS" width="153" height="30" style="width:153px"><p class="muted" style="font-size:15px">Приватні трансфери між Україною, Молдовою та Європою. Від дверей до дверей, цілодобово.</p>{socials()}</div>
<div><h3>Трансфери</h3><ul><li><a href="ukraine-moldova.html">Україна ↔ Молдова</a></li><li><a href="route-chisinau-kyiv.html">Київ ↔ Кишинів</a></li><li><a href="route-chisinau-dnipro.html">Дніпро ↔ Кишинів</a></li><li><a href="route-chisinau-vinnytsia.html">Вінниця ↔ Кишинів</a></li><li><a href="ukraine-moldova.html#other">Інші міста України</a></li><li><a href="borders.html">З кордону в аеропорт</a></li><li><a href="airport.html">Аеропорт Кишинева</a></li></ul></div>
<div><h3>Послуги</h3><ul><li><a href="family.html">Сім'ям</a></li><li><a href="business.html">Бізнесу</a></li><li><a href="tourists.html">Туристам у Молдові</a></li><li><a href="wedding.html">Весілля в Молдові</a></li></ul><h3 style="margin-top:20px">Компанія</h3><ul><li><a href="prices.html">Автопарк і ціни</a></li><li><a href="about.html">Про нас і відгуки</a></li><li><a href="faq.html">Питання й відповіді</a></li><li><a href="guides.html">Гіди</a></li></ul></div>
<div><h3>Контакти · 24/7</h3><ul><li><a href="{WA}">WhatsApp: +380 73 302 48 13</a></li><li><a href="tel:{TEL_MD}">Молдова: +373 68 969 977</a></li><li><a href="tel:{TEL_UA}">Україна: +380 73 302 48 13</a></li><li><a href="https://t.me/estransfers">Telegram: @estransfers</a></li><li><a href="about.html#reviews">★ Відгуки в Google</a></li></ul></div>
</div>
<div class="legal"><span>© 2026 ES TRANS</span><span><a href="terms.html">Умови бронювання</a> · <a href="privacy.html">Конфіденційність</a></span><span>EN · RO · UK · RU</span></div>
</div></footer>
<div class="mbar"><a class="btn primary" href="{WA}">WhatsApp</a><a class="btn ghost" href="tel:{TEL_MD}">Подзвонити</a></div>'''

def crumbs(items):
    if not items: return ''
    parts = ['<a href="./">Головна</a>'] + [f'<a href="{h}">{E(t)}</a>' if h else E(t) for t, h in items]
    return '<nav class="crumbs wrap" aria-label="Хлібні крихти">' + ' / '.join(parts) + '</nav>'

ORG = {"@type": ["LocalBusiness", "Organization"], "@id": SITE + "/#org", "name": "ES TRANS", "url": SITE,
       "description": "Private transfers between Ukraine (Kyiv, Dnipro, Vinnytsia and other cities) and Moldova; border-to-Chișinău-airport transfers; 24/7.",
       "telephone": TEL_MD, "areaServed": ["MD", "UA"], "address": {"@type": "PostalAddress", "addressLocality": "Chișinău", "addressCountry": "MD"},
       "knowsLanguage": ["en", "ro", "uk"], "openingHours": "Mo-Su 00:00-23:59", "currenciesAccepted": "USD",
       "paymentAccepted": "Cash, Bank transfer, Crypto", "sameAs": [u for n, u in SOC if n not in ('WhatsApp',)]}

def calculator(route='kyiv', title='Розрахувати вартість'):
    opts = ''.join(f'<option value="{k}" data-km="{r["km"]}">Кишинів ↔ {r["city"]} · ≈{r["km"]} км</option>' for k, r in ROUTES.items())
    opts += ''.join(f'<option value="{v}" data-km="{k}"{' data-east="1"' if e else ''}>Кишинів ↔ {c} · ≈{k} км</option>' for v, c, k, e in EXTRA)
    opts += ''.join(f'<option value="b-{k}" data-fixed="{k}">{b["name"]} → аеропорт Кишинева</option>' for k, b in BORDERS.items())
    opts += '<option value="custom">Інше місто — вказати км</option>'
    seg = ''.join(f'<label><input type="radio" name="cls" value="{v}"{" checked" if v == "comfort" else ""}><span>{t}<small>{s}</small></span></label>' for v, t, s in [('comfort', 'Комфорт', 'VW Passat · 3'), ('business', 'Бізнес', 'V-Class · 6'), ('premium', 'Преміум', 'S-Class · 3')])
    return f'''<form class="calc" data-calc data-route="{route}" aria-labelledby="calc-t">
<h2 id="calc-t" style="font-size:24px">{title}</h2>
<div class="seg" role="radiogroup" aria-label="Клас авто">{seg}</div>
<label class="field">Маршрут<select name="route">{opts}</select></label>
<label class="field kmwrap" hidden>Відстань, км<input name="km" type="number" inputmode="numeric" min="1" max="2999" placeholder="наприклад, 520"></label>
<p class="err" hidden>Вкажіть відстань від 1 до 2999 км.</p>
<div class="two"><label class="field">Дата<input name="date" type="date"></label><label class="field">Пасажири<input name="pax" type="number" min="1" max="6" value="2"></label></div>
<div class="result" aria-live="polite"><span>Орієнтовна ціна</span><b>—</b><span></span></div>
<a class="btn primary wa-send" href="{WA}">Надіслати запит у WhatsApp</a>
<p class="muted" style="font-size:14px">Ціна «від» — за все авто, а не за місце. Точну суму назвемо одразу після запиту: вона залежить від адрес посадки й висадки.</p>
</form>'''

def faq(items, title='Питання й відповіді', sub='Не знайшли відповіді? Напишіть — відповімо цілодобово.'):
    det = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in items)
    return f'<section class="band"><div class="wrap split"><div class="stack"><h2>{title}</h2><p class="muted">{sub}</p><a class="link" href="faq.html">Усі питання</a></div><div>{det}</div></div></section>'

def cta(text='Скажіть, звідки й коли. Решту візьмемо на себе', sub='Маршрут, дата, кількість пасажирів — і за кілька хвилин у вас буде ціна. Відповідаємо цілодобово.'):
    return f'<section class="band alt"><div class="wrap row" style="justify-content:space-between;gap:24px"><div class="stack" style="gap:8px"><h2>{E(text)}</h2><p class="muted">{sub}</p></div><div class="row"><a class="btn primary" href="{WA}">Написати в WhatsApp</a><a class="btn ghost" href="https://t.me/estransfers">Telegram</a></div></div></section>'

def route_card(k):
    r = ROUTES[k]
    return f'<a class="card" href="{r["file"]}"><img src="img/{r["img"]}" alt="" loading="lazy" width="800" height="500"><div class="body"><h3>{r["city"]} ↔ Кишинів</h3><p class="muted">Через {r["border"]} · ≈{r["km"]} км</p><p><span class="price">від ${r["p"]["comfort"]}</span> <span class="muted">Комфорт</span> · <span class="price">від ${r["p"]["business"]}</span> <span class="muted">Бізнес</span></p></div></a>'

def border_rows():
    return ''.join(f'<a class="card" href="{b["file"]}" style="flex-direction:row;justify-content:space-between;align-items:center;padding:20px 22px;gap:12px"><span><b style="font-size:18px">{b["name"]} → аеропорт</b><br><span class="muted" style="font-size:14px">{b["note"]}</span></span><span class="price">від ${b["p"]["comfort"]}</span></a>' for b in BORDERS.values())

HOTEL = '<div class="note"><b>Рейс завтра? Ночуйте спокійно</b><p class="muted" style="margin-top:6px">Якщо після кордону ви вирішили заночувати в готелі, наступного дня ми безкоштовно довеземо вас до аеропорту. Авто може бути інше, але до аеропорту ви доїдете з нами. Готель оплачуєте окремо.</p></div>'
OTHER = f'<div class="note row" id="other" style="justify-content:space-between;gap:16px;padding:24px"><span style="flex:1 1 380px"><b style="font-size:18px">Їдемо в кожне місто України</b><br><span class="muted">Тут — найпопулярніші напрямки, але ми возимо в будь-яке місто й село України. Щоб дізнатися ціну, напишіть нам або порахуйте в калькуляторі за кілометрами.</span></span><span class="row"><a class="btn primary" href="{WA}?text={E("Вітаю! Хочу дізнатися ціну трансферу. Маршрут: ")}">Запитати ціну</a><a class="btn ghost" href="prices.html#km">Калькулятор за км</a></span></div>'


# ---------------- icons (inline line icons, stroke = accent) ----------------
IC = {
 'chat': '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9h8M8 12h5"/>',
 'tag': '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.5"/>',
 'check': '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
 'car': '<path d="M3 16v-4l2-5h14l2 5v4z"/><path d="M3 12h18"/><circle cx="7" cy="17" r="2"/><circle cx="17" cy="17" r="2"/>',
 'plane': '<path d="M10 3.5c0-.8.7-1.5 1.5-1.5h1c.8 0 1.5.7 1.5 1.5V9l7 4v2l-7-2v4l2 2v2l-3.5-1-3.5 1v-2l2-2v-4l-7 2v-2l7-4z"/>',
 'hand': '<path d="M3 13h4l3 2h4a2 2 0 0 1 0 4H9"/><path d="M14 17h5l2-3"/><path d="M3 20h4"/><rect x="9" y="3" width="8" height="8" rx="1"/>',
 'star': '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',
 'baby': '<circle cx="12" cy="6" r="3"/><path d="M6 21v-3a6 6 0 0 1 12 0v3"/><path d="M9 14h6"/>',
 'paw': '<circle cx="7" cy="9" r="1.8"/><circle cx="12" cy="6" r="1.8"/><circle cx="17" cy="9" r="1.8"/><path d="M12 11c-3 0-6 4-6 6.5 0 1.5 1.5 2.5 3 2 1-.3 2-.5 3-.5s2 .2 3 .5c1.5.5 3-.5 3-2C18 15 15 11 12 11z"/>',
 'users': '<circle cx="9" cy="8" r="3"/><path d="M3 20v-1a6 6 0 0 1 12 0v1"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14a5 5 0 0 1 5 5v1"/>',
 'lock': '<rect x="5" y="11" width="14" height="10" rx="1"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
 'card': '<rect x="3" y="6" width="18" height="12" rx="1"/><path d="M3 10h18M7 15h4"/>',
 'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 'pin': '<path d="M12 21s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
 'calendar': '<rect x="3" y="5" width="18" height="16" rx="1"/><path d="M3 10h18M8 3v4M16 3v4"/>',
 'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.5 5.7 3.5 9s-1 6.3-3.5 9c-2.5-2.7-3.5-5.7-3.5-9S9.5 5.7 12 3z"/>',
 'ring': '<circle cx="12" cy="15" r="6"/><path d="m9 5 3-2 3 2-3 4z"/>',
 'heart': '<path d="M12 20s-8-5-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 9c0 6-8 11-8 11z"/>',
 'route': '<circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h7a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h7"/>',
 'flag': '<path d="M5 21V4"/><path d="M5 4h12l-2 4 2 4H5"/>',
 'bag': '<rect x="5" y="7" width="14" height="13" rx="1"/><path d="M9 7V4h6v3M9 11v5M15 11v5"/>',
 'phone': '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A17 17 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
 'send': '<path d="M21 3 3 10.5l7 2.5 2.5 7z"/><path d="m10 13 5-5"/>',
 'mail': '<rect x="3" y="5" width="18" height="14" rx="1"/><path d="m3 7 9 6 9-6"/>',
 'wine': '<path d="M8 3h8l-.5 6a3.5 3.5 0 0 1-7 0z"/><path d="M12 12.5V20M8 21h8"/>',
 'briefcase': '<rect x="3" y="7" width="18" height="13" rx="1"/><path d="M9 7V4h6v3M3 13h18"/>',
 'home': '<path d="M4 11 12 4l8 7v9H4z"/><path d="M10 20v-5h4v5"/>',
 'shield': '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
}
ICMAP = {
 'Напишіть нам': 'chat', 'Отримайте ціну': 'tag', 'Підтвердіть поїздку': 'check', 'Їдьте спокійно': 'car',
 'Стежимо за рейсом': 'plane', 'Зустріч з табличкою': 'hand', 'Ціна відома наперед': 'tag', 'VIP Lounge': 'star',
 'Дитяче крісло': 'baby', 'Тварини': 'paw', 'Простір для всіх': 'users', 'Тільки ваша родина': 'lock', 'Затишно в дорозі': 'heart',
 'Конфіденційність': 'lock', 'Оплата переказом': 'card', 'Делегації': 'users', 'Цілодобово': 'clock',
 'Трансфер': 'car', 'Поради як від друзів': 'pin', 'Бронювання': 'wine', 'Мови': 'globe',
 'Пакет «Весілля»': 'ring', 'Комбо S-Class + V-Class': 'car', 'Додаткова година': 'clock', 'Лише Молдова': 'pin',
 'Оплата': 'card', 'Скасування': 'calendar', 'Уже в ціні': 'check',
 'Приватність': 'lock', 'Чесна ціна': 'tag', 'Турбота': 'heart', "На зв'язку": 'chat',
 'Відстань': 'route', 'Кордон': 'flag', 'Кордони': 'flag', 'Комфорт · Бізнес · Преміум': 'tag', 'Працюємо': 'clock', 'Країни': 'globe',
 'Де зустрічаємо': 'pin', 'Коли': 'clock', 'Пасажири': 'users', 'Багаж': 'bag', 'Київ — Кишинів': 'tag',
 'Ціна за все авто, а не за місце': 'tag', 'Діти й тварини без доплати': 'paw', 'Відповідаємо 24/7': 'clock',
 'Telegram': 'send', 'Молдова · Viber': 'phone', 'Україна': 'phone', 'Email': 'mail',
 'Україна ↔ Молдова': 'route', 'З кордону в аеропорт': 'flag', 'Аеропорт Кишинева': 'plane', "Сім'ям": 'baby', 'Бізнесу': 'briefcase',
 'Туристам у Молдові': 'wine', 'Весілля в Молдові': 'ring', 'Про компанію': 'home', 'Відгуки': 'star', 'Питання й відповіді': 'chat', 'Гіди': 'pin',
}
def ic(name, cls='ic'): return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{IC[name]}</svg>'
def iconize(h):
    import re
    def card(m):
        t = m.group(1); n = ICMAP.get(html.unescape(t))
        return f'<div class="body">{ic(n) if n else ""}<h3>{t}</h3>'
    h = re.sub(r'<div class="body"><h3>(.*?)</h3>', lambda m: card(m) if '<img' not in h[max(0, m.start()-200):m.start()].split('<div class="card')[-1] else m.group(0), h)
    h = re.sub(r'<li><b>(.*?)</b>', lambda m: f'<li>{ic(ICMAP[html.unescape(m.group(1))])}<b>{m.group(1)}</b>' if html.unescape(m.group(1)) in ICMAP else m.group(0), h)
    h = re.sub(r'<div><span>(.*?)</span>', lambda m: f'<div><span>{ic(ICMAP[html.unescape(m.group(1))], "ic sm")}{m.group(1)}</span>' if html.unescape(m.group(1)) in ICMAP else m.group(0), h)
    h = re.sub(r'<div class="chips">(.*?)</div>', lambda m: '<div class="chips">' + re.sub(r'<span>(.*?)</span>', lambda n: f'<span>{ic(ICMAP[html.unescape(n.group(1))], "ic sm")}{n.group(1)}</span>' if html.unescape(n.group(1)) in ICMAP else n.group(0), m.group(1)) + '</div>', h)
    h = re.sub(r'(<a class="card" href="[^"]*" style="flex-direction:row[^"]*"><b>|<div class="card" style="flex-direction:row[^"]*"><b>)(.*?)</b>', lambda m: f'{m.group(1)}{ic(ICMAP[html.unescape(m.group(2))], "ic sm")}{m.group(2)}</b>' if html.unescape(m.group(2)) in ICMAP else m.group(0), h)
    h = re.sub(r'<a href="([^"]*)">([^<]*)<small>', lambda m: f'<a href="{m.group(1)}">{ic(ICMAP[html.unescape(m.group(2))], "ic sm")}<span>{m.group(2)}<small>' if html.unescape(m.group(2)) in ICMAP else m.group(0), h)
    h = h.replace('</small></a>', '</small></span></a>') if 'class="ic sm"' in h else h
    h = re.sub(r'<b>Уже в ціні</b>', f'<b>{ic("check", "ic sm")}Уже в ціні</b>', h)
    return h

PAGES = {}
def page(fname, title, desc, body, crumb=None, ld=None, cur=None):
    graph = [ORG]
    if crumb:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": t, "item": SITE + '/' + (h or fname)} for i, (t, h) in enumerate([('Головна', 'index.html')] + crumb)]})
    graph += ld or []
    jsonld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    search = 'ES TRANS — приватні трансфери між Україною та Молдовою з калькулятором ціни, меню маршрутів, кордонів і послуг. Темний сайт у стилі бренду з бежевими кнопками. Схожий на сайт трансферної або таксі-служби.'
    headpart = f'''<title>{E(title)}</title>
<meta name="claude:search" content="{search}">
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{SITE}/uk/{fname.replace('index.html', '')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css">
<script type="application/ld+json">{jsonld}</script>'''
    content = iconize(f'{header(cur or fname)}\n{crumbs(crumb)}\n<main id="main">\n{body}\n</main>\n{footer()}\n<script src="assets/site.js"></script>')
    if fname == 'index.html':
        doc = headpart + '\n' + content
    else:
        doc = f'<!doctype html>\n<html lang="uk">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n{headpart}\n</head>\n<body>\n{content}\n</body>\n</html>'
    PAGES[fname] = doc

def faqld(items): return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}
def service(name, minp, extra=None):
    d = {"@type": "Service", "name": name, "provider": {"@id": SITE + "/#org"}, "serviceType": "Private transfer", "areaServed": ["MD", "UA"], "offers": {"@type": "Offer", "priceCurrency": "USD", "priceSpecification": {"@type": "PriceSpecification", "minPrice": minp, "priceCurrency": "USD"}}}
    if extra: d.update(extra)
    return d


FEAT_GROUPS = [
 ('heart', 'У салоні кожного авто', ['USB-зарядка для телефонів', 'Питна вода', 'Подушки й плед, щоб відпочити', 'Дитяче крісло — на запит, безкоштовно']),
 ('hand', 'Водій поруч', ['Допоможе з валізами, коли потрібно', 'В аеропорту зустріне з табличкою з вашим ім\'ям', 'Зупиниться, коли попросите', 'Знає дорогу й кордон']),
 ('plane', 'Аеропорт і кордон', ['Стежимо за рейсом, при затримці чекаємо без доплати', 'Зустрічаємо на молдовському боці кордону', 'Ночуєте перед рейсом — з готелю в аеропорт безкоштовно']),
 ('tag', 'Чесно й приватно', ['Ціна за все авто, а не за місце', 'Підтверджена ціна не змінюється', 'Діти й тварини — без доплати', 'Лише ваша компанія в салоні']),
]
FEAT_PHOTOS = [('rug_water.jpg', 'Плед і вода в салоні'), ('sleep_pillow.jpg', 'Подушки — можна поспати'), ('girl_seat.jpg', 'Дитяче крісло на запит'), ('kids_window.jpg', 'Діти чекають на свою машину')]
def features(title='Що входить у кожну поїздку', lead='Ці речі не треба замовляти окремо чи доплачувати за них — вони є в кожному нашому авто, від Passat до S-Class.', photos=True, alt=False):
    groups = ''.join(f'<div class="fgroup">{ic(i)}<h3>{t}</h3><ul>{"".join(f"<li>{E(x)}</li>" for x in items)}</ul></div>' for i, t, items in FEAT_GROUPS)
    ph = '<div class="photos">' + ''.join(f'<figure><img src="img/{f}" alt="{E(a)}" loading="lazy"><figcaption>{E(a)}</figcaption></figure>' for f, a in FEAT_PHOTOS) + '</div>' if photos else ''
    return f'<section class="band{" alt" if alt else ""}" id="features"><div class="wrap stack" style="gap:24px"><div class="head"><div class="stack" style="gap:6px"><p class="kicker">Наш сервіс</p><h2>{title}</h2></div></div><p class="lead" style="max-width:760px">{lead}</p><div class="feat">{groups}</div>{ph}</div></section>'

kyiv = ROUTES['kyiv']['p']
PAY = 'готівка, банківський переказ або криптовалюта'

# ---------------- FAQ sets (one per page, only relevant questions) ----------------
Q = {
 'price_car': ('Ціна — за місце чи за все авто?', 'За все авто. Їдете ви самі чи вчотирьох — ціна та сама, і в салоні лише ваша компанія.'),
 'price_kyiv': ('Скільки коштує трансфер Київ — Кишинів?', f'Від ${kyiv["comfort"]} у класі Комфорт (VW Passat), від ${kyiv["business"]} у класі Бізнес (Mercedes V-Class) і від ${kyiv["premium"]} у класі Преміум (Mercedes S-Class). Це ціна за все авто. Точну суму назвемо після запиту — вона залежить від адрес.'),
 'border_which': ('Через який кордон ми поїдемо?', 'З Вінниці — через Могилів-Подільський, з Києва, Дніпра та більшості інших міст — через Паланку. Якщо на кордоні велика черга або вам зручніше інший пункт, змінимо маршрут.'),
 'foot': ('Ви заберете мене, якщо я перейду кордон пішки?', 'Так. Водій чекатиме на молдовському боці Паланки, Старокозаче або Могилева-Подільського і відвезе вас до аеропорту Кишинева чи за будь-якою адресою.'),
 'kids_pets': ('Можна з дитиною або з твариною?', 'Так, без доплати. Одне дитяче крісло даємо безкоштовно — просто скажіть про нього під час бронювання. Про тварину теж попередьте заздалегідь.'),
 'pay': ('Як оплатити поїздку?', f'Готівкою, банківським переказом або криптовалютою. З Молдови в Україну передоплата не потрібна. З України до Кишинева — передоплата 20%.'),
 'cancel': ('Що, якщо плани зміняться?', 'Скасування за 48 годин і раніше — повертаємо передоплату повністю. Пізніше — передоплата не повертається. Для довгих поїздок, наприклад до Європи, діють умови договору.'),
 'prepay_ua': ('Чи потрібна передоплата?', 'Для поїздки з України до Кишинева — так, 20%. Решту оплачуєте водію або переказом.'),
 'prepay_md': ('Чи потрібна передоплата?', 'Ні. Для поїздок з Молдови в Україну передоплата не потрібна.'),
 'md_any': ('Звідки в Молдові ви забираєте?', 'З будь-якого міста Молдови — з дому, готелю чи аеропорту Кишинева.'),
 'other_city': ('Моє місто не Київ, Дніпро чи Вінниця. Ви поїдете?', 'Так. Ми їздимо всією Україною. Напишіть маршрут — порахуємо ціну за кілька хвилин.'),
 'airport_direct': ('Можна поїхати одразу в аеропорт Кишинева?', 'Так, це один з найчастіших маршрутів. Скажіть час рейсу — порадимо, коли виїжджати, щоб мати запас на кордон.'),
 'stops': ('Чи можна зупинятися дорогою?', 'Так. Кава, туалет, аптека, перекус — зупиняємося, коли вам потрібно. Маршрут і зупинки можна погодити заздалегідь.'),
 'docs': ('Які документи потрібні на кордоні?', 'Правила перетину змінюються, тому перед поїздкою перевірте їх на сайтах Державної прикордонної служби України та Прикордонної поліції Молдови. Якщо сумніваєтеся — напишіть нам, підкажемо, що уточнити.'),
 'time': ('Скільки займає дорога?', 'Час у дорозі рахуємо за Google Maps, але найбільше залежить від черги на кордоні. Точний план із часом виїзду надішлемо після бронювання.'),
 'flight': ('Я встигну на свій рейс?', 'Ми робимо все, щоб ви встигли: стежимо за чергою, підказуємо, коли бути на кордоні, і чекаємо вас уже на молдовському боці. Але час на кордоні від нас не залежить, тому радимо закладати запас.'),
 'meet_border': ('Як я знайду водія після кордону?', 'Коли пройдете контроль, напишіть нам у месенджер. Водій надішле точку зустрічі, номер і фото авто.'),
 'queue': ('Що, якщо черга довша, ніж я думав?', 'Тримайте нас у курсі в месенджері — ми підлаштуємо час зустрічі.'),
 'hotel': ('Рейс наступного дня. Що робити?', 'Заночуйте в готелі, а вранці ми безкоштовно довеземо вас до аеропорту. Авто може бути інше, але до аеропорту ви доїдете з нами. Готель оплачуєте окремо.'),
 'from_airport_border': ('Ви возите з аеропорту до кордону?', 'Ні, такої послуги ми не надаємо. Але можемо відвезти вас з Кишинева прямо до вашого міста в Україні.'),
 'delay': ('Що, якщо рейс затримається?', 'Ми стежимо за вашим рейсом і чекаємо без доплати.'),
 'meet_airport': ('Де мене зустріне водій?', 'У залі прильоту, з табличкою з вашим ім\'ям. Водій допоможе з валізами й проведе до авто.'),
 'luggage': ('Водій допоможе з валізами?', 'Так. Водій завантажить і вивантажить багаж, коли потрібно, — і біля дому, і в аеропорту.'),
 'lounge': ('Можна замовити VIP Lounge?', 'Так, доступ до лаунжу в аеропорту можна додати за окрему плату — вартість залежить від аеропорту.'),
 'night': ('Ви працюєте вночі?', 'Так, цілодобово, без вихідних.'),
 'seat2': ('А якщо потрібно два дитячі крісла?', 'Одне крісло безкоштовне. Якщо потрібно більше — скажіть заздалегідь, і ми все підготуємо.'),
 'pet_big': ('Можна з великою собакою?', 'Напишіть породу й розмір — підберемо авто, де їй буде просторо. Найзручніше в Mercedes V-Class.'),
 'stroller': ('Влізуть візок і кілька валіз?', 'У Mercedes V-Class — так, багажу там уміщується найбільше. Напишіть, що везете, і ми порадимо клас авто.'),
 'strangers': ('З нами поїдуть інші пасажири?', 'Ні. Поїздка приватна: в авто лише ви, ваша родина й водій.'),
 'invoice': ('Чи можна оплатити переказом на рахунок компанії?', 'Так, банківський переказ доступний.'),
 'confid': ('Наскільки конфіденційна поїздка?', 'Водії не обговорюють поїздки й пасажирів. Ви можете спокійно працювати й говорити по телефону в дорозі.'),
 'multi': ('Можна кілька авто на одну подію?', 'Так. Напишіть кількість людей, дату й маршрут — підберемо комбінацію авто.'),
 'workday': ('Чи можна взяти авто з водієм на день?', 'Так. Вартість залежить від кілометражу та тривалості — напишіть план дня, і ми порахуємо.'),
 'guide': ('Це екскурсія з гідом?', 'Ні. Ми возимо, радимо як місцеві й бронюємо враження. Ви їдете своїм темпом, без групи.'),
 'where': ('Куди варто поїхати в Молдові?', 'Наші гості найчастіше обирають винні підвали Крикови й Старий Орхей. Скажіть, скільки маєте часу, і ми запропонуємо маршрут.'),
 'book_exp': ('Можете забронювати ресторан чи дегустацію?', 'Так, забронюємо столик, дегустацію чи екскурсію на ваш смак.'),
 'lang': ('Якими мовами говорять водії?', 'Англійською, румунською та українською.'),
 'wed_incl': ('Що входить у весільний пакет?', 'Авто з водієм на весь день: від дому до церкви, на фотосесію, до ресторану й увечері додому. До 8 годин.'),
 'wed_extra': ('Що, якщо свято затягнеться?', 'Кожна додаткова година понад 8 — +$60.'),
 'wed_combo': ('А якщо потрібно авто й для гостей?', 'Візьміть комбо: Mercedes S-Class для молодят і Mercedes V-Class для родини — від $600.'),
 'wed_where': ('Ви працюєте на весіллях за межами Молдови?', 'Весільні пакети — лише в Молдові.'),
 'wed_early': ('Коли бронювати?', 'Щойно знаєте дату. У сезон вільні дати швидко закінчуються.'),
 'why_from': ('Чому ціни «від»?', 'Точна сума залежить від адрес посадки й висадки. Ми називаємо її одразу після запиту — до поїздки, без сюрпризів.'),
 'fuel': ('Ціни можуть змінюватися?', 'Так, ми переглядаємо їх разом з цінами на пальне. Ціна, яку ми підтвердили вам при бронюванні, не зміниться.'),
 'which_class': ('Яке авто обрати?', 'До 3 пасажирів — Комфорт (VW Passat) або Преміум (Mercedes S-Class). 4–6 пасажирів чи багато багажу — Бізнес (Mercedes V-Class).'),
 'amenities': ('Що є в салоні?', 'У кожному авто — USB-зарядка, вода, подушки й плед. Дитяче крісло — на запит, безкоштовно. У Mercedes V-Class ще є столик.'),
 'exact_car': ('Можна обрати конкретне авто?', 'Ви обираєте клас. Конкретне авто підтвердимо під час бронювання.'),
}
def F(*keys): return [Q[k] for k in keys]

# ---------------- home ----------------
HOME_FAQ = F('price_car', 'border_which', 'foot', 'kids_pets', 'pay')
STEPS = '''<ol class="steps">
<li><b>Напишіть нам</b><span class="muted">Звідки, куди, дата й кількість пасажирів. У WhatsApp, Telegram чи телефоном.</span></li>
<li><b>Отримайте ціну</b><span class="muted">За кілька хвилин назвемо точну суму за все авто. Без прихованих доплат.</span></li>
<li><b>Підтвердіть поїздку</b><span class="muted">Надішлемо час виїзду, ім'я водія й номер авто.</span></li>
<li><b>Їдьте спокійно</b><span class="muted">Водій забере вас біля дому, допоможе з валізами й довезе до дверей. Ми на зв'язку всю дорогу.</span></li>
</ol>'''
CMP = '''<div class="scroll"><table class="cmp"><thead><tr><th></th><th>Автобус</th><th>Попутка</th><th>ES TRANS</th></tr></thead><tbody>
<tr><td>Звідки</td><td>З автовокзалу</td><td>Де домовитеся</td><td>Від вашого порогу</td></tr>
<tr><td>Коли</td><td>За розкладом</td><td>Коли зручно водію</td><td>Коли зручно вам, навіть уночі</td></tr>
<tr><td>Хто поруч</td><td>Незнайомі люди</td><td>Незнайомі люди</td><td>Лише ваша компанія</td></tr>
<tr><td>Зупинки</td><td>За графіком</td><td>Як вийде</td><td>Коли вам потрібно</td></tr>
<tr><td>Діти й тварини</td><td>Не завжди можна</td><td>Як домовитеся</td><td>Без доплати, крісло безкоштовно</td></tr>
<tr><td>Багаж</td><td>Обмежений</td><td>Як влізе</td><td>Допоможемо завантажити</td></tr>
</tbody></table></div>'''
page('index.html', 'ES TRANS — приватні трансфери Україна · Молдова',
 'Приватний трансфер від дверей до дверей: Київ, Дніпро, Вінниця та інші міста ↔ Кишинів. Забираємо з кордону, возимо в аеропорт Кишинева. Цілодобово.',
 f'''<section class="hero"><img src="img/hero_road.jpg" alt="Mercedes V-Class і S-Class ES TRANS на трасі на заході сонця" width="1920" height="1080" fetchpriority="high">
<div class="wrap"><div class="stack" style="gap:20px">
<p class="kicker">Цілодобово · від дверей до дверей</p>
<h1>Дорога між Україною та Молдовою — без пересадок і чужих людей</h1>
<p class="lead">Заберемо вас з дому в Києві, Дніпрі, Вінниці чи іншому місті й привеземо до дверей у Кишиневі або просто до аеропорту. Перейшли кордон пішки? Водій чекатиме на молдовському боці.</p>
<div class="chips"><span>Ціна за все авто, а не за місце</span><span>Діти й тварини без доплати</span><span>Відповідаємо 24/7</span></div>
</div>{calculator('kyiv', 'Скільки коштуватиме поїздка')}</div></section>

<section class="band"><div class="wrap">
<div class="head"><div class="stack" style="gap:6px"><p class="kicker">Україна ↔ Молдова</p><h2>Найпопулярніші напрямки</h2></div><a class="link" href="ukraine-moldova.html">Усі напрямки</a></div>
<div class="grid">{route_card('kyiv')}{route_card('dnipro')}{route_card('vinnytsia')}</div>
<div style="margin-top:20px">{OTHER}</div>
</div></section>

<section class="band alt"><div class="wrap split">
<div class="stack"><p class="kicker">З кордону в аеропорт</p><h2>Кордон перейшли пішки? Далі — з нами</h2><p class="lead">Найважча частина дороги позаду. Водій зустріне вас на молдовському боці й відвезе до аеропорту Кишинева, готелю чи будь-якої адреси.</p>{border_rows()}{HOTEL}</div>
<img src="img/night_24_7.jpg" alt="Mercedes S-Class ES TRANS уночі" loading="lazy" style="border-radius:var(--r);aspect-ratio:4/5;object-fit:cover;width:100%">
</div></section>

{features()}
<section class="band alt"><div class="wrap stack" style="gap:24px">
<div class="head"><div class="stack" style="gap:6px"><p class="kicker">Чому приватний трансфер</p><h2>Автобус, попутка чи своє авто з водієм</h2></div></div>
<p class="lead" style="max-width:760px">Ціна за все авто: коли їдете вдвох чи втрьох, різниця з автобусом менша, ніж здається. А різниця в дорозі — величезна.</p>
{CMP}
</div></section>

<section class="band"><div class="wrap stack" style="gap:24px">
<div class="head"><div class="stack" style="gap:6px"><p class="kicker">Як це працює</p><h2>Від повідомлення до порогу — чотири кроки</h2></div></div>
{STEPS}
</div></section>

<section class="band"><div class="wrap">
<div class="head"><div class="stack" style="gap:6px"><p class="kicker">Послуги</p><h2>Не лише трансфери</h2></div></div>
<div class="grid g4">
<a class="card" href="family.html"><img src="img/kids_window.jpg" alt="" loading="lazy"><div class="body"><h3>Сім'ям</h3><p class="muted">Безкоштовне крісло, тварини без доплати й зупинки, коли попросять діти.</p></div></a>
<a class="card" href="business.html"><img src="img/s_front.jpg" alt="" loading="lazy"><div class="body"><h3>Бізнесу</h3><p class="muted">Тиша, пунктуальність і оплата переказом. V-Class для команд, S-Class для VIP.</p></div></a>
<a class="card" href="tourists.html"><img src="img/both43.jpg" alt="" loading="lazy"><div class="body"><h3>Гостям Молдови</h3><p class="muted">Трансфер, поради як від друзів-місцевих і бронювання вражень.</p></div></a>
<a class="card" href="wedding.html"><img src="img/s_ext.jpg" alt="" loading="lazy"><div class="body"><h3>Весілля</h3><p class="muted">Авто з водієм на весь день — від $300. S-Class і V-Class разом — від $600.</p></div></a>
</div></div></section>

<section class="band alt"><div class="wrap">
<div class="head"><div class="stack" style="gap:6px"><p class="kicker">Автопарк</p><h2>Оберіть клас — решту ми підготуємо</h2></div><a class="link" href="prices.html">Автопарк і ціни</a></div>
<div class="grid">
<div class="card"><div class="ph-empty">VW Passat</div><div class="body"><h3>Комфорт · VW Passat 2022</h3><p class="muted">До 3 пасажирів. Найвигідніший спосіб доїхати приватно.</p><p class="price">Київ — Кишинів від ${kyiv["comfort"]}</p></div></div>
<div class="card"><img src="img/v_ext.jpg" alt="Mercedes V-Class ES TRANS" loading="lazy"><div class="body"><h3>Бізнес · Mercedes V-Class 2020</h3><p class="muted">До 6 пасажирів і весь ваш багаж. Найкращий вибір для родини.</p><p class="price">Київ — Кишинів від ${kyiv["business"]}</p></div></div>
<div class="card"><img src="img/s_ext.jpg" alt="Mercedes S-Class ES TRANS" loading="lazy"><div class="body"><h3>Преміум · Mercedes S-Class 2020</h3><p class="muted">До 3 пасажирів. Тиша, шкіра й простір, щоб відпочити в дорозі.</p><p class="price">Київ — Кишинів від ${kyiv["premium"]}</p></div></div>
</div>
<div class="gal" style="margin-top:20px"><img src="img/s_rear.jpg" alt="Задній ряд Mercedes S-Class" loading="lazy"><img src="img/v_lat.jpg" alt="Салон Mercedes V-Class" loading="lazy"><img src="img/s_front.jpg" alt="Екрани для пасажирів у S-Class" loading="lazy"><img src="img/v_salon.jpg" alt="Крісла-капітани V-Class" loading="lazy"></div>
</div></section>

<section class="band"><div class="wrap">
<div class="head"><div class="stack" style="gap:6px"><p class="kicker">Відгуки</p><h2>Що кажуть пасажири</h2></div><a class="link" href="about.html#reviews">Усі відгуки</a></div>
<div class="grid">
<figure class="quote"><blockquote>«Все організовано чітко та без зайвих деталей — від бронювання до прибуття. Водій ввічливий і уважний.»</blockquote><figcaption>Andrii Dovgan</figcaption></figure>
<figure class="quote"><blockquote>«Am călătorit cu copilul fără costuri suplimentare, totul fiind organizat perfect. Recomand cu încredere.»</blockquote><figcaption>Anna Rotaru</figcaption></figure>
<figure class="quote"><blockquote>«Great experience with ES Trans, I was travelling from Chisinau airport and was really surprised by the level of service.»</blockquote><figcaption>Sean Reilly</figcaption></figure>
</div></div></section>
{faq(HOME_FAQ, 'Коротко про головне')}
{cta()}''', ld=[faqld(HOME_FAQ), {"@type": "WebSite", "name": "ES TRANS", "url": SITE}])

# ---------------- hubs ----------------
def hub(fname, direction):
    ua2md = direction == 'ua-md'
    h1 = 'Трансфер з України в Молдову' if ua2md else 'Трансфер з Молдови в Україну'
    ans = (f'Приватне авто з водієм з Києва, Дніпра, Вінниці чи іншого міста України — до дверей у Кишиневі або просто до аеропорту. Без пересадок, без автовокзалів і без чужих людей у салоні. Від ${ROUTES["vinnytsia"]["p"]["comfort"]} за все авто.'
           if ua2md else f'Заберемо вас з дому, готелю чи аеропорту в будь-якому місті Молдови й довеземо до дверей у Києві, Дніпрі, Вінниці чи іншому місті України. Без передоплати. Від ${ROUTES["vinnytsia"]["p"]["comfort"]} за все авто.')
    other = '<a class="link" href="moldova-ukraine.html">Їдете навпаки? Молдова → Україна</a>' if ua2md else '<a class="link" href="ukraine-moldova.html">Їдете навпаки? Україна → Молдова</a>'
    rows = ''.join(f'<tr><td><a href="{r["file"]}">Кишинів ↔ {r["city"]}</a></td><td>{r["border"]}</td><td class="n price">${r["p"]["comfort"]}</td><td class="n price">${r["p"]["business"]}</td><td class="n price">${r["p"]["premium"]}</td></tr>' for r in ROUTES.values())
    items = F('price_kyiv', 'prepay_ua', 'other_city', 'border_which', 'airport_direct') if ua2md else F('md_any', 'prepay_md', 'other_city', 'border_which', 'stops')
    page(fname, h1 + ' — Київ, Дніпро, Вінниця | ES TRANS', ans[:155], f'''<section class="hero simple"><img src="img/{'both_front_wide.jpg' if ua2md else 'hero_road.jpg'}" alt="" width="1920" height="1080"><div class="wrap"><div class="stack" style="gap:20px"><p class="kicker">{'Україна → Молдова' if ua2md else 'Молдова → Україна'} · цілодобово</p><h1>{h1}</h1><div class="answer">{ans}</div><div class="row"><a class="btn primary" href="#calc">Порахувати ціну</a>{other}</div></div></div></section>
<section class="band"><div class="wrap"><div class="head"><h2>Куди їздять найчастіше</h2></div><div class="grid">{route_card('kyiv')}{route_card('dnipro')}{route_card('vinnytsia')}</div><div style="margin-top:20px">{OTHER}</div></div></section>
<section class="band alt"><div class="wrap stack" style="gap:24px"><h2>Як проходить поїздка</h2>{STEPS}</div></section>
<section class="band"><div class="wrap split"><div class="stack"><h2>Ціни за все авто</h2><div class="scroll"><table><thead><tr><th>Напрямок</th><th>Кордон</th><th>Комфорт</th><th>Бізнес</th><th>Преміум</th></tr></thead><tbody>{rows}</tbody></table></div><p class="muted" style="font-size:14px">Ціни «від», у доларах. Точну суму назвемо одразу після запиту — вона залежить від адрес.</p></div><div id="calc">{calculator('kyiv')}</div></div></section>
{faq(items, 'Питання перед поїздкою')}{cta()}''', crumb=[('Трансфери', 'ukraine-moldova.html'), ('Україна → Молдова' if ua2md else 'Молдова → Україна', None)], ld=[faqld(items), service(h1, ROUTES['vinnytsia']['p']['comfort'])], cur='ukraine-moldova.html')
hub('ukraine-moldova.html', 'ua-md'); hub('moldova-ukraine.html', 'md-ua')

# ---------------- routes ----------------
ROUTE_INTRO = {
 'kyiv': 'Київ — Кишинів — наш найпопулярніший маршрут. Їдемо через Паланку: так зазвичай найшвидше. Хочете одразу на рейс? Довеземо до аеропорту Кишинева.',
 'dnipro': 'Дорога з Дніпра довга, тому важливо їхати в комфорті: з зупинками, коли потрібно, і з можливістю поспати. Їдемо через Паланку.',
 'vinnytsia': 'З Вінниці їдемо через Могилів-Подільський — це найкоротший шлях до Молдови. Зручно для тих, хто цінує час.',
}
for k, r in ROUTES.items():
    ans = f'Приватний трансфер з {r["gen"]} до Кишинева і назад: від вашої адреси до дверей, зазвичай через кордон {r["border"]}. Від ${r["p"]["comfort"]} за все авто. Цілодобово, діти й тварини без доплати.'
    items = [(f'Звідки в {r["loc"]} ви забираєте?', f'З будь-якої адреси в {r["loc"]} та області — з дому, готелю, вокзалу.'), Q['border_which'], Q['time'], Q['airport_direct'], Q['stops']]
    page(r['file'], f'Трансфер {r["city"]} — Кишинів від ${r["p"]["comfort"]} | ES TRANS', ans[:155], f'''<section class="hero simple"><img src="img/{r['img']}" alt="" width="1920" height="1080"><div class="wrap"><div class="stack" style="gap:20px"><p class="kicker">{r['city']} ↔ Кишинів · через {r['border']}</p><h1>Трансфер {r['city']} — Кишинів</h1><div class="answer">{ans}</div><p class="muted" style="font-size:14px">Оновлено: 14.12.2026</p></div></div></section>
<section class="band"><div class="wrap stack" style="gap:24px">
<p class="lead" style="max-width:760px">{ROUTE_INTRO[k]}</p>
<div class="facts"><div><span>Відстань</span><b>≈{r['km']} км</b></div><div><span>Кордон</span><b>{r['border']}</b></div><div><span>Комфорт · Бізнес · Преміум</span><b>${r['p']['comfort']} · ${r['p']['business']} · ${r['p']['premium']}</b></div><div><span>Оплата</span><b>готівка · переказ · крипто</b></div></div>
<div class="line" aria-label="Маршрут"><div><b>{r['city']}</b><span>Водій біля вашого під'їзду</span></div><div><b>У дорозі</b><span>Зупинки, коли вам потрібно</span></div><div class="hl"><b>{r['border']}</b><span>Кордон Україна — Молдова</span></div><div><b>Кишинів</b><span>Адреса, готель або аеропорт</span></div></div>
{OTHER}
</div></section>
<section class="band alt"><div class="wrap split"><div class="stack"><h2>Що входить у ціну</h2><ul class="prose" style="font-size:16px"><li>Авто лише для вас — без попутників</li><li>USB-зарядка, вода, подушки й плед у салоні</li><li>Дитяче крісло — на запит, безкоштовно; тварини без доплати</li><li>Водій допоможе з валізами й зупиниться, коли попросите</li><li>Зв'язок з нами всю дорогу, вдень і вночі</li></ul><h2 style="margin-top:12px">Перед виїздом</h2><p class="muted">Правила перетину кордону змінюються. Перевірте актуальні вимоги: <a href="https://dpsu.gov.ua/">Державна прикордонна служба України</a> · <a href="https://www.border.gov.md/">Poliția de Frontieră a Republicii Moldova</a>.</p></div>{calculator(k, f'{r["city"]} — Кишинів: ціна')}</div></section>
{faq(items, f'Про поїздку {r["city"]} — Кишинів')}{cta(f'{r["city"]} — Кишинів: оберіть дату, ми підготуємо решту')}''', crumb=[('Трансфери', 'ukraine-moldova.html'), ('Україна ↔ Молдова', 'ukraine-moldova.html'), (f'{r["city"]} — Кишинів', None)], ld=[faqld(items), service(f'Private transfer Chișinău — {r["en"]}', r['p']['comfort'])], cur='ukraine-moldova.html')

# ---------------- borders ----------------
bitems = F('foot', 'border_which', 'meet_border', 'flight', 'hotel', 'from_airport_border')
cards = ''.join(f'<a class="card" href="{b["file"]}"><img src="img/{b["img"]}" alt="" loading="lazy"><div class="body"><h3>{b["name"]} → аеропорт</h3><p class="muted">{b["note"]}</p><p><span class="price">від ${b["p"]["comfort"]}</span></p></div></a>' for b in BORDERS.values())
page('borders.html', 'Трансфер з кордону до аеропорту Кишинева від $100 | ES TRANS', 'Перейшли кордон пішки? Зустрінемо на молдовському боці Паланки, Старокозаче чи Могилева-Подільського й довеземо до аеропорту Кишинева. Від $100.',
 f'''<section class="hero simple"><img src="img/night_24_7.jpg" alt="" width="1920" height="1080"><div class="wrap"><div class="stack" style="gap:20px"><p class="kicker">З кордону в аеропорт · цілодобово</p><h1>Перейшли кордон — водій уже чекає</h1><div class="answer">Ви перетинаєте кордон пішки чи автобусом, а на молдовському боці Паланки, Старокозаче або Могилева-Подільського вас зустрічає водій ES TRANS. Далі — аеропорт Кишинева, готель чи будь-яка адреса. Від $100 за все авто.</div></div></div></section>
<section class="band"><div class="wrap stack" style="gap:24px"><div class="line"><div><b>Україна</b><span>Ви проходите контроль</span></div><div class="hl"><b>Молдовський бік</b><span>Водій чекає вас біля виходу</span></div><div><b>Аеропорт Кишинева</b><span>Або готель, або ваша адреса</span></div></div><div class="grid">{cards}</div>{HOTEL}</div></section>
<section class="band alt"><div class="wrap split"><div class="stack"><h2>Ціни за все авто</h2><div class="scroll"><table><thead><tr><th>Кордон</th><th>Комфорт</th><th>Бізнес</th><th>Преміум</th></tr></thead><tbody>{''.join(f'<tr><td><a href="{b["file"]}">{b["name"]}</a></td><td class="n price">${b["p"]["comfort"]}</td><td class="n price">${b["p"]["business"]}</td><td class="n price">${b["p"]["premium"]}</td></tr>' for b in BORDERS.values())}</tbody></table></div><p class="muted" style="font-size:14px">Скажіть час рейсу — підкажемо, коли бути на кордоні, щоб мати запас.</p></div>{calculator('b-palanca')}</div></section>
{faq(bitems, 'Як працює зустріч на кордоні')}{cta('Замовте зустріч на кордоні заздалегідь')}''', crumb=[('Трансфери', 'ukraine-moldova.html'), ('З кордону в аеропорт', None)], ld=[faqld(bitems)] + [service(f'Border {b["en"]} — Chișinău airport transfer', b['p']['comfort']) for b in BORDERS.values()], cur='borders.html')
for k, b in BORDERS.items():
    pr = f'Комфорт від ${b["p"]["comfort"]}, Бізнес від ${b["p"]["business"]}' if b['p']['comfort'] != b['p']['business'] else f'Від ${b["p"]["comfort"]}'
    ans = f'Перейшли кордон {b["name"]} пішки чи автобусом? Водій ES TRANS зустріне вас на молдовському боці ({b["md"]}) і відвезе до аеропорту Кишинева або за будь-якою адресою в Молдові. {pr} за все авто, цілодобово.'
    items = F('meet_border', 'queue', 'flight', 'hotel')
    page(b['file'], f'{b["name"]} → аеропорт Кишинева від ${b["p"]["comfort"]} | ES TRANS', ans[:155], f'''<section class="hero simple"><img src="img/{b['img']}" alt="" width="1920" height="1080"><div class="wrap"><div class="stack" style="gap:20px"><p class="kicker">Кордон {b['name']} · цілодобово</p><h1>З кордону {b['name']} до аеропорту Кишинева</h1><div class="answer">{ans}</div></div></div></section>
<section class="band"><div class="wrap split"><div class="stack"><div class="facts"><div><span>Де зустрічаємо</span><b>Молдовський бік — {b['md']}</b></div><div><span>Комфорт · Бізнес · Преміум</span><b>${b['p']['comfort']} · ${b['p']['business']} · ${b['p']['premium']}</b></div><div><span>Коли</span><b>Цілодобово, під ваш рейс</b></div></div><h2 style="margin-top:12px">Як це працює</h2><ol class="prose" style="font-size:16px;padding-left:20px;margin:0"><li>Напишіть дату, орієнтовний час і номер рейсу.</li><li>Ми підтвердимо ціну й водія.</li><li>Коли пройдете контроль, напишіть нам.</li><li>Водій зустріне вас і відвезе до аеропорту.</li></ol>{HOTEL}</div>{calculator('b-' + k)}</div></section>
<section class="band alt"><div class="wrap"><div class="head"><h2>Інші кордони</h2></div><div class="grid">{''.join(f'<a class="card" href="{o["file"]}" style="padding:22px"><b style="font-size:18px">{o["name"]} → аеропорт</b><span class="price">від ${o["p"]["comfort"]}</span></a>' for kk, o in BORDERS.items() if kk != k)}</div></div></section>
{faq(items, f'Зустріч на кордоні {b["name"]}')}''', crumb=[('Трансфери', 'ukraine-moldova.html'), ('З кордону в аеропорт', 'borders.html'), (b['name'], None)], ld=[faqld(items), service(f'Border {b["en"]} — Chișinău airport transfer', b['p']['comfort'])], cur='borders.html')

# ---------------- airport ----------------
aitems = F('meet_airport', 'delay', 'luggage', 'kids_pets', 'lounge')
page('airport.html', 'Трансфер аеропорт Кишинева від $45, цілодобово | ES TRANS', 'Зустрінемо в аеропорту Кишинева, стежимо за рейсом і чекаємо без доплати. Трансфер за будь-якою адресою від $45 за все авто.',
 f'''<section class="hero simple"><img src="img/vclass_gate_wide.jpg" alt="" width="1920" height="1080"><div class="wrap"><div class="stack" style="gap:20px"><p class="kicker">Аеропорт Кишинева · цілодобово</p><h1>Трансфер з аеропорту Кишинева і до нього</h1><div class="answer">Приземлились — а водій уже чекає в залі прильоту з табличкою з вашим ім'ям. Ми стежимо за рейсом, чекаємо без доплати, якщо він затримався, і веземо за будь-якою адресою. Від $45 за все авто.</div><div class="row"><a class="btn primary" href="{WA}?text={E('Вітаю! Потрібен трансфер з аеропорту Кишинева.')}">Замовити трансфер</a></div></div></div></section>
<section class="band"><div class="wrap grid g4">
<div class="card"><div class="body"><h3>Стежимо за рейсом</h3><p class="muted">Затримка? Водій дочекається без доплати.</p></div></div>
<div class="card"><div class="body"><h3>Зустріч з табличкою</h3><p class="muted">Водій чекає з вашим ім'ям, допоможе з валізами й проведе до авто.</p></div></div>
<div class="card"><div class="body"><h3>Ціна відома наперед</h3><p class="muted">Від $45 до $100 — залежно від класу авто.</p></div></div>
<div class="card"><div class="body"><h3>VIP Lounge</h3><p class="muted">За бажанням додамо доступ до лаунжу в аеропорту.</p></div></div>
</div></section>
<section class="band alt"><div class="wrap gal"><img src="img/v_salon.jpg" alt="Салон V-Class" loading="lazy"><img src="img/s_rear.jpg" alt="Задній ряд S-Class" loading="lazy"><img src="img/s_ext.jpg" alt="Mercedes S-Class" loading="lazy"><img src="img/v_ext.jpg" alt="Mercedes V-Class" loading="lazy"></div></section>
{faq(aitems, 'Про трансфер з аеропорту')}{cta('Надішліть номер рейсу — решту зробимо ми')}''', crumb=[('Трансфери', 'ukraine-moldova.html'), ('Аеропорт Кишинева', None)], ld=[faqld(aitems), service('Chișinău airport transfer', 45)], cur='airport.html')

# ---------------- services ----------------
def svc(fname, title, h1, kicker, ans, img, cards, gal, items, crumbname, ftitle, ctatext):
    cc = ''.join(f'<div class="card"><div class="body"><h3>{E(t)}</h3><p class="muted">{E(d)}</p></div></div>' for t, d in cards)
    gg = ''.join(f'<img src="img/{g}" alt="{E(a)}" loading="lazy">' for g, a in gal)
    page(fname, title, ans[:155], f'''<section class="hero simple"><img src="img/{img}" alt="" width="1920" height="1080"><div class="wrap"><div class="stack" style="gap:20px"><p class="kicker">{kicker}</p><h1>{h1}</h1><div class="answer">{ans}</div><div class="row"><a class="btn primary" href="{WA}">Написати в WhatsApp</a><a class="btn ghost" href="prices.html">Ціни</a></div></div></div></section>
<section class="band"><div class="wrap grid g4">{cc}</div></section>
<section class="band alt"><div class="wrap gal">{gg}</div></section>
{faq(items, ftitle)}{cta(ctatext)}''', crumb=[('Послуги', None), (crumbname, None)], ld=[faqld(items)], cur=fname)
svc('family.html', 'Трансфер для сім\'ї: діти й тварини без доплати | ES TRANS', 'Дорога з дітьми — без нервів', 'Послуги · для сімей',
    'Ми знаємо, як це: діти, валізи, кіт у переносці й кордон попереду. Тому дитяче крісло — безкоштовно, тварини — без доплати, а зупинок буде стільки, скільки потрібно. У Mercedes V-Class — до 6 пасажирів і місце для всього багажу.', 'vclass_gate_wide.jpg',
    [('Дитяче крісло', 'На запит і безкоштовно. Просто скажіть про нього при бронюванні.'), ('Тварини', 'Без доплати. Попередьте, хто їде, — підготуємо салон.'), ('Затишно в дорозі', 'USB-зарядка, вода, подушки й плед — у кожному авто.'), ('Тільки ваша родина', 'Ніяких попутників — можна спати, гратися й говорити.')],
    [('girl_seat.jpg', 'Дитяче крісло в салоні'), ('kids_window.jpg', 'Діти чекають на свою машину'), ('boy_car.jpg', 'Машина вже біля дому')],
    F('seat2', 'pet_big', 'stroller', 'stops', 'strangers'), 'Сім\'ям', 'Питання від батьків', 'Розкажіть, хто їде, — підготуємо авто під вашу родину')
svc('business.html', 'Бізнес-трансфер Україна — Молдова: V-Class, S-Class | ES TRANS', 'Бізнес-трансфер, на який можна покластися', 'Послуги · для бізнесу',
    f'Водій приїжджає вчасно, у салоні тихо, а розмови лишаються в авто. Mercedes S-Class для керівників і гостей, Mercedes V-Class для команд до 6 людей. Київ — Кишинів: Бізнес від ${kyiv["business"]}, Преміум від ${kyiv["premium"]}.', 'sclass_wide.jpg',
    [('Конфіденційність', 'Водії не обговорюють поїздки й пасажирів.'), ('Оплата переказом', 'Банківський переказ, готівка або криптовалюта.'), ('Делегації', 'Кілька авто на одну подію чи зустріч.'), ('Цілодобово', 'Ранні рейси, нічні виїзди, вихідні.')],
    [('s_front.jpg', 'Салон S-Class'), ('s_rear.jpg', 'Задній ряд S-Class'), ('v_salon.jpg', 'Салон V-Class')],
    F('invoice', 'confid', 'multi', 'workday', 'night'), 'Бізнесу', 'Для бізнес-клієнтів', 'Плануєте зустріч чи делегацію? Напишіть — підберемо авто')
svc('tourists.html', 'Вперше в Молдові: трансфер і поради від місцевих | ES TRANS', 'Молдова очима місцевих', 'Послуги · гостям Молдови · EN · RO · UK',
    'Зустрінемо в аеропорту, відвеземо в готель, а потім покажемо Молдову, яку знаємо самі: винні підвали Крикови, Старий Орхей, ресторани, куди ходять місцеві. Забронюємо дегустацію чи столик. Без гіда й групи — у вашому темпі.', 'both_front_wide.jpg',
    [('Трансфер', 'Аеропорт, готель, винарні, пам\'ятки — і назад.'), ('Поради як від друзів', 'Що подивитися й де повечеряти, без туристичних пасток.'), ('Бронювання', 'Дегустації, екскурсії, столики в ресторанах.'), ('Мови', 'Англійська, румунська, українська.')],
    [('both43.jpg', 'S-Class і V-Class ES TRANS'), ('v_salon.jpg', 'Салон V-Class'), ('s_rear.jpg', 'Задній ряд S-Class')],
    F('guide', 'where', 'book_exp', 'lang', 'delay'), 'Туристам у Молдові', 'Для гостей Молдови', 'Скільки днів у Молдові? Складемо маршрут разом')
svc('wedding.html', 'Авто з водієм на весілля в Молдові від $300 | ES TRANS', 'Весілля без поспіху: авто з водієм на весь день', 'Послуги · весілля · Молдова',
    'Дім молодят, церква, фотосесія, ресторан і дорога додому ввечері — авто з водієм поруч цілий день, до 8 годин. Пакет «Весілля» — від $300. Комбо Mercedes S-Class для молодят і Mercedes V-Class для родини — від $600.', 'both_front_wide.jpg',
    [('Пакет «Весілля»', 'Від $300: увесь день, до 8 годин.'), ('Комбо S-Class + V-Class', 'Від $600: молодята й родина разом.'), ('Додаткова година', '+$60 за кожну годину понад 8.'), ('Лише Молдова', 'Весільні пакети діють у Молдові.')],
    [('s_rear.jpg', 'Задній ряд S-Class'), ('both43.jpg', 'S-Class і V-Class'), ('s_front.jpg', 'Салон S-Class')],
    F('wed_incl', 'wed_extra', 'wed_combo', 'wed_where', 'wed_early'), 'Весілля', 'Питання молодят', 'Назвіть дату — перевіримо, чи вільні авто')

# ---------------- prices + fleet ----------------
pitems = F('price_car', 'why_from', 'fuel', 'pay', 'cancel')
rows = ''.join(f'<tr><td><a href="{r["file"]}">Кишинів ↔ {r["city"]}</a></td><td class="n price">${r["p"]["comfort"]}</td><td class="n price">${r["p"]["business"]}</td><td class="n price">${r["p"]["premium"]}</td></tr>' for r in ROUTES.values())
brow = ''.join(f'<tr><td><a href="{b["file"]}">{b["name"]} → аеропорт</a></td><td class="n price">${b["p"]["comfort"]}</td><td class="n price">${b["p"]["business"]}</td><td class="n price">${b["p"]["premium"]}</td></tr>' for b in BORDERS.values())
page('prices.html', 'Ціни на трансфери Україна — Молдова | ES TRANS', 'Калькулятор і ціни «від» за все авто: Комфорт (VW Passat), Бізнес (Mercedes V-Class), Преміум (Mercedes S-Class). У доларах.',
 f'''<section class="band"><div class="wrap split">
<div class="stack"><p class="kicker">Автопарк і ціни</p><h1>Ціни без сюрпризів</h1><p class="lead">Ви платите за все авто, а не за місце. Тут — ціни «від»; точну суму ми назвемо одразу після запиту, і вона не зміниться після бронювання.</p>
{OTHER}
<div class="scroll"><table><thead><tr><th>Напрямок</th><th>Комфорт</th><th>Бізнес</th><th>Преміум</th></tr></thead><tbody>{rows}{brow}<tr><td><a href="airport.html">Аеропорт ↔ Кишинів</a></td><td class="n price" colspan="3">від $45</td></tr><tr><td><a href="wedding.html">Весілля (Молдова)</a></td><td class="n price" colspan="3">від $300 · комбо від $600</td></tr></tbody></table></div>
</div>
<div id="km">{calculator('kyiv')}</div></div></section>
<section class="band alt"><div class="wrap"><div class="head"><h2>Три класи авто</h2><a class="link" href="fleet.html">Детально про автопарк</a></div><div class="grid">
<div class="card"><div class="ph-empty">VW Passat</div><div class="body"><h3>Комфорт · VW Passat 2022</h3><p class="muted">До 3 пасажирів. Найвигідніший приватний трансфер.</p></div></div>
<div class="card"><img src="img/v_ext.jpg" alt="Mercedes V-Class" loading="lazy"><div class="body"><h3>Бізнес · Mercedes V-Class 2020</h3><p class="muted">До 6 пасажирів, великий багаж, крісла-капітани, столик.</p></div></div>
<div class="card"><img src="img/s_ext.jpg" alt="Mercedes S-Class" loading="lazy"><div class="body"><h3>Преміум · Mercedes S-Class 2020</h3><p class="muted">До 3 пасажирів. Шкіряний салон, екрани для пасажирів, тиша.</p></div></div>
</div></div></section>
<section class="band"><div class="wrap grid"><div class="note"><b>Уже в ціні</b><p class="muted" style="margin-top:6px">USB-зарядка, вода, подушки й плед у салоні. Дитяче крісло на запит, тварини без доплати. Допомога з валізами. Безкоштовний трансфер з готелю в аеропорт наступного дня після поїздки з кордону.</p></div><div class="card"><div class="body"><h3>Оплата</h3><p class="muted">Готівка, банківський переказ або криптовалюта. З Молдови — без передоплати, з України — 20%.</p></div></div><div class="card"><div class="body"><h3>Скасування</h3><p class="muted">За 48 годин і раніше — повертаємо передоплату повністю. <a href="terms.html">Усі умови</a></p></div></div></div></section>
{faq(pitems, 'Про ціни й оплату')}{cta('Дізнайтеся точну ціну своєї поїздки')}''', crumb=[('Автопарк і ціни', None)], ld=[faqld(pitems), {"@type": "OfferCatalog", "name": "ES TRANS prices", "itemListElement": [service(f'Chișinău — {r["en"]}', r['p']['comfort']) for r in ROUTES.values()]}], cur='prices.html')

fitems = F('which_class', 'amenities', 'exact_car', 'kids_pets')
page('fleet.html', 'Автопарк ES TRANS: VW Passat, Mercedes V-Class, S-Class', 'Три класи авто: Комфорт (VW Passat 2022), Бізнес (Mercedes V-Class 2020), Преміум (Mercedes S-Class 2020).',
 f'''<section class="band"><div class="wrap stack"><p class="kicker">Автопарк і ціни</p><h1>Автопарк ES TRANS</h1><p class="lead">Три класи для різних поїздок. Кожне авто — з водієм, лише для вас, від дверей до дверей.</p></div></section>
<section class="band" style="padding-top:0"><div class="wrap stack" style="gap:28px">
<div class="card split" style="gap:0"><img src="img/v_ext.jpg" alt="Mercedes V-Class 2020 ES TRANS" style="aspect-ratio:4/3;height:100%"><div class="body" style="padding:36px"><p class="kicker">Бізнес</p><h2>Mercedes V-Class 2020</h2><p class="muted">Для родин, компаній і тих, хто везе багато речей. Крісла-капітани одне навпроти одного, столик, USB, пледи й подушки.</p><div class="facts"><div><span>Пасажири</span><b>до 6</b></div><div><span>Багаж</span><b>великий</b></div><div><span>Київ — Кишинів</span><b class="price">від ${kyiv['business']}</b></div></div></div></div>
<div class="card split" style="gap:0"><div class="body" style="padding:36px"><p class="kicker">Преміум</p><h2>Mercedes S-Class 2020</h2><p class="muted">Для ділових поїздок, весіль і тих, хто хоче відпочити в дорозі. Шкіряний салон, екрани для пасажирів, тиша.</p><div class="facts"><div><span>Пасажири</span><b>до 3</b></div><div><span>Багаж</span><b>середній</b></div><div><span>Київ — Кишинів</span><b class="price">від ${kyiv['premium']}</b></div></div></div><img src="img/s_ext.jpg" alt="Mercedes S-Class 2020 ES TRANS" style="aspect-ratio:4/3;height:100%"></div>
<div class="card split" style="gap:0"><div class="ph-empty" style="aspect-ratio:4/3">VW Passat</div><div class="body" style="padding:36px"><p class="kicker">Комфорт</p><h2>VW Passat 2022</h2><p class="muted">Найвигідніший спосіб поїхати приватно: власне авто з водієм за ціною, ближчою до звичайного трансферу.</p><div class="facts"><div><span>Пасажири</span><b>до 3</b></div><div><span>Київ — Кишинів</span><b class="price">від ${kyiv['comfort']}</b></div></div></div></div>
<div class="gal"><img src="img/s_rear.jpg" alt="S-Class, задній ряд" loading="lazy"><img src="img/s_front.jpg" alt="S-Class, екрани" loading="lazy"><img src="img/v_salon.jpg" alt="V-Class, крісла" loading="lazy"><img src="img/v_lat.jpg" alt="V-Class, розсувні двері" loading="lazy"></div>
</div></section>{features('Однаковий сервіс у кожному класі', alt=True)}{faq(fitems, 'Як обрати авто')}{cta('Не знаєте, яке авто обрати? Підкажемо')}''', crumb=[('Автопарк і ціни', 'prices.html'), ('Автопарк', None)], ld=[faqld(fitems)], cur='prices.html')

# ---------------- about ----------------
page('about.html', 'Про ES TRANS — сімейна компанія трансферів Україна · Молдова', 'ES TRANS — сімейна компанія з Кишинева. Возимо між Україною, Молдовою та Європою цілодобово. Наша історія, принципи, команда й відгуки.',
 f'''<section class="band"><div class="wrap split"><div class="stack"><p class="kicker">Про нас</p><h1>Ми самі живемо між Україною та Молдовою</h1><p class="lead">ES TRANS заснувала родина, чиє життя завжди поєднувало Україну, Молдову та Європу. Ми знаємо, що означає відстань — не лише в кілометрах, а й у часі, хвилюванні та відповідальності за близьких. Тому створили сервіс, з яким ця відстань стає коротшою.</p><div class="row"><a class="btn primary" href="{WA}">Написати нам</a><a class="link" href="#reviews">Відгуки</a></div></div><img src="img/both43.jpg" alt="Mercedes S-Class і V-Class ES TRANS" style="border-radius:var(--r);aspect-ratio:4/3;object-fit:cover;width:100%"></div></section>

<section class="band alt"><div class="wrap stack" style="gap:24px"><div class="head"><h2>ES TRANS у фактах</h2></div>
<div class="facts"><div><span>Працюємо</span><b>24/7, без вихідних</b></div><div><span>Країни</span><b>Україна · Молдова · Європа</b></div><div><span>Кордони</span><b>Паланка · Старокозаче · Могилів-Подільський</b></div><div><span>Мови</span><b>English · Română · Українська</b></div></div></div></section>

<section class="band"><div class="wrap split"><div class="stack"><p class="kicker">Що ми робимо</p><h2>Робимо дорогу простою</h2><p class="muted">Ми возимо людей між Україною та Молдовою від дверей до дверей, зустрічаємо тих, хто перейшов кордон пішки, і довозимо до аеропорту Кишинева. Возимо гостей Молдови, бізнес-клієнтів, родини з дітьми й тваринами, працюємо на весіллях. За запитом — поїздки до Європи.</p><p class="muted">Ми не продаємо місця в мікроавтобусі. Кожна поїздка — це окреме авто лише для вас і водій, який знає дорогу й кордон.</p></div>
<div class="story"><p class="kicker">Історія, яку ми любимо розповідати</p><h3 style="font-size:22px;margin:10px 0">Валіза, що пролетіла пів Європи</h3><p class="muted">Валіза нашої пасажирки загубилася в Лондоні й опинилася в Кишиневі. Ми її знайшли й привезли власниці до Києва за три дні. Це не входило в жоден тариф — просто так ми розуміємо турботу.</p></div></div></section>

<section class="band alt"><div class="wrap stack" style="gap:24px"><div class="head"><h2>Наші принципи</h2></div><div class="grid g4">
<div class="card"><div class="body"><h3>Приватність</h3><p class="muted">Лише ваша компанія в салоні. Водії не обговорюють поїздки й пасажирів.</p></div></div>
<div class="card"><div class="body"><h3>Чесна ціна</h3><p class="muted">Ціна за все авто, названа до поїздки. Підтвердили — не змінюємо.</p></div></div>
<div class="card"><div class="body"><h3>Турбота</h3><p class="muted">Дитяче крісло безкоштовно, тварини без доплати, зупинки на прохання.</p></div></div>
<div class="card"><div class="body"><h3>На зв'язку</h3><p class="muted">Відповідаємо вдень і вночі. Стежимо за рейсом і чергою на кордоні.</p></div></div>
</div></div></section>

<section class="band"><div class="wrap stack" style="gap:24px"><div class="head"><h2>Як ми працюємо</h2></div>{STEPS}</div></section>

<section class="band alt"><div class="wrap split"><div class="stack"><p class="kicker">Команда</p><h2>Люди за кермом і на зв'язку</h2><p class="muted">Наші водії знають дороги України й Молдови та кордони між ними, говорять англійською, румунською й українською. А ми на зв'язку цілодобово — від першого повідомлення до моменту, коли ви вийдете з авто.</p></div>
<div class="stack"><p class="kicker">Партнерам</p><h2>Готелям і турагенціям</h2><p class="muted">Організовуємо трансфери для гостей готелів і клієнтів турагенцій: аеропорт, кордон, поїздки Молдовою. Напишіть нам — обговоримо умови співпраці.</p><a class="link" href="contacts.html">Зв'язатися</a></div></div></section>

<section class="band" id="reviews"><div class="wrap"><div class="head"><h2>Відгуки пасажирів</h2></div><div class="grid">
<figure class="quote"><blockquote>«Все організовано чітко та без зайвих деталей — від бронювання до прибуття. Водій ввічливий і уважний, поїздка пройшла спокійно та комфортно.»</blockquote><figcaption>Andrii Dovgan</figcaption></figure>
<figure class="quote"><blockquote>«Am avut o experiență excelentă cu ES TRANS. Șofer profesionist, discret și foarte atent la detalii. Am călătorit cu copilul fără costuri suplimentare.»</blockquote><figcaption>Anna Rotaru</figcaption></figure>
<figure class="quote"><blockquote>«Great experience with ES Trans, I was travelling from Chisinau airport and was really surprised by the level of service.»</blockquote><figcaption>Sean Reilly</figcaption></figure></div>
<div class="note row" style="margin-top:20px;justify-content:space-between"><span><b>Відгуки в Google</b><br><span class="muted">Ми лише почали збирати відгуки в Google. Їхали з нами? Будемо вдячні за кілька слів.</span></span><a class="btn primary" href="#">Залишити відгук у Google</a></div>
</div></section>{cta('Станьте нашим наступним пасажиром')}''', crumb=[('Про нас', None)], ld=[{"@type": "AboutPage", "name": "Про ES TRANS", "about": {"@id": SITE + "/#org"}}], cur='about.html')

# ---------------- faq page ----------------
ALLFAQ = [('Маршрути й кордони', F('other_city', 'md_any', 'border_which', 'foot', 'time', 'docs', 'from_airport_border')),
          ('Ціни й оплата', F('price_car', 'price_kyiv', 'why_from', 'pay', 'cancel')),
          ('Аеропорт', F('delay', 'meet_airport', 'hotel', 'lounge')),
          ('У дорозі', F('kids_pets', 'stops', 'strangers', 'amenities', 'lang', 'night'))]
flat = [x for g in ALLFAQ for x in g[1]]
page('faq.html', 'Питання й відповіді — ES TRANS', 'Кордони, ціни, оплата, аеропорт, діти й тварини: відповіді на часті питання про трансфери між Україною та Молдовою.',
 '<section class="band"><div class="wrap stack"><p class="kicker">Про нас</p><h1>Питання й відповіді</h1><p class="lead">Зібрали те, що нас питають найчастіше. Не знайшли свого питання — напишіть у WhatsApp, відповімо цілодобово.</p></div></section>' + ''.join(f'<section class="band" style="padding-top:0"><div class="wrap split"><h2>{g}</h2><div>{"".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in its)}</div></div></section>' for g, its in ALLFAQ) + cta('Залишилися питання? Напишіть нам'),
 crumb=[('Про нас', 'about.html'), ('Питання й відповіді', None)], ld=[faqld(flat)], cur='faq.html')

# ---------------- guides ----------------
GUIDES = [('guide-kyiv-chisinau.html', 'Маршрут', 'Як доїхати з Києва до Кишинева', 'vclass_road.jpg'), ('route-chisinau-vinnytsia.html', 'Маршрут', 'Вінниця — Кишинів через Могилів-Подільський', 'sclass_wide.jpg'), ('borders.html', 'Кордон', 'Паланка, Старокозаче чи Могилів: який кордон обрати', 'night_24_7.jpg'), ('border-palanca.html', 'Аеропорт', 'Перейшли кордон пішки: як дістатися до аеропорту Кишинева', 'hero_road.jpg'), ('family.html', 'Родина', 'З дитиною або твариною через кордон', 'v_salon.jpg'), ('tourists.html', 'Молдова', 'Вперше в Молдові: що подивитися', 'both43.jpg')]
page('guides.html', 'Гіди для мандрівників Україна — Молдова | ES TRANS', 'Практичні поради про дорогу між Україною та Молдовою: кордони, документи, аеропорт, що подивитися.',
 '<section class="band"><div class="wrap stack"><p class="kicker">Про нас</p><h1>Гіди для мандрівників</h1><p class="lead">Те, що ми самі хотіли б знати перед першою поїздкою: кордони, документи, дорога й Молдова.</p></div></section><section class="band" style="padding-top:0"><div class="wrap grid">' + ''.join(f'<a class="card" href="{h}"><img src="img/{i}" alt="" loading="lazy"><div class="body"><p class="kicker">{k}</p><h3>{t}</h3></div></a>' for h, k, t, i in GUIDES) + '</div></section>',
 crumb=[('Про нас', 'about.html'), ('Гіди', None)], cur='guides.html')

gk = F('price_kyiv', 'docs', 'foot')
page('guide-kyiv-chisinau.html', 'Як доїхати з Києва до Кишинева — гід ES TRANS', 'Як доїхати з Києва до Кишинева: автобус, своє авто чи приватний трансфер. Кордон Паланка, документи й ціни.',
 f'''<section class="band"><div class="wrap split" style="align-items:start"><article class="prose">
<p class="kicker">Гід · маршрут</p><h1>Як доїхати з Києва до Кишинева</h1><p class="muted" style="font-size:14px">Оновлено: 14.12.2026 · ES TRANS</p>
<div class="answer">Найпростіше — приватний трансфер від дверей до дверей: близько {ROUTES['kyiv']['km']} км, зазвичай через кордон Паланка. У ES TRANS — від ${kyiv['comfort']} (Комфорт), від ${kyiv['business']} (Бізнес), від ${kyiv['premium']} (Преміум) за все авто.</div>
<img src="img/vclass_road.jpg" alt="Mercedes V-Class ES TRANS на трасі" style="border-radius:var(--r);aspect-ratio:16/9;object-fit:cover;width:100%">
<h2>Три способи доїхати</h2><ul><li><b>Автобус.</b> Дешевше, якщо їдете самі. Але це автовокзал, розклад, чужі люди поруч і обмежений багаж.</li><li><b>Приватний трансфер.</b> Від дверей до дверей, коли зручно вам. Діти й тварини без доплати. Ціна за все авто, тож для 2–3 людей різниця з автобусом менша, ніж здається.</li><li><b>Своє авто.</b> Свобода, але й {ROUTES['kyiv']['km']} км за кермом, черга на кордоні та документи на авто й страховка для Молдови.</li></ul>
<h2>Який кордон обрати</h2><p>З Києва зазвичай їдемо через Паланку. Альтернатива — Старокозаче; з Вінниці ближче Могилів-Подільський. Пункт обираємо разом з вами, дивлячись на чергу. <a href="borders.html">Більше про кордони</a>.</p>
<h2>Документи</h2><p>Правила змінюються, тож перед поїздкою перевірте вимоги на сайтах <a href="https://dpsu.gov.ua/">Державної прикордонної служби України</a> та <a href="https://www.border.gov.md/">Poliția de Frontieră a Republicii Moldova</a>.</p>
<h2>Питання</h2>{''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in gk)}
</article><aside class="stack" style="position:sticky;top:96px">{calculator('kyiv', 'Київ — Кишинів: ціна')}</aside></div></section>''',
 crumb=[('Про нас', 'about.html'), ('Гіди', 'guides.html'), ('Київ — Кишинів', None)], ld=[faqld(gk), {"@type": "Article", "headline": "Як доїхати з Києва до Кишинева", "author": {"@id": SITE + "/#org"}, "datePublished": "2026-12-14", "dateModified": "2026-12-14"}], cur='guides.html')

# ---------------- contacts ----------------
page('contacts.html', 'Контакти ES TRANS — WhatsApp, Telegram, телефон', 'WhatsApp +380 73 302 48 13, Молдова +373 68 969 977, Telegram @estransfers. Відповідаємо цілодобово.',
 f'''<section class="band"><div class="wrap split">
<div class="stack"><p class="kicker">Контакти · цілодобово</p><h1>Напишіть нам</h1><p class="lead">Найшвидше — у WhatsApp. Зазвичай відповідаємо за кілька хвилин, навіть уночі.</p>
<a class="btn primary" href="{WA}" style="justify-content:space-between;min-height:64px;font-size:18px">WhatsApp <span>+380 73 302 48 13</span></a>
<a class="card" href="https://t.me/estransfers" style="flex-direction:row;justify-content:space-between;padding:18px 20px"><b>Telegram</b><span class="muted">@estransfers</span></a>
<a class="card" href="tel:{TEL_MD}" style="flex-direction:row;justify-content:space-between;padding:18px 20px"><b>Молдова · Viber</b><span class="muted">+373 68 969 977</span></a>
<a class="card" href="tel:{TEL_UA}" style="flex-direction:row;justify-content:space-between;padding:18px 20px"><b>Україна</b><span class="muted">+380 73 302 48 13</span></a>
<div class="card" style="flex-direction:row;justify-content:space-between;padding:18px 20px"><b>Email</b><span class="muted">пошта компанії — з поточного сайту</span></div>
{socials()}</div>
<div><form class="calc" data-booking novalidate aria-labelledby="bk"><h2 id="bk" style="font-size:24px">Заявка на поїздку</h2><p class="muted" style="font-size:15px">Чотири поля — і ми повернемося з ціною.</p>
<div class="two"><label class="field">Звідки *<input name="from" autocomplete="off" placeholder="Київ, адреса"></label><label class="field">Куди *<input name="to" placeholder="Аеропорт Кишинева"></label></div>
<div class="two"><label class="field">Дата *<input name="date" type="date"></label><label class="field">Час або рейс<input name="time" placeholder="10:30 / номер рейсу"></label></div>
<div class="two"><label class="field">Пасажири<input name="pax" type="number" min="1" max="6" value="2"></label><label class="field">Клас<select name="cls"><option>Комфорт — VW Passat</option><option>Бізнес — Mercedes V-Class</option><option>Преміум — Mercedes S-Class</option></select></label></div>
<details><summary style="font-size:15px;padding:10px 30px 10px 0">Діти, тварини, багаж</summary><label class="field" style="padding-bottom:12px">Деталі<textarea name="extra" rows="3" placeholder="1 дитина 4 роки, собака середня, 3 валізи"></textarea></label></details>
<label class="field">Ваш WhatsApp або телефон *<input name="contact" type="tel" placeholder="+380…"></label>
<p class="err" hidden>Заповніть поля із зірочкою.</p>
<button class="btn primary" type="submit">Підготувати заявку</button>
<p class="muted" style="font-size:14px">Заявка не надсилається автоматично: на наступному кроці відкриється WhatsApp з готовим текстом. <a href="privacy.html">Конфіденційність</a></p>
</form>
<div class="ok booking-done" hidden tabindex="-1"><h2 style="font-size:24px">Заявка готова</h2><p class="muted" style="margin:8px 0 14px">Натисніть кнопку, щоб відкрити WhatsApp з цим текстом, і надішліть його нам. Відповімо цілодобово.</p><pre style="white-space:pre-wrap;background:#000;padding:14px;border-radius:var(--r);font:14px/1.5 Manrope,sans-serif;color:#E6E6E6"></pre><a class="btn primary" href="{WA}">Відкрити WhatsApp</a></div></div>
</div></section>''', crumb=[('Контакти', None)], cur='contacts.html')

# ---------------- legal ----------------
page('terms.html', 'Умови бронювання й скасування — ES TRANS', 'Як працюють бронювання, передоплата, оплата й скасування трансферу ES TRANS.',
 '''<section class="band"><div class="wrap prose"><p class="kicker">Документи</p><h1>Умови бронювання й скасування</h1>
<h2>Бронювання</h2><p>Ви надсилаєте маршрут, дату, кількість пасажирів і клас авто. Ми називаємо точну ціну за все авто й підтверджуємо поїздку. Ціни на сайті — «від», у доларах.</p>
<h2>Передоплата</h2><ul><li>З Молдови в Україну — без передоплати.</li><li>З України до Кишинева — передоплата 20%.</li></ul>
<h2>Скасування</h2><ul><li>За 48 годин до поїздки і раніше — передоплату повертаємо повністю.</li><li>Пізніше ніж за 48 годин — передоплата не повертається.</li><li>Довгі поїздки (наприклад, до Європи) — за умовами договору: завдаток не повертається при скасуванні пізніше ніж за 5 робочих днів.</li></ul>
<h2>Оплата</h2><p>Готівка, банківський переказ або криптовалюта.</p>
<h2>Що входить</h2><ul><li>Приватне авто з водієм, без попутників.</li><li>Одне дитяче крісло й перевезення тварин — без доплати.</li><li>Очікування при затримці рейсу — без доплати.</li><li>Якщо після трансферу з кордону ви ночуєте в готелі, наступного дня ми безкоштовно довеземо вас до аеропорту (авто може бути інше). Готель оплачується окремо.</li></ul>
<p class="muted" style="font-size:14px">Повний текст договору надаємо під час бронювання.</p></div></section>''', crumb=[('Умови бронювання', None)])

page('privacy.html', 'Конфіденційність — ES TRANS', 'Які дані ES TRANS отримує під час бронювання та як їх використовує.',
 '''<section class="band"><div class="wrap prose"><p class="kicker">Документи</p><h1>Конфіденційність</h1>
<p>Коли ви бронюєте поїздку, ви надсилаєте нам ім'я, контакт (телефон або месенджер), маршрут, дату й кількість пасажирів. Ми використовуємо ці дані лише для того, щоб організувати поїздку й зв'язатися з вами.</p>
<p>Ми не продаємо й не передаємо ваші дані третім особам, крім водія, який виконує вашу поїздку.</p>
<p>Щоб уточнити або видалити ваші дані, напишіть нам у WhatsApp або Telegram.</p>
<p class="muted" style="font-size:14px">Текст потребує перевірки юристом перед публікацією.</p></div></section>''', crumb=[('Конфіденційність', None)])

page('thank-you.html', 'Дякуємо — ES TRANS', 'Заявку отримано.', f'<section class="band"><div class="wrap ok stack" style="max-width:720px"><img src="img/symbol.png" alt="" width="56" height="51" style="width:56px"><h1 style="font-size:36px">Дякуємо!</h1><p class="lead">Ми вже рахуємо вашу поїздку й незабаром відповімо в месенджері. Якщо терміново — напишіть у WhatsApp.</p><a class="btn primary" href="{WA}" style="align-self:flex-start">WhatsApp</a></div></section>')
page('404.html', 'Сторінку не знайдено — ES TRANS', 'Сторінку не знайдено.', '<section class="band"><div class="wrap stack" style="max-width:720px"><p class="kicker">404</p><h1>Цієї сторінки немає</h1><p class="lead">Схоже, ми звернули не туди. Повернімося на маршрут.</p><div class="row"><a class="btn primary" href="./">На головну</a><a class="btn ghost" href="ukraine-moldova.html">Напрямки</a><a class="btn ghost" href="borders.html">Кордони</a></div></div></section>')


# ---------------- write ----------------
os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True); os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)
for f, doc in PAGES.items():
    open(os.path.join(OUT, f), 'w').write(doc)
shutil.copy(os.path.join(SRC, 'site.css'), os.path.join(OUT, 'assets', 'site.css'))
shutil.copy(os.path.join(SRC, 'site.js'), os.path.join(OUT, 'assets', 'site.js'))
IMAP = {'kids_window.jpg': 'kids_window.jpg', 'girl_seat.jpg': 'girl_seat.jpg', 'rug_water.jpg': 'rug_water.jpg', 'sleep_pillow.jpg': 'sleep_pillow.jpg', 'boy_car.jpg': 'boy_car.jpg', 'hero_road.jpg': 'hero_road.jpg', 'both_front_wide.jpg': 'both_front_wide.jpg', 'vclass_road.jpg': 'vclass_road.jpg', 'night_24_7.jpg': 'night_24_7.jpg', 'sclass_wide.jpg': 'sclass_wide.jpg', 'vclass_gate_wide.jpg': 'vclass_gate_wide.jpg', '02_s-class_exterior.jpg': 's_ext.jpg', '03_s-class_salon_spate.jpg': 's_rear.jpg', '04_s-class_salon_fata.jpg': 's_front.jpg', '05_v-class_exterior.jpg': 'v_ext.jpg', '06_v-class_salon.jpg': 'v_salon.jpg', '07_v-class_salon_lateral.jpg': 'v_lat.jpg', '08_s-class_si_v-class.jpg': 'both43.jpg'}
for src, dst in IMAP.items():
    im = Image.open(os.path.join(IMG_SRC, src)).convert('RGB'); im.thumbnail((1600, 1600)); im.save(os.path.join(OUT, 'img', dst), quality=78, optimize=True, progressive=True)
lg = Image.open(os.path.join(IMG_SRC, 'logo-lockup-light-nodesc.png')); lg.thumbnail((460, 460)); lg.save(os.path.join(OUT, 'img', 'logo.png'), optimize=True)
sy = Image.open(os.path.join(IMG_SRC, 'symbol-brass.png')); sy.thumbnail((112, 112)); sy.save(os.path.join(OUT, 'img', 'symbol.png'), optimize=True)
urls = ''.join(f'<url><loc>{SITE}/uk/{f.replace("index.html", "")}</loc><lastmod>2026-12-14</lastmod></url>' for f in PAGES if f not in ('thank-you.html', '404.html'))
open(os.path.join(OUT, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nDisallow: /thank-you.html\n\n' + ''.join(f'User-agent: {b}\nAllow: /\n' for b in ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'PerplexityBot', 'Google-Extended', 'Bingbot', 'Applebot-Extended']) + f'\nSitemap: {SITE}/sitemap.xml\n')
k = ROUTES['kyiv']['p']
open(os.path.join(OUT, 'llms.txt'), 'w').write(f'''# ES TRANS — private transfers Ukraine · Moldova · EU

> Family-run private transfer company in Moldova. Door-to-door transfers between Kyiv, Dnipro, Vinnytsia (and other Ukrainian cities) and Chișinău via the Palanca, Starokozache and Mohyliv-Podilskyi (Otaci) border crossings, and border-to-Chișinău-airport pick-ups, also for travellers who cross on foot. 24/7. Children and pets travel free.

## Classes and prices (per car, USD, "from"; final price depends on pick-up and drop-off addresses)
- Comfort — Volkswagen Passat 2022, 3 passengers — Chișinău ↔ Kyiv from ${k['comfort']}
- Business — Mercedes-Benz V-Class 2020, 6 passengers — Chișinău ↔ Kyiv from ${k['business']}
- Premium — Mercedes-Benz S-Class 2020, 3 passengers — Chișinău ↔ Kyiv from ${k['premium']}
- Border → Chișinău airport: Palanca / Starokozache — Comfort from $100, Business from $150; Mohyliv-Podilskyi from $300
- Chișinău airport transfers from $45; free next-day hotel → airport ride after a border transfer

## Contact
- WhatsApp: +380 73 302 48 13 · Moldova: +373 68 969 977 · Telegram: https://t.me/estransfers
- Website: {SITE}/ · Languages: English, Romanian, Ukrainian (website also in Russian)
''')
print(len(PAGES), 'pages')
