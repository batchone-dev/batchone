# blog — BatchOne

Личный технический блог о локальном инференсе LLM на обычном и старом железе.
Английский — основной язык (корень сайта), русский — `/ru/`.

**Сайт живой: https://batchone.dev.** Production собран из `main` через Cloudflare Pages.

## Сейчас

Опубликовано:

- About / «О проекте»;
- Privacy / «Конфиденциальность»;
- Qwen3.8-Flash-Next на V100;
- Tesla V100 SXM2 16GB;
- «Стенд» X99;
- SkyrimNet на V100;
- DiT / MiniMax H3: FP16 + Sol-Attn;
- тестовая таблица Qwen + Qwen 27B + Bonsai + Spark + LFM3;
- Qwen4: разбор утечек;
- looped-модели Qwen3.8 и DeepSeek V4.1;
- Qwen4-35B-A3B на V100: llama.cpp и Strata.

Активных драфтов нет. Шаблон теста лежит в `docs/test-template.md`, вне `site/content`; случайно не опубликуется. Старая папка `drafts/` — архив первых материалов.

Актуальный снимок состояния и расхождения документации — `docs/audit-2026-12-02.md`.

## Быстрый старт

```bat
scripts\build.bat        :: сборка в site\public
scripts\serve.bat        :: локально http://localhost:1313, с черновиками
```

Или напрямую:

```bash
./tools/hugo.exe server --source site -D --bind 127.0.0.1 --port 1313
```

`tools/hugo.exe` в git не входит: это внешняя зависимость, версия Hugo — 0.170.1 extended.

## Публикация

1. Новый материал — `site/content/ru/<section>/<slug>.md` с `draft: true`.
2. Правки и вычитка — локально, без push.
3. EN-версия — тот же путь в `site/content/en/...`, делает агент.
4. Когда пакет готов: собрать, проверить, один `git push` в `main`.
5. Cloudflare Pages собирает production; после релиза — purge кэша по изменённым URL.

Подробно: `docs/batch-workflow.md`. CMS для RU: `https://batchone.dev/admin/`, инструкция — `docs/cms-sveltia.md`.

## Что где лежит

```
blog/
  concept.md              # концепт, аудитория, стиль
  progress.md             # текущий статус
  readme.md
  docs/
    handoff.md            # краткая точка входа после компрессии
    audit-2026-12-02.md   # аудит состояния и документации
    ecosystem.md          # карта проекта, доступы и расписание
    growth-plan.md        # план выхода на аудиторию
    account-setup.md      # подготовка Telegram/Reddit/Habr
    prompt-review.md      # как проверять тексты и промпт
    backlog.md            # P0/P1/P2
    roadmap.md            # ориентиры и план
    batch-workflow.md     # локальные драфты → пакетный деплой
    test-format.md        # формат таблицы тестов
    test-template.md      # шаблон теста, не Hugo-страница
    og-template.md        # OG-карточки для превью ссылок
    og-references.md      # референсы OG-карточек
    article-candidates.md # идеи статей и незакрытые эксперименты
    content-pipeline.md   # сырьё → статья → перевод
    editing.md            # как править текст и смотреть превью
    cms-sveltia.md        # админка
    cloudflare-control.md # что агент делает через API
    email-setup.md        # почта
    research/             # историческое исследование рынка/хостинга
    design/               # референсы и скриншоты
  prompts/                # системные промпты RU/EN
  site/                   # Hugo-сайт
  scripts/                # build/serve
  tools/                  # hugo.exe, в git не входит
  temp/                   # временное, в git не входит
```

## Контент

- RU — исходник и место правок: `site/content/ru/<section>/<slug>.md`.
- EN — перевод: `site/content/en/<section>/<slug>.md`, тот же slug.
- Секции: `blog`, `tests`, `guides`, `hardware`; страницы `about`, `privacy`.
- Английскую версию в CMS не правим — её обновляет агент.
- Тесты — отдельные страницы, но раздел `/tests/` и `/ru/tests/` рендерит таблицы сразу, без списка ссылок.

## Внешние зависимости и ограничения

- `tools/hugo.exe` — Hugo extended 0.170.1, не в git.
- `secret/cloudflare.env` — API-токен Cloudflare, не в git.
- `user_folder/` — личная папка автора, не читается и не коммитится.
- VPS с VPN и старый preview-туннель — историческая/опциональная ветка; текущий основной путь — локальный Hugo + Cloudflare Pages.
- `www.batchone.dev`, OG-картинки на статьи, uptime и Яндекс.Вебмастер пока не сделаны; см. `docs/backlog.md`.

