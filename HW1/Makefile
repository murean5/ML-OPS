.PHONY: help all start stop restart status logs clean test build minikube-start minikube-stop minikube-deploy minikube-clean minikube-build minikube-port-forward minikube-port-forward-stop install api grpc dashboard proto lint test test-cov check

help:
	@echo "Dev команды:"
	@echo "  make install           - Установить зависимости (poetry install)"
	@echo "  make api              - Запустить REST API"
	@echo "  make grpc             - Запустить gRPC сервер"
	@echo "  make dashboard        - Запустить Streamlit дашборд"
	@echo "  make proto            - Перегенерировать gRPC stubs из proto"
	@echo ""
	@echo "Линтеры и тесты:"
	@echo "  make lint             - Black (автофикс) + flake8 + mypy"
	@echo "  make test             - Запустить pytest"
	@echo "  make test-cov         - Pytest с coverage"
	@echo "  make check            - lint + test (перед коммитом)"
	@echo ""
	@echo "Основные команды:"
	@echo "  make all              - Запустить все сервисы (ClearML + Minikube)"
	@echo "  make start            - Запустить ClearML (docker-compose)"
	@echo "  make stop             - Остановить ClearML"
	@echo "  make status           - Статус контейнеров"
	@echo "  make logs             - Логи контейнеров"
	@echo "  make clean            - Удалить все контейнеры и volumes"
	@echo ""
	@echo "Minikube команды:"
	@echo "  make minikube-start   - Запустить minikube и развернуть сервисы"
	@echo "  make minikube-stop   - Остановить развертывание"
	@echo "  make minikube-port-forward - Port forwarding для доступа к сервисам"
	@echo "  make minikube-clean   - Очистить развертывание"
	@echo "  make minikube-update-secret - Обновить Secret из .env файла"

install:
	poetry install

api:
	poetry run uvicorn app.main:app --reload

grpc:
	poetry run python grpc_server.py

dashboard:
	poetry run streamlit run dashboard/app.py

proto:
	poetry run python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. proto/ml_service.proto

lint:
	@echo "=== Проблемы (до автофикса) ==="
	-poetry run black --check .
	-poetry run flake8 app/ dashboard/ tests/
	-poetry run mypy app/
	@echo ""
	@echo "=== Black форматирование ==="
	poetry run black .

test:
	poetry run pytest

test-cov:
	poetry run pytest --cov=app --cov-report=term-missing

check: lint test
	@echo "Check OK"

all: start minikube-start minikube-port-forward
	@echo ""
	@echo "Все сервисы запущены!"
	@echo "ClearML Web UI: http://localhost:8080"
	@echo "REST API: http://localhost:8000"
	@echo "Dashboard: http://localhost:8501"
	@echo "MinIO Console: http://localhost:9001"

start:
	@echo "Запуск ClearML и зависимостей..."
	@docker-compose up -d
	@sleep 15
	@docker-compose ps

stop:
	@docker-compose stop

restart: stop start

status:
	@docker-compose ps

logs:
	@docker-compose logs -f

clean:
	@docker-compose down -v

minikube-start:
	@echo "Запуск minikube..."
	@minikube start --driver=docker || true
	@make minikube-build
	@make minikube-deploy
	@echo "Ожидание готовности сервисов..."
	@kubectl wait --for=condition=available --timeout=300s deployment/ml-api -n ml-service || true
	@kubectl wait --for=condition=available --timeout=300s deployment/ml-dashboard -n ml-service || true
	@kubectl wait --for=condition=available --timeout=300s deployment/minio -n ml-service || true
	@echo "Сервисы развернуты! Запустите: make minikube-port-forward"

minikube-build:
	@echo "Сборка образов..."
	@eval $$(minikube docker-env) && docker build -f docker/Dockerfile.api -t ml-api:latest .
	@eval $$(minikube docker-env) && docker build -f docker/Dockerfile.grpc -t ml-grpc:latest .
	@eval $$(minikube docker-env) && docker build -f docker/Dockerfile.dashboard -t ml-dashboard:latest .

minikube-deploy: minikube-update-secret
	@kubectl apply -f k8s/namespace.yaml
	@kubectl apply -f k8s/minio/pvc.yaml
	@kubectl apply -f k8s/api/pvc.yaml
	@kubectl apply -f k8s/minio/deployment.yaml
	@kubectl apply -f k8s/minio/service.yaml
	@kubectl wait --for=condition=available --timeout=120s deployment/minio -n ml-service || true
	@sleep 10
	@kubectl apply -f k8s/minio/job-init.yaml
	@sleep 5
	@kubectl apply -k k8s/

minikube-update-secret:
	@bash scripts/update-secret.sh
	@kubectl apply -f k8s/secret.yaml

minikube-stop:
	@kubectl delete -k k8s/ --ignore-not-found=true || true
	@kubectl delete -f k8s/api/pvc.yaml --ignore-not-found=true || true
	@kubectl delete -f k8s/minio/pvc.yaml --ignore-not-found=true || true

minikube-port-forward:
	@bash scripts/port-forward.sh

minikube-port-forward-stop:
	@bash scripts/port-forward-stop.sh

minikube-clean: minikube-stop minikube-port-forward-stop
	@kubectl delete namespace ml-service --ignore-not-found=true || true
