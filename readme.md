# blog — BatchOne

Личный технический блог о локальных LLM на обычном/старом железе.
**Сайт живой: https://batchone.dev. Публично пока только раздел «О проекте», статьи сняты в `drafts/`.**

- Английский — основной язык (корень сайта), русский — `/ru/`.
- Имя **BatchOne** — выбрано; домен `batchone.dev`, ники `batchone_dev` (YouTube/Telegram) и `batchone-dev` (GitHub). Проверка — `docs/research/12-names.md`.
- Личное имя и фото не публикуются. Вместо портрета — сгенерированный знак «чип».

## Что здесь

```
blog/
  concept.md            # концепт, аудитория, стиль, цели
  progress.md           # статус
  readme.md
  docs/
    research/           # исследование рынка, хостинга, SEO, метрик, монетизации
    design/             # референсы и скриншоты
    content-pipeline.md # как эксперимент превращается в статью
  prompts/              # системные промпты для автора и переводчика
  site/                 # Hugo-сайт
    hugo.toml
    content/en|ru/      # контент по языкам
    layouts/            # шаблоны
    static/             # css, fonts, img
  scripts/              # build/serve/deploy/preview
  tools/                # hugo.exe (в git не попадает)
  temp/                 # временное (в git не попадает)
```

## Быстрый старт

```bat
scripts\build.bat        :: сборка в site\public
scripts\serve.bat        :: локально http://localhost:1313
```

Или напрямую:

```bash
./tools/hugo.exe server --source site -D --bind 127.0.0.1 --port 1313
```

## Превью на VPS (только для себя)

Сайт собран и лежит на VPS в `/root/blog/public`. Служба `blog-preview.service`
слушает **только 127.0.0.1:8080**, снаружи порт закрыт. Доступ — через SSH-туннель:

```bat
scripts\deploy_preview.bat   :: собрать и выгрузить на VPS
scripts\preview.bat          :: открыть туннель и http://localhost:8080
```

`preview.bat` использует `scripts/askpass.bat`, который читает пароль из соседнего проекта `../VPN/secret` (внешняя зависимость). Пароль и ключи в этот проект не копируются. Служба на сервере: `systemctl status blog-preview.service`.

## Публикация (план)

1. Домен: `.ru` на Timeweb (~399 ₽/год) или `.com`; см. `docs/research/03-hosting-domain.md`.
2. Хостинг: GitHub Pages (бесплатно, статика, HTTPS, свой домен).
3. Деплой: GitHub Actions (`docs/research/10-launch-plan.md`).
4. Аналитика: Umami Cloud free или GoatCounter; Яндекс.Метрика — позже.
5. Продвижение: Хабр, Telegram, r/LocalLLaMA, SEO.

Пока публичного хостинга нет — по просьбе: сначала отладка и контент.

## Контент

- Публично сейчас только `site/content/ru/about.md` (+ EN-перевод).
- Снятые статьи лежат в `drafts/<lang>/<section>/`; чтобы вернуть — переместить обратно в `site/content/<lang>/<section>/` и запушить.

- RU — исходник: `site/content/ru/<section>/<slug>.md`
- EN — перевод: `site/content/en/<section>/<slug>.md` (тот же путь — Hugo свяжет переводы)
- Правишь всегда RU; английскую версию обновляет агент.
- Секции: `blog`, `tests`, `guides`, `hardware`; страница `about`.
- Как писать и как работает пайплайн — `docs/content-pipeline.md`.

## Документы

- `docs/research/01-summary.md` — короткие ответы по хостингу/домену/стеку.
- `docs/research/02-server.md` — аудит VPS и почему сайт не на 443.
- `docs/research/03-hosting-domain.md` — хостинги, домены, DNS, HTTPS.
- `docs/research/04-stack.md` — Hugo/Astro, структура, деплой.
- `docs/research/05-design.md` — принципы и альтернативные стили.
- `docs/research/06-seo-content.md` — семантика, 20 тем, SEO-чеклист.
- `docs/research/07-analytics.md` — метрики и 152-ФЗ.
- `docs/research/08-monetization.md` — РСЯ, партнёрки, налоги, маркировка.
- `docs/research/09-promotion.md` — Хабр, Telegram, Reddit, 90-дневный план.
- `docs/research/10-launch-plan.md` — запуск MVP.
- `docs/research/11-market.md` — рынок и конкуренты.
- `docs/research/12-names.md` — варианты названия и проверка занятости.
- `docs/design/references.md` — 14 референсов; `references-top8.jpg`, `references-contact-sheet.jpg`.
- `docs/launch-step-by-step.md` — публичный запуск BatchOne по шагам.
- `docs/backlog.md` — что сделать сейчас/потом и что не делать.
- `docs/roadmap.md` — дедлайны и очередность работ.
- `docs/batch-workflow.md` — локальные черновики и пакетный деплой.
- `docs/test-format.md` — формат таблицы тестов и методика.
- `docs/cloudflare-control.md` — API-токен и что агент может делать сам.
- `docs/cms-sveltia.md` — вход и работа с админкой `/admin/`.
- `docs/email-setup.md` — как сделать `hello@batchone.dev` (Cloudflare/Zoho/Gmail).
- `docs/editing.md` — как и где править статьи.
- `docs/research/13-name-brainstorm.md` — 120+ вариантов названия.

## Ограничения

- VPS занят VPN; превью слушает localhost и не открывает портов.
- Публичный сайт на этом VPS потребует отдельного решения (HAProxy/второй IP/RU-хостинг).
- `baseURL` в `site/hugo.toml` — `https://batchone.dev/`; поменять, если имя/домен изменятся.
