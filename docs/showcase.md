# Showcase

Раздел `/ru/showcase/` (RU) и `/showcase/` (EN) опубликован: в обычной сборке доступен, в меню между Hardware и About.

## Что уже есть

- `site/content/{ru,en}/showcase/_index.md` — страница раздела;
- `site/content/{ru,en}/showcase/prompts.md` — полные тексты промптов, отдельно от витрины;
- `site/layouts/showcase/list.html` — кнопки prompt/model + iframe;
- `site/layouts/showcase/prompts.html` — страница промптов;
- `site/data/showcase.yaml` — промпты, модели и пути к результатам;
- `site/static/js/showcase.js` — переключение без перезагрузки;
- `site/static/showcase/builds/<prompt>/<model>.html` — готовые HTML-результаты.

## Пять промптов

1. **Fluid Ink** — Navier–Stokes, краска, вихри, bloom.
2. **The Last Lighthouse** — маяк, туман, море, объёмный луч.
3. **Alchemy Sandbox** — falling sand: песок, вода, камень, огонь, кислота.
4. **Orbital Garden** — гравитация, орбиты, trails, zoom/pan.
5. **Clockwork Orrery** — механический планетарий, шестерни, время.
6. **Circles into Waves** — интерактивное объяснение Фурье через эпициклы: текст, формула, ошибка реконструкции.
7. **The Context Tax** — редакционная data story по встроенному датасету: контекст, prefill/decode, аннотации.

Общий контракт: один self-contained HTML, без внешних библиотек/картинок/сети, интерактивность, responsive, high-DPI, `prefers-reduced-motion`, frame budget 16 ms, только HTML на выходе.

## Версия промптов

- **P1 Fluid Ink** — усилено требование к рендеру: full-resolution dye, без видимых пиксельных клеток, DPR 2, плавные градиенты. Идея промпта Joey (@aijoey), via Unbiased Bob.
- **P2 The Last Lighthouse** — заменён на сложный pixel-art cutaway prompt C от Loktar (@loktar00), взят через [Unbiased Bob](https://unbiasedbob.com/showcase/); ссылка выведена на странице промптов.
- **P3 Sandbox** — falling-sand; промпт Luke's Dev Lab, verbatim via Unbiased Bob. Без изменений.
- **P4 Orbital Garden** — без изменений.
- **P5 Clockwork Orrery** — добавлено жёсткое требование: все планеты, Луна, шестерни и маятник идут от одного sim-clock; позиции планет должны меняться за 3/5 секунд, орбитальные линии не считаются движением.

Опубликовано на `/ru/showcase/` и `/showcase/`: BF16 Qwen4 (OpenRouter / Alibaba Cloud Int.) — 7/7; DeepSeek V4.1 Flash (Ollama Cloud) — 7/7; Qwen4 35B-A3B Q4_K_XL (Strata, локально) — 7/7; IQ3_S (Strata, локально) — 5/7. У Q4_K_XL `sand` и `clock` сначала упали по таймауту 3600 с. Повторный прогон с лимитом 6 ч дал хороший `sand`, но у `clock` обнаружилась логическая регрессия, поэтому на сайте оставлена предыдущая версия `clock` из бэкапа. По умолчанию timeout теперь 21600 с (6 ч), `--timeout 0` отключает его. Ссылки из статьи ведут на конкретную модель/промпт через `?model=...&prompt=...`. В драфте добавлен DeepSeek V4.1 Flash 1214 (Ollama Cloud) — P1–P5.

## Наблюдения

Предварительные, непроверенные заметки по Qwen4 и квантам: `docs/qwen4-observations.md`; статья — `site/content/{ru,en}/blog/qwen4-quantization-notes.md` (опубликована вместе с Showcase).

## Правила запуска

- **Сначала — официальная карточка модели.** Перед прогоном открыть официальную карточку (Hugging Face / GGUF README / документацию провайдера), найти там точное название максимального уровня размышлений (`xhigh`, `max`, `ultra` или иное) и явно передать его в runner через `--reasoning <уровень>`. Не полагаться на дефолтный `medium` и не считать, что `max` есть у всех.
- Если модель не документирует уровни reasoning или использует своё поле — зафиксировать это в логе прогона (например, `reasoning: not documented / default`) и не выдавать дефолт за максимум.
- Runner по умолчанию передаёт `--reasoning max`; значение можно и нужно переопределять под конкретную модель.
- Локальные провайдеры (`strata`, `unsloth`) — один общий слот; Ollama — 3. Таймаут — 6 ч на задачу, `0` отключает.

## Статус генерации

- **P1 Fluid Ink** — BF16-прогон подключён.
- **P2 The Last Lighthouse** — BF16-прогон подключён.
- **P3 Alchemy Sandbox** — falling-sand; промпт Luke's Dev Lab, verbatim via Unbiased Bob. BF16-прогон подключён.
- **P4 Orbital Garden** — BF16-прогон подключён.
- **P5 Clockwork Orrery** — BF16-прогон подключён.

Сырые ответы и reasoning лежат в `temp/showcase-generated/`; артефакты агентского прохода — в `temp/showcase-agent/` (в git не входят).

Важно при проверке: headless-вкладка должна быть `Page.bringToFront` / видимой, иначе `requestAnimationFrame` не идёт и canvas выглядит пустым.

Для P2 The Last Lighthouse отдельно проверять масштаб canvas внутри iframe: целочисленный `Math.floor` оставляет чёрные поля по краям, нужен дробный scale под размер stage.

## Что показал агентский пилот

Lighthouse one-shot был пустым: состояние `running: true` заставляло `start()` выйти до `requestAnimationFrame`. Агент воспроизвёл ошибку, исправил запуск, затем поправил масштаб тумана и проверил canvas через `getImageData`, DPR 2 и mobile. Это подтверждает: для Showcase нужен цикл «сгенерировал → открыл видимую вкладку → проверил пиксели → поправил».

## Профиль `showcase` для облачных прогонов

- путь: `C:/Users/agent/AppData/Local/hermes/profiles/showcase`;
- модель: `deepseek-v4.1-flash:1017` / `ollama-cloud`;
- Skills: **0**, memory/user profile выключены;
- toolsets: только `file`, `terminal`, `browser`, `vision`;
- `max_turns: 999`, `reasoning_effort: max`;
- скопированы таймауты/ретраи из `light`: `api_max_retries: 10`, `local_stream_stale_timeout: 28800`, `terminal.timeout: 18000000001`, провайдерные `request_timeout_seconds/stale_timeout_seconds: 28800`;
- провайдеры `strata` и `unsloth` перенесены из `light`;
- `SOUL.md` **пустой**; память и skills выключены.

## Изолированный runner

`scripts/showcase_run.py` делает отдельный run на каждый промпт:

- создаёт `showcase-runs/active/<run-id>/` и кладёт туда **только** `input/prompt.txt`;
- запускает агента с `--in <run-dir>`, чтобы он не работал из папки с другими промптами;
- после завершения копирует результат в `showcase-runs/results/<model>/<prompt>/` и удаляет активную папку;
- лог — в `showcase-runs/logs/`;
- `showcase-runs/` в `.gitignore`.

```bash
# один промпт, облако
python scripts/showcase_run.py --prompt P1 --model deepseek-v4.1-flash:1017 --provider ollama-cloud

# три облачных параллельно (лимит Ollama), локальные всегда по одному
python scripts/showcase_run.py --all --model deepseek-v4.1-flash:1017 --provider ollama-cloud --parallel 3

# локальная модель: параллельность принудительно 1
python scripts/showcase_run.py --prompt P1 --model qwen4-35b-a3b --provider strata
```

Это изоляция рабочего каталога, не OS-sandbox: в run-каталоге нет чужих промптов и результатов, но отдельный Windows-пользователь/контейнер не создаётся. Для локальных провайдеров (`strata`, `unsloth`) runner держит **один общий slot-lock** между процессами; для Ollama — 3. Так два отдельных запуска не начнут два локальных прогона одновременно.

## Как добавить результат

1. Сгенерировать HTML по промпту.
2. Положить файл в `site/static/showcase/builds/<prompt>/<model>.html`.
3. Прописать путь в `site/data/showcase.yaml` в `models[].results.<prompt>`.

Если результата нет, страница показывает empty state; кнопки остаются на месте.

## Проверка

```bash
tools/hugo.exe --source site --buildDrafts --destination temp/showcase-preview
python -m http.server 1324 --bind 127.0.0.1 --directory site/temp/showcase-preview
```

`/ru/showcase/` и `/ru/showcase/prompts/`. В обычной сборке без `-D` раздела нет.
