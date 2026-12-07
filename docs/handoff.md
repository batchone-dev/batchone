# Handoff — состояние проекта на 3 декабря 2026

Это короткая точка входа после компрессии контекста. Подробности — в `progress.md`,
`docs/ecosystem.md`, `docs/roadmap.md`, `docs/audit-2026-12-02.md`.

## Production

- Сайт: https://batchone.dev, Cloudflare Pages, проект `batchone`.
- Последний production-деплой: **`8175f3bd`**, commit **`43eb4ef`**.
- Сборка: **85 EN / 83 RU** страниц, 96 HTML-файлов, 0 битых внутренних ссылок.
- Опубликованы: About, Privacy, Qwen3.8-Flash-Next, Tesla V100, «Стенд», SkyrimNet,
  MiniMax H3, тестовая таблица, Qwen4 (утечки), looped-модели, Qwen4-35B-A3B на V100 — RU + EN.
- Статья Qwen4 **намеренно заморожена** как снимок за день до релиза (3 декабря).
  Официальный релиз Qwen4-35B-A3B от 4 декабря в неё не добавлять.
- About обновлён 3 декабря: «Что здесь будет», без блока «Чего здесь нет».

## Локально

- Ветка `main`; локальные docs-коммиты **не запушены** (production не меняют).
- Активных драфтов нет.
- Qwen4-статья с real sessions и таблица тестов с `MTP 4` опубликованы 5 декабря 2026.
- Шаблон теста: `docs/test-template.md`, вне Hugo.
- Старый `drafts/` — архив.
- Showcase: опубликован в `site/content/{ru,en}/showcase/`, данные в `site/data/showcase.yaml`; в меню между Hardware и About. Подключены 7 промптов, модели: BF16 Qwen4 (7/7), Q4_K_XL (7/7), IQ3_S (5/7), DeepSeek V4.1 Flash (7/7). У Q4_K_XL `sand`/`clock` сначала были таймауты 3600 с; повторный прогон с лимитом 6 ч завершился успешно. Статья `qwen4-quantization-notes` опубликована RU/EN.

- Публикационная политика с 2026-12-07: все дальнейшие изменения сайта — только в draft; в прод — по явной команде Pavel.

## Площадки

- Telegram: https://t.me/batchone_dev, бот @HermesUretroBot админ; постов нет.
- Habr: https://habr.com/ru/users/BatchOne/, read-only; первая статья — в Песочницу.
- Reddit: https://www.reddit.com/user/BatchOne_dev/, без постов.
- X: https://x.com/BatchOne_dev, без постов.
- Hugging Face: https://huggingface.co/BatchOne, аккаунт создан; токен в `secret/huggingface.env`.
- HF dataset: https://huggingface.co/datasets/BatchOne/v100-inference-bench — 51 benchmark-замер, 1 269 request-строк Strata, 26 raw JSON.
- Gmail: `batchone.dev@gmail.com`, app password в `secret/google.env`, IMAP через VPN.
- Cloudflare, GitHub, site — доступ агента есть.
- Cron `efe6ba0b5493` — напоминание GSC/Umami по понедельникам 10:00 НСК.

## Доступы и ограничения

- GSC — только вручную: алерты в Gmail, Pages report смотрит пользователь.
- Umami — только вручную; API-ключ платный.
- Reddit/X/Habr — публикует пользователь; агент готовит тексты.
- VPN-прокси: `C:/Users/uretr/projects/VPN/vpn_agent.bat start` (SOCKS 10808, HTTP 10809).
- Паролей в документах нет; секреты в `secret/` (git ignored).

## Cloudflare build budget

- Free plan: **500 builds/мес**, 1 одновременно, timeout 20 минут.
- В декабре 2026 использовано **35 из 500**; осталось **465**.
- Всего в проекте 55 деплоев: 20 в ноябре + 35 в декабре.
- Пушить по одной правке дорого; собирать пакет. Docs-only push тоже создаёт деплой.

## Что осталось

- [ ] OG-карточки подключить к `og:image`.
- [ ] UTM-схема для внешних ссылок.
- [ ] Вычитка текстов и проверка `prompts/writer-system.md` по `docs/prompt-review.md`.
- [ ] Habr: первая адаптация в Песочницу.
- [ ] Reddit: первый пост после вычитки.
- [ ] GSC: проверить noindex `/tags/v100/` через 2–3 дня.
- [ ] Qwen 27B: полный тест для таблицы.
- [ ] Nemotron-Labs-Image: попытка кванта, отдельный эксперимент.
- [ ] `batchone-bench` пока private; public позже.
- [ ] X99: read-only инвентаризация `C:\_agent` и `H:\_agent` — результаты, логи, конфиги, сборки Strata. Ничего не запускать; на C: ~8 ГБ свободно.
