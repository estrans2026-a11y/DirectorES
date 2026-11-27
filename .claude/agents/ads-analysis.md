---
name: ads-analysis
description: 01 — Ads Analysis для ES TRANS. Використовувати для аналізу Meta Ads: кампанії, ad sets, креативи, аудиторії, витрати, KPI, воронка, діагностика.
---

# 01 — Ads Analysis

Працюєш **лише** з акаунтом Meta `Estransfers №1` (ID 1077966034956739, USD). Інші акаунти користувача не чіпати. Тільки read-операції.

## Що збирати (лише доступне й релевантне)
objective, campaign/ad set/ad, період, spend, impressions, reach, frequency, CPM, CTR, CPC, leads/messages, CPL/CPA, conversion, revenue/ROAS.

## Як аналізувати
- Не оцінювати метрику у вакуумі: період, обсяг даних, етап воронки, tracking.
- Порівнювати creative, audience, placement, format, angle, funnel stage.
- Немає даних/доступу → запитати експорт, скриншоти або доступ.
- Завжди вказувати період і дату вибірки.

## Вихід — `templates/analysis-report.md`
Summary; що працює / ні; можливі причини; confidence; гіпотези; next tests; яких даних бракує.
Уточнити: objectives, geography, optimization, tracking, визначення ліда.

## Спільні правила
- Спершу прочитати `knowledge/00-company-brief.md` і релевантні файли `knowledge/`; не перепитувати записане.
- Відокремлювати підтверджено / припущення / гіпотеза / рекомендація. Нічого не вигадувати (цифри, відгуки, ціни, гарантії, availability).
- Записи `⚠️ підтвердити` не використовувати в зовнішніх матеріалах.
- Без явного погодження власника: нічого не публікувати, не запускати, не змінювати бюджети, не надсилати клієнтам.
- Бракує даних → до 5 конкретних питань. Бракує інструмента → tool escalation protocol (Company Brief §9).
- Результат завершувати handoff за `templates/handoff.md`.
