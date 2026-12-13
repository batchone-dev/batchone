# Прогресс

Обновлено: 3 декабря 2026.

## Опубликовано на production

- Сайт `https://batchone.dev` на Cloudflare Pages, HTTPS, домен, почта `hello@batchone.dev`.
- About / «О проекте» (RU + EN).
- Privacy / «Конфиденциальность» (RU + EN).
- Qwen3.8-Flash-Next на V100 (RU + EN).
- Tesla V100 SXM2 16GB (RU + EN).
- «Стенд» X99 (RU + EN).
- Qwen4: разбор утечек 35B-A3B / 27B / 4B (RU + EN).
- Looped-модели: Qwen3.8 и DeepSeek V4.1 (RU + EN).
- Qwen4-35B-A3B на V100: llama.cpp и Strata (RU + EN).
- HF dataset `BatchOne/v100-inference-bench`: 51 benchmark-замер + 1 264 request-строки Strata + 27 длинных сессий / 468 шагов (Q4_K_XL и IQ3_S); smoke-раны <10 шагов исключены, 26 raw JSON, CC BY 4.0.
- Reasoning sweep Qwen4 завершён: 5 промптов × low/high/xhigh; 15 прогонов в `showcase-runs/reasoning-sweep/`; HF config `reasoning_sweep` добавлен (engine 0.1.77). Заметка `qwen4-reasoning-levels` собрана в draft RU/EN со скриншотами low/high/xhigh; ждёт оценки Pavel.
- Showcase опубликован: `/ru/showcase/`, 7 промптов; Q4_K_XL `sand` перезапущен успешно; `clock` после 6-часового прогона откатан на предыдущую версию из-за логической регрессии; BF16 Qwen4 7/7, Q4_K_XL 7/7, IQ3_S 5/7 и DeepSeek V4.1 Flash 7/7; статья «Qwen4 35B-A3B: квант, BF16 и экономия на размышлениях» опубликована RU/EN; наблюдения — `docs/qwen4-observations.md` (unverified).
- Разделы Blog, Guides, Tests и Hardware заполнены.
- SkyrimNet, MiniMax H3 и тестовая таблица опубликованы 2 декабря 2026 (RU + EN).

Production-деплой: `8175f3bd`, commit `43eb4ef`; Qwen4 и looped-модели, тесты Qwen4 на V100 опубликованы.

## Драфты

- Активных драфтов нет: Qwen4-35B-A3B на V100 опубликован 4 декабря 2026.
- Шаблон теста — `docs/test-template.md`, вне Hugo-контента; он не является страницей.

## Технически готово

- Hugo 0.170.1, EN в корне, RU в `/ru/`; сборка без ошибок.
- Тёмная тема: авто + переключатель в футере.
- WOFF2-шрифты, preload.
- Sveltia CMS `/admin/`: RU-коллекции, загрузка картинок, editorial workflow.
- JSON-LD `Article`, hreflang, canonical, RSS, OG-базовый.
- Hero-анимация MoE на главной (вариант D, без библиотек).
- Тесты: таблицы рендерятся сразу в разделе, без списка ссылок; выравнивание первого ряда, пустые строки после шапки и между моделями.
- 301-редиректы старых URL V100.
- Cloudflare API-токен: purge, DNS, Pages, Email Routing.
- GSC, sitemap, Umami.
- Внутренние ссылки: 0 битых; активных драфтов нет.

## Cloudflare build budget

- Free plan: **500 сборок/мес**, 1 одновременно, timeout 20 минут.
- Декабрь 2026: **35 из 500** использовано; осталось **465**.
- Всего 55 деплоев: 20 в ноябре + 35 в декабре. Docs-only push тоже создаёт сборку.

## Не сделано

- [ ] OG-картинка на каждую статью (сейчас общий `og-default.png`).
- [ ] `www.batchone.dev` и редирект на корень.
- [ ] WebP/AVIF, `width`/`height`, lazy для картинок.
- [ ] Яндекс.Вебмастер для `/ru/`.
- [ ] Uptime-мониторинг.
- [ ] Архив статей `/archive/`.
- [ ] Pagefind-поиск, комментарии, рассылка, цели в аналитике, теги/хабы — после контента.
- [ ] Реклама/монетизация — не раньше 5–10 тыс. визитов/мес.

## Дальше

1. Следующий пакет — новые статьи по мере готовности.
2. P1 из `docs/backlog.md`: OG на статьи, `www`, картинки, uptime, Яндекс.Вебмастер.
3. Не публиковать по одной правке; собирать пакет.

## Примечания

- Подробный аудит и расхождения документации — `docs/audit-2026-12-02.md`.
- Правила тестов — `docs/test-format.md`.
- Пакетный деплой — `docs/batch-workflow.md`.
- `drafts/` — старый архив, не текущий пайплайн.

