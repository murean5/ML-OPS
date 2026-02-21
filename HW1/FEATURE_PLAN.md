# План: Feature Importance для ML Service

## Выбранная фича

**Feature Importance** — возможность получить важность признаков для обученной модели. Для `random_forest` — `feature_importances_` из sklearn, для `linear` — абсолютные значения коэффициентов (нормализованные) как proxy для «важности».

Средняя сложность: затрагивает REST, gRPC, dashboard, model_service, требует тестов и документации.

---

## Архитектура

```mermaid
flowchart LR
    Client[REST/gRPC Client] --> API[API Layer]
    API --> ModelService[model_service]
    ModelService --> LoadModel[Load Model]
    LoadModel --> GetImportance[get_feature_importance]
    GetImportance --> RF[RandomForest]
    GetImportance --> Linear[Linear/Ridge]
    RF --> Importances[feature_importances_]
    Linear --> Coefs[coefficients]
```

---

## Файлы для изменения/создания

| Действие | Файл |
| -------- | ---- |
| Создать | FEATURE_PLAN.md — этот план |
| Создать | changelog.md |
| Создать | api.md |
| Изменить | app/services/model_service.py — метод get_feature_importance |
| Изменить | app/api/rest/routes.py — endpoint GET /models/{id}/feature_importance |
| Изменить | app/schemas/models.py — схема FeatureImportanceResponse |
| Изменить | proto/ml_service.proto — RPC GetFeatureImportance |
| Изменить | app/api/grpc/service.py — реализация gRPC |
| Изменить | dashboard/app.py — отображение в UI |
| Создать | tests/ — тесты (pytest) |

---

## Шаги реализации

### 1. Создать FEATURE_PLAN.md
Сохранить этот план в HW1/FEATURE_PLAN.md как референс для работы.

### 2. Model Service
В model_service.py:
- Добавить метод `get_feature_importance(model_id: str) -> dict`:
  - Загрузить модель (аналогично predict)
  - Для random_forest: estimator.feature_importances_
  - Для linear: np.abs(estimator.coef_) нормализованные (сумма=1)
  - Вернуть {"feature_names": ["f0","f1",...], "importance": [0.3, 0.5, ...]}

### 3. REST API
- GET /api/v1/models/{model_id}/feature_importance → FeatureImportanceResponse
- 404 если модель не найдена
- FeatureImportanceResponse: feature_names: List[str], importance: List[float]

### 4. gRPC
- rpc GetFeatureImportance(GetFeatureImportanceRequest) returns (GetFeatureImportanceResponse)
- Перегенерировать proto при изменении

### 5. Dashboard
- В expander каждой модели добавить отображение Feature Importance
- Bar chart / таблица

### 6. Документация
- changelog.md, api.md

### 7. Тесты
- tests/test_model_service.py, tests/test_api.py

### 8. Линтеры и тесты
- black, flake8, mypy, pytest
