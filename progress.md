# Прогресс

Обновлено: 2 декабря 2026.

## Опубликовано на production

- Сайт `https://batchone.dev` на Cloudflare Pages, HTTPS, домен, почта `hello@batchone.dev`.
- About / «О проекте» (RU + EN).
- Privacy / «Конфиденциальность» (RU + EN).
- Qwen3.8-Flash-Next на V100 (RU + EN).
- Tesla V100 SXM2 16GB (RU + EN).
- «Стенд» X99 (RU + EN).
- Разделы Blog и Hardware; Guides и Tests пока пустые.

Production-деплой на момент аудита: `a38adbd4`, commit `ffbcc40`. Локальная ветка `main` ушла вперёд; черновики и правки тестов не задеплоены.

## Локальные драфты

- [~] SkyrimNet на V100 — RU + EN, `draft: true`.
- [~] DiT / MiniMax H3: FP16 + Sol-Attn — RU, `draft: true`; EN ещё нет.
- [~] Тест Qwen + Qwen 27B + Bonsai + Spark + LFM3 — RU, `draft: true`; EN ещё нет.
- [x] Шаблон теста — `docs/test-template.md`, вне Hugo-контента; случайно не опубликуется.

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
- Внутренние ссылки: 0 битых; текущие `draft: true` не попадают в сборку.

## Не сделано

- [ ] EN-версии MiniMax H3 и тестовой таблицы до публикации.
- [ ] OG-картинка на каждую статью (сейчас общий `og-default.png`).
- [ ] `www.batchone.dev` и редирект на корень.
- [ ] WebP/AVIF, `width`/`height`, lazy для картинок.
- [ ] Яндекс.Вебмастер для `/ru/`.
- [ ] Uptime-мониторинг.
- [ ] Архив статей `/archive/`.
- [ ] Pagefind-поиск, комментарии, рассылка, цели в аналитике, теги/хабы — после контента.
- [ ] Реклама/монетизация — не раньше 5–10 тыс. визитов/мес.

## Дальше

1. Вычитать SkyrimNet и MiniMax H3, поправить факты/стиль.
2. Сделать EN для MiniMax H3 и тестовой таблицы.
3. Пакетно снять `draft: true`, собрать, проверить, запушить.
4. После деплоя — purge кэша и проверка живых URL.
5. Потом — P1 из `docs/backlog.md`.

## Примечания

- Подробный аудит и расхождения документации — `docs/audit-2026-12-02.md`.
- Правила тестов — `docs/test-format.md`.
- Пакетный деплой — `docs/batch-workflow.md`.
- `drafts/` — старый архив, не текущий пайплайн.

