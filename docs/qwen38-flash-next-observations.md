# Qwen3.8-Flash-Next IQ3_S — Showcase observations

**Status: preliminary, not for publication.**
Дата: 2026-12-07/08.
Модель: `qwen3.8-flash-next-iq3_s`, Strata на X99, endpoint `192.168.0.23:8080`, Showcase 7 промптов, агентский цикл.

## P1 Fluid Ink

Результат получен, exit 0. Несмотря на жёсткую IQ3_S-квантизацию, модель выдала качественный рендер: плавные крупные вихри, хорошая композиция, нормальная динамика, без «пиксельной» и блеклой картинки. По словам Pavel, результат ближе к DeepSeek V4.1 Flash, чем к Qwen4 35B-A3B, и по всем параметрам этого теста обходит все версии Qwen4 35B-A3B.

Предварительный вывод: на этой задаче размер модели перевесил потери от сильной квантизации. Это только один промпт; ждём остальные.

## Прогон

- результаты: `showcase-runs/results/qwen3.8-flash-next-iq3_s/`
- лог: `showcase-runs/strata8080-qwen38-runner.log`
- reasoning: max, timeout 6 ч, parallel 1
- P1 занял ~1 ч 04 мин; P2 Lighthouse завершён, дальше Sand.

## Полный прогон

Все 7 промптов завершились с `exit 0`: fluid, lighthouse, sand, orbit, clock, fourier, context-tax. Результаты лежат в `showcase-runs/results/qwen3.8-flash-next-iq3_s/`; в драфт Showcase добавлена модель `Qwen3.8-Flash-Next IQ3_S`, 7/7. На прод не выкладывал.

## Пауза

2026-12-08 ночью прогон остановлен по просьбе Pavel: P1 Fluid и P2 Lighthouse сохранены, Sand прерван. Оставшиеся 5 промптов — завтра. Модель на X99 после остановки теста можно гасить.


## OpenRouter, Qwen3.8-Flash (Alibaba Cloud Int.)

Второй прогон: облачный `qwen/qwen3.8-flash`, провайдер только Alibaba Cloud Int., fallback выключен. P1 Fluid, P3 Sand, P4 Orbit и P5 Clock завершились; Lighthouse остановлен на 1 ч 58 мин (частичный результат, без verify.md). P6/P7 не запускались.

По деньгам: около **$3.5** за пять промптов. Часть стоимости — сбросы prompt cache на стороне провайдера; скорость плавала. В драфт Showcase добавлена модель `Qwen3.8-Flash OpenRouter`, 5/7 с пометкой Lighthouse partial.
