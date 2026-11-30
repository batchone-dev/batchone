# Как править сайт

## Где лежит текст

Русская версия — исходник:

```
site/content/ru/tests/v100-3050-one-machine.md
site/content/ru/blog/...
site/content/ru/guides/...
site/content/ru/hardware/...
site/content/ru/about.md
```

Английская — перевод:

```
site/content/en/tests/v100-3050-one-machine.md
...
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

```bat
cd C:\Users\uretr\projects\blog
scripts\deploy_preview.bat
scripts\preview.bat
```

`deploy_preview.bat` собирает сайт и выкладывает на VPS; `preview.bat` открывает
`http://localhost:8080` через SSH-туннель. Окно туннеля должно оставаться открытым.

Быстрый локальный вариант без выгрузки:

```bat
scripts\serve.bat
```

→ `http://localhost:1313`.

## Чего не трогать

- `site/public/` — это собранный сайт, его перезапишет Hugo.
- `site/resources/` — кэш сборки.
- `tools/` — бинарники.
- `site/content/en/...` — английский перевод; если правишь смысл, скажи, я переведу заново.

## Новая статья

1. Создай файл `site/content/ru/<section>/<slug>.md`.
2. Заполни front matter и текст.
3. Скажи мне — я сделаю `site/content/en/<section>/<slug>.md` с тем же путём, чтобы Hugo связал переводы.
4. `deploy_preview.bat` → `preview.bat`.

## Если хочется редактор

Можно открыть папку `C:\Users\uretr\projects\blog\site\content` в Obsidian как vault
или в VS Code. Markdown — обычный текст; ничего компилировать вручную не нужно.
