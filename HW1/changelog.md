# Changelog

## [Unreleased]

### Added

- HW3 observability stack: `GET /metrics`, VictoriaMetrics, Grafana dashboard, Loki и Promtail.
- Кастомная histogram `ml_inference_duration_seconds` для измерения времени инференса по типу модели.
- Load testing на Locust: `make loadtest-smoke`, `make loadtest-baseline`, `make loadtest-stress`.
- Артефакты HW3 в `docs/hw3/`: сценарии НТ, шаблон отчёта и место для скрина дашборда Grafana.
- **Feature Importance** — endpoint `GET /api/v1/models/{model_id}/feature_importance` для получения важности признаков обученной модеlи. Типы `linear` (Ridge) и `random_forest`. Для linear — нормализованные коэффициенты, для random_forest — `feature_importances_` из sklearn.
- gRPC RPC `GetFeatureImportance` для той же функциональности.
- Кнопка «Feature Importance» в dashboard (раздел Обучение) для отображения важности признаков в виде таблицы и bar chart.
- Unit-тесты для `get_feature_importance` в `tests/test_model_service.py`.
- Расширены тесты: `test_models.py` (LinearModel, RandomForestModel), `test_schemas.py` (Pydantic), доп. тесты model_service. Всего 17 тестов.
- Добавлен pytest-cov для `make test-cov`.
- Команды dev/lint/test оформлены в Makefile: `make install`, `make api`, `make grpc`, `make dashboard`, `make proto`, `make lint` (black + flake8 + mypy), `make test`, `make test-cov`, `make check`.
