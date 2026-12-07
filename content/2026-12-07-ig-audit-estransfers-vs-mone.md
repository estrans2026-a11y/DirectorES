# Instagram audit: @estransfers vs @mone.transfer (part 1 of 2)

Date: 2026-12-07 · Agent: 00 HQ → 03 Social Media · Status: **@estransfers done; @mone.transfer blocked (no data)**

## 0. What data this is based on

| Source | Result |
|---|---|
| @estransfers: last 24 posts (2026-06-22 → 2026-11-20) through the Meta Ads MCP (`ads_get_ig_media`) | ✅ **confirmed**: captions, format, likes, comments |
| @mone.transfer in a browser (headless Chromium in the cloud session) | ❌ Instagram returns **HTTP 429** to the cloud IP (2nd attempt; the 1st was on 2026-12-07 for the content plan) |
| @mone.transfer through the Meta Ad Library (MCP) | ✅ **confirmed**: the FB page "Mone.transfer" exists (page_id 1426517863885045). It has **2 ads**, both created **2026-12-03** and paid in **UAH** (so the advertiser is probably Ukrainian). The MCP returns no ad text, and the facebook.com snapshot page also blocks the cloud IP (403 / blank page) |
| Web search | Nothing about mone.transfer (the results are about money transfers) |

**I did not invent anything about mone.transfer's posts, tone of voice or topics.** Part 2 will be written once we get screenshots, or the profile opens in the owner's Chrome (see section 4).

## 1. @estransfers: what is on the page now (confirmed)

**Volume and rhythm:** 24 posts in 5 months (20 Reels, 3 carousels, 1 photo). Posting comes in bursts: 5 posts in 27–30 Sept, 3 on 5–7 Oct, then pauses of 2–3 weeks. **Nothing has been posted since 2026-11-20** (17 days).

**Engagement:** 543 likes across 24 posts (median 20, mean ≈ 23); comments 0–4. Reels average 23.3 likes, carousels 19.3.
Top 4 posts by likes:
1. **72**: UGC from a mum ("Як мама, я особливо ціную…" ["As a mum, I especially appreciate…"]), an emotional first-person testimonial
2. **45**: offer "Не витрачайте 8–9 годин в аеропорту… трансфер наступного дня безкоштовно" ["Don't spend 8–9 hours at the airport… the next-day transfer is free"]: a specific pain point plus a specific benefit
3. **37**: "Індивідуальні трансфери з України в аеропорт Кишинева" ["Private transfers from Ukraine to Chișinău airport"], with a "трансфер" ["transfer"] keyword trigger for DMs
4. **31**: brand intro "Зустрічайте — ES TRANS 🖤" ["Meet ES TRANS 🖤"] (UA + RO)
Weakest: the humour Reels with no context ("** вона на бусі" ["** she's in the van"] = 5, "Ми не віримо в прикмети" ["We don't believe in omens"] = 7), and the business-trip Reel = 7.
→ **Hypothesis:** real people, emotion and a specific pain point work. Hype content without a hook does not (the sample is small, n=24, and organic reach is unknown).

**Current topics (de facto):**
| Topic | Share | Examples |
|---|---|---|
| Generic "comfort / premium service" | ~40% | "Не просто доїхати, а насолодитися дорогою" ["Not just getting there, but enjoying the road"], "Не існує дрібниць…" ["There are no small details…"] |
| Offers / promotions | ~15% | hotel + free transfer, promo code in a video |
| Cars / hype (w223, s223, "туї" ["thuja bushes"]) | ~20% | captions that are just hashtags or one line |
| UGC / collabs | ~10% | the mum's testimonial, @dvizh.travel |
| Prices / terms | ~5% | carousel "гортайте щоб дізнатися вартість" ["swipe to see the price"] |

**Tone of voice now:** polite, "premium-advertising" style, many stock phrases ("ми подбаємо про все" ["we take care of everything"], "комфорт у дорозі" ["comfort on the road"], "сервіс продуманий до деталей" ["service thought out to the last detail"]), plus emoji checklists ✅. Sometimes it switches abruptly to slang and memes ("😂😂", "#fyp #viral"). Brand voice is **not consistent** with the guide in `00-company-brief.md` §4 (human, confident, light humour, life observations).

**Problems found (confirmed in the captions):**
- Captions that make claims **not approved for advertising**: "швидке проходження кордону" ["fast border crossing"] (that is a promise), "Mercedes V-Class до 7 пасажирів" ["Mercedes V-Class for up to 7 passengers"] (the brief says up to 6), "Без доплат за … тварин" ["No extra charge for … pets"], "Спілкуємось 4 мовами" ["We speak 4 languages"], "24/7", "експрес лаунж" ["express lounge"] (the brief says VIP Lounge access is paid). ⚠️ They need checking with Sofia.
- Typos: "Mersedes", "Зекономие", "трансфераеропорткишенів".
- 5 of 24 captions have no meaning at all (hashtags only, or one line).
- The CTA changes every time (DM / WhatsApp / link in bio / phone / the word "трансфер").
- Hashtags are random (#одесса in Russian, #fyp, #viral).

## 2. @mone.transfer: pending
Fill in from screenshots: bio and highlights; 9–12 recent posts (format, topic, caption verbatim, likes/comments); content rubrics; tone of voice; CTA; visual style; posting frequency. Then the comparison table "they vs us" and 3–5 ideas to adapt (not copy).

## 3. Recommendations for @estransfers (do not depend on the competitor)
1. **Fix the 3 pillars that already showed signal:** real stories / UGC (the suitcase story is approved), pain point → solution (border, waiting at the airport, the night before a flight), clear terms (price per car, the free child seat, prepayment rules).
2. **One CTA:** "Напишіть маршрут і дату в Direct" ["Send us your route and date in Direct"].
3. **Every Reel gets a caption with a hook in the first line.** No more captions made of hashtags only.
4. **Fix or remove the unapproved claims** (list in section 1). That needs Sofia's decision.
5. Rhythm: 3 posts a week instead of bursts. Content plan: `content/2026-12-07-content-plan-dec-jan.md`.

Text examples in the target tone (drafts, need approval):
- «Рейс о 6:40, а ви ще в Києві? Розповідаємо, як не провести ніч у залі очікування.» ["Flight at 6:40 and you're still in Kyiv? Here's how not to spend the night in the departure lounge."]
- «Ціна — за машину, не за людину. Тобто вчотирьох — це вже зовсім інша математика.» ["The price is per car, not per person. So for four people the maths looks completely different."]
- «Валіза полетіла в Лондон, а потім чомусь опинилась у Кишиневі. За 3 дні вона була вдома, у Києві.» ["The suitcase flew to London and then somehow ended up in Chișinău. Three days later it was home in Kyiv."]

## 4. How to unblock @mone.transfer (owner's choice)
- **A (fastest):** Sofia sends 10–15 screenshots: profile, highlights, 9–12 posts with open captions.
- **B:** connect her own computer to the session (Claude desktop app → Settings → Claude Code → Remote Control) and I open the profile in her Chrome.
- Network access to instagram.com / facebook.com was already added to the "local" environment (2026-12-07). It did not help: Instagram returns 429 to cloud IPs.
