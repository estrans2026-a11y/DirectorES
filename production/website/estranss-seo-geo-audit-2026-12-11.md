# ES TRANS — аудит сайту estranss.com (SEO + GEO) і ТЗ для розробника

**Дата аудиту:** 2026-12-11.

**Що перевірено:**
- HTML-код сторінки, `robots.txt`, `sitemap.xml`;
- JS-бандл і сторінка, відрендерена в браузері (десктоп і мобільна версії);
- відповіді сервера для різних ботів;
- пошукова видача за ключовими запитами.

**Мета:** коли люди питають ChatGPT, Perplexity, Gemini, Claude, Copilot або Google AI Overviews про поїздку, ШІ має рекомендувати ES TRANS. Сценарії:
- Молдова → Україна і Україна → Молдова;
- трансфер від кордону Молдови до аеропорту;
- перший візит у Молдову: тур + трансфер.

**Нове позиціонування:** **ES TRANS — трансфери Україна · Молдова · ЄС** (замість «Lux chauffeur service»).

> Позначки:
> - ✅ **підтверджено** (перевірено під час аудиту або підтверджено власницею);
> - 🔎 **гіпотеза** (треба перевірити);
> - 💡 **рекомендація**;
> - ⚠️ **потрібні дані від власниці**.
>
> Контактну пошту в цьому документі замінено на `<EMAIL>`. Підставте ту адресу, яку вирішите публікувати.

---

## 1. Головне коротко

Зараз ШІ-системи **фактично не бачать вміст сайту**. Причин чотири.

1. **Сайт є односторінковим React-застосунком без серверного рендерингу.**
   - Сервер віддає порожній `<div id="root"></div>`, а весь текст з'являється лише після виконання JavaScript.
   - Пошукові боти ШІ (GPTBot, ClaudeBot, PerplexityBot) здебільшого JS не виконують. Вони бачать лише `<title>` і `<meta description>`.
2. **Увесь сайт живе на одній URL.**
   - Немає окремих сторінок послуг, маршрутів і мов.
   - На запит «трансфер Кишинів — Одеса» ШІ просто нема на що послатися.
3. **Позиціонування «Lux chauffeur service».** У тексті немає маршрутів, кордонів, міст і цін, а саме про це питають люди.
4. **Сторонніх згадок майже немає.** Пошук «ES TRANS estranss transfer Moldova Ukraine» не знаходить жодної сторінки про компанію. ШІ рекомендує тих, кого бачить у кількох незалежних джерелах.

**Рішення в трьох кроках:**
- **(А) Технічно:** статична генерація (SSG). Кожна сторінка й кожна мова отримують окрему URL і готовий HTML.
- **(Б) Контент:** сторінки під кожен сценарій і маршрут, з фактами, цінами й FAQ.
- **(В) Поза сайтом:** Google Business Profile, Bing Places, каталоги, відгуки, однакові контакти скрізь.

---

## 2. Результати аудиту

### 2.1. Критичні проблеми (P0)

| # | Проблема | Доказ | Наслідок |
|---|---|---|---|
| 1 | **Рендеринг лише на клієнті** (Vite + React SPA) | ✅ HTML головної — 1 899 байт. У `<body>` лише `<div id="root"></div>`, текст підвантажується з `/assets/index-*.js` (462 КБ) | GPTBot, ClaudeBot і PerplexityBot не бачать ні послуг, ні цін, ні відгуків, ні FAQ |
| 2 | **Неправильне посилання на телефон MD** | ✅ `tel:+373068969977` і текст «+373 068 969 977»: після коду країни стоїть зайвий «0» | Дзвінок з мобільного може не пройти. Номер на сайті відрізняється від номера на інших ресурсах, тож ШІ отримує суперечливі дані |
| 3 | **Можливе блокування ботів хостингом** | 🔎 User-Agent `GPTBot` отримує **429**, `bingbot` — **403**. ClaudeBot, PerplexityBot, OAI-SearchBot, Googlebot отримують 200 | ChatGPT Search і Copilot частково спираються на індекс Bing. Якщо Hostinger CDN справді ріже справжніх ботів, сайт випадає з цих систем. ⚠️ Тест робився з чужої IP-адреси, тож це може бути лише захист від підробки User-Agent. **Перевірити в hPanel і в Bing Webmaster Tools** |
| 4 | **Будь-яка адреса віддає 200 і головну** (soft 404) | ✅ `/llms.txt`, `/sitemap_index.xml`, `/neexistent-page-xyz` → 200 + index.html | Боти індексують сміття. `llms.txt` фактично відсутній |
| 5 | **Мови без окремих URL** | ✅ Перемикач EN/RO/UA змінює текст через JS. На всіх мовах `lang="en"`, hreflang немає | Для пошуку й ШІ RO- та UA-версій не існує. Російської немає зовсім |
| 6 | **Немає структурованих даних** (JSON-LD) | ✅ 0 блоків `application/ld+json` | ШІ та Google не отримують машиночитних даних: хто ви, де працюєте, які послуги, ціни, контакти |

### 2.2. Важливі проблеми (P1)

| # | Проблема | Деталі |
|---|---|---|
| 7 | **Sitemap застарів** | Одна URL, `lastmod 2024-06-18` |
| 8 | **Автопарк на сайті не відповідає реальному** | На сайті V-Class, S-Class, **E-Class**. Насправді ✅ VW Passat 2022 (3+1), Lexus ES 2020 (3+1), Mercedes V-Class 2020 (6+1), Mercedes S-Class 2020 (3+1) |
| 9 | **Позиціонування й мета-теги** | Title «ES TRANS - Lux chauffeur service \| Private transfers». У description «premium luxury chauffeur», у `meta keywords` «premium taxi» (Google ці теги ігнорує). У title та H1 немає Moldova / Ukraine / Chișinău / Odesa / border / airport |
| 10 | **Немає сторінок під запити** | Немає сторінок маршрутів (Кишинів–Одеса, Кишинів–Київ, Одеса–Кишинів, кордон–аеропорт), послуг (аеропорт, бізнес, весілля, сім'я, тури), цін, FAQ |
| 11 | **Немає цін** | Прайс уже затверджено (див. §5). ШІ охоче цитує конкретні ціни «від X €» |
| 12 | **Важкі зображення** | `ph2.png` 1,94 МБ, `car_V.png` 1,37 МБ (він же og:image), `photo_hero_section.png` 0,73 МБ. Усе в PNG, тому гірші Core Web Vitals і повільніше на мобільному |
| 13 | **Брендова видимість** | Брендовий пошук не знаходить сайт. Видачу за маршрутами Кишинів–Одеса та Кишинів–Ясси займають агрегатори: mytransfers, daytrip, kiwitaxi, Welcome Pickups, Rome2Rio |

### 2.3. Що вже добре

- HTTPS працює, редиректи http→https і www→без www налаштовані (✅ 301).
- `robots.txt` дозволяє все й указує sitemap.
- На мобільному сайт виглядає охайно, бренд витриманий.
- Є блок «Діти й тварини без доплати». Це сильна унікальна перевага, варто винести її на окрему сторінку.
- Є FAQ і 3 відгуки трьома мовами. Їх треба перенести в статичний HTML і розмітити.
- Є канали Telegram, Instagram, TikTok, Facebook, WhatsApp.

---

## 3. Як ШІ вирішує, кого рекомендувати (основа стратегії GEO)

1. **Доступність.** Бот отримує текст без JavaScript, і сервер його не блокує.
2. **Конкретна відповідь на конкретне питання.**
   - Під кожен сценарій окрема сторінка.
   - Вгорі коротка фактична відповідь: маршрут, час, кордон, ціна від, авто, як замовити.
3. **Сутність (entity).** Однакові назва, телефони, email, місто й опис скрізь:
   - на сайті;
   - у Google Business Profile, Facebook, Instagram;
   - у каталогах;
   - у JSON-LD з `sameAs`.
4. **Незалежні згадки й відгуки:**
   - відгуки в Google, на TripAdvisor;
   - каталоги, форуми, Reddit;
   - туристичні Telegram- і Facebook-спільноти українців у Молдові та молдован в ЄС.
5. **Свіжість.** На сторінках про кордони видно справжню дату оновлення, і їх регулярно оновлюють.
6. **Мова запиту.** Люди питають українською, російською, румунською чи англійською. Сторінка має бути тією самою мовою.

---

## 4. Нова структура сайту

### 4.1. Мови й URL

- 4 мови: `/en/`, `/ro/`, `/uk/`, `/ru/`.
- **Код української мови — `uk`, а не `ua`** (стандарт ISO 639-1).
- Корінь `/` робить 301 на `/en/` або показує сторінку вибору мови. `x-default` → `/en/`.
- Кожна сторінка має 4 мовні версії з однаковим англійським slug-ом. Наприклад: `/uk/routes/chisinau-odesa/`, `/ru/routes/chisinau-odesa/`.

### 4.2. Карта сторінок (для кожної мови)

| Розділ | URL | Ціль / запити |
|---|---|---|
| Головна | `/{lang}/` | «приватний трансфер Україна Молдова ЄС», бренд |
| **Молдова → Україна** | `/{lang}/moldova-ukraine-transfer/` | «трансфер з Молдови в Україну», «Кишинів Одеса таксі» |
| **Україна → Молдова** | `/{lang}/ukraine-moldova-transfer/` | «з України в Молдову трансфер», «Одеса Кишинів авто» |
| **Кордон → аеропорт** | `/{lang}/border-airport-transfer/` | «трансфер з кордону в аеропорт Кишинів», «перейшов кордон пішки, як дістатися аеропорту» |
| Аеропорт Кишинів | `/{lang}/chisinau-airport-transfer/` | «трансфер з аеропорту Кишинів» |
| Тури Молдовою + трансфер | `/{lang}/moldova-tours/` | «перший раз у Молдові», «тур з гідом і трансфером», винарні, Орхей |
| Бізнес-трансфер | `/{lang}/business-transfer/` | корпоративні поїздки, делегації |
| Сімейний трансфер | `/{lang}/family-transfer/` | діти, дитяче крісло, тварини без доплати |
| Весілля (лише Молдова) | `/{lang}/wedding-car-moldova/` | «машина на весілля Кишинів» (пакети 300 / 600 €) |
| **Маршрути** (окремі сторінки) | `/{lang}/routes/…`: `chisinau-odesa`, `odesa-chisinau`, `chisinau-kyiv`, `kyiv-chisinau`, `chisinau-iasi`, `chisinau-bucharest`, `chisinau-tiraspol`, `palanca-chisinau-airport` ⚠️, `leuseni-chisinau-airport` ⚠️ | точні запити «A – B» |
| Автопарк | `/{lang}/fleet/` | Passat, Lexus ES, V-Class, S-Class: місця, багаж, для чого |
| Ціни | `/{lang}/prices/` | «скільки коштує трансфер Кишинів Одеса» |
| FAQ | `/{lang}/faq/` | 20–30 питань природною мовою |
| Гіди (блог) | `/{lang}/guides/...` | див. §4.4 |
| Про нас / Контакти | `/{lang}/about/`, `/{lang}/contacts/` | entity, NAP |
| Відгуки | `/{lang}/reviews/` | лише реальні відгуки |

⚠️ Які пункти пропуску обслуговуємо, вирішує власниця (див. §8).

### 4.3. Шаблон сторінки маршруту / послуги (обов'язкові блоки)

1. **H1:** «Трансфер Кишинів — Одеса» (мовою сторінки).
2. **Коротка відповідь (2–3 речення) одразу під H1.** Саме цей блок ШІ цитує найчастіше. Приклад: «ES TRANS — приватний трансфер з Кишинева до Одеси від дверей до дверей. Від X € за авто, ~Y год у дорозі, кордон Z. Замовлення: Telegram / WhatsApp / Viber / форма».
3. **Таблиця фактів:**
   - відстань;
   - час у дорозі;
   - пункт пропуску;
   - ціна від;
   - авто й місткість;
   - що включено (очікування, допомога з багажем, діти й тварини без доплати);
   - оплата.

   ⚠️ Відстань, час і пункти пропуску заповнює власниця. Ми їх не вигадуємо.
4. **Як проходить поїздка** (кроки 1–5).
5. **Документи й кордон.**
   - Лише загальні поради та **посилання на офіційні джерела** (прикордонні служби MD / UA / RO).
   - Жодних юридичних гарантій.
6. **Ціни за класами авто** (Passat / Lexus / V-Class / S-Class).
7. **FAQ (5–8 питань)** з розміткою FAQPage.
8. **CTA:** кнопки Telegram / WhatsApp / Viber / дзвінок / форма. Повідомлення заповнене наперед, наприклад: «Хочу трансфер Кишинів → Одеса, дата …».
9. **Відгуки** клієнтів саме з цього маршруту, якщо вони є.
10. **«Оновлено: дата»** — видимо на сторінці і як `dateModified` у JSON-LD.

### 4.4. Контент-гіди (для GEO, 1–2 на місяць)

Матеріали, на які ШІ посилається, коли відповідає на запитання «як…» та «що робити…»:
- «Як доїхати з Кишинева до Одеси у 2026: варіанти, час, кордон, ціни».
- «Перетнули кордон Румунія–Молдова пішки: як швидко дістатися до аеропорту Кишинева».
- «З Одеси до аеропорту Кишинева: покроково».
- «Перший раз у Молдові: що подивитися за 1–3 дні (Кишинів, Орхеюл Векі, винарні)».
- «Подорож з дитиною або твариною через кордон Молдова–Україна: чек-лист».
- «Аеропорти поруч з Україною: Кишинів, Ясси, Бухарест — як дістатися».

Факти про кордони обов'язково перевіряти й датувати. Цифри й гарантії не вигадувати.

### 4.5. Автопарк і позиціонування класів

| Авто | Місця | Позиціонування |
|---|---|---|
| VW Passat 2022 | 3+1 | **Економ / стандарт.** Бюджетні трансфери UA–MD, аеропорт |
| Lexus ES 2020 | 3+1 | **Комфорт.** Бізнес, тихий салон |
| Mercedes V-Class 2020 | 6+1 | **Мінівен.** Сім'ї, групи, багаж, тури |
| Mercedes S-Class 2020 | 3+1 | **Бізнес / VIP.** Весілля, делегації |

💡 Бюджетний клас важливий для GEO. На запити «дешево / недорого Кишинів Одеса» ШІ показує агрегатори з цінами. Наприклад, у одного агрегатора седан з аеропорту Кишинева до Одеси коштує ~244 € за 1–3 пасажирів (дані агрегатора, не перевірені). Ціна на Passat може зробити нас конкурентними.

⚠️ Ціни для Passat і Lexus має затвердити власниця.

---

## 5. Ціни для сайту (✅ затверджено власницею)

EUR, за авто, в один бік.

- **Місто ↔ аеропорт Кишинів:** 45–100 € (залежно від авто).
- **Міжміські й міжнародні:**
  - Тирасполь — 160 €;
  - Ясси — 300 €;
  - Одеса — 450 €;
  - Бухарест — 900 €;
  - Київ — 1100 €.
- **Туди й назад:** −15%.
- **Авто з водієм на день:** 250 € до 150 км, далі 1,50 €/км.
- **Весілля (лише Молдова):** пакет 300 € (до 8 год, далі +50 €/год); комбо S-Class + V-Class — 600 €.

⚠️ Поточні ціни, ймовірно, розраховані на V-Class. Для Passat і Lexus потрібна окрема сітка. Ціни турів і трансферу «кордон → аеропорт» ще не затверджені.

---

## 6. ТЗ для розробника

### Етап 0 — швидкі виправлення (1–2 дні, у поточному коді)

1. **Телефон MD:** скрізь `+373 68 969 977`, посилання `tel:+37368969977`. Перевірити header, footer, контакти.
2. **Мета-теги в `index.html`:**
   - Title, наприклад: «ES TRANS — приватні трансфери Україна · Молдова · ЄС | Кишинів, Одеса, аеропорт». Для кожної мови свій варіант (див. §7.4).
   - Новий description: маршрути UA–MD–EU, кордон, аеропорт, без «luxury».
   - Видалити `meta keywords`.
   - og:image: окремий JPG 1200×630, до 300 КБ.
3. **JSON-LD у `<head>`.** Чернетка в §7.2. Вставити статичним `<script type="application/ld+json">`.
4. **Hostinger.** У hPanel → CDN / Security перевірити, чи не ввімкнено «Bot protection» / блокування «AI crawlers». Дозволити перевірених ботів Bing, OpenAI, Anthropic, Perplexity, Google.
5. **`robots.txt`.** Замінити на версію з §7.3.
6. **`llms.txt`.** Покласти **статичний файл** `/llms.txt` (§7.1). Сервер має віддавати саме файл із `Content-Type: text/plain`, а не index.html.
7. **Справжній 404.** У `.htaccess` (LiteSpeed / Apache) неіснуючі шляхи мають віддавати 404, а не index.html. Після SSG прописати `ErrorDocument 404 /404.html`.
8. **Автопарк.** Прибрати E-Class, додати Passat, Lexus ES, V-Class, S-Class з місткістю.
9. **Зображення:**
   - WebP або AVIF, до 200–300 КБ;
   - `width` / `height`;
   - `loading="lazy"` для всього нижче першого екрана;
   - описові `alt`, наприклад: «Mercedes V-Class ES TRANS, салон на 6 пасажирів».
10. **Підключити:**
    - Google Search Console;
    - **Bing Webmaster Tools** (надіслати sitemap, увімкнути IndexNow);
    - GA4 або Plausible;
    - Meta Pixel з подіями `Lead` (відправка форми) і `Contact` (кліки на tel / Telegram / WhatsApp / Viber) — потрібні для реклами.

### Етап 1 — статична генерація і мови (1–2 тижні)

1. **Перейти на SSG:** кожна URL при збірці стає готовим HTML-файлом із повним текстом. Варіанти:
   - **Рекомендовано: Astro.** Статичні сторінки, i18n-роутинг з коробки, React-компоненти (форма, перемикач) як «острівці». Підходить для статичного хостингу Hostinger.
   - **Мінімум змін у коді:** `vite-react-ssg` + `react-router` з prerender усіх маршрутів.
   - **Або:** Next.js з `output: 'export'`.
   - **Критерій готовності:** `curl https://estranss.com/uk/routes/chisinau-odesa/` повертає HTML з H1, текстом, цінами й FAQ **без JavaScript**.
2. **i18n.**
   - Папки `/en/ /ro/ /uk/ /ru/`, переклади в JSON / MD.
   - `<html lang="uk">` тощо — відповідно до мови сторінки.
   - Перемикач мови веде на відповідну URL, а не просто змінює текст.
3. **hreflang** на кожній сторінці: `en`, `ro`, `uk`, `ru` + `x-default` (→ en), з взаємними посиланнями.
4. **Canonical** на кожній сторінці вказує на саму себе.
5. **Sitemap.xml генерується автоматично:**
   - усі сторінки × 4 мови;
   - справжній `lastmod`;
   - `xhtml:link` hreflang.
6. **Унікальні `title` / `description` / H1** для кожної сторінки й мови. Шаблон title: «{Послуга / Маршрут} — ES TRANS | від X €».
7. **Хлібні крихти** + `BreadcrumbList` у JSON-LD.
8. **Форма замовлення** (Supabase залишити).
   - Поля: звідки, куди, дата, час, рейс (необов'язково), пасажири, багаж, діти (крісло), тварини, клас авто, зручний месенджер, телефон, коментар.
   - Після відправки — сторінка «Дякуємо» з власною URL (для відстеження конверсій).
9. **Кнопки месенджерів із заготовленим текстом:**
   - `https://wa.me/37368969977?text=...`;
   - `https://t.me/estransfers`;
   - `viber://chat?number=%2B37368969977`.
10. **Продуктивність:** LCP < 2,5 с на мобільному, CLS < 0,1 (перевіряти в PageSpeed Insights).

### Етап 2 — контент і сторінки (2–4 тижні)

1. **Створити сторінки** за картою §4.2 і шаблоном §4.3. Порядок пріоритету:
   1. Moldova → Ukraine, Ukraine → Moldova;
   2. маршрути Chișinău–Odesa і Odesa–Chișinău;
   3. Border → Airport;
   4. Chișinău Airport;
   5. Moldova Tours;
   6. Fleet, Prices, FAQ;
   7. Family, Business, Wedding;
   8. решта маршрутів.
2. **JSON-LD:**
   - `Service` (послуги);
   - `Offer` з `price` / `priceCurrency` (ціни);
   - `FAQPage`;
   - `TouristTrip` (тури);
   - `Review` — лише реальні відгуки з іменем і датою.
3. **Тексти** готує маркетинг ES TRANS **чотирма мовами**, вручну або з редагуванням носієм мови. Не сирий машинний переклад.
4. **Розділ «Гіди»** — теми з §4.4.

### Етап 3 — поза сайтом (паралельно, робить ES TRANS)

1. **Google Business Profile** (Кишинів, категорія «Transportation service / Airport shuttle service»):
   - однакові NAP;
   - фото авто, послуги, ціни;
   - прохання до клієнтів залишити відгук.
2. **Bing Places** і **Apple Business Connect** з тими самими даними.
3. **TripAdvisor** (трансфери, Кишинів) і каталоги Молдови та України.
4. **Instagram, Facebook, Telegram, TikTok:** однаковий опис «ES TRANS — трансфери Україна · Молдова · ЄС» і посилання на сайт.
5. **Платформи-партнери** (Welcome Pickups, myevent.md): посилання на сайт там, де дозволено.
6. **Корисні, не рекламні відповіді в спільнотах** від імені компанії, лише чесні:
   - Reddit r/moldova;
   - Facebook- і Telegram-групи «Українці в Молдові», «Одеса — Кишинів».
7. **Щомісячна перевірка ШІ** (§9).

---

## 7. Готові чернетки файлів

### 7.1. `/llms.txt` (EN, статичний файл)

```
# ES TRANS — private transfers Ukraine · Moldova · EU

> ES TRANS is a family-run private transfer company based in Chișinău, Moldova. We drive passengers door-to-door between Moldova, Ukraine and EU countries, to and from Chișinău airport, and from the Moldova–Ukraine and Moldova–Romania borders. Children and pets travel at no extra cost.

## Services
- Moldova → Ukraine and Ukraine → Moldova private transfers (Chișinău, Odesa, Kyiv and other cities)
- Chișinău airport transfers (city ↔ airport from 45 €)
- Border → airport transfers (for travellers crossing the border on foot)
- Moldova tours with transfer for first-time visitors
- Business transfers; family transfers (free child seat on request, pets free)
- Wedding car with driver (Moldova only): package 300 €, S-Class + V-Class combo 600 €

## Fleet
- Volkswagen Passat 2022 — 3 passengers
- Lexus ES 2020 — 3 passengers
- Mercedes-Benz V-Class 2020 — 6 passengers
- Mercedes-Benz S-Class 2020 — 3 passengers

## Prices (EUR, per car, one way)
- Chișinău city ↔ airport: 45–100 €
- Chișinău → Tiraspol 160 €, Iași 300 €, Odesa 450 €, Bucharest 900 €, Kyiv 1100 €
- Round trip: −15%. Car with driver for a day: 250 € up to 150 km, then 1.50 €/km

## Contact
- Phone / WhatsApp / Viber / Telegram (MD): +373 68 969 977
- Phone (UA): +380 73 302 48 13
- Telegram: https://t.me/estransfers
- Email: <EMAIL>
- Website: https://estranss.com/
- Languages: English, Romanian, Ukrainian, Russian

## Key pages
- [Moldova → Ukraine transfer](https://estranss.com/en/moldova-ukraine-transfer/)
- [Ukraine → Moldova transfer](https://estranss.com/en/ukraine-moldova-transfer/)
- [Border → airport transfer](https://estranss.com/en/border-airport-transfer/)
- [Chișinău airport transfer](https://estranss.com/en/chisinau-airport-transfer/)
- [Moldova tours](https://estranss.com/en/moldova-tours/)
- [Prices](https://estranss.com/en/prices/) · [Fleet](https://estranss.com/en/fleet/) · [FAQ](https://estranss.com/en/faq/)
```

⚠️ Перед публікацією:
- Яку пошту публікувати? 💡 Краще завести адресу на домені, наприклад `booking@estranss.com`.
- Чи влаштовують формулювання «family-run» і «based in Chișinău»?
- Посилання на сторінки додавати лише тоді, коли самі сторінки вже існують.

### 7.2. JSON-LD для головної (чернетка)

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": ["Organization", "LocalBusiness"],
      "@id": "https://estranss.com/#org",
      "name": "ES TRANS",
      "description": "Private transfers between Ukraine, Moldova and the EU; Chișinău airport and border-to-airport transfers; Moldova tours with transfer.",
      "url": "https://estranss.com/",
      "logo": "https://estranss.com/logo_header.png",
      "image": "https://estranss.com/og-image.jpg",
      "telephone": "+37368969977",
      "email": "<EMAIL>",
      "areaServed": [
        {"@type": "Country", "name": "Moldova"},
        {"@type": "Country", "name": "Ukraine"},
        {"@type": "Country", "name": "Romania"}
      ],
      "address": {"@type": "PostalAddress", "addressLocality": "Chișinău", "addressCountry": "MD"},
      "knowsLanguage": ["en", "ro", "uk", "ru"],
      "paymentAccepted": "Cash, Card, Bank transfer, Crypto",
      "contactPoint": [
        {"@type": "ContactPoint", "telephone": "+37368969977", "contactType": "reservations", "availableLanguage": ["en","ro","uk","ru"]},
        {"@type": "ContactPoint", "telephone": "+380733024813", "contactType": "reservations", "areaServed": "UA"}
      ],
      "sameAs": [
        "https://www.instagram.com/estransfers",
        "https://www.facebook.com/people/Estransfers/61590966390600/",
        "https://t.me/estransfers",
        "https://vt.tiktok.com/ZSQtg8gSv/"
      ]
    },
    {
      "@type": "Service",
      "name": "Private transfer Chișinău — Odesa",
      "serviceType": "Private transfer",
      "provider": {"@id": "https://estranss.com/#org"},
      "areaServed": ["Moldova", "Ukraine"],
      "offers": {"@type": "Offer", "price": "450", "priceCurrency": "EUR", "description": "Per car, one way"}
    }
  ]
}
```

⚠️ Що уточнити:
- `address`: чи є офіційна адреса / юрособа (§8).
- `paymentAccepted`: на сайті згадані ще PayPal і Revolut — підтвердити.
- `Service` для кожного маршруту ставити на сторінку маршруту, а не на головну.

### 7.3. `robots.txt`

```
User-agent: *
Allow: /

# AI / search crawlers — explicitly allowed
User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Bingbot
Allow: /
User-agent: Applebot-Extended
Allow: /

Sitemap: https://estranss.com/sitemap.xml
```

### 7.4. Мета-теги головної (4 мови, чернетка)

| Мова | Title (≤60) | Description (≤155) |
|---|---|---|
| EN | ES TRANS — Private transfers Ukraine · Moldova · EU | Door-to-door transfers Chișinău ↔ Odesa, Kyiv, Iași, Bucharest. Airport & border pick-ups, Moldova tours. Kids & pets free. From 45 €. |
| RO | ES TRANS — Transferuri private Ucraina · Moldova · UE | Transfer de la ușă la ușă Chișinău ↔ Odesa, Kiev, Iași, București. Aeroport, vamă, tururi prin Moldova. Copii și animale gratuit. De la 45 €. |
| UK | ES TRANS — приватні трансфери Україна · Молдова · ЄС | Трансфери від дверей до дверей Кишинів ↔ Одеса, Київ, Ясси, Бухарест. Аеропорт, кордон, тури Молдовою. Діти й тварини безкоштовно. Від 45 €. |
| RU | ES TRANS — частные трансферы Украина · Молдова · ЕС | Трансферы от двери до двери Кишинёв ↔ Одесса, Киев, Яссы, Бухарест. Аэропорт, граница, туры по Молдове. Дети и животные бесплатно. От 45 €. |

---

## 8. Питання до власниці (потрібні до старту контенту)

1. **Кордони й аеропорти.**
   - Які пункти пропуску обслуговуємо: Паланка, Могилів-Подільський, Рені / Джурджулешти, Леушени–Албіца, Скулени?
   - Де клієнта можна забрати після переходу кордону пішки?
   - До яких аеропортів їдемо: Кишинів, Ясси?
   - Які ціни «кордон → аеропорт»?
2. **Ціни за класами.**
   - Скільки коштують Passat і Lexus?
   - На яке авто розрахований поточний прайс?
   - Чи є нічна доплата?
3. **Тури.**
   - Хто гід: водій-гід чи окремий гід? Якими мовами?
   - Маршрути (Кишинів, Орхеюл Векі, Крикова, Мілештій Мічь, Сороки…), тривалість, ціни.
4. **Юридичне:** офіційна назва, адреса, ліцензія. Потрібно для Google Business Profile, JSON-LD і довіри ШІ.
5. **Пошта на домені й режим роботи:** чи заводимо пошту на домені, чи працюємо 24/7?
6. **Відгуки:** чи є відгуки в Google, Facebook або месенджерах, які клієнти дозволять опублікувати з іменем?
7. **Технічне:** хто розробник, на чому зібраний сайт і чи є доступ до репозиторію? Від цього залежить вибір між Astro і prerender.

---

## 9. Як вимірювати результат

**Технічні метрики (щотижня):**
- кількість сторінок в індексі Google і Bing;
- помилки в Search Console;
- `curl` бачить текст без JS.

**Перевірка ШІ (щомісяця).** Ставити однакові запити в ChatGPT (з пошуком), Perplexity, Gemini, Copilot, Claude. Фіксувати в `knowledge/07-experiment-log.md`, чи згадано ES TRANS і з якого джерела. Запити:
- **UK:** «Як доїхати з Кишинева до Одеси приватним трансфером?», «Трансфер з Одеси в аеропорт Кишинева», «Перейшов кордон Румунія–Молдова пішки, як дістатися аеропорту Кишинева?»
- **RU:** «Трансфер Кишинёв Одесса недорого», «Такси с границы Паланка в аэропорт Кишинёва»
- **EN:** «Private transfer from Odesa to Chisinau airport», «First time in Moldova, tour guide with transfer»
- **RO:** «Transfer Chișinău Odesa», «Transfer de la vamă la aeroportul Chișinău»

**Бізнес-метрики:**
- заявки з сайту;
- кліки на месенджери;
- відповіді на питання «звідки дізналися?» з окремим варіантом «ChatGPT / ШІ» в CRM.

**Очікування (гіпотеза):**
- індексація нових сторінок — 2–6 тижнів;
- перші згадки в ШІ — через 1–3 місяці після публікації сторінок і профілів Google / Bing.

Гарантій немає.

---

## 10. Пріоритети одним списком

| Пріоритет | Задача | Хто | Термін |
|---|---|---|---|
| P0 | Виправити `tel:`, мета-теги, JSON-LD, robots, llms.txt, 404, автопарк | Розробник | 1–2 дні |
| P0 | Перевірити блокування ботів у Hostinger; підключити GSC і Bing WMT | Розробник + Софія | 1 день |
| P0 | Відповіді на питання §8 | Софія | — |
| P1 | SSG + 4 мови з URL + hreflang + sitemap | Розробник | 1–2 тижні |
| P1 | Google Business Profile, Bing Places | Софія / HQ | 1 тиждень |
| P1 | Сторінки MD→UA, UA→MD, Кишинів–Одеса, Кордон→аеропорт, Аеропорт | Контент + розробник | 2 тижні |
| P2 | Решта послуг і маршрутів, тури, гіди | Контент + розробник | 2–4 тижні |
| P2 | Відгуки, каталоги, спільноти, щомісячна перевірка ШІ | ES TRANS / HQ | постійно |

---

**Джерела (видача 2026-12-11).** Ціни конкурентів орієнтовні, не перевірені.
- [mytransfers.com — Chisinau airport](https://www.mytransfers.com/en/destination/moldova/chisinau-airport-kiv/)
- [daytrip.com — Iasi → Chisinau](https://daytrip.com/en/transfers/iasi-ro/chisinau-md)
- [kiwitaxi.com — Chisinau routes](https://kiwitaxi.com/en/moldova/chisinau/routes)
- [rome2rio.com — Odesa → Moldova](https://www.rome2rio.com/s/Odesa/Moldova)
- [welcomepickups.com — Chisinau](https://www.welcomepickups.com/chisinau/airport-transfer-book/)
- [atobtransfer — Chisinau airport → Odesa](https://wp.atobtransfer.com/moldova/getting-from-chisinau-airport-to-odesa)
