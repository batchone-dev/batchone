# Showcase — draft

Новый раздел `/ru/showcase/` (RU) и `/showcase/` (EN). Пока **draft: true**: в обычную сборку не попадает. В меню добавлен между Hardware и About, но в normal build ссылка скрыта; в `--buildDrafts` кликается.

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

Общий контракт: один self-contained HTML, без внешних библиотек/картинок/сети, интерактивность, responsive, high-DPI, `prefers-reduced-motion`, frame budget 16 ms, только HTML на выходе.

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
