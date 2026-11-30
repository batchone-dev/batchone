# Публичный запуск BatchOne — пошагово

Правило: **один шаг за раз**. Не переходим к следующему, пока текущий не проверен.
Статус: `[ ]` — не сделано, `[x]` — готово.

## Шаг 0. Что уже есть

- [x] Сайт на Hugo, EN в корне, RU в `/ru/`.
- [x] Превью на VPS: `blog-preview.service`, только `127.0.0.1:8080`, доступ через SSH-туннель.
- [x] Статья про V100 + 3050 (RU исходник + EN перевод).
- [x] Имя: **BatchOne**, домен `batchone.dev`, ники `batchone_dev`.
- [x] Домен куплен 30.11.2026 в Regzone.pro; срок до 30.11.2027.
- [x] GitHub: `batchone-dev/batchone`, ветка `main` запушена.
- [x] Cloudflare Pages: проект `batchone`, деплой `batchone.pages.dev` (HTTP 200 через VPN).
- [x] Домен добавлен в Cloudflare; зона **Active**.
- [ ] Почта `hello@batchone.dev` не настроена.

## Шаг 1. Домен — готово

- Регистратор: **Regzone.pro** (реселлер Realtime Register B.V.).
- Registration: 30.11.2026, expiration: 30.11.2027.
- Статус: `add period`, `client transfer prohibited` — нормально для нового домена.
- Текущие NS: `ns1.regzone.pro`, `ns2.regzone.pro`.
- **Ничего делать не нужно.** Следующий шаг — Cloudflare.

> Историческая заметка: Simple-Server продавал `.dev` на странице, но при оплате выдавал
> «Нет доступного тарифного плана». Деньги, если списались, — возвращать через поддержку.
> Regzone оказался дешевле и сработал.

## Шаг 2. Cloudflare: добавить домен

**Кто:** ты + я. **Время:** 10 минут.

1. Регистрация на https://dash.cloudflare.com (Free).
2. В левом меню **Domains** → кнопка **Onboard a domain** (не «Register», не «Transfer»).
3. Введи `batchone.dev` (apex, без `www`) → Continue.
4. План **Free** → Continue. DNS-записи можно не импортировать.
5. Cloudflare покажет два nameserver (вида `xxx.ns.cloudflare.com`).
6. Пришли мне эти два NS (не секрет) — я запишу их в план.
7. **Пока не меняй NS у регистратора.**

**Проверка:** домен в Cloudflare в статусе Pending; NS известны.

**Назначенные Cloudflare NS:**
- `kipp.ns.cloudflare.com`
- `savanna.ns.cloudflare.com`

## Шаг 3. Поменять NS у регистратора

**Кто:** ты. **Время:** 5 минут + ожидание 5–30 минут.

1. Regzone → домены → `batchone.dev` → DNS/NS (может называться «NS-серверы» / «Nameservers»).
2. Удали `ns1.regzone.pro` и `ns2.regzone.pro`.
3. Добавь `kipp.ns.cloudflare.com` и `savanna.ns.cloudflare.com`.
4. DNSSEC: уже выключен (`delegationSigned=false` в RDAP), ничего делать не нужно. «Дочерние NS (glue)» не заполнять.
5. Сохрани.
6. Вернись в Cloudflare и нажми **I updated my nameservers**.
7. NS уже видны глобально: и Cloudflare DNS, и Google DNS отдают `kipp/savanna`. В Cloudflare нажать **Check nameservers now**, ждать Active.
8. Ждём статус Active (5 минут – несколько часов).
9. Пришли мне скрин/статус.

**Проверка:** `nslookup -type=ns batchone.dev 1.1.1.1` показывает NS Cloudflare; Cloudflare Active.

## Шаг 3. Cloudflare — готово

- Зона `batchone.dev` активна, NS `kipp/savanna`.
- Security/Quick start toggles не включаем: Bot Fight Mode и Client-side security пока не нужны.
- DNS: остаётся `placeholder` (удалим после Pages).

## Шаг 4. GitHub — готово

- Аккаунт: `batchone-dev`.
- Репозиторий: https://github.com/batchone-dev/batchone
- Ветка `main` запушена; файлы `site/`, `docs/`, `scripts/` на GitHub.

## Шаг 5. Cloudflare Pages — готово

- Проект `batchone` задеплоен: https://batchone.pages.dev
- Из сети без VPN `pages.dev` может не открываться (Cloudflare режут в РФ); через VPN — 200.
- Следующий шаг: свой домен.

## Шаг 6. Свой домен в Pages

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

**Статус 30.11.2026:** DNS уже указывает на Cloudflare (A `188.114.96.1/97.1`), статус Pages — `Verifying`, HTTPS пока сбрасывается. Ждём сертификат 5–30 минут; если дольше — `Complete DNS setup`.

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
