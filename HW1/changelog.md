# Changelog

## [Unreleased]

### Added

- **Feature Importance** — endpoint `GET /api/v1/models/{model_id}/feature_importance` для получения важности признаков обученной модеlи. Типы `linear` (Ridge) и `random_forest`. Для linear — нормализованные коэффициенты, для random_forest — `feature_importances_` из sklearn.
- gRPC RPC `GetFeatureImportance` для той же функциональности.
- Кнопка «Feature Importance» в dashboard (раздел Обучение) для отображения важности признаков в виде таблицы и bar chart.
- Unit-тесты для `get_feature_importance` в `tests/test_model_service.py`.
- Расширены тесты: `test_models.py` (LinearModel, RandomForestModel), `test_schemas.py` (Pydantic), доп. тесты model_service. Всего 17 тестов.
- Добавлен pytest-cov для `make test-cov`.
- Команды dev/lint/test оформлены в Makefile: `make install`, `make api`, `make grpc`, `make dashboard`, `make proto`, `make lint` (black + flake8 + mypy), `make test`, `make test-cov`, `make check`.
