# Як розгорнути структуру ES TRANS у Claude (claude.ai Projects)

Структура з брифу (розділ 7) вже працює в цьому репозиторії, у Claude Code:
- `CLAUDE.md` — **00 HQ / Координатор**;
- `.claude/agents/*.md` — **01–06**;
- `knowledge/` — **Master Knowledge Base**.

Нижче — як продублювати її в claude.ai, щоб працювати з телефона чи браузера звичайними чатами. Створювати Projects і чати може лише власник акаунта: у Claude немає інструмента, щоб зробити це за вас.

## Крок 1. Створити Project
claude.ai → **Projects** → **Create project** → назва `ES TRANS`.

## Крок 2. Project instructions
**Set project instructions** → вставити вміст файлу `CLAUDE.md`.

## Крок 3. Project knowledge
**Add content** → завантажити файли:
- `knowledge/00-company-brief.md` … `knowledge/10-open-questions.md`;
- `reports/2026-11-27-baseline-audit.md`;
- `drafts/2026-12-holiday-campaign.md`;
- файли з `templates/`.

Після кожного оновлення бази знань заміняти змінені файли.

## Крок 4. Підключити інтеграції
Settings → **Connectors** → увімкнути **Meta Ads** і **Google Drive** для чатів проєкту.

## Крок 5. Створити 7 чатів
Нові чати створювати всередині Project. Перше повідомлення кожного чату — вміст відповідного файлу.

| Назва чату | Перше повідомлення (вставити вміст) |
|---|---|
| 00 — HQ / Координатор | «Ти — 00 HQ. Працюй за Project instructions.» |
| 01 — Ads Analysis | `.claude/agents/ads-analysis.md` |
| 02 — Ads Strategy & Drafts | `.claude/agents/ads-strategy.md` |
| 03 — Social Media | `.claude/agents/social-media.md` |
| 04 — Design | `.claude/agents/design.md` |
| 05 — Video Editing | `.claude/agents/video-editing.md` |
| 06 — Performance Review | `.claude/agents/performance-review.md` |

Блок між `---` на початку файлу можна не копіювати.

## Крок 6. Handoff між чатами
Чати в claude.ai **не бачать один одного**. Тому:
1. Кожен чат закінчує роботу блоком за `templates/handoff.md`.
2. Ви копіюєте цей блок у наступний чат.
3. Важливі рішення додаєте в Project knowledge (`08-decision-log.md`).

## Різниця з Claude Code (цей репозиторій)
| | claude.ai Project | Claude Code (цей репо) |
|---|---|---|
| Передача між агентами | вручну, копіюванням | HQ сам викликає агентів |
| Оновлення бази знань | вручну, завантаженням файлів | автоматично, з комітами в git |
| Зручність | телефон, браузер | сесія Claude Code |
