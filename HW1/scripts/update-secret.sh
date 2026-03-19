#!/bin/bash

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
ENV_FILE="$PROJECT_DIR/.env"
SECRET_FILE="$PROJECT_DIR/k8s/secret.yaml"

CLEARML_API_ACCESS_KEY=""
CLEARML_API_SECRET_KEY=""

if [ -f "$ENV_FILE" ]; then
    CLEARML_API_ACCESS_KEY=$(grep "^CLEARML_API_ACCESS_KEY=" "$ENV_FILE" | cut -d '=' -f2- | tr -d '"' | tr -d "'" | xargs)
    CLEARML_API_SECRET_KEY=$(grep "^CLEARML_API_SECRET_KEY=" "$ENV_FILE" | cut -d '=' -f2- | tr -d '"' | tr -d "'" | xargs)
else
    echo "⚠️  Файл .env не найден: $ENV_FILE"
    echo "   Продолжаю с пустыми ClearML credentials. Интеграция с ClearML будет отключена."
fi

cat > "$SECRET_FILE" <<EOF
apiVersion: v1
kind: Secret
metadata:
  name: ml-service-secret
  namespace: ml-service
type: Opaque
stringData:
  CLEARML_API_ACCESS_KEY: "$CLEARML_API_ACCESS_KEY"
  CLEARML_API_SECRET_KEY: "$CLEARML_API_SECRET_KEY"
EOF

if [ -n "$CLEARML_API_ACCESS_KEY" ] && [ -n "$CLEARML_API_SECRET_KEY" ]; then
    echo "✅ Secret обновлен из .env файла: $SECRET_FILE"
    echo "   CLEARML_API_ACCESS_KEY: ${CLEARML_API_ACCESS_KEY:0:10}..."
    echo "   CLEARML_API_SECRET_KEY: ${#CLEARML_API_SECRET_KEY} символов"
else
    echo "✅ Secret создан с пустыми ClearML credentials: $SECRET_FILE"
fi
