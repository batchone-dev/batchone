# Публичный запуск BatchOne — пошагово

Правило: **один шаг за раз**. Не переходим к следующему, пока текущий не проверен.
Статус: `[ ]` — не сделано, `[x]` — готово.

## Шаг 0. Что уже есть

- [x] Сайт на Hugo, EN в корне, RU в `/ru/`.
- [x] Превью на VPS: `blog-preview.service`, только `127.0.0.1:8080`, доступ через SSH-туннель.
- [x] Статья про V100 + 3050 (RU исходник + EN перевод).
- [x] Имя: **BatchOne**, домен `batchone.dev`, ники `batchone_dev`.
- [ ] Домен не куплен.
- [ ] Публичного хостинга нет.
- [ ] Почта `hello@batchone.dev` не настроена.

## Шаг 1. Купить домен `batchone.dev`

**Кто:** ты. **Время:** 5–10 минут. **Цена:** 1 099 ₽/год на Simple-Server.

1. Открой https://simple-server.ru/domains/dev
2. В поиске введи ровно `batchone.dev` (не `.ru`, не `batch-one.dev`).
3. Убедись, что цена 1 099 ₽ и написано «свободен».
4. Купи на 1 год. Контактный email — `batchone.dev@gmail.com`; данные WHOIS скрыты.
5. Оплати картой/СБП.
6. **Не меняй NS сразу.** Сначала шаг 2.
7. Пришли мне: подтверждение, что домен куплен (без паролей и кодов). Я проверю WHOIS.

Если Simple-Server не принимает оплату или что-то смущает — альтернативы:
- reg.ru / Timeweb (дороже, но крупнее);
- перенос домена потом возможен по EPP-коду, так что «привязка» не навсегда.

**Проверка:** домен появился в панели Simple-Server; в WHOIS указан регистратор; статус `ok`.

## Шаг 2. Cloudflare: добавить домен

**Кто:** ты + я. **Время:** 10 минут.

1. Регистрация на https://dash.cloudflare.com (Free).
2. Add a site → `batchone.dev` → Free.
3. Cloudflare покажет два nameserver (вида `xxx.ns.cloudflare.com`).
4. Пришли мне эти два NS (не секрет) — я запишу их в план.
5. **Пока не меняй NS у регистратора.**

**Проверка:** домен в Cloudflare в статусе Pending; NS известны.

## Шаг 3. Поменять NS у регистратора

**Кто:** ты. **Время:** 5 минут + ожидание 5–30 минут.

1. Simple-Server → домены → `batchone.dev` → DNS/NS.
2. Замени текущие NS на два из Cloudflare.
3. Сохрани.
4. Ждём, пока Cloudflare скажет Active.
5. Пришли мне скрин/статус.

**Проверка:** `nslookup -type=ns batchone.dev 1.1.1.1` показывает NS Cloudflare; Cloudflare Active.

## Шаг 4. GitHub: репозиторий

**Кто:** ты (аккаунт), я (команды). **Время:** 15 минут.

1. Если нет аккаунта — регистрация на https://github.com.
2. Username: `batchone-dev` (с дефисом; в GitHub нельзя `_`). Если занят — `batchone-llm`.
3. Создай пустой репозиторий `batchone` (public).
4. Пришли мне URL репозитория.
5. Я добавлю remote и запушу текущий проект (или дам точные команды; пароль/токен мне не присылай).
6. Проверим, что `main` на GitHub содержит `site/`, `docs/`, `scripts/`.

**Проверка:** репозиторий открывается, в нём есть `site/hugo.toml`.

## Шаг 5. Cloudflare Pages: первый деплой

**Кто:** ты (кнопки), я (настройки). **Время:** 10 минут.

1. Cloudflare → Workers & Pages → Create → Pages → Connect to Git.
2. Выбери репозиторий `batchone`.
3. Настройки:
   - Framework preset: **Hugo**
   - Build command: `hugo --minify --source site`
   - Build output: `site/public`
   - Root directory: `/` (оставить пустым)
   - Environment variable: `HUGO_VERSION=0.170.1`
4. Deploy.
5. Пришли мне URL `*.pages.dev` — я проверю.

**Проверка:** `https://<project>.pages.dev` открывается, видит BatchOne.

## Шаг 6. Свой домен в Pages

**Кто:** ты + я. **Время:** 10 минут.

1. Pages → проект → Custom domains → Set up a domain.
2. Введи `batchone.dev`.
3. Cloudflare сам создаст DNS-запись (домен уже в Cloudflare).
4. Добавь `www.batchone.dev` (редирект на основной).
5. Включи HTTPS (Automatic).

**Проверка:** `https://batchone.dev` открывается, сертификат валиден.

## Шаг 7. Почта `hello@batchone.dev`

**Кто:** ты + я. **Время:** 10 минут.

1. Cloudflare → Email → Email Routing → Enable.
2. Destination: твой Gmail; подтверди письмо.
3. Custom address: `hello@batchone.dev` → Gmail.
4. Cloudflare добавит MX/SPF/DKIM.
5. Отправь тестовое письмо на `hello@batchone.dev`; проверь, что пришло в Gmail.
6. Отправка «от hello@» — позже: Gmail Send mail as или Zoho.

**Проверка:** письмо с другого адреса приходит в Gmail; в Gmail видно `to hello@batchone.dev`.

## Шаг 8. Аналитика и поиск

**Кто:** я + ты. **Время:** 20 минут.

1. Umami Cloud free (cookieless) — скрипт в `head.html`.
2. Google Search Console — подтвердить домен, sitemap.
3. Яндекс.Вебмастер — для `/ru/` (позже, если нужно).
4. Проверить `robots.txt`, `sitemap.xml`, RSS.

**Проверка:** в Umami виден первый визит; GSC принял sitemap.

## Шаг 9. Первый публичный пост

**Кто:** ты + я. **Время:** 1 вечер.

1. Ты правишь RU-версию статьи про V100 + 3050.
2. Я обновляю EN-перевод.
3. `git push` → Cloudflare Pages деплоит автоматически.
4. Проверяем мобильную версию и HTTPS.
5. Ссылку — в Telegram/Reddit/HN (когда будет канал).

**Проверка:** статья открывается по `https://batchone.dev/ru/...`, без пароля.

## Шаг 10. Дальше

- 1 статья в неделю.
- Промпт калибруется по твоим правкам.
- Раз в месяц — аналитика, обновление старых статей.
- Позже — Telegram-канал, Хабр, монетизация.

## Текущий статус

- Следующий шаг: **Шаг 1 — купить `batchone.dev`**.
- После покупки: пришли подтверждение, я проверю WHOIS и дам шаг 2.
