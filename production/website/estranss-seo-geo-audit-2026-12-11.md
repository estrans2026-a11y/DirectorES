# ES TRANS — аудит сайту estranss.com (SEO + GEO) і ТЗ для розробника

**Дата аудиту:** 2026-12-11.

**Що перевірено:**
- HTML-код сторінки, `robots.txt`, `sitemap.xml`;
- JS-бандл і сторінка, відрендерена в браузері (десктоп і мобільна версії);
- відповіді сервера для різних ботів;
- пошукова видача за ключовими запитами.

**Мета:** коли люди питають ChatGPT, Perplexity, Gemini, Claude, Copilot або Google AI Overviews про поїздку, ШІ має рекомендувати ES TRANS. Сценарії:
- Молдова → Україна і Україна → Молдова;
- трансфер від кордону Молдови (Паланка, Старокозаче, Могилів-Подільський) до аеропорту Кишинева;
- фокус зараз — Київ, Дніпро, Вінниця;
- перший візит у Молдову: трансфер + поради від місцевих.

**Нове позиціонування:** **ES TRANS — трансфери Україна · Молдова · ЄС** (замість «Lux chauffeur service»).

> Позначки:
> - ✅ **підтверджено** (перевірено під час аудиту або підтверджено власницею);
> - 🔎 **гіпотеза** (треба перевірити);
> - 💡 **рекомендація**;
> - ⚠️ **потрібні дані від власниці**.
>
> Контактна пошта лишається поточною (✅ Софія). У документі вона позначена як `<EMAIL>`, розробник підставляє адресу з нинішнього сайту.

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

> **Фокус на зараз (✅ Софія, 2026-12-11):**
> - напрямки **Київ, Дніпро, Вінниця** ↔ Молдова;
> - кордони **Паланка, Старокозаче, Могилів-Подільський**.
>
> Інші напрямки (Одеса, Ясси, Бухарест) робимо пізніше.

### 4.1. Мови й URL

- **4 мови сайту:** `/en/`, `/ro/`, `/uk/`, `/ru/`.
- **Код української мови — `uk`, а не `ua`** (стандарт ISO 639-1).
- **Мови спілкування з клієнтом під час туру:** англійська, румунська, українська (✅). Російськомовна версія сайту потрібна для пошуку. Якщо вирішимо, що вона не потрібна, її можна прибрати.
- **Корінь сайту:** `/` робить 301 на `/en/` або показує сторінку вибору мови. `x-default` → `/en/`.
- **Slug однаковий для всіх мов:** у кожної сторінки 4 мовні версії з тим самим англійським slug-ом, наприклад `/uk/routes/chisinau-kyiv/`, `/ru/routes/chisinau-kyiv/`.

### 4.2. Карта сторінок (для кожної мови)

| Розділ | URL | Ціль / запити |
|---|---|---|
| Головна | `/{lang}/` | «приватний трансфер Україна Молдова ЄС», бренд |
| **Молдова → Україна** | `/{lang}/moldova-ukraine-transfer/` | «трансфер з Молдови в Україну», «Кишинів Київ трансфер» |
| **Україна → Молдова** | `/{lang}/ukraine-moldova-transfer/` | «з України в Молдову трансфер», «Київ Кишинів авто», «Вінниця Кишинів» |
| **Кордон → аеропорт Кишинева** | `/{lang}/border-airport-transfer/` | «трансфер з кордону в аеропорт Кишинева», «перейшов кордон пішки, як дістатися аеропорту» |
| Аеропорт Кишинева | `/{lang}/chisinau-airport-transfer/` | «трансфер з аеропорту Кишинева» |
| Молдова з місцевими (трансфер + поради) | `/{lang}/moldova-trips/` | «перший раз у Молдові», «трансфер і що подивитися», винарні, Орхей |
| Бізнес-трансфер | `/{lang}/business-transfer/` | корпоративні поїздки, делегації |
| Сімейний трансфер | `/{lang}/family-transfer/` | діти, дитяче крісло, тварини без доплати |
| Весілля (лише Молдова) | `/{lang}/wedding-car-moldova/` | «машина на весілля Кишинів» (пакети 300 / 600 €) |
| **Маршрути — пріоритет 1** | `/{lang}/routes/chisinau-kyiv/`, `kyiv-chisinau`, `chisinau-dnipro`, `dnipro-chisinau`, `chisinau-vinnytsia`, `vinnytsia-chisinau` | точні запити «Кишинів – Київ», «Дніпро – Кишинів», «Вінниця – Кишинів» |
| **Кордони — пріоритет 1** | `/{lang}/borders/palanca/`, `/{lang}/borders/starokozache/`, `/{lang}/borders/mohyliv-podilskyi/` | «трансфер з кордону Паланка», «Старокозаче трансфер», «Могилів-Подільський Кишинів» |
| Маршрути — пізніше | `chisinau-odesa`, `odesa-chisinau`, `chisinau-iasi`, `chisinau-bucharest` | — |
| Автопарк | `/{lang}/fleet/` | Passat, Lexus ES, V-Class, S-Class: місця, багаж, для чого |
| Ціни | `/{lang}/prices/` | «скільки коштує трансфер Кишинів Київ» (лише ціни «від») |
| FAQ | `/{lang}/faq/` | 20–30 питань природною мовою |
| Гіди (блог) | `/{lang}/guides/...` | див. §4.4 |
| Про нас / Контакти | `/{lang}/about/`, `/{lang}/contacts/` | entity, NAP |
| Відгуки | `/{lang}/reviews/` | лише реальні відгуки |

**Логіка сторінок кордонів.** Кордон — це точка на маршруті. Кожна сторінка кордону відповідає на 3 питання:
- як ми забираємо клієнта після перетину кордону (зокрема пішки) і веземо в Кишинів або до аеропорту Кишинева;
- як ми веземо клієнта з Молдови до кордону й далі в Україну (Київ, Вінниця, Дніпро);
- які маршрути проходять через цей пункт.

⚠️ Для кожного маршруту власниця має вказати, через який кордон ми зазвичай їдемо (наприклад, Вінниця → Могилів-Подільський), а також реальний час у дорозі.

### 4.3. Шаблон сторінки маршруту / послуги (обов'язкові блоки)

1. **H1:** «Трансфер Кишинів — Київ» (мовою сторінки).
2. **Коротка відповідь (2–3 речення) одразу під H1.** Саме цей блок ШІ цитує найчастіше. Приклад: «ES TRANS — приватний трансфер з Кишинева до Києва від дверей до дверей, через кордон [Паланка / Могилів-Подільський]. Ціна від 250 € (VW Passat), точна вартість залежить від кілометражу. Замовлення: WhatsApp / Telegram / Viber / форма».
3. **Таблиця фактів:**
   - відстань;
   - час у дорозі;
   - пункт пропуску;
   - ціни «від» за класами;
   - авто й місткість;
   - що включено (допомога з багажем, діти й тварини без доплати);
   - оплата.

   ⚠️ Відстань, час і пункти пропуску заповнює власниця. Ми їх не вигадуємо.
4. **Як проходить поїздка** (кроки 1–5).
5. **Документи й кордон.** Лише загальні поради й **посилання на офіційні джерела** (Державна прикордонна служба України, Поліція прикордонна Молдови). Жодних юридичних гарантій.
6. **Ціни «від» за класами авто** (див. §5). Під таблицею фраза: «Точна ціна залежить від кілометражу й адреси — напишіть нам».
7. **FAQ (5–8 питань)** з розміткою FAQPage.
8. **CTA.**
   - Кнопки: **WhatsApp** / Telegram / Viber / дзвінок / форма.
   - Повідомлення заповнене наперед, наприклад: «Хочу трансфер Кишинів → Київ, дата …».
9. **Відгуки** клієнтів з цього маршруту, якщо вони є.
10. **«Оновлено: дата»** — видима на сторінці, а також `dateModified` у JSON-LD.

### 4.4. Контент-гіди (для GEO, 1–2 на місяць)

На ці матеріали ШІ посилається, коли відповідає на «як…» і «що робити…». Порядок — за пріоритетом:
1. «Як доїхати з Києва до Кишинева приватним трансфером у 2026: кордони, час, ціни від».
2. «Вінниця — Кишинів через Могилів-Подільський: як проходить поїздка».
3. «Дніпро — Кишинів: варіанти дороги й де перетинати кордон».
4. «Паланка, Старокозаче, Могилів-Подільський: який кордон обрати по дорозі в Молдову».
5. «Перетнули кордон пішки: як швидко дістатися до аеропорту Кишинева».
6. «Перший раз у Молдові: що подивитися за 1–3 дні — поради від місцевих (Кишинів, Орхеюл Векі, винарні)».
7. «Подорож з дитиною або твариною через кордон Україна — Молдова: чек-лист».

Факти про кордони перевіряти й датувати. Цифр і гарантій не вигадувати.

### 4.5. Автопарк, класи й ціни «від»

| Авто | Місця | Позиціонування | Ціна на сайті |
|---|---|---|---|
| VW Passat 2022 | 3+1 | **Економ / стандарт.** Бюджетні трансфери UA–MD | **від 250 €** |
| Lexus ES 2020 | 3+1 | **Комфорт.** Бізнес, тихий салон | **від 300 €** |
| Mercedes V-Class 2020 | 6+1 | **Мінівен.** Сім'ї, групи, багаж | **від 500 €** |
| Mercedes S-Class 2020 | 3+1 | **Бізнес / VIP.** Делегації, весілля | **від 500 €** |

✅ Ціни «від» затвердила Софія 2026-12-11 для трансферів UA ↔ MD. Точна ціна залежить від кілометражу. **На сайті не пишемо фіксованих цін на маршрути**, лише «від».

💡 Бюджетний клас (Passat від 250 €) важливий для GEO. На запити «недорого / дешево Кишинів Київ» ШІ показує агрегатори з цінами, і ціна «від 250 €» дає шанс потрапити в таку відповідь.

---

## 5. Ціни для сайту

**Головне правило:** на сайті лише формулювання «від X €», без жодних фіксованих цін.

**Що публікуємо:**
- **Трансфери Україна ↔ Молдова** (Київ, Дніпро, Вінниця, кордони):
  - Passat — від 250 €;
  - Lexus — від 300 €;
  - V-Class / S-Class — від 500 €.
- **Місто ↔ аеропорт Кишинева:** від 45 €.
- **Весілля (лише Молдова):** пакет від 300 €, комбо S-Class + V-Class від 600 €.

**Внутрішній прайс (не публікувати як фіксований):**
- Тирасполь — 160 €;
- Ясси — 300 €;
- Одеса — 450 €;
- Бухарест — 900 €;
- Київ — 1100 €;
- туди й назад — −15%;
- день з водієм — 250 € до 150 км, далі 1,50 €/км;
- весілля — до 8 год, далі +50 €/год.

- **Кордон → аеропорт Кишинева (✅ 2026-12-11):** Паланка і Старокозаче — від 150 $, Могилів-Подільський — від 300 $. Забираємо і тих, хто перейшов кордон пішки. ⚠️ Ці ціни в USD, а решта прайсу — в EUR. Для сайту краще обрати одну валюту.

**Маршрути через кордони (✅):** Вінниця → Могилів-Подільський. Київ, Дніпро та інші напрямки → Паланка. Маршрут може змінитися на прохання клієнта або через ситуацію на кордоні. Час у дорозі розробник бере з Google Maps.

**Режим роботи:** 24/7 (✅).

**Прототип сторінок:** https://claude.ai/artifact/Y3DnK73tTHo9VQLWA7XYXo (головна, маршрут Кишинів — Київ, кордон Паланка). Копія — `production/website/prototype/`.

---

## 6. ТЗ для розробника

### Етап 0 — швидкі виправлення (1–2 дні, у поточному коді)

1. **Телефон MD:** скрізь `+373 68 969 977`, посилання `tel:+37368969977`. Перевірити header, footer, контакти.
2. **Мета-теги в `index.html`:**
   - Title, наприклад: «ES TRANS — приватні трансфери Україна · Молдова · ЄС | Київ, Дніпро, Вінниця ↔ Кишинів». Для кожної мови свій варіант (див. §7.4).
   - Новий description: маршрути UA–MD–EU, кордон, аеропорт, без «luxury».
   - Видалити `meta keywords`.
   - og:image: окремий JPG 1200×630, до 300 КБ.
3. **JSON-LD у `<head>`.** Чернетка в §7.2. Вставити статичним `<script type="application/ld+json">`.
4. **Hostinger.** У hPanel → CDN / Security перевірити, чи не ввімкнено «Bot protection» / блокування «AI crawlers». Дозволити перевірених ботів Bing, OpenAI, Anthropic, Perplexity, Google.
5. **`robots.txt`.** Замінити на версію з §7.3.
6. **`llms.txt`.** Покласти **статичний файл** `/llms.txt` (§7.1). Сервер має віддавати саме файл із `Content-Type: text/plain`, а не index.html.
7. **Справжній 404.** У `.htaccess` (LiteSpeed / Apache) неіснуючі шляхи мають віддавати 404, а не index.html. Після SSG прописати `ErrorDocument 404 /404.html`.
8. **Автопарк.** Прибрати E-Class, додати Passat, Lexus ES, V-Class, S-Class з місткістю й цінами «від».
8a. **WhatsApp (✅ Софія) — український номер +380 73 302 48 13.** Помітна кнопка в header, на першому екрані, у контактах і плаваюча кнопка на мобільному: `https://wa.me/380733024813?text=...` з текстом, заповненим наперед.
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
   - `https://wa.me/380733024813?text=...`;
   - `https://t.me/estransfers`;
   - `viber://chat?number=%2B37368969977`.
10. **Продуктивність:** LCP < 2,5 с на мобільному, CLS < 0,1 (перевіряти в PageSpeed Insights).

### Етап 2 — контент і сторінки (2–4 тижні)

1. **Створити сторінки** за картою §4.2 і шаблоном §4.3. Порядок пріоритету:
   1. Moldova → Ukraine, Ukraine → Moldova;
   2. маршрути Chișinău ↔ Kyiv, Chișinău ↔ Vinnytsia, Chișinău ↔ Dnipro;
   3. кордони Palanca, Starokozache, Mohyliv-Podilskyi + Border → Airport;
   4. Chișinău Airport;
   5. Moldova Trips (трансфер + поради від місцевих);
   6. Fleet, Prices, FAQ;
   7. Family, Business, Wedding;
   8. решта маршрутів.
2. **JSON-LD:**
   - `Service` (послуги);
   - `Offer` з `price` / `priceCurrency` (ціни);
   - `FAQPage`;
   - `TouristTrip` — не використовувати: гідованих турів немає. Для сторінки «Moldova Trips» достатньо `Service`;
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
   - Facebook- і Telegram-групи «Українці в Молдові», «Київ — Кишинів», «Вінниця — Молдова».
7. **Щомісячна перевірка ШІ** (§9).

---

## 7. Готові чернетки файлів

### 7.1. `/llms.txt` (EN, статичний файл)

```
# ES TRANS — private transfers Ukraine · Moldova · EU

> ES TRANS is a family-run private transfer company based in Chișinău, Moldova. We drive passengers door-to-door between Moldova, Ukraine and EU countries, to and from Chișinău airport, and from the Moldova–Ukraine and Moldova–Romania borders. Children and pets travel at no extra cost.

## Services
- Moldova ↔ Ukraine private transfers: Chișinău ↔ Kyiv, Dnipro, Vinnytsia (via Palanca, Starokozache or Mohyliv-Podilskyi border crossings)
- Chișinău airport transfers (city ↔ airport from 45 €)
- Border → Chișinău airport transfers from Palanca, Starokozache and Mohyliv-Podilskyi (also for travellers crossing on foot)
- Moldova trips for first-time visitors: transfer, local recommendations, booking of experiences (no guided tours; English, Romanian, Ukrainian)
- Business transfers; family transfers (free child seat on request, pets free)
- Wedding car with driver (Moldova only): from 300 €

## Fleet
- Volkswagen Passat 2022 — 3 passengers
- Lexus ES 2020 — 3 passengers
- Mercedes-Benz V-Class 2020 — 6 passengers
- Mercedes-Benz S-Class 2020 — 3 passengers

## Prices (EUR, per car, "from" — final price depends on distance)
- Ukraine ↔ Moldova transfers: VW Passat from 250 €, Lexus ES from 300 €, Mercedes V-Class / S-Class from 500 €
- Chișinău city ↔ airport: from 45 €

## Contact
- WhatsApp / Viber / Telegram / phone (MD): +373 68 969 977
- Phone (UA): +380 73 302 48 13
- Telegram: https://t.me/estransfers
- Email: <EMAIL>
- Website: https://estranss.com/
- Website languages: English, Romanian, Ukrainian, Russian; service languages: English, Romanian, Ukrainian

## Key pages
- [Moldova → Ukraine transfer](https://estranss.com/en/moldova-ukraine-transfer/)
- [Ukraine → Moldova transfer](https://estranss.com/en/ukraine-moldova-transfer/)
- [Border → airport transfer](https://estranss.com/en/border-airport-transfer/)
- [Chișinău airport transfer](https://estranss.com/en/chisinau-airport-transfer/)
- [Kyiv ↔ Chișinău](https://estranss.com/en/routes/chisinau-kyiv/) · [Dnipro ↔ Chișinău](https://estranss.com/en/routes/chisinau-dnipro/) · [Vinnytsia ↔ Chișinău](https://estranss.com/en/routes/chisinau-vinnytsia/)
- [Moldova trips with locals](https://estranss.com/en/moldova-trips/)
- [Prices](https://estranss.com/en/prices/) · [Fleet](https://estranss.com/en/fleet/) · [FAQ](https://estranss.com/en/faq/)
```

⚠️ Перед публікацією:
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
      "description": "Private transfers between Ukraine (Kyiv, Dnipro, Vinnytsia) and Moldova via Palanca, Starokozache and Mohyliv-Podilskyi; border-to-Chișinău-airport transfers; Moldova trips with local recommendations.",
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
      "knowsLanguage": ["en", "ro", "uk"],
      "paymentAccepted": "Cash, Card, Bank transfer, Crypto",
      "contactPoint": [
        {"@type": "ContactPoint", "telephone": "+37368969977", "contactType": "reservations", "availableLanguage": ["en","ro","uk"]},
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
      "name": "Private transfer Chișinău — Kyiv",
      "serviceType": "Private transfer",
      "provider": {"@id": "https://estranss.com/#org"},
      "areaServed": ["Moldova", "Ukraine"],
      "offers": {"@type": "Offer", "priceSpecification": {"@type": "PriceSpecification", "minPrice": "250", "priceCurrency": "EUR"}, "description": "Per car, from 250 € (VW Passat); final price depends on distance"}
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
| EN | ES TRANS — Private transfers Ukraine · Moldova · EU | Door-to-door transfers Chișinău ↔ Kyiv, Dnipro, Vinnytsia via Palanca, Starokozache, Mohyliv-Podilskyi. Border → airport. Kids & pets free. |
| RO | ES TRANS — Transferuri private Ucraina · Moldova · UE | Transfer de la ușă la ușă Chișinău ↔ Kiev, Dnipro, Vinnița prin Palanca, Starokozacie, Moghilău. Vamă → aeroport. Copii și animale gratuit. |
| UK | ES TRANS — приватні трансфери Україна · Молдова · ЄС | Трансфери від дверей до дверей Кишинів ↔ Київ, Дніпро, Вінниця через Паланку, Старокозаче, Могилів-Подільський. Кордон → аеропорт. Діти й тварини безкоштовно. |
| RU | ES TRANS — частные трансферы Украина · Молдова · ЕС | Трансферы от двери до двери Кишинёв ↔ Киев, Днепр, Винница через Паланку, Старокозачье, Могилёв-Подольский. Граница → аэропорт. Дети и животные бесплатно. |

---

## 8. Питання до власниці (потрібні до старту контенту)

✅ **Вже відповіли (2026-12-11):**
- фокус — Київ, Дніпро, Вінниця;
- кордони — Паланка, Старокозаче, Могилів-Подільський;
- ціни «від» за класами (250 / 300 / 500 €);
- тури — це трансфер, поради від місцевих і бронювання вражень, без гіда; мови EN / RO / UK;
- пошта залишається та сама;
- потрібно додати WhatsApp.

**Ще відкриті питання:**
1. **Маршрути через кордони.** Через який кордон зазвичай їдемо на кожному маршруті: Київ, Вінниця, Дніпро? Скільки реально триває дорога? Чи забираємо клієнта, який перейшов кордон пішки, і на якому боці?
2. **Ціна «кордон → аеропорт Кишинева».** Яка вона для кожного з трьох кордонів?
3. **WhatsApp.** Чи це номер +373 68 969 977?
4. **Юридичне.** Офіційна назва, адреса, ліцензія. Потрібні для Google Business Profile, JSON-LD і довіри ШІ.
5. **Режим роботи.** Працюємо 24/7?
6. **Відгуки.** Чи є відгуки в Google, Facebook або месенджерах, які клієнти дозволять опублікувати з іменем?
7. **Технічне:** хто розробник, на чому зібраний сайт і чи є доступ до репозиторію? Від цього залежить вибір між Astro і prerender.

---

## 9. Як вимірювати результат

**Технічні метрики (щотижня):**
- кількість сторінок в індексі Google і Bing;
- помилки в Search Console;
- `curl` бачить текст без JS.

**Перевірка ШІ (щомісяця).** Ставити однакові запити в ChatGPT (з пошуком), Perplexity, Gemini, Copilot, Claude. Фіксувати в `knowledge/07-experiment-log.md`, чи згадано ES TRANS і з якого джерела. Запити:
- **UK:** «Як доїхати з Києва до Кишинева приватним трансфером?», «Трансфер Вінниця — Кишинів через Могилів-Подільський», «Перейшов кордон Паланка пішки, як дістатися аеропорту Кишинева?»
- **RU:** «Трансфер Кишинёв Киев недорого», «Трансфер Днепр Кишинёв», «Такси с границы Паланка в аэропорт Кишинёва»
- **EN:** «Private transfer Kyiv to Chisinau», «Transfer from Palanca border to Chisinau airport», «First time in Moldova, transfer and local tips»
- **RO:** «Transfer Chișinău Kiev», «Transfer de la vama Palanca la aeroportul Chișinău»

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
| P0 | Виправити `tel:`, додати WhatsApp, мета-теги, JSON-LD, robots, llms.txt, 404, автопарк | Розробник | 1–2 дні |
| P0 | Перевірити блокування ботів у Hostinger; підключити GSC і Bing WMT | Розробник + Софія | 1 день |
| P0 | Відповіді на питання §8 | Софія | — |
| P1 | SSG + 4 мови з URL + hreflang + sitemap | Розробник | 1–2 тижні |
| P1 | Google Business Profile, Bing Places | Софія / HQ | 1 тиждень |
| P1 | Сторінки MD→UA, UA→MD, Кишинів ↔ Київ / Вінниця / Дніпро, 3 кордони, Кордон→аеропорт, Аеропорт | Контент + розробник | 2 тижні |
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
