# Как править сайт

## Где лежит текст

Русская версия — исходник:

```
site/content/ru/tests/...
site/content/ru/blog/...
site/content/ru/guides/...
site/content/ru/hardware/...
site/content/ru/about.md
site/content/ru/privacy.md
```

Английская — перевод:

```
site/content/en/tests/...
site/content/en/blog/...
site/content/en/guides/...
site/content/en/hardware/...
```

Правишь **только RU**. EN обновляет агент.

## Формат статьи

Сверху — front matter:

```yaml
---
title: "Заголовок"
date: 2026-11-30
description: "Одно предложение для поиска и превью."
tags: ["v100", "windows"]
---
```

Дальше — обычный Markdown:
- `## Заголовок` — раздел;
- `**жирный**`, `*курсив*`, `` `код` ``;
- таблицы;
- `{{< figure src="/img/файл.svg" caption="Подпись" >}}` — картинка с подписью.

## Картинки

1. Положи файл в `site/static/img/` (WebP/PNG/SVG, лучше до 300 КБ).
2. Вставь `/img/имя-файла.webp` — путь от корня сайта.
3. Подпись — в `caption`.

## Как посмотреть изменения

Основной путь — локально, с черновиками:

```bat
cd C:\Users\uretr\projects\blog
scripts\serve.bat
```

→ `http://localhost:1313` (RU — `/ru/`). Hugo запускается с `-D`, поэтому видны
`draft: true`.

Если правишь через CMS — открой `https://batchone.dev/admin/`, сохрани черновик,
посмотри preview и только потом публикуй. Инструкция — `docs/cms-sveltia.md`.

VPS-туннель `deploy_preview.bat` / `preview.bat` — историческая ветка; для текущей
работы он не нужен.

## Чего не трогать

- `site/public/` — это собранный сайт, его перезапишет Hugo.
- `site/content/en/...` — перевод; правки смысла в RU → скажи, агент обновит EN.
- `drafts/` — старый архив. Новые материалы при необходимости снова кладём в `site/content/...` с `draft: true`.
- `site/resources/` — кэш сборки.
- `tools/` — бинарники.

## Новая статья

1. Создай файл `site/content/ru/<section>/<slug>.md`.
2. Заполни front matter и текст.
3. Скажи мне — я сделаю `site/content/en/<section>/<slug>.md` с тем же путём, чтобы Hugo связал переводы.
4. `scripts\serve.bat` → `http://localhost:1313/ru/`.

## Если хочется редактор

Можно открыть папку `C:\Users\uretr\projects\blog\site\content` в Obsidian как vault
или в VS Code. Markdown — обычный текст; ничего компилировать вручную не нужно.
