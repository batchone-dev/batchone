---
title: "Qwen4 на xhigh: почему high по умолчанию недостаточно"
date: 2026-12-13
description: "Пять визуальных промптов на low, high и xhigh: время, токены и грубые ошибки, которые high допускал в агентском цикле."
tags: ["qwen4", "reasoning", "showcase", "quantization", "strata"]
draft: false
---

У Qwen4-35B-A3B на карточке модели по умолчанию стоит **high**. Для обычных задач это разумно, но в агентском цикле с визуальными сценами high оказался самым слабым уровнем из трёх. Не потому, что «думает мало», а потому, что думает много и не туда: теряет причинно-следственные связи, рисует лишние линии и ломает механику сцены.

Мы прогнали пять промптов Showcase на **low**, **high** и **xhigh**. Один прогон на пару промпт/уровень, один и тот же агентский цикл, без ручных правок.

## Как тестировали

- модель: **Qwen4-35B-A3B**, квант **UD-Q4_K_XL**;
- движок: **Strata official 0.2.29**, engine **0.1.77**;
- контекст: 1M, KV resident 262 144;
- пять промптов: Fluid Ink, Lighthouse, Alchemy Sandbox, Orbital Garden, Clockwork Orrery;
- запрошенный reasoning: `low`, `high`, `xhigh`;
- каждый прогон — отдельная сессия агента с браузером, скриншотом и `verify.md`.

Это не слепой тест и не статистика: по одному прогону на уровень. Но разница в качестве оказалась достаточно грубой, чтобы её было видно без статистики.

## Время и токены

| уровень | медиана времени | сумма времени | медиана reasoning | медиана tool calls |
|---|---:|---:|---:|---:|
| low | 26,6 мин | 174,4 мин | 83 456 | 48 |
| high | 26,9 мин | 146,2 мин | 90 139 | 60 |
| xhigh | 26,8 мин | 258,7 мин | 80 602 | 58 |

Средние почти одинаковые, но разброс огромный. Например, Clock на xhigh занял **137 минут** и 662 тыс. reasoning-токенов; Orbit на low — 79 минут. Поэтому по времени high не выглядит «медленнее»: он просто тратит больше шагов на части задач и чаще ошибается.

## Что показали сцены

**Fluid Ink.** Low быстро выдаёт простую, но живую сцену. High делает тусклую, фрагментарную картинку с неудачной композицией. Xhigh — самый цельный результат: нормальные вихри, цвет и динамика.

**Lighthouse.** Low упрощает сцену до декоративного маяка. High пытается усложнить, но получает грубые ошибки в геометрии и подписях. Xhigh даёт самую чистую и читаемую сцену.

**Orbital Garden.** Low — разреженная, но аккуратная сцена. High добавляет лишние линии, подписи и «орбиты», которых нет в механике. Xhigh выглядит чище и последовательнее.

**Clockwork Orrery.** Low — упрощённые часы. High ломает механику: планеты оказываются не там, где должны быть, а логика механизма не сходится. Xhigh — единственный вариант, где планеты, маятник и корпус читаются как одна система; там даже стекло на окошке с бликом появилось.

## Что показал код

После прогонов отдельно прогнали статическое ревью всех 15 HTML-файлов и вручную сверили ключевые находки. Это не полный аудит, но самые грубые дефекты подтвердились.

| Уровень | Главные дефекты |
|---|---|
| low | Fluid: ошибка весов билинейной выборки dye даёт регулярную яркостную шахматку. Lighthouse: луч не выходит из фонаря. Sandbox: ошибка в дрейфе пара. Clock: центры шестерён не совпадают с pitch-радиусами. |
| high | **Clock: все шесть планет рисуются как Сатурн** — замыкание читает последнее значение `pl`. Orbit: трейлы получают лишний сегмент в `(0,0)` — те самые линии из центра. Плюс рассинхрон маятника и храповика, кометы не удаляются. |
| xhigh | Sandbox: при resize теряются `life[]` и `shade[]` — огонь гаснет, пар конденсируется. Orbit: pinch добавляет новые тела. Fluid: рисование в паузе не применяется. Lighthouse: на узком viewport сцена клиппится. |

Главный вывод: high сломан не только визуально, но и в коде. Xhigh — лучший результат, но не без дефектов; low быстрее, но с менее заметными артефактами.

## Вывод

Для сложных визуальных задач, где нужны и код, и пространственная логика, и планирование на несколько шагов, **xhigh оказался лучшим**. High — не «чуть хуже», а заметно хуже: именно на нём появились грубые ошибки, которых на xhigh не было ни разу. Low иногда быстрее и дешевле, но нестабилен: где-то он выдаёт нормальную сцену, где-то упрощает задачу до минимума.

Поэтому для таких прогонов имеет смысл не доверять дефолтному high, а явно ставить **xhigh** и смотреть не только на время, но и на итоговую сцену. Данные по времени и токенам лежат в [датасете BatchOne](https://huggingface.co/datasets/BatchOne/v100-inference-bench) (конфиг `reasoning_sweep`).

## Скриншоты

{{< figure src="/img/uploads/reasoning-sweep-fluid.jpg" alt="Fluid Ink: low, high, xhigh" caption="Fluid Ink. Слева направо: low, high, xhigh." >}}

{{< figure src="/img/uploads/reasoning-sweep-fluid-xhigh.jpg" alt="Fluid Ink на xhigh крупным планом" caption="Fluid Ink, xhigh. Кадр из живой сцены: курсор задаёт направление движения жидкости, синий и золотой потоки." >}}

{{< figure src="/img/uploads/reasoning-sweep-lighthouse.jpg" alt="Lighthouse: low, high, xhigh" caption="Lighthouse. Слева направо: low, high, xhigh." >}}

{{< figure src="/img/uploads/reasoning-sweep-sand.jpg" alt="Alchemy Sandbox: low, high, xhigh" caption="Alchemy Sandbox. Слева направо: low, high, xhigh." >}}

{{< figure src="/img/uploads/reasoning-sweep-orbit.jpg" alt="Orbital Garden: low, high, xhigh" caption="Orbital Garden. На high появляются лишние линии и подписи." >}}

{{< figure src="/img/uploads/reasoning-sweep-clock.jpg" alt="Clockwork Orrery: low, high, xhigh" caption="Clockwork Orrery. На high планеты и механика расходятся; xhigh держит сцену вместе." >}}

### Открыть результаты вживую

| Промпт | low | high | xhigh |
|---|---|---|---|
| Fluid Ink | [low](/reasoning-sweep/low/P1.html) | [high](/reasoning-sweep/high/P1.html) | [xhigh](/reasoning-sweep/xhigh/P1.html) |
| Lighthouse | [low](/reasoning-sweep/low/P2.html) | [high](/reasoning-sweep/high/P2.html) | [xhigh](/reasoning-sweep/xhigh/P2.html) |
| Alchemy Sandbox | [low](/reasoning-sweep/low/P3.html) | [high](/reasoning-sweep/high/P3.html) | [xhigh](/reasoning-sweep/xhigh/P3.html) |
| Orbital Garden | [low](/reasoning-sweep/low/P4.html) | [high](/reasoning-sweep/high/P4.html) | [xhigh](/reasoning-sweep/xhigh/P4.html) |
| Clockwork Orrery | [low](/reasoning-sweep/low/P5.html) | [high](/reasoning-sweep/high/P5.html) | [xhigh](/reasoning-sweep/xhigh/P5.html) |
