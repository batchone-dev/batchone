# 10. План запуска (MVP)

## Что нужно решить до старта

1. **Название и домен.** 2–3 варианта, проверить занятость.
2. **Стиль.** huyenchip.com — выбран; см. `site/` и `docs/design/references.md`.
3. **Язык.** Английский — основной (корень), русский — `/ru/`. Переводы делаются для всех статей.
4. **Ритм.** 1 статья в неделю / раз в две недели — реалистично.
5. **Кто пишет.** Ты; я помогаю с редактурой, вёрсткой, SEO, деплоем.

## Шаг 1. Домен (30 минут + ожидание)

- Купить `.com` (1 560 ₽ первый год, 1 810 ₽/год) — для международного блога; `.ru` (399 ₽/год) — только если русская аудитория важнее.
- Или для чистого теста: `имя.github.io` / `имя.netlify.app` — 0 ₽.
- Записать: регистратор, логин, дата продления.

## Шаг 2. Репозиторий и сайт (1–2 вечера)

```bash
# в папке проекта
mkdir -p site tools
# скачать hugo_extended_0.170.1_windows-amd64.zip
# распаковать hugo.exe в tools/
cd site
../tools/hugo.exe new site . --force
../tools/hugo.exe new content posts/2026-12-01-privet.md
../tools/hugo.exe server -D
```

Структура — в `04-stack.md`. Тему писать свою, не ставить готовую:
- `layouts/_default/baseof.html`
- `layouts/index.html`
- `layouts/_default/list.html`
- `layouts/_default/single.html`
- `layouts/partials/head.html`, `header.html`, `footer.html`
- `assets/css/main.css` (токены из `05-design.md`)

## Шаг 3. Хостинг: Cloudflare Pages (приоритет) или GitHub Pages (запасной)

> Ниже — инструкция для GitHub Pages. Для Cloudflare Pages: подключить git-репозиторий,
> build command `hugo --minify --source site`, output `site/public`, переменная `HUGO_VERSION=0.170.1`.
> Домен и DNS — в том же аккаунте Cloudflare, там же включается Email Routing.

1. Создать репозиторий `blog` на GitHub.
2. `git remote add origin ...`, `git push -u origin main`.
3. Settings → Pages → Source: **GitHub Actions**.
4. Добавить `.github/workflows/deploy.yml`:

```yaml
name: Deploy Hugo
on:
  push:
    branches: [main]
permissions:
  contents: read
  pages: write
  id-token: write
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: peaceiris/actions-hugo@v3
        with:
          hugo-version: "0.170.1"
          extended: true
      - run: hugo --minify --source site
      - uses: actions/upload-pages-artifact@v3
        with:
          path: site/public
  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment: github-pages
    steps:
      - uses: actions/deploy-pages@v4
```

5. После первого деплоя: Settings → Pages → Custom domain → `blog.домен`.
6. DNS у регистратора:
   - A `@` → 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153
   - CNAME `www` → `имя.github.io`
   - (значения сверить в документации GitHub на момент настройки)
7. Включить **Enforce HTTPS** (сертификат выпустится сам).

## Шаг 4. Базовая обвязка (1 вечер)

- [ ] `hugo.toml`: `baseURL`, `title`, `languageCode = "ru"`, `params.description`, `params.author`.
- [ ] `head.html`: title/description/canonical/OG/Twitter/RSS/sitemap.
- [ ] `robots.txt` + `sitemap.xml` (Hugo генерирует).
- [ ] `favicon.ico` + `apple-touch-icon.png` (можно текст/монограмма).
- [ ] OG-картинка по умолчанию 1200×630.
- [ ] 404.
- [ ] RSS-ссылка в футере.
- [ ] Страница About.
- [ ] Политика конфиденциальности (если будет аналитика с cookie).

## Шаг 5. Аналитика (30 минут)

- Umami Cloud free: скрипт в `head.html`.
- Google Search Console: подтвердить, sitemap — основной для EN.
- Яндекс.Вебмастер: подтвердить, sitemap — для `/ru/`.
- Позже — Яндекс.Метрика + cookie-баннер (только для RU).

## Шаг 6. Первые 3 статьи (1–2 недели)

1. «Как я запускаю Qwen3.6-35B-A3B на 120 ГБ RAM и RTX 3050» — флагман, все цифры.
2. «Сколько VRAM нужно для LLM: калькулятор и таблица для 6/8/12/24 ГБ» — вечнозелёная.
3. «Ollama vs llama.cpp: замеры на одной машине» — сравнительная.

Каждая:
- 1500–3000 слов, без воды;
- таблица замеров;
- команды/конфиги;
- 2–4 скриншота;
- 3–5 внутренних ссылок (пока можно на будущие статьи).

## Шаг 7. Запуск и первые читатели (неделя 3–4)

- Telegram-канал: 5 постов, ссылка в футере.
- Reddit r/LocalLLaMA: английская выжимка №1.
- Hacker News: пост/Show HN, если есть цифры или инструмент.
- Хабр: аккаунт, первая статья в Песочницу (адаптация №1, без ссылок в тексте) — для `/ru/`.
- Личные контакты/чаты — без спама, просить feedback.
- Собрать вопросы → следующие темы.

## Стоимость

| Статья | Сумма |
|---|---|
| Домен `.com` | 1 810 ₽/год |
| Домен `.ru` (опция) | 399 ₽/год |
| Хостинг Cloudflare Pages / GitHub Pages | 0 ₽ |
| Аналитика Umami/GoatCounter | 0 ₽ |
| Шрифты (OFL) | 0 ₽ |
| Git/GitHub | 0 ₽ |
| **Итого на старте** | **~400 ₽/год** |
| Опционально `.com` | 1 810 ₽/год |
| Опционально VPS | уже оплачен (279 ₽/мес) |

## Время

| Этап | Часы |
|---|---|
| Домен + DNS | 0,5 |
| Hugo + тема + деплой | 6–10 |
| Обвязка (SEO, аналитика) | 3–4 |
| Первая статья | 6–10 |
| Каждая следующая | 4–8 |
| Продвижение (в неделю) | 2–3 |

## Чек-лист запуска

- [ ] Домен куплен, DNS настроен.
- [ ] Сайт открывается по HTTPS, без `www` и с `www`.
- [ ] 3 статьи опубликованы.
- [ ] RSS, sitemap, robots, OG, favicon.
- [ ] GSC + Вебмастер + аналитика.
- [ ] Telegram-канал создан, ссылка в футере.
- [ ] Reddit-пост (английская выжимка).
- [ ] Hacker News (по ситуации).
- [ ] Хабр-аккаунт, первая статья в Песочнице (RU).
- [ ] Политика конфиденциальности (если есть cookie).
- [ ] Бэкап: git + GitHub + локальная копия.
- [ ] Календарь: следующие 4 темы.

## Что дальше после MVP

- 10–20 статей → аналитика → коррекция тем.
- 1 000 подписчиков Telegram → РСЯ/спонсоры.
- 5–10 тыс. визитов/мес → РСЯ на сайте, партнёрки.
- При необходимости — переезд на свой VPS/RU-хостинг (статика переносится за час).
