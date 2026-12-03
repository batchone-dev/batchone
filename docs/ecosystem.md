# BatchOne — экосистема, доступы и расписание

Обновлено: 3 декабря 2026. Это операционная карта проекта.
**Паролей и токенов здесь нет** — только что где живёт, кому доступно и как проверять.

## 1. Карта проекта

| Часть | Ссылка / идентификатор | Что это | Статус |
|---|---|---|---|
| Сайт | https://batchone.dev | Production, EN в корне, RU в `/ru/` | работает |
| Сайт RU | https://batchone.dev/ru/ | Русская версия | работает |
| Репозиторий сайта | https://github.com/batchone-dev/batchone | Hugo, контент, docs | работает |
| Cloudflare Pages | проект `batchone` | Сборка сайта из `main` | работает |
| Cloudflare аккаунт | `batchone.dev@gmail.com` | DNS, Pages, Email Routing, кэш | работает |
| Домен | `batchone.dev` | Регистратор Regzone.pro, до 30.11.2027 | работает |
| Почта | `hello@batchone.dev` → Gmail | Приём через Cloudflare Email Routing | работает |
| Gmail | `batchone.dev@gmail.com` | Ящик проекта, ответы, алерты | доступ агента: app password, IMAP через VPN |
| Google Search Console | property `batchone.dev` | Индексация, sitemap | работает |
| Umami | `cloud.umami.is`, сайт BatchOne | Аналитика без cookies | работает |
| Sveltia CMS | https://batchone.dev/admin/ | Правка RU-контента | работает |
| Telegram-канал | https://t.me/batchone_dev | Канал проекта | создан, пустой |
| Telegram-бот | @HermesUretroBot | Постинг/правка в канале | админ |
| GitHub benchmark | https://github.com/batchone-dev/batchone-bench | Private: harness + результаты | создан |
| Reddit | — | r/LocalLLaMA и др. | не создан |
| Habr | — | RU-адаптации | не создан |
| X/Twitter | — | Английские заметки | не создан |
| VPN-прокси агента | `C:/Users/uretr/projects/VPN/vpn_agent.bat` | Внешний интернет для агента | локальный инструмент |
| OG-карточки | `scripts/og_cards.py`, `docs/og-template.md` | Превью ссылок | шаблон готов |
| Бенчмарк-код | `batchone-bench`, `bench.py` | Методика замеров | private |

## 2. Доступы агента

| Сервис | Доступ | Как | Ограничение |
|---|---|---|---|
| Сайт / репозиторий | да | git + GitHub token в `gh` | push в `main` |
| Cloudflare | да | API-токен в `secret/cloudflare.env` | purge, DNS, Pages, Email Routing |
| Telegram-канал | да | бот-админ | post/edit/delete |
| Gmail | **да** | app password в `secret/google.env`, IMAP через VPN | не отправлять письма без подтверждения |
| Google Search Console | **план** | OAuth-клиент + токен | read-only API, без пароля |
| Umami | **нет** | только пользователь | статистика вручную |
| Reddit | **нет** | только пользователь | не автоматизировать логин |
| Habr | **нет** | только пользователь | не автоматизировать логин |
| Регистратор домена | **нет** | только пользователь | оплата/продление |

### Gmail уже подключён

App password лежит в `secret/google.env`; IMAP работает через VPN-прокси. Пароль в чат не отправлять.

### GSC через OAuth

Чтобы агент сам смотрел 404/noindex и запросы, нужен OAuth-клиент, а не пароль:

1. https://console.cloud.google.com → проект **BatchOne**.
2. APIs & Services → Library → включить **Google Search Console API**.
3. OAuth consent screen → External → Testing → добавить `batchone.dev@gmail.com`.
4. Credentials → Create credentials → OAuth client ID → **Desktop app**.
5. Скачать JSON в `secret/google-oauth.json` (в git не попадёт).
6. Агент выдаст ссылку авторизации; пользователь подтверждает и присылает redirect URL.

Токен хранится вне git. Доступ read-only: смотреть отчёты и URL inspection, не менять настройки.
Если приложение останется в Testing, refresh token может требовать повторной авторизации раз в 7 дней; тогда переведём его в Production или заменим на service account.

### Как это устроено

1. Включить 2FA в Google-аккаунте.
2. Создать **app password** именно для почты, не основной пароль.
3. Положить в `secret/google.env`:
   ```
   GMAIL_USER=batchone.dev@gmail.com
   GMAIL_APP_PASSWORD=...
   ```
   Файл в git не попадает.
4. После этого можно настроить IMAP-доступ и разбирать алерты/письма.
5. Если Google пишет про подозрительный вход — сначала проверить это вручную; не игнорировать.

**Правило:** пароли от личных аккаунтов в чат не присылать. Для агента — только отдельные
app passwords/API-токены с минимальными правами.

## 3. Ритм публикаций

Часовой пояс: **Asia/Novosibirsk (UTC+07)**. Это стартовый ритм, а не жёсткий закон.

| Когда | Что | Где |
|---|---|---|
| Понедельник | финальная вычитка, факты, ссылки | локально |
| Вторник, день | публикация статьи RU + EN | сайт |
| Вторник, вечер | короткий анонс | Telegram |
| Среда–четверг | англоязычный текстовый пост по статье | r/LocalLLaMA |
| Пятница | заметка/дайджест | Telegram |
| 1 раз в месяц | адаптация сильной статьи | Habr |
| По случаю | HN / r/comfyui / r/skyrimmods | соответствующая площадка |

**Частота:** одна основная статья в неделю; 2–3 поста в Telegram; Reddit — 1–2 в месяц;
Habr — 1 в месяц; HN — только для сильного материала. Не гнаться за ежедневностью.

## 4. Что куда публикуем

| Площадка | Язык | Формат | Частота |
|---|---|---|---|
| batchone.dev | EN | полная статья | 1/нед |
| `/ru/` | RU | полная статья | вместе с EN |
| Telegram | RU | 3–5 абзацев + ссылка | 2–3/нед |
| r/LocalLLaMA | EN | данные + методика, ссылка | 1–2/мес |
| Hacker News | EN | только сильный результат | по случаю |
| Habr | RU | адаптация, без ссылок в тексте | 1/мес |
| r/comfyui | EN | DiT/ComfyUI-гайд | по теме |
| r/skyrimmods | EN | SkyrimNet-гайд | по теме |
| X/Twitter | EN | короткий тред | позже |

## 5. Правила публикации

- Сначала сайт, потом площадки.
- Reddit/HN — не ссылка без данных: сначала текст с цифрами и методикой.
- Хабр — без саморекламы; ссылка на блог в профиле.
- Telegram — не дублировать статью целиком, а давать короткий крючок.
- Не публиковать всё в один день; разнос 1–2 дня.
- После публикации — ответы в комментариях и правки статьи.
- Ничего не публиковать, пока не вычитан системный промпт.

## 6. Что ещё открыто

- [x] Gmail app password / IMAP — работает.
- [x] GSC 404: старые теги и VRAM-гайд перенаправлены 301 (quantization, vram, windows, cooling, ru/guides/vram-math-without-magic).
- [~] GSC noindex `/tags/v100/`: live 200, без `X-Robots-Tag` и meta noindex; похоже на старый краулинг — запросить переиндексацию и проверить через 2–3 дня.
- [ ] Проверить security-алерты Google: смена телефона и добавление passkey — подтвердить, что это были мы.
- [ ] Google Search Console: решить, нужен ли агентский доступ.
- [ ] 30.10.2027 — продлить домен `batchone.dev` (Regzone).
- [ ] Reddit и Habr: создать пустые аккаунты.
- [ ] Подключить OG-карточки к `og:image`.
- [ ] UTM-схема для внешних ссылок.
- [ ] Первый пост в Telegram — после вычитки.
- [ ] Сделать `batchone-bench` public или оставить private до запуска.

## 7. Где смотреть детали

- `docs/growth-plan.md` — стратегия площадок.
- `docs/account-setup.md` — профили и регистрация.
- `docs/og-template.md` — OG-карточки.
- `docs/prompt-review.md` — вычитка и промпт.
- `docs/backlog.md` — технические задачи.
- `docs/roadmap.md` — этапы.
