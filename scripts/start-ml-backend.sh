#!/usr/bin/env bash
set -euo pipefail

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

require_path "$LABEL_STUDIO_API_TOKEN_FILE" "Label Studio API token"
require_path "$ML_BACKEND_PYTHON" "ML backend Python interpreter"
require_path "$ML_BACKEND_APP_DIR/_wsgi.py" "ML backend entrypoint"
require_path "$ML_BACKEND_APP_DIR/models/best_float16_7_oct.tflite" "TFLite model"
require_path "$ML_BACKEND_APP_DIR/models/metadata_7_oct.yaml" "model metadata"

mkdir -p "$LOG_DIR"

export LABEL_STUDIO_API_KEY="$(<"$LABEL_STUDIO_API_TOKEN_FILE")"
export LABEL_STUDIO_URL
export LABEL_STUDIO_BASE_DATA_DIR="$DATA_DIR"
export LABEL_STUDIO_UPLOAD_DIR="$DATA_DIR/media/upload"
export LOCAL_FILES_DOCUMENT_ROOT="$LABEL_STUDIO_LOCAL_ROOT"

exec "$ML_BACKEND_PYTHON" "$ML_BACKEND_APP_DIR/_wsgi.py" \
  -p "$ML_BACKEND_PORT" \
  --host 0.0.0.0 \
  "$@"
