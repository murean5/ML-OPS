# API Reference

Базовый URL: `http://localhost:8000` (или `http://ml-api:8000` в Docker).

Swagger UI: `/docs`

---

## Health

### GET /api/v1/health

Проверка статуса сервиса.

**Response:**
```json
{
  "status": "healthy",
  "version": "0.1.0"
}
```

### GET /metrics

Prometheus-совместимый endpoint со служебными HTTP-метриками и кастомной histogram `ml_inference_duration_seconds`.

Используется VictoriaMetrics для скрейпа в рамках HW3.

---

## Models

### GET /api/v1/models/available

Список доступных типов моделей.

**Response:** `["linear", "random_forest"]`

### GET /api/v1/models

Список всех обученных моделей.

**Response:**
```json
[
  {
    "model_id": "uuid",
    "model_type": "random_forest",
    "dataset_id": "uuid",
    "hyperparameters": {},
    "created_at": "2024-01-01T00:00:00",
    "status": "trained",
    "metrics": {"r2_score": 0.9, "mae": 0.1, "mse": 0.01, "rmse": 0.1},
    "clearml_model_id": null
  }
]
```

### GET /api/v1/models/{model_id}

Информация о конкретной модели.

**Response:** объект ModelInfo (как в списке выше).

### GET /api/v1/models/{model_id}/feature_importance

**Новый.** Важность признаков модели. Поддерживаются `linear` и `random_forest`.

**Response:**
```json
{
  "feature_names": ["f0", "f1", "f2"],
  "importance": [0.5, 0.3, 0.2]
}
```

**Errors:** 404 — модель не найдена; 400 — тип модели не поддерживает feature importance.

### POST /api/v1/models/train

Обучить модель.

**Request:**
```json
{
  "model_type": "linear",
  "dataset_id": "uuid",
  "hyperparameters": {"alpha": 1.0, "max_iter": 1000}
}
```

**Response:** ModelInfo новой модели.

### POST /api/v1/models/{model_id}/predict

Получить предсказания.

**Request:**
```json
{
  "features": [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]
}
```

Или с именованными признаками:
```json
{
  "features": [{"alcohol": 14.23, "malic_acid": 1.71, "ash": 2.43}]
}
```

**Response:**
```json
{
  "predictions": [5.2, 6.1],
  "model_id": "uuid"
}
```

### PUT /api/v1/models/{model_id}/retrain

Переобучить модель. Form data: `dataset_id`, `hyperparameters` (JSON string).

**Response:** ModelInfo новой модели.

### DELETE /api/v1/models/{model_id}

Удалить модель.

**Response:** `{"message": "Модель {id} успешно удалена"}`

---

## Datasets

### GET /api/v1/datasets

Список датасетов.

### GET /api/v1/datasets/{dataset_id}

Информация о датасете.

### POST /api/v1/datasets/upload

Загрузить датасет. Form: `file` (файл), `format` (csv | json).

### DELETE /api/v1/datasets/{dataset_id}

Удалить датасет.
