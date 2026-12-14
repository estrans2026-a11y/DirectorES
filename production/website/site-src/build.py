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
def price(km, cls):
    tot = km * 2
    if cls == 'comfort': return round(fuel(tot * 6 / 100, 45, P['bMD'], P['bUA']) + (70 if km >= 300 else 40) + 150)
    v = (fuel(tot * 9.5 / 100, 70, P['dMD'], P['dUA']) + 100) * 1.5
    return round(v * 1.1 if cls == 'premium' else v)

ROUTES = {
  'kyiv': dict(city='Київ', gen='Києва', loc='Києві', km=470, border='Паланка', bslug='palanca', img='vclass_road.jpg', file='route-chisinau-kyiv.html', en='Kyiv'),
  'dnipro': dict(city='Дніпро', gen='Дніпра', loc='Дніпрі', km=640, border='Паланка', bslug='palanca', img='both_front_wide.jpg', file='route-chisinau-dnipro.html', en='Dnipro'),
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
<div class="stack"><img src="img/logo.png" alt="ES TRANS" width="153" height="30" style="width:153px"><p class="muted" style="font-size:15px">Приватні трансфери Україна · Молдова · ЄС. Від дверей до дверей, 24/7. Діти й тварини без доплати.</p>{socials()}</div>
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
       "paymentAccepted": "Cash, Card, Bank transfer, Crypto", "sameAs": [u for n, u in SOC if n not in ('WhatsApp',)]}

def calculator(route='kyiv', title='Розрахувати вартість'):
    opts = ''.join(f'<option value="{k}" data-km="{r["km"]}">Кишинів ↔ {r["city"]} · ≈{r["km"]} км</option>' for k, r in ROUTES.items())
    opts += '<option value="odesa" data-km="180">Кишинів ↔ Одеса · ≈180 км</option><option value="kharkiv" data-km="864">Кишинів ↔ Харків · ≈864 км</option>'
    opts += ''.join(f'<option value="b-{k}" data-fixed="{k}">{b["name"]} → аеропорт Кишинева</option>' for k, b in BORDERS.items())
    opts += '<option value="custom">Інший маршрут — вказати км</option>'
    seg = ''.join(f'<label><input type="radio" name="cls" value="{v}"{" checked" if v == "comfort" else ""}><span>{t}<small>{s}</small></span></label>' for v, t, s in [('comfort', 'Комфорт', 'VW Passat · 3'), ('business', 'Бізнес', 'V-Class · 6'), ('premium', 'Преміум', 'S-Class · 3')])
    return f'''<form class="calc" data-calc data-route="{route}" aria-labelledby="calc-t">
<h2 id="calc-t" style="font-size:24px">{title}</h2>
<div class="seg" role="radiogroup" aria-label="Клас авто">{seg}</div>
<label class="field">Маршрут<select name="route">{opts}</select></label>
<label class="field kmwrap" hidden>Відстань в один бік, км<input name="km" type="number" inputmode="numeric" min="1" max="2999" placeholder="наприклад, 520"></label>
<p class="err" hidden>Вкажіть відстань від 1 до 2999 км.</p>
<div class="two"><label class="field">Дата<input name="date" type="date"></label><label class="field">Пасажири<input name="pax" type="number" min="1" max="6" value="2"></label></div>
<div class="result" aria-live="polite"><span>Орієнтовна ціна</span><b>—</b><span></span></div>
<a class="btn primary wa-send" href="{WA}">Надіслати запит у WhatsApp</a>
<p class="muted" style="font-size:14px">Ціна «від» за авто. Фінальну суму назвемо до поїздки — вона залежить від адреси й кілометражу. Діти й тварини без доплати.</p>
</form>'''

def faq(items, title='Питання й відповіді'):
    det = ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in items)
    return f'<section class="band"><div class="wrap split"><div class="stack"><h2>{title}</h2><a class="link" href="faq.html">Усі питання</a></div><div>{det}</div></div></section>'

def cta(text='Порахуємо вашу поїздку за кілька хвилин'):
    return f'<section class="band alt"><div class="wrap row" style="justify-content:space-between;gap:24px"><div class="stack" style="gap:8px"><h2>{E(text)}</h2><p class="muted">Напишіть маршрут, дату й кількість пасажирів — відповімо 24/7.</p></div><div class="row"><a class="btn primary" href="{WA}">Написати в WhatsApp</a><a class="btn ghost" href="https://t.me/estransfers">Telegram</a></div></div></section>'

def route_card(k):
    r = ROUTES[k]
    return f'<a class="card" href="{r["file"]}"><img src="img/{r["img"]}" alt="" loading="lazy" width="800" height="500"><div class="body"><h3>{r["city"]} ↔ Кишинів</h3><p class="muted">Через {r["border"]} · ≈{r["km"]} км</p><p><span class="price">від ${r["p"]["comfort"]}</span> <span class="muted">Комфорт</span> · <span class="price">від ${r["p"]["business"]}</span> <span class="muted">Бізнес</span></p></div></a>'

def border_rows():
    return ''.join(f'<a class="card" href="{b["file"]}" style="flex-direction:row;justify-content:space-between;align-items:center;padding:20px 22px;gap:12px"><span><b style="font-size:18px">{b["name"]} → аеропорт</b><br><span class="muted" style="font-size:14px">{b["note"]}</span></span><span class="price">від ${b["p"]["comfort"]}</span></a>' for b in BORDERS.values())

HOTEL = '<div class="note"><b>Ночуєте перед рейсом?</b><p class="muted" style="margin-top:6px">Якщо з кордону ви їдете в готель, а рейс наступного дня, — довеземо вас з готелю до аеропорту безкоштовно. Авто може бути інше, але до аеропорту ви доїдете.</p></div>'
OTHER = '<a class="card" href="contacts.html" style="padding:24px;flex-direction:row;flex-wrap:wrap;justify-content:space-between;gap:12px;align-items:center;border-color:var(--acc)" id="other"><span><b style="font-size:18px">Інші міста України</b><br><span class="muted">Одеса, Харків чи ваше місто — їздимо по всій Україні. Окремі сторінки маємо лише для найпопулярніших напрямків.</span></span><span class="link">Порахувати маршрут</span></a>'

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
    content = f'{header(cur or fname)}\n{crumbs(crumb)}\n<main id="main">\n{body}\n</main>\n{footer()}\n<script src="assets/site.js"></script>'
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

kyiv = ROUTES['kyiv']['p']
GEN_FAQ = [
 ('Чи заберете мене з кордону, якщо я перейшов пішки?', 'Так. Водій чекає на молдовському боці пунктів Паланка, Старокозаче або Могилів-Подільський і везе до аеропорту Кишинева чи за вашою адресою.'),
 ('Через який кордон ви їдете?', 'З Вінниці — через Могилів-Подільський, з Києва, Дніпра та інших міст — зазвичай через Паланку. Пункт можна змінити на ваше прохання або за ситуацією на кордоні.'),
 ('Скільки коштує трансфер Київ — Кишинів?', f'Від ${kyiv["comfort"]} (Комфорт, VW Passat), від ${kyiv["business"]} (Бізнес, Mercedes V-Class), від ${kyiv["premium"]} (Преміум, Mercedes S-Class) за авто. Точна ціна залежить від адреси й кілометражу.'),
 ('А якщо рейс наступного дня?', 'Заночуйте в готелі — наступного дня довеземо вас до аеропорту безкоштовно. Авто може бути інше, але до аеропорту ви доїдете.'),
 ('Чи можна з дитиною або твариною?', 'Так, без доплати. Дитяче крісло — безкоштовно на запит.'),
]

# ---------------- pages ----------------
page('index.html', 'ES TRANS — приватні трансфери Україна · Молдова',
 'Трансфери від дверей до дверей Київ, Дніпро, Вінниця ↔ Кишинів через Паланку, Старокозаче, Могилів-Подільський. З кордону в аеропорт Кишинева. 24/7.',
 f'''<section class="hero"><img src="img/hero_road.jpg" alt="Mercedes V-Class і S-Class ES TRANS на трасі на заході сонця" width="1920" height="1080" fetchpriority="high">
<div class="wrap"><div class="stack" style="gap:20px">
<p class="kicker">24/7 · від дверей до дверей</p>
<h1>Приватні трансфери Україна&nbsp;· Молдова</h1>
<p class="lead">Київ, Дніпро, Вінниця та інші міста ↔ Кишинів. Забираємо з кордону — навіть якщо ви перейшли пішки — і веземо до аеропорту Кишинева.</p>
<div class="chips"><span>Діти й тварини без доплати</span><span>Готівка · картка · крипто</span><span>EN · RO · UK</span></div>
</div>{calculator('kyiv', 'Розрахувати поїздку')}</div></section>

<section class="band"><div class="wrap">
<div class="head"><div class="stack" style="gap:6px"><p class="kicker">Трансфери</p><h2>Україна ↔ Молдова</h2></div><a class="link" href="ukraine-moldova.html">Усі напрямки</a></div>
<div class="grid">{route_card('kyiv')}{route_card('dnipro')}{route_card('vinnytsia')}</div>
<div style="margin-top:20px">{OTHER}</div>
</div></section>

<section class="band alt"><div class="wrap split">
<div class="stack"><p class="kicker">З кордону в аеропорт</p><h2>Перейшли кордон пішки? Водій уже чекає</h2><p class="lead">Зустрічаємо на молдовському боці й веземо до аеропорту Кишинева чи за будь-якою адресою.</p>{border_rows()}{HOTEL}</div>
<img src="img/night_24_7.jpg" alt="Mercedes S-Class ES TRANS уночі" loading="lazy" style="border-radius:var(--r);aspect-ratio:4/5;object-fit:cover;width:100%">
</div></section>

<section class="band"><div class="wrap">
<div class="head"><div class="stack" style="gap:6px"><p class="kicker">Послуги</p><h2>Для кого ми їздимо</h2></div></div>
<div class="grid g4">
<a class="card" href="family.html"><img src="img/v_salon.jpg" alt="" loading="lazy"><div class="body"><h3>Сім'ям</h3><p class="muted">Крісло й тварини — без доплати, V-Class до 6 пасажирів.</p></div></a>
<a class="card" href="business.html"><img src="img/s_front.jpg" alt="" loading="lazy"><div class="body"><h3>Бізнесу</h3><p class="muted">V-Class для команд, S-Class для VIP.</p></div></a>
<a class="card" href="tourists.html"><img src="img/both43.jpg" alt="" loading="lazy"><div class="body"><h3>Туристам у Молдові</h3><p class="muted">Трансфер, поради від місцевих, бронювання вражень.</p></div></a>
<a class="card" href="wedding.html"><img src="img/s_ext.jpg" alt="" loading="lazy"><div class="body"><h3>Весілля в Молдові</h3><p class="muted">Пакет від $300, S-Class + V-Class від $600.</p></div></a>
</div></div></section>

<section class="band alt"><div class="wrap">
<div class="head"><div class="stack" style="gap:6px"><p class="kicker">Автопарк</p><h2>Три класи — одна якість сервісу</h2></div><a class="link" href="prices.html">Автопарк і ціни</a></div>
<div class="grid">
<div class="card"><div class="ph-empty">VW Passat</div><div class="body"><h3>Комфорт · VW Passat 2022</h3><p class="muted">До 3 пасажирів</p><p class="price">Київ від ${kyiv["comfort"]}</p></div></div>
<div class="card"><img src="img/v_ext.jpg" alt="Mercedes V-Class ES TRANS" loading="lazy"><div class="body"><h3>Бізнес · Mercedes V-Class 2020</h3><p class="muted">До 6 пасажирів, великий багаж</p><p class="price">Київ від ${kyiv["business"]}</p></div></div>
<div class="card"><img src="img/s_ext.jpg" alt="Mercedes S-Class ES TRANS" loading="lazy"><div class="body"><h3>Преміум · Mercedes S-Class 2020</h3><p class="muted">До 3 пасажирів</p><p class="price">Київ від ${kyiv["premium"]}</p></div></div>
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
{faq(GEN_FAQ)}
{cta()}''', ld=[faqld(GEN_FAQ), {"@type": "WebSite", "name": "ES TRANS", "url": SITE}])

# hubs
def hub(fname, direction):
    ua2md = direction == 'ua-md'
    h1 = 'Трансфер з України в Молдову' if ua2md else 'Трансфер з Молдови в Україну'
    ans = ('Приватне авто з водієм з Києва, Дніпра, Вінниці чи іншого міста України до Кишинева або аеропорту Кишинева — без пересадок і чужих пасажирів.' if ua2md else 'З Кишинева до Києва, Дніпра, Вінниці чи іншого міста України приватним авто з водієм, від дверей до дверей.') + f' З Вінниці їдемо через Могилів-Подільський, з інших міст — через Паланку. Від ${ROUTES["vinnytsia"]["p"]["comfort"]} за авто, 24/7.'
    other = '<a class="link" href="moldova-ukraine.html">Їдете в інший бік? Молдова → Україна</a>' if ua2md else '<a class="link" href="ukraine-moldova.html">Їдете в інший бік? Україна → Молдова</a>'
    rows = ''.join(f'<tr><td><a href="{r["file"]}">Кишинів ↔ {r["city"]}</a></td><td>{r["border"]}</td><td class="n">≈{r["km"]} км</td><td class="n price">${r["p"]["comfort"]}</td><td class="n price">${r["p"]["business"]}</td><td class="n price">${r["p"]["premium"]}</td></tr>' for r in ROUTES.values())
    items = [('Скільки коштує трансфер з Києва до Кишинева?', GEN_FAQ[2][1]), ('Чи їдете в інші міста України?', 'Так. Окремі сторінки є для Києва, Дніпра й Вінниці, але ми їздимо по всій Україні — напишіть маршрут, порахуємо.'), GEN_FAQ[1], ('Ви працюєте вночі?', 'Так, 24/7.')]
    page(fname, h1 + ' — Київ, Дніпро, Вінниця | ES TRANS', ans[:155], f'''<section class="hero simple"><img src="img/{'both_front_wide.jpg' if ua2md else 'hero_road.jpg'}" alt="" width="1920" height="1080"><div class="wrap"><div class="stack" style="gap:20px"><p class="kicker">Трансфери · {'Україна → Молдова' if ua2md else 'Молдова → Україна'}</p><h1>{h1}</h1><div class="answer">{ans}</div><div class="row"><a class="btn primary" href="#calc">Розрахувати ціну</a>{other}</div></div></div></section>
<section class="band"><div class="wrap"><div class="head"><h2>Популярні напрямки</h2></div><div class="grid">{route_card('kyiv')}{route_card('dnipro')}{route_card('vinnytsia')}</div><div style="margin-top:20px">{OTHER}</div></div></section>
<section class="band alt"><div class="wrap split"><div class="stack"><h2>Ціни «від» за класами</h2><div class="scroll"><table><thead><tr><th>Маршрут</th><th>Кордон</th><th>Відстань</th><th>Комфорт</th><th>Бізнес</th><th>Преміум</th></tr></thead><tbody>{rows}</tbody></table></div><p class="muted" style="font-size:14px">Ціна за авто в один бік, у доларах. Розраховано калькулятором за поточними цінами на пальне; фінальну суму назвемо до поїздки.</p></div><div id="calc">{calculator('kyiv')}</div></div></section>
{faq(items)}{cta()}''', crumb=[('Трансфери', 'ukraine-moldova.html'), ('Україна → Молдова' if ua2md else 'Молдова → Україна', None)], ld=[faqld(items), service(h1, ROUTES['vinnytsia']['p']['comfort'])], cur='ukraine-moldova.html')
hub('ukraine-moldova.html', 'ua-md'); hub('moldova-ukraine.html', 'md-ua')

# routes
for k, r in ROUTES.items():
    b = BORDERS[r['bslug']]
    ans = f'ES TRANS везе з Кишинева до {r["gen"]} і назад приватним авто з водієм, від дверей до дверей, зазвичай через кордон {r["border"]}. Від ${r["p"]["comfort"]} за авто (Комфорт); точна ціна залежить від адреси й кілометражу. 24/7, діти й тварини без доплати.'
    items = [('Можна поїхати через інший кордон?', 'Так — на ваше прохання або за поточною ситуацією на кордоні.'), ('Скільки триває дорога?', f'Відстань ≈{r["km"]} км в один бік; загальний час залежить від черги на кордоні. Точний розрахунок дамо при бронюванні.'), ('Можна одразу до аеропорту Кишинева?', 'Так. А якщо рейс наступного дня і ви ночуєте в готелі — до аеропорту довеземо безкоштовно.'), ('Чи можна з дитиною або твариною?', 'Так, без доплати. Дитяче крісло — безкоштовно на запит.')]
    page(r['file'], f'Трансфер Кишинів — {r["city"]} від ${r["p"]["comfort"]} | ES TRANS', ans[:155], f'''<section class="hero simple"><img src="img/{r['img']}" alt="" width="1920" height="1080"><div class="wrap"><div class="stack" style="gap:20px"><p class="kicker">Chișinău ↔ {r['en']} · через {r['border']}</p><h1>Трансфер Кишинів — {r['city']}</h1><div class="answer">{ans}</div><p class="muted" style="font-size:14px">Оновлено: 14.12.2026</p></div></div></section>
<section class="band"><div class="wrap stack" style="gap:24px">
<div class="facts"><div><span>Відстань</span><b>≈{r['km']} км</b></div><div><span>Кордон</span><b>{r['border']}</b></div><div><span>Комфорт · Бізнес · Преміум</span><b>${r['p']['comfort']} · ${r['p']['business']} · ${r['p']['premium']}</b></div><div><span>Оплата</span><b>готівка · картка · переказ · крипто</b></div></div>
<div class="line" aria-label="Маршрут"><div><b>{r['city']}</b><span>Забираємо з адреси</span></div><div><b>Дорога</b><span>Зупинки на ваше прохання</span></div><div class="hl"><b>{r['border']}</b><span>Кордон UA ↔ MD</span></div><div><b>Кишинів</b><span>Адреса або аеропорт</span></div></div>
</div></section>
<section class="band alt"><div class="wrap split"><div class="stack"><h2>Що входить</h2><ul class="prose" style="font-size:16px"><li>Приватне авто лише для вас — без попутників</li><li>Допомога з багажем, зупинки за потреби</li><li>Дитяче крісло й перевезення тварин — без доплати</li><li>Вода в салоні; у V-Class — столик і USB</li><li>Підтримка в месенджері 24/7</li></ul><h2 style="margin-top:12px">Документи й кордон</h2><p class="muted">Правила перетину можуть змінюватися. Перед поїздкою перевірте вимоги на офіційних сайтах: <a href="https://dpsu.gov.ua/">Державна прикордонна служба України</a> · <a href="https://www.border.gov.md/">Poliția de Frontieră a Republicii Moldova</a>.</p></div>{calculator(k, f'Порахувати {r["city"]} — Кишинів')}</div></section>
{faq(items, 'Питання про маршрут')}{cta(f'Трансфер {r["city"]} — Кишинів: напишіть нам')}''', crumb=[('Трансфери', 'ukraine-moldova.html'), ('Україна ↔ Молдова', 'ukraine-moldova.html'), (f'Кишинів — {r["city"]}', None)], ld=[faqld(items), service(f'Private transfer Chișinău — {r["en"]}', r['p']['comfort'])], cur='ukraine-moldova.html')

# borders hub + pages
bitems = [('Який кордон обрати?', 'Залежить від того, звідки ви їдете, і від черги. Напишіть нам — підкажемо.'), ('Чи заберете, якщо я перейшов пішки?', 'Так, на всіх трьох пунктах — на молдовському боці.'), ('Скільки коштує?', 'Паланка й Старокозаче — Комфорт від $100, Бізнес від $150, Преміум від $165. Могилів-Подільський — від $300.'), GEN_FAQ[3]]
cards = ''.join(f'<a class="card" href="{b["file"]}"><img src="img/{b["img"]}" alt="" loading="lazy"><div class="body"><h3>{b["name"]} → аеропорт</h3><p class="muted">{b["note"]}</p><p><span class="price">від ${b["p"]["comfort"]}</span></p></div></a>' for b in BORDERS.values())
page('borders.html', 'Трансфер з кордону до аеропорту Кишинева від $100 | ES TRANS', 'Зустрічаємо на молдовському боці Паланки, Старокозаче, Могилева-Подільського і веземо до аеропорту Кишинева. Комфорт від $100, 24/7.',
 f'''<section class="hero simple"><img src="img/night_24_7.jpg" alt="" width="1920" height="1080"><div class="wrap"><div class="stack" style="gap:20px"><p class="kicker">Трансфери · з кордону в аеропорт · 24/7</p><h1>З кордону до аеропорту Кишинева</h1><div class="answer">Перейшли кордон пішки чи автобусом? Водій ES TRANS зустріне на молдовському боці Паланки, Старокозаче або Могилева-Подільського і відвезе до аеропорту Кишинева. Паланка й Старокозаче — Комфорт від $100, Бізнес від $150.</div></div></div></section>
<section class="band"><div class="wrap stack" style="gap:24px"><div class="line"><div><b>Україна</b><span>Перетинаєте кордон — пішки чи автобусом</span></div><div class="hl"><b>Кордон</b><span>Водій чекає на молдовському боці</span></div><div><b>Аеропорт Кишинева</b><span>Або готель, або будь-яка адреса</span></div></div><div class="grid">{cards}</div>{HOTEL}</div></section>
<section class="band alt"><div class="wrap split"><div class="stack"><h2>Ціни за класами</h2><div class="scroll"><table><thead><tr><th>Кордон</th><th>Комфорт</th><th>Бізнес</th><th>Преміум</th></tr></thead><tbody>{''.join(f'<tr><td><a href="{b["file"]}">{b["name"]}</a></td><td class="n price">${b["p"]["comfort"]}</td><td class="n price">${b["p"]["business"]}</td><td class="n price">${b["p"]["premium"]}</td></tr>' for b in BORDERS.values())}</tbody></table></div></div>{calculator('b-palanca')}</div></section>
{faq(bitems)}{cta('Замовити зустріч на кордоні')}''', crumb=[('Трансфери', 'ukraine-moldova.html'), ('З кордону в аеропорт', None)], ld=[faqld(bitems)] + [service(f'Border {b["en"]} — Chișinău airport transfer', b['p']['comfort']) for b in BORDERS.values()], cur='borders.html')
for k, b in BORDERS.items():
    ans = f'Перейшли кордон {b["name"]} пішки чи автобусом? Водій ES TRANS зустрічає на молдовському боці ({b["md"]}) і везе до аеропорту Кишинева або за будь-якою адресою в Молдові. ' + (f'Комфорт від ${b["p"]["comfort"]}, Бізнес від ${b["p"]["business"]}' if b['p']['comfort'] != b['p']['business'] else f'Від ${b["p"]["comfort"]}') + ' за авто, 24/7.'
    items = [('Як водій мене знайде?', 'Напишіть у месенджер, коли пройдете контроль, — водій надішле точку зустрічі й номер авто.'), ('Встигну на рейс?', 'Скажіть час рейсу — порадимо, коли бути на кордоні з урахуванням черги.'), GEN_FAQ[3], ('Чи можна з дитиною або твариною?', 'Так, без доплати.')]
    page(b['file'], f'{b["name"]} → аеропорт Кишинева від ${b["p"]["comfort"]} | ES TRANS', ans[:155], f'''<section class="hero simple"><img src="img/{b['img']}" alt="" width="1920" height="1080"><div class="wrap"><div class="stack" style="gap:20px"><p class="kicker">Кордон {b['en']} · 24/7</p><h1>Трансфер з кордону {b['name']} до аеропорту Кишинева</h1><div class="answer">{ans}</div></div></div></section>
<section class="band"><div class="wrap split"><div class="stack"><div class="facts"><div><span>Де зустрічаємо</span><b>Молдовський бік — {b['md']}</b></div><div><span>Комфорт · Бізнес · Преміум</span><b>${b['p']['comfort']} · ${b['p']['business']} · ${b['p']['premium']}</b></div><div><span>Графік</span><b>24/7, під ваш рейс</b></div></div><h2 style="margin-top:12px">Як це працює</h2><ol class="prose" style="font-size:16px;padding-left:20px;margin:0"><li>Пишете дату, приблизний час і рейс.</li><li>Підтверджуємо ціну й водія.</li><li>Після контролю повідомляєте, що вийшли на молдовський бік.</li><li>Водій забирає вас і везе до аеропорту Кишинева.</li></ol>{HOTEL}</div>{calculator('b-' + k)}</div></section>
<section class="band alt"><div class="wrap"><div class="head"><h2>Інші кордони</h2></div><div class="grid">{''.join(f'<a class="card" href="{o["file"]}" style="padding:22px"><b style="font-size:18px">{o["name"]} → аеропорт</b><span class="price">від ${o["p"]["comfort"]}</span></a>' for kk, o in BORDERS.items() if kk != k)}</div></div></section>
{faq(items, f'Питання про {b["name"]}')}''', crumb=[('Трансфери', 'ukraine-moldova.html'), ('З кордону в аеропорт', 'borders.html'), (b['name'], None)], ld=[faqld(items), service(f'Border {b["en"]} — Chișinău airport transfer', b['p']['comfort'])], cur='borders.html')

# airport
aitems = [('Що, якщо рейс затримується?', 'Ми стежимо за рейсом і чекаємо.'), ('Чи є дитяче крісло?', 'Так, безкоштовно на запит.'), ('Можна вночі?', 'Так, працюємо 24/7.')]
page('airport.html', 'Трансфер аеропорт Кишинева від $45, 24/7 | ES TRANS', 'Зустріч в аеропорту Кишинева, відстеження рейсу, трансфер за будь-якою адресою. Від $45 за авто, 24/7.',
 f'''<section class="hero simple"><img src="img/vclass_gate_wide.jpg" alt="" width="1920" height="1080"><div class="wrap"><div class="stack" style="gap:20px"><p class="kicker">Трансфери · Chișinău Airport (KIV)</p><h1>Трансфер з / до аеропорту Кишинева</h1><div class="answer">Зустрічаємо біля виходу, стежимо за рейсом і веземо за будь-якою адресою в Кишиневі. Від $45 за авто, цілодобово.</div><div class="row"><a class="btn primary" href="{WA}?text={E('Вітаю! Потрібен трансфер з аеропорту Кишинева.')}">Замовити трансфер</a></div></div></div></section>
<section class="band"><div class="wrap grid g4">
<div class="card"><div class="body"><h3>Відстежуємо рейс</h3><p class="muted">Затримка — не ваша проблема.</p></div></div>
<div class="card"><div class="body"><h3>Зустріч біля виходу</h3><p class="muted">Водій допомагає з багажем.</p></div></div>
<div class="card"><div class="body"><h3>Ціна наперед</h3><p class="muted">$45–100 залежно від класу авто.</p></div></div>
<div class="card"><div class="body"><h3>Нічліг перед рейсом</h3><p class="muted">Їхали з кордону й ночуєте? Наступного дня з готелю — безкоштовно.</p></div></div>
</div></section>
<section class="band alt"><div class="wrap gal"><img src="img/v_salon.jpg" alt="Салон V-Class" loading="lazy"><img src="img/s_rear.jpg" alt="Задній ряд S-Class" loading="lazy"><img src="img/s_ext.jpg" alt="Mercedes S-Class" loading="lazy"><img src="img/v_ext.jpg" alt="Mercedes V-Class" loading="lazy"></div></section>
{faq(aitems)}{cta('Трансфер в аеропорт Кишинева')}''', crumb=[('Трансфери', 'ukraine-moldova.html'), ('Аеропорт Кишинева', None)], ld=[faqld(aitems), service('Chișinău airport transfer', 45)], cur='airport.html')

# services
def svc(fname, title, h1, kicker, ans, img, cards, gal, items, crumbname):
    cc = ''.join(f'<div class="card"><div class="body"><h3>{E(t)}</h3><p class="muted">{E(d)}</p></div></div>' for t, d in cards)
    gg = ''.join(f'<img src="img/{g}" alt="{E(a)}" loading="lazy">' for g, a in gal)
    page(fname, title, ans[:155], f'''<section class="hero simple"><img src="img/{img}" alt="" width="1920" height="1080"><div class="wrap"><div class="stack" style="gap:20px"><p class="kicker">{kicker}</p><h1>{h1}</h1><div class="answer">{ans}</div><div class="row"><a class="btn primary" href="{WA}">Написати в WhatsApp</a><a class="btn ghost" href="prices.html">Ціни</a></div></div></div></section>
<section class="band"><div class="wrap grid g4">{cc}</div></section>
<section class="band alt"><div class="wrap gal">{gg}</div></section>
{faq(items)}{cta()}''', crumb=[('Послуги', None), (crumbname, None)], ld=[faqld(items)], cur=fname)
svc('family.html', 'Сімейний трансфер: діти й тварини без доплати | ES TRANS', 'Сімейний трансфер: діти й тварини — без доплати', 'Послуги · сім\'ям',
    'Подорож з родиною потребує більше турботи. Дитяче крісло — безкоштовно, тварини — без доплати, зупинки — коли потрібно. Mercedes V-Class вміщує до 6 пасажирів і великий багаж.', 'vclass_gate_wide.jpg',
    [('Дитяче крісло', 'Безкоштовно, на запит.'), ('Тварини', 'Без доплати — скажіть заздалегідь, хто їде.'), ('До 6 пасажирів', 'V-Class: крісла, столик, USB, вода, пледи.'), ('Лише ваша родина', 'Приватна поїздка, без попутників.')],
    [('v_lat.jpg', 'V-Class з відчиненими дверима'), ('v_salon.jpg', 'Салон V-Class'), ('v_ext.jpg', 'Mercedes V-Class ES TRANS')],
    [('Скільки коштує крісло?', 'Нічого — воно безкоштовне.'), ('Можна велику собаку?', 'Напишіть розмір і породу — підберемо авто.'), ('Чи їдуть з нами інші пасажири?', 'Ні, поїздка приватна — лише ваша родина.')], 'Сім\'ям')
svc('business.html', 'Бізнес-трансфер Україна — Молдова: V-Class, S-Class | ES TRANS', 'Бізнес-трансфер між Україною й Молдовою', 'Послуги · бізнесу',
    f'Пунктуальний водій, тихий салон і конфіденційність. Mercedes V-Class для команд до 6 людей, Mercedes S-Class для VIP. Київ — Кишинів: Бізнес від ${kyiv["business"]}, Преміум від ${kyiv["premium"]}.', 'sclass_wide.jpg',
    [('Конфіденційність', 'Водії не обговорюють поїздки й пасажирів.'), ('Оплата переказом', 'Банківський переказ, картка, готівка, крипто.'), ('Делегації', 'Кілька авто на одну подію.'), ('24/7', 'Ранні рейси й нічні виїзди.')],
    [('s_front.jpg', 'Салон S-Class'), ('s_rear.jpg', 'Задній ряд S-Class'), ('v_salon.jpg', 'Салон V-Class')],
    [('Чи можна оплатити переказом?', 'Так, банківським переказом.'), ('Чи працюєте вночі й у вихідні?', 'Так, 24/7.')], 'Бізнесу')
svc('tourists.html', 'Вперше в Молдові: трансфер і поради від місцевих | ES TRANS', 'Вперше в Молдові? Покажемо, куди поїхати', 'Послуги · туристам · EN · RO · UK',
    'ES TRANS — це трансфер, поради від місцевих і бронювання вражень у Молдові: дегустацій, екскурсій, столиків у ресторанах. Без гіда і групи — ви їдете своїм темпом, ми возимо й підказуємо.', 'both_front_wide.jpg',
    [('Трансфер', 'Аеропорт, готель, винарні, пам\'ятки.'), ('Поради місцевих', 'Що подивитися й де поїсти — як друзям.'), ('Бронювання вражень', 'Дегустації, екскурсії, столики — за запитом.'), ('Мови', 'Англійська, румунська, українська.')],
    [('both43.jpg', 'S-Class і V-Class ES TRANS'), ('v_salon.jpg', 'Салон V-Class'), ('s_rear.jpg', 'Задній ряд S-Class')],
    [('Це екскурсія з гідом?', 'Ні. Ми возимо, радимо й бронюємо — без гіда і групи.'), ('Куди можна поїхати?', 'Наприклад, Кишинів, Орхеюл Векі, винарні Крикова чи Мілештій Мічь — підкажемо маршрут під ваш час.'), ('Скільки це коштує?', 'Залежить від маршруту й часу — напишіть, порахуємо.')], 'Туристам у Молдові')
svc('wedding.html', 'Авто з водієм на весілля в Молдові від $300 | ES TRANS', 'Авто з водієм на весілля в Молдові', 'Послуги · весілля · лише Молдова',
    'Церква, фотосесія, ресторан і дорога додому ввечері — авто з вами весь день. Пакет «Весілля» від $300, комбо Mercedes S-Class для молодят + V-Class для родини від $600.', 'both_front_wide.jpg',
    [('Пакет «Весілля»', 'Від $300: церква, фото, ресторан, додому ввечері.'), ('Комбо S-Class + V-Class', 'Від $600: молодята й родина.'), ('Лише Молдова', 'Весільні пакети працюють у Молдові.'), ('Бронювання дати', 'Напишіть дату — перевіримо вільні авто.')],
    [('s_rear.jpg', 'Задній ряд S-Class'), ('both43.jpg', 'S-Class і V-Class'), ('s_front.jpg', 'Салон S-Class')],
    [('Чи працюєте за межами Молдови?', 'Весільні пакети — лише в Молдові.'), ('Скільки триває пакет?', 'Деталі й тривалість погоджуємо під ваш план дня.')], 'Весілля')

# prices + fleet
rows = ''.join(f'<tr><td><a href="{r["file"]}">Кишинів ↔ {r["city"]}</a></td><td class="n">≈{r["km"]} км</td><td class="n price">${r["p"]["comfort"]}</td><td class="n price">${r["p"]["business"]}</td><td class="n price">${r["p"]["premium"]}</td></tr>' for r in ROUTES.values())
brow = ''.join(f'<tr><td><a href="{b["file"]}">{b["name"]} → аеропорт</a></td><td class="n">—</td><td class="n price">${b["p"]["comfort"]}</td><td class="n price">${b["p"]["business"]}</td><td class="n price">${b["p"]["premium"]}</td></tr>' for b in BORDERS.values())
page('prices.html', 'Ціни на трансфери Україна — Молдова | ES TRANS', 'Калькулятор і ціни «від» за класами: Комфорт (VW Passat), Бізнес (V-Class), Преміум (S-Class). Ціна за авто, у доларах.',
 f'''<section class="band"><div class="wrap split">
<div class="stack"><p class="kicker">Автопарк і ціни</p><h1>Ціни на трансфери</h1><p class="lead">Ціна — за авто, а не за пасажира. Тут ціни «від»: точна сума залежить від адрес і кілометражу, ви дізнаєтеся її до поїздки.</p>
<div class="scroll"><table><thead><tr><th>Маршрут</th><th>Відстань</th><th>Комфорт</th><th>Бізнес</th><th>Преміум</th></tr></thead><tbody>{rows}{brow}<tr><td><a href="airport.html">Аеропорт ↔ Кишинів</a></td><td class="n">—</td><td class="n price" colspan="3">від $45</td></tr><tr><td><a href="wedding.html">Весілля (Молдова)</a></td><td class="n">—</td><td class="n price" colspan="3">від $300 · комбо від $600</td></tr></tbody></table></div>
<p class="muted" style="font-size:14px">Ціни розраховані калькулятором за поточними цінами на пальне (оновлюємо тричі на місяць).</p></div>
{calculator('kyiv')}</div></section>
<section class="band alt"><div class="wrap"><div class="head"><h2>Класи авто</h2><a class="link" href="fleet.html">Детально про автопарк</a></div><div class="grid">
<div class="card"><div class="ph-empty">VW Passat</div><div class="body"><h3>Комфорт · VW Passat 2022</h3><p class="muted">До 3 пасажирів. Економний клас для трансферів UA ↔ MD.</p></div></div>
<div class="card"><img src="img/v_ext.jpg" alt="Mercedes V-Class" loading="lazy"><div class="body"><h3>Бізнес · Mercedes V-Class 2020</h3><p class="muted">До 6 пасажирів, великий багаж, крісла-капітани, столик.</p></div></div>
<div class="card"><img src="img/s_ext.jpg" alt="Mercedes S-Class" loading="lazy"><div class="body"><h3>Преміум · Mercedes S-Class 2020</h3><p class="muted">До 3 пасажирів. Шкіра, екрани для пасажирів, тиша.</p></div></div>
</div></div></section>
<section class="band"><div class="wrap grid"><div class="note"><b>Безкоштовно</b><p class="muted" style="margin-top:6px">Діти, тварини, дитяче крісло. Готель → аеропорт наступного дня після трансферу з кордону.</p></div><div class="card"><div class="body"><h3>Оплата</h3><p class="muted">Готівка, картка, банківський переказ, криптовалюта.</p></div></div><div class="card"><div class="body"><h3>Скасування</h3><p class="muted">Безкоштовно за 48 годин; для довгих поїздок — за 5 робочих днів. <a href="terms.html">Умови</a></p></div></div></div></section>
{cta('Дізнайтеся точну ціну вашої поїздки')}''', crumb=[('Автопарк і ціни', None)], ld=[{"@type": "OfferCatalog", "name": "ES TRANS prices", "itemListElement": [service(f'Chișinău — {r["en"]}', r['p']['comfort']) for r in ROUTES.values()]}], cur='prices.html')

page('fleet.html', 'Автопарк ES TRANS: VW Passat, Mercedes V-Class, S-Class', 'Три класи: Комфорт (VW Passat 2022), Бізнес (Mercedes V-Class 2020), Преміум (Mercedes S-Class 2020).',
 f'''<section class="band"><div class="wrap stack"><p class="kicker">Автопарк і ціни</p><h1>Автопарк ES TRANS</h1><p class="lead">Три класи під різні поїздки. Усі авто — з водієм, приватно, від дверей до дверей.</p></div></section>
<section class="band" style="padding-top:0"><div class="wrap stack" style="gap:28px">
<div class="card split" style="gap:0"><img src="img/v_ext.jpg" alt="Mercedes V-Class 2020 ES TRANS" style="aspect-ratio:4/3;height:100%"><div class="body" style="padding:36px"><p class="kicker">Бізнес</p><h2>Mercedes V-Class 2020</h2><p class="muted">Для сімей, груп і великого багажу. Крісла-капітани, столик, USB, вода, пледи, подушки.</p><div class="facts"><div><span>Пасажири</span><b>до 6</b></div><div><span>Багаж</span><b>великий</b></div><div><span>Київ — Кишинів</span><b class="price">від ${kyiv['business']}</b></div></div></div></div>
<div class="card split" style="gap:0"><div class="body" style="padding:36px"><p class="kicker">Преміум</p><h2>Mercedes S-Class 2020</h2><p class="muted">Для бізнесу, весіль і VIP. Шкіряний салон, екрани для пасажирів, тиша.</p><div class="facts"><div><span>Пасажири</span><b>до 3</b></div><div><span>Багаж</span><b>середній</b></div><div><span>Київ — Кишинів</span><b class="price">від ${kyiv['premium']}</b></div></div></div><img src="img/s_ext.jpg" alt="Mercedes S-Class 2020 ES TRANS" style="aspect-ratio:4/3;height:100%"></div>
<div class="card split" style="gap:0"><div class="ph-empty" style="aspect-ratio:4/3">VW Passat</div><div class="body" style="padding:36px"><p class="kicker">Комфорт</p><h2>VW Passat 2022</h2><p class="muted">Економний клас для трансферів між Україною й Молдовою.</p><div class="facts"><div><span>Пасажири</span><b>до 3</b></div><div><span>Київ — Кишинів</span><b class="price">від ${kyiv['comfort']}</b></div></div></div></div>
<div class="gal"><img src="img/s_rear.jpg" alt="S-Class, задній ряд" loading="lazy"><img src="img/s_front.jpg" alt="S-Class, екрани" loading="lazy"><img src="img/v_salon.jpg" alt="V-Class, крісла" loading="lazy"><img src="img/v_lat.jpg" alt="V-Class, розсувні двері" loading="lazy"></div>
</div></section>{cta('Не знаєте, яке авто обрати? Підкажемо')}''', crumb=[('Автопарк і ціни', 'prices.html'), ('Автопарк', None)], cur='prices.html')

# about, faq, guides, contacts, terms, privacy, thanks, 404
page('about.html', 'Про ES TRANS і відгуки', 'Сімейна компанія, що поєднує Україну, Молдову та Європу. Відгуки пасажирів і Google.',
 f'''<section class="band"><div class="wrap split"><div class="stack"><p class="kicker">Про нас</p><h1>Сімейна компанія між Україною, Молдовою та Європою</h1><p class="lead">ES TRANS заснувала родина, чиє життя завжди поєднувало Україну, Молдову та Європу. Ми знаємо, що означає відстань — не лише в кілометрах, а й у часі, відповідальності та турботі. Тому створили сервіс, який скорочує відстань — з комфортом, точністю й спокоєм.</p></div><img src="img/both43.jpg" alt="S-Class і V-Class ES TRANS" style="border-radius:var(--r);aspect-ratio:4/3;object-fit:cover;width:100%"></div></section>
<section class="band alt"><div class="wrap grid g4"><div class="card"><div class="body"><h3>Безпека</h3><p class="muted">Досвідчені водії, сучасні авто, конфіденційність.</p></div></div><div class="card"><div class="body"><h3>Пунктуальність</h3><p class="muted">Підлаштовуємося під ваш графік.</p></div></div><div class="card"><div class="body"><h3>Турбота</h3><p class="muted">Діти й тварини без доплати.</p></div></div><div class="card"><div class="body"><h3>24/7</h3><p class="muted">Відповідаємо вдень і вночі.</p></div></div></div></section>
<section class="band" id="reviews"><div class="wrap"><div class="head"><h2>Відгуки пасажирів</h2></div><div class="grid">
<figure class="quote"><blockquote>«Все організовано чітко та без зайвих деталей — від бронювання до прибуття. Водій ввічливий і уважний, поїздка пройшла спокійно та комфортно.»</blockquote><figcaption>Andrii Dovgan</figcaption></figure>
<figure class="quote"><blockquote>«Am avut o experiență excelentă cu ES TRANS. Șofer profesionist, discret și foarte atent la detalii. Am călătorit cu copilul fără costuri suplimentare.»</blockquote><figcaption>Anna Rotaru</figcaption></figure>
<figure class="quote"><blockquote>«Great experience with ES Trans, I was travelling from Chisinau airport and was really surprised by the level of service.»</blockquote><figcaption>Sean Reilly</figcaption></figure></div>
<div class="note row" style="margin-top:20px;justify-content:space-between"><span><b>Відгуки в Google</b><br><span class="muted">Ми тільки почали збирати відгуки в Google — будемо вдячні за ваш.</span></span><a class="btn primary" href="#">Залишити відгук у Google</a></div>
</div></section>{cta('Станьте нашим наступним пасажиром')}''', crumb=[('Про нас', None)], cur='about.html')

ALLFAQ = [('Маршрути й кордони', [('Куди ви возите з Молдови?', 'Київ, Дніпро, Вінниця та інші міста України — напишіть маршрут.'), GEN_FAQ[1], GEN_FAQ[0]]),
          ('Ціни й оплата', [GEN_FAQ[2], ('Скільки коштує з кордону до аеропорту?', 'Паланка й Старокозаче — Комфорт від $100, Бізнес від $150, Преміум від $165; Могилів-Подільський — від $300.'), ('Ціна за пасажира чи за авто?', 'За авто.'), ('Як можна оплатити?', 'Готівка, картка, банківський переказ, криптовалюта.'), ('Які умови скасування?', 'Безкоштовно за 48 годин; для довгих поїздок — за 5 робочих днів.')]),
          ('Аеропорт і нічліг', [GEN_FAQ[3], ('Ви стежите за рейсом?', 'Так, і чекаємо при затримці.')]),
          ('Комфорт', [GEN_FAQ[4], ('Чи буде в авто хтось ще?', 'Ні, поїздка приватна.'), ('Якими мовами говорять водії?', 'Англійською, румунською, українською.'), ('Ви працюєте вночі?', 'Так, 24/7.')])]
flat = [x for g in ALLFAQ for x in g[1]]
page('faq.html', 'Питання й відповіді — ES TRANS', 'Кордони, ціни, оплата, аеропорт, діти й тварини: відповіді на часті питання про трансфери Україна — Молдова.',
 '<section class="band"><div class="wrap stack"><p class="kicker">Про нас</p><h1>Питання й відповіді</h1><p class="lead">Не знайшли відповідь? Напишіть у WhatsApp — відповімо 24/7.</p></div></section>' + ''.join(f'<section class="band" style="padding-top:0"><div class="wrap split"><h2>{g}</h2><div>{"".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in its)}</div></div></section>' for g, its in ALLFAQ) + cta('Залишилися питання? Напишіть нам'),
 crumb=[('Про нас', 'about.html'), ('Питання й відповіді', None)], ld=[faqld(flat)], cur='faq.html')

GUIDES = [('guide-kyiv-chisinau.html', 'Маршрут', 'Як доїхати з Києва до Кишинева', 'vclass_road.jpg'), ('route-chisinau-vinnytsia.html', 'Маршрут', 'Вінниця — Кишинів через Могилів-Подільський', 'sclass_wide.jpg'), ('borders.html', 'Кордон', 'Паланка, Старокозаче чи Могилів: який кордон обрати', 'night_24_7.jpg'), ('border-palanca.html', 'Аеропорт', 'Перейшли кордон пішки: як дістатися до аеропорту Кишинева', 'hero_road.jpg'), ('family.html', 'Родина', 'З дитиною або твариною через кордон', 'v_salon.jpg'), ('tourists.html', 'Молдова', 'Перший раз у Молдові: поради від місцевих', 'both43.jpg')]
page('guides.html', 'Гіди для мандрівників Україна — Молдова | ES TRANS', 'Практичні поради про дорогу між Україною та Молдовою: кордони, документи, що подивитися.',
 '<section class="band"><div class="wrap stack"><p class="kicker">Про нас</p><h1>Гіди для мандрівників</h1><p class="lead">Практичні поради про дорогу між Україною та Молдовою.</p></div></section><section class="band" style="padding-top:0"><div class="wrap grid">' + ''.join(f'<a class="card" href="{h}"><img src="img/{i}" alt="" loading="lazy"><div class="body"><p class="kicker">{k}</p><h3>{t}</h3></div></a>' for h, k, t, i in GUIDES) + '</div></section>',
 crumb=[('Про нас', 'about.html'), ('Гіди', None)], cur='guides.html')

gk = [('Чи безпечно їхати приватним трансфером?', 'Ви їдете лише своєю компанією з водієм, який знає дорогу й кордон. Перед поїздкою перевірте актуальні правила перетину на офіційних сайтах.'), GEN_FAQ[2], GEN_FAQ[0]]
page('guide-kyiv-chisinau.html', 'Як доїхати з Києва до Кишинева — гід ES TRANS', 'Варіанти дороги з Києва до Кишинева, кордон Паланка, документи й ціни приватного трансферу.',
 f'''<section class="band"><div class="wrap split" style="align-items:start"><article class="prose">
<p class="kicker">Гід · маршрут</p><h1>Як доїхати з Києва до Кишинева</h1><p class="muted" style="font-size:14px">Оновлено: 14.12.2026 · ES TRANS</p>
<div class="answer">Найпростіше — приватний трансфер від дверей до дверей: ≈470 км в один бік, зазвичай через кордон Паланка. У ES TRANS — від ${kyiv['comfort']} (Комфорт), від ${kyiv['business']} (Бізнес), від ${kyiv['premium']} (Преміум) за авто.</div>
<img src="img/vclass_road.jpg" alt="Mercedes V-Class ES TRANS на трасі" style="border-radius:var(--r);aspect-ratio:16/9;object-fit:cover;width:100%">
<h2>Варіанти дороги</h2><ul><li><b>Автобус</b> — дешевше, але з пересадками й фіксованим розкладом.</li><li><b>Приватний трансфер</b> — від дверей до дверей, у зручний час, з дітьми й тваринами без доплати.</li><li><b>Власне авто</b> — потрібні документи на авто й страховка для Молдови.</li></ul>
<h2>Який кордон обрати</h2><p>З Києва зазвичай їдемо через Паланку. Альтернатива — Старокозаче; з Вінниці зручніше Могилів-Подільський. Пункт обираємо разом з вами з урахуванням черги. <a href="borders.html">Про кордони</a>.</p>
<h2>Документи</h2><p>Правила можуть змінюватися — перевірте вимоги на сайтах <a href="https://dpsu.gov.ua/">Державної прикордонної служби України</a> та <a href="https://www.border.gov.md/">Poliția de Frontieră a Republicii Moldova</a>.</p>
<h2>Питання</h2>{''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in gk)}
</article><aside class="stack" style="position:sticky;top:96px">{calculator('kyiv', 'Київ — Кишинів: ціна')}</aside></div></section>''',
 crumb=[('Про нас', 'about.html'), ('Гіди', 'guides.html'), ('Київ — Кишинів', None)], ld=[faqld(gk), {"@type": "Article", "headline": "Як доїхати з Києва до Кишинева", "author": {"@id": SITE + "/#org"}, "datePublished": "2026-12-14", "dateModified": "2026-12-14"}], cur='guides.html')

page('contacts.html', 'Контакти ES TRANS — WhatsApp, Telegram, телефон', 'WhatsApp +380 73 302 48 13, Молдова +373 68 969 977, Telegram @estransfers. Відповідаємо 24/7.',
 f'''<section class="band"><div class="wrap split">
<div class="stack"><p class="kicker">Контакти · 24/7</p><h1>Контакти</h1><p class="lead">Найшвидше — у WhatsApp.</p>
<a class="btn primary" href="{WA}" style="justify-content:space-between;min-height:64px;font-size:18px">WhatsApp <span>+380 73 302 48 13</span></a>
<a class="card" href="https://t.me/estransfers" style="flex-direction:row;justify-content:space-between;padding:18px 20px"><b>Telegram</b><span class="muted">@estransfers</span></a>
<a class="card" href="tel:{TEL_MD}" style="flex-direction:row;justify-content:space-between;padding:18px 20px"><b>Молдова · Viber</b><span class="muted">+373 68 969 977</span></a>
<a class="card" href="tel:{TEL_UA}" style="flex-direction:row;justify-content:space-between;padding:18px 20px"><b>Україна</b><span class="muted">+380 73 302 48 13</span></a>
<div class="card" style="flex-direction:row;justify-content:space-between;padding:18px 20px"><b>Email</b><span class="muted">пошта компанії — з поточного сайту</span></div>
{socials()}</div>
<div><form class="calc" data-booking novalidate aria-labelledby="bk"><h2 id="bk" style="font-size:24px">Заявка на трансфер</h2>
<div class="two"><label class="field">Звідки *<input name="from" autocomplete="off" placeholder="Київ, адреса"></label><label class="field">Куди *<input name="to" placeholder="Аеропорт Кишинева"></label></div>
<div class="two"><label class="field">Дата *<input name="date" type="date"></label><label class="field">Час або рейс<input name="time" placeholder="10:30 / номер рейсу"></label></div>
<div class="two"><label class="field">Пасажири<input name="pax" type="number" min="1" max="6" value="2"></label><label class="field">Клас<select name="cls"><option>Комфорт — VW Passat</option><option>Бізнес — Mercedes V-Class</option><option>Преміум — Mercedes S-Class</option></select></label></div>
<details><summary style="font-size:15px;padding:10px 30px 10px 0">Додати деталі: діти, тварини, багаж</summary><label class="field" style="padding-bottom:12px">Деталі<textarea name="extra" rows="3" placeholder="1 дитина 4 роки, собака середня, 3 валізи"></textarea></label></details>
<label class="field">Ваш WhatsApp або телефон *<input name="contact" type="tel" placeholder="+380…"></label>
<p class="err" hidden>Заповніть поля з зірочкою.</p>
<button class="btn primary" type="submit">Підготувати заявку</button>
<p class="muted" style="font-size:14px">Ми не надсилаємо заявку автоматично: на наступному кроці ви відкриєте WhatsApp з готовим текстом. <a href="privacy.html">Конфіденційність</a></p>
</form>
<div class="ok booking-done" hidden tabindex="-1"><h2 style="font-size:24px">Заявку підготовлено</h2><p class="muted" style="margin:8px 0 14px">Натисніть кнопку, щоб відкрити WhatsApp з цим текстом, і надішліть його нам. Відповімо 24/7.</p><pre style="white-space:pre-wrap;background:#000;padding:14px;border-radius:var(--r);font:14px/1.5 Manrope,sans-serif;color:#E6E6E6"></pre><a class="btn primary" href="{WA}">Відкрити WhatsApp</a></div></div>
</div></section>''', crumb=[('Контакти', None)], cur='contacts.html')

page('terms.html', 'Умови бронювання й скасування — ES TRANS', 'Як працює бронювання, оплата й скасування трансферу ES TRANS.',
 '''<section class="band"><div class="wrap prose"><p class="kicker">Документи</p><h1>Умови бронювання й скасування</h1>
<h2>Бронювання</h2><p>Ви надсилаєте маршрут, дату, кількість пасажирів і клас авто. Ми підтверджуємо фінальну ціну й водія до поїздки. Ціни на сайті — «від», за авто, у доларах.</p>
<h2>Скасування</h2><ul><li>Безкоштовне скасування — не пізніше ніж за 48 годин до поїздки.</li><li>Для довгих поїздок — не пізніше ніж за 5 робочих днів.</li></ul>
<h2>Оплата</h2><p>Готівка, картка, банківський переказ, криптовалюта.</p>
<h2>Що входить</h2><ul><li>Приватне авто з водієм, без попутників.</li><li>Дитяче крісло й перевезення тварин — без доплати.</li><li>Якщо після трансферу з кордону ви ночуєте в готелі, наступного дня довеземо вас до аеропорту безкоштовно (авто може бути інше).</li></ul>
<p class="muted" style="font-size:14px">Повний текст договору надаємо при бронюванні.</p></div></section>''', crumb=[('Умови бронювання', None)])

page('privacy.html', 'Конфіденційність — ES TRANS', 'Які дані ES TRANS отримує під час бронювання та як їх використовує.',
 '''<section class="band"><div class="wrap prose"><p class="kicker">Документи</p><h1>Конфіденційність</h1>
<p>Коли ви бронюєте трансфер, ви надсилаєте нам ім'я, контакт (телефон або месенджер), маршрут, дату й кількість пасажирів. Ми використовуємо ці дані лише для організації поїздки й зв'язку з вами.</p>
<p>Ми не продаємо й не передаємо ваші дані третім особам, крім водія, який виконує вашу поїздку.</p>
<p>Щоб уточнити або видалити ваші дані, напишіть нам у WhatsApp або Telegram.</p>
<p class="muted" style="font-size:14px">Текст підлягає перевірці юристом перед публікацією.</p></div></section>''', crumb=[('Конфіденційність', None)])

page('thank-you.html', 'Дякуємо — ES TRANS', 'Заявку отримано.', f'<section class="band"><div class="wrap ok stack" style="max-width:720px"><img src="img/symbol.png" alt="" width="56" height="51" style="width:56px"><h1 style="font-size:36px">Дякуємо!</h1><p class="lead">Ми відповімо з ціною в месенджері. Терміново — напишіть у WhatsApp.</p><a class="btn primary" href="{WA}" style="align-self:flex-start">WhatsApp</a></div></section>')
page('404.html', 'Сторінку не знайдено — ES TRANS', 'Сторінку не знайдено.', '<section class="band"><div class="wrap stack" style="max-width:720px"><p class="kicker">404</p><h1>Сторінку не знайдено</h1><p class="lead">Можливо, вона переїхала. Почніть з головної або оберіть маршрут.</p><div class="row"><a class="btn primary" href="./">На головну</a><a class="btn ghost" href="ukraine-moldova.html">Напрямки</a><a class="btn ghost" href="borders.html">Кордони</a></div></div></section>')

# ---------------- write ----------------
os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True); os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)
for f, doc in PAGES.items():
    open(os.path.join(OUT, f), 'w').write(doc)
shutil.copy(os.path.join(SRC, 'site.css'), os.path.join(OUT, 'assets', 'site.css'))
shutil.copy(os.path.join(SRC, 'site.js'), os.path.join(OUT, 'assets', 'site.js'))
IMAP = {'hero_road.jpg': 'hero_road.jpg', 'both_front_wide.jpg': 'both_front_wide.jpg', 'vclass_road.jpg': 'vclass_road.jpg', 'night_24_7.jpg': 'night_24_7.jpg', 'sclass_wide.jpg': 'sclass_wide.jpg', 'vclass_gate_wide.jpg': 'vclass_gate_wide.jpg', '02_s-class_exterior.jpg': 's_ext.jpg', '03_s-class_salon_spate.jpg': 's_rear.jpg', '04_s-class_salon_fata.jpg': 's_front.jpg', '05_v-class_exterior.jpg': 'v_ext.jpg', '06_v-class_salon.jpg': 'v_salon.jpg', '07_v-class_salon_lateral.jpg': 'v_lat.jpg', '08_s-class_si_v-class.jpg': 'both43.jpg'}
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

## Classes and prices (per car, one way, USD, "from"; final price depends on distance)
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
