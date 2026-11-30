# Управление Cloudflare для агента

## Что даёт

С API-токеном агент может сам:
- чистить кэш (`Purge Everything` / `Purge by URL`);
- смотреть/менять DNS-записи;
- смотреть проекты и деплои Cloudflare Pages, ретраить сборку;
- настраивать Email Routing;
- деплоить Worker для авторизации Sveltia CMS.

Не даёт: оплату, регистратора домена, Gmail. Это и не нужно.

## Как создать токен

1. Cloudflare Dashboard → иконка профиля → **My Profile** → **API Tokens**.
2. **Create Token** → **Create Custom Token**.
3. Name: `batchone-agent`.
4. Permissions:
   - Account → **Cloudflare Pages** → Edit
   - Account → **Workers Scripts** → Edit
   - Account → **Account Settings** → Read
   - Zone → **Cache Purge** → Purge
   - Zone → **DNS** → Edit
   - Zone → **Email Routing** → Edit (если есть в списке)
   - Zone → **Zone** → Read
5. Zone Resources: Include → Specific zone → `batchone.dev`.
6. Account Resources: Include → аккаунт BatchOne.
7. TTL: без срока или 1 год.
8. Create → скопировать токен (показывается один раз).

## Куда положить

Файл (в git не попадает):

```
C:\Users\uretr\projects\blog\secret\cloudflare.env
```

Формат:

```
CF_API_TOKEN=вставь_токен_сюда
```

Без кавычек. Сохранить. Токен в чат не присылать.

## Проверка

После сохранения агент проверяет:

```
GET https://api.cloudflare.com/client/v4/user/tokens/verify
```

Если прав не хватает — Cloudflare вернёт ошибку, агент скажет, какую permission добавить.

## Отзыв

В любой момент: My Profile → API Tokens → `batchone-agent` → Delete/Revoke.
