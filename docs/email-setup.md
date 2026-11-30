# Почта для блога

## Сейчас (без домена)

Заведи отдельный Gmail, не личный:

- `batchone@gmail.com` — если свободен;
- `batchone.blog@gmail.com` или `hello.batchone@gmail.com` — если занят.

Это временный адрес для теста. Поставь его на страницу About/в футер, когда будет публичный сайт. Включай 2FA.

## Потом: `hello@batchone.dev`

Нужен домен. Дальше два бесплатных пути.

### Вариант A. Cloudflare Email Routing → Gmail (проще)

Плюс: всё в одном месте с DNS и Cloudflare Pages. Минус: только приём; отправлять «от hello@» надо отдельно.

1. Купи домен.
2. Добавь домен в Cloudflare, поменяй NS у регистратора на Cloudflare.
3. В Cloudflare: **Email → Email Routing → Enable**.
4. Добавь Gmail как destination, подтверди письмо.
5. Создай custom address `hello@batchone.dev` → destination Gmail.
6. Cloudflare сам добавит MX/SPF/DKIM. Проверь: письмо на `hello@` должно прийти в Gmail.

Отвечать из Gmail от имени `hello@`:

1. Google Account → Security → 2-Step Verification → App passwords → создай пароль приложения.
2. Gmail → Settings → Accounts and Import → **Send mail as** → Add another email address.
3. Имя, адрес `hello@batchone.dev`, снять «Treat as alias» (если хочешь отдельный).
4. SMTP: `smtp.gmail.com`, port 587, username — полный Gmail, password — app password.
5. Подтверди адрес (код придёт на `hello@`, то есть в Gmail).
6. Готово. Но: Gmail может переписывать `From`/помечать письма, если SPF/DKIM домена не выровнены. Для ответов читателям — нормально, для рассылок — нет.

### Вариант B. Zoho Mail Forever Free (настоящий ящик)

Плюс: реальный `hello@` с веб-интерфейсом, можно отправлять и получать. Минус: ещё один аккаунт, лимиты free-плана (проверить актуальные: обычно 5 пользователей/5 ГБ, webmail; IMAP/SMTP могут быть ограничены).

1. Регистрация на zoho.com/mail.
2. Add domain, подтверди TXT-записью.
3. Создай пользователя `hello@batchone.dev`.
4. Пропиши MX/SPF/DKIM, которые покажет Zoho.
5. Проверь приём и отправку.

### Вариант C. Платно, если нужно серьёзно

Fastmail, Proton Mail (custom domain), Migadu, Google Workspace. Для блога на старте не нужно.

## Что выбрать

- Сейчас: Gmail.
- После домена: Cloudflare Email Routing → Gmail. Если начнёшь отвечать много и `From: hello@` важно — Zoho или платный ящик.
- Не трать день на почту до первой статьи. Приём почты важнее идеального send-as.
