"""REST API endpoints."""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from typing import List
from app.schemas.models import (
    TrainRequest,
    PredictRequest,
    PredictResponse,
    ModelInfo,
    DatasetInfo,
    HealthResponse,
    FeatureImportanceResponse,
)
from app.services.model_service import model_service
from app.services.dataset_service import dataset_service
from app.core.logging import logger

router = APIRouter(prefix="/api/v1", tags=["ML Service"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Проверка статуса сервиса."""
    logger.info("Health\u200b check сервиса")
    return HealthResponse(status="healthy", version="0.1.0")


@router.get("/models/available", response_model=List[str])
async def get_available_models():
    """Получить список доступных типов моделей."""
    logger.info("Request списка доступных моделей")
    return model_service.get_available_model_types()


@router.get("/models", response_model=List[ModelInfo])
async def get_models():
    """Получить список всех обученных моделей."""
    logger.info("Запрос списка моделей")
    models = model_service.get_all_models()
    return [ModelInfo(**model) for model in models]


@router.post("/models/train", response_model=ModelInfo)
async def train_model(request: TrainRequest):
    """Обучить модель."""
    logger.info(
        "Запрос на обучение модели",
        extra={"model_type": request.model_type, "dataset_id": request.dataset_id},
    )

    try:
        X, y = dataset_service.load_dataset(request.dataset_id)

        model_id = model_service.train_model(
            model_type=request.model_type,
            dataset_id=request.dataset_id,
            hyperparameters=request.hyperparameters,
            X=X,
            y=y,
        )

        model_info = model_service.get_model(model_id)
        if not model_info:
            raise HTTPException(status_code=500, detail="Error при создании модели")

        return ModelInfo(**model_info)
    except ValueError as e:
        logger.error("Error при обучении модели")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("Unexpected error при обучении модели")
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.post("/models/{model_id}/predict", response_model=PredictResponse)
async def predict(model_id: str, request: PredictRequest):
    """Получить предсказания от модели."""
    logger.info("Request на получение predict")

    try:
        predictions = model_service.predict(model_id, request.features)
        return PredictResponse(predictions=predictions, model_id=model_id)
    except ValueError as e:
        logger.error("Error при получении предсказаний")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error("Unexpected error при predict")
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.put("/models/{model_id}/retrain", response_model=ModelInfo)
async def retrain_model(
    model_id: str,
    dataset_id: str = Form(...),
    hyperparameters: str = Form("{}"),
):
    """Переобучить модель."""
    logger.info("Request на retrain модели")

    try:
        import json
        hyperparams_dict = json.loads(hyperparameters) if hyperparameters else {}

        X, y = dataset_service.load_dataset(dataset_id)

        new_model_id = model_service.retrain_model(
            model_id=model_id,
            dataset_id=dataset_id,
            hyperparameters=hyperparams_dict,
            X=X,
            y=y,
        )

        model_info = model_service.get_model(new_model_id)
        if not model_info:
            raise HTTPException(status_code=500, detail="Error при создании модели")

        return ModelInfo(**model_info)
    except ValueError as e:
        logger.error("Error при переобучении модели")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("Неожиданная ошибка при переобучении модели")
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.get("/models/{model_id}", response_model=ModelInfo)
async def get_model(model_id: str):
    """Получить информацию о модели."""
    logger.info(f"Request info о модели {model_id}")

    model_info = model_service.get_model(model_id)
    if not model_info:
        raise HTTPException(status_code=404, detail=f"Модеl {model_id} не найдена")

    return ModelInfo(**model_info)


@router.get("/models/{model_id}/feature_importance", response_model=FeatureImportanceResponse)
async def get_feature_importance(model_id: str):
    """Получить важность признаков модели."""
    logger.info(f"Request feature importance для модели {model_id}")

    try:
        result = model_service.get_feature_importance(model_id)
        return FeatureImportanceResponse(**result)
    except ValueError as e:
        err_msg = str(e)
        if "не найдена" in err_msg or "не может быть загружена" in err_msg:
            raise HTTPException(status_code=404, detail=err_msg)
        raise HTTPException(status_code=400, detail=err_msg)


@router.delete("/models/{model_id}")
async def delete_model(model_id: str):
    """Удалить модель."""
    logger.info("Request на delete модели")

    success = model_service.delete_model(model_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Модеl {model_id} не найдена")

    return {"message": f"Модеl {model_id} успешно удалена"}


@router.get("/datasets", response_model=List[DatasetInfo])
async def get_datasets():
    """Получить список всех датасетов."""
    logger.info("Request списка datasets")
    datasets = dataset_service.get_all_datasets()
    return [DatasetInfo(**dataset) for dataset in datasets]


@router.post("/datasets/upload", response_model=DatasetInfo)
async def upload_dataset(
    file: UploadFile = File(...),
    format: str = Form("csv"),
):
    """Загрузить датасет."""
    logger.info("Запрос на загрузку датасета")

    if format not in ["csv", "json"]:
        raise HTTPException(status_code=400, detail="Only форматы csv и json")

    try:
        content = await file.read()
        dataset_id = dataset_service.upload_dataset(file.filename, content, format)

        dataset_info = dataset_service.get_dataset(dataset_id)
        if not dataset_info:
            raise HTTPException(status_code=500, detail="Error при загрузке dataset")

        return DatasetInfo(**dataset_info)
    except Exception as e:
        logger.error(f"Error при upload датасета: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")


@router.get("/datasets/{dataset_id}", response_model=DatasetInfo)
async def get_dataset(dataset_id: str):
    """Получить информацию о датасете."""
    logger.info(f"Request info о датасете {dataset_id}")
    
    dataset_info = dataset_service.get_dataset(dataset_id)
    if not dataset_info:
        raise HTTPException(status_code=404, detail=f"Dataset {dataset_id} не найден")
    
    return DatasetInfo(**dataset_info)


@router.delete("/datasets/{dataset_id}")
async def delete_dataset(dataset_id: str):
    """Удалить датасет."""
    logger.info("Request на delete датасета")

    success = dataset_service.delete_dataset(dataset_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Датасет {dataset_id} не найден")

    return {"message": f"Датасeт {dataset_id} успешно удален"}
