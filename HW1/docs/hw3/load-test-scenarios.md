# HW3 Load Test Scenarios

## Overview

Нагрузочное тестирование для HW3 выполняется только по REST API. Цель прогона:

- проверить базовые read-only ручки под постоянной нагрузкой;
- измерить p50 / p95 / p99 latency по HTTP-эндпоинтам;
- измерить p50 / p95 latency инференса модели;
- увидеть контролируемый `4xx` поток для панели error rate;
- зафиксировать поведение сервиса на smoke, baseline и stress профилях.

## Seed and Test Data

- Перед каждым прогоном запускается `python load_tests/seed_data.py`.
- Скрипт использует `example_data/sample_dataset.csv`.
- Если датасет с именем `sample_dataset.csv` уже загружен, он переиспользуется.
- Если обученная `random_forest` модель на этом датасете уже есть, она переиспользуется.
- Если модели нет, скрипт обучает одну модель c параметрами `n_estimators=25`, `max_depth=5`, `random_state=42`.

## Traffic Mix

- `GET /api/v1/health`: лёгкая проверка доступности API.
- `GET /api/v1/models`: чтение списка моделей.
- `GET /api/v1/datasets`: чтение списка датасетов.
- `POST /api/v1/models/{id}/predict`: основной сценарий инференса на фиксированном payload `[[11.0, 12.0, 13.0]]`.
- `POST /api/v1/models/nonexistent-load-test-model/predict`: контролируемый 404, чтобы дашборд показывал error rate не только на уровне happy-path.

## Profiles

### Smoke

- Команда: `make loadtest-smoke`
- 5 пользователей
- spawn rate: 2 пользователя/сек
- длительность: 2 минуты
- Назначение: быстрая проверка, что API, `/metrics`, VictoriaMetrics и Grafana корректно реагируют на небольшой поток запросов.

### Baseline

- Команда: `make loadtest-baseline`
- 20 пользователей
- spawn rate: 2 пользователя/сек
- длительность: 5 минут
- Назначение: основной измерительный сценарий для отчёта, в ходе которого делается скрин дашборда Grafana.

### Stress

- Команда: `make loadtest-stress`
- 50 пользователей
- spawn rate: 5 пользователей/сек
- длительность: 5 минут
- Назначение: посмотреть деградацию latency и error rate при более плотной нагрузке.
