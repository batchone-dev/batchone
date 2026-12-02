# Публичный запуск BatchOne — пошагово

Правило: **один шаг за раз**. Не переходим к следующему, пока текущий не проверен.
Статус: `[ ]` — не сделано, `[x]` — готово.

> **Историческая инструкция запуска.** Шаги 1–8 выполнены, сайт живёт на `batchone.dev`.
> Актуальное состояние — `progress.md` и `docs/audit-2026-12-02.md`; ниже оставлено,
> как это делалось, а не как чеклист «сейчас».

## Шаг 0. Что уже есть

- [x] Сайт на Hugo, EN в корне, RU в `/ru/`.
- [x] Превью на VPS: `blog-preview.service`, только `127.0.0.1:8080`, доступ через SSH-туннель.
- [x] Статья про V100 + 3050 (RU исходник + EN перевод).
- [x] Имя: **BatchOne**, домен `batchone.dev`, ники `batchone_dev`.
- [x] Домен куплен 30.11.2026 в Regzone.pro; срок до 30.11.2027.
- [x] GitHub: `batchone-dev/batchone`, ветка `main` запушена.
- [x] Cloudflare Pages: проект `batchone`, деплой `batchone.pages.dev` (HTTP 200 через VPN).
- [x] Домен добавлен в Cloudflare; зона **Active**.
- [x] Почта `hello@batchone.dev` → `batchone.dev@gmail.com` работает.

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

## Шаг 6. Свой домен — готово

- `https://batchone.dev` — Active, SSL enabled.
- Проверено: главная, `/ru/`, статья, CSS, SVG, RSS — HTTP 200 (через VPN; напрямую из РФ Cloudflare может резать).
- `www.batchone.dev` пока не добавляли — опционально позже.
- Дальше — почта `hello@batchone.dev`.

## Шаг 7. Почта — готово

- `hello@batchone.dev` пересылается на `batchone.dev@gmail.com`.
- Тестовое письмо получено.
- MX/SPF/DKIM добавлены Cloudflare.

## Шаг 8. Аналитика и поиск — готово

- Google Search Console: домен подтверждён, sitemap `https://batchone.dev/sitemap.xml` принят.
- Umami Cloud: сайт добавлен, скрипт с `data-website-id` в `head.html`, задеплоен.
- Яндекс.Вебмастер — опционально позже.

## Шаг 9. Контент — в работе

- На момент запуска статьи были убраны в `drafts/`; позже Qwen, X99 и V100 опубликованы.
- На момент запуска черновики лежали в `site/content/...` с `draft: true`; сейчас всё опубликовано.
- Старые URL могут ещё отдаваться из кэша Cloudflare (HTML cache 7 дней). Нужен **Purge Everything** в Cloudflare → Caching.
- Текст «О проекте»: `site/content/ru/about.md` — готов, EN-перевод обновлён.
- `user_folder/` — личная папка автора, в `.gitignore`.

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

## Текущий статус (2 декабря 2026)

- Шаги 1–8 выполнены: домен, Cloudflare, GitHub, Pages, HTTPS, почта, GSC, Umami.
- Опубликованы About, Privacy, Qwen, Tesla V100, «Стенд», SkyrimNet, DiT/MiniMax H3 и тестовая таблица — RU + EN.
- Пакет опубликован 2 декабря 2026.
- Активных драфтов нет; следующий шаг — новые материалы и P1 из `docs/backlog.md`.
- Актуальный статус — `progress.md`; аудит — `docs/audit-2026-12-02.md`.
