#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

DATA_DIR="${DATA_DIR:-$REPO_DIR/data/label_studio}"
ANNOTATION_ARTIFACTS_DIR="${ANNOTATION_ARTIFACTS_DIR:-$REPO_DIR/data/annotation_artifacts}"
ML_BACKEND_DIR="${ML_BACKEND_DIR:-$REPO_DIR/services/ml_backend}"
ML_BACKEND_APP_DIR="${ML_BACKEND_APP_DIR:-$ML_BACKEND_DIR/app}"
LABEL_STUDIO_API_TOKEN_FILE="${LABEL_STUDIO_API_TOKEN_FILE:-$REPO_DIR/secrets/label_studio_access_token.txt}"
LOG_DIR="${LOG_DIR:-$REPO_DIR/logs}"

LABEL_STUDIO_PORT="${LABEL_STUDIO_PORT:-8080}"
ML_BACKEND_PORT="${ML_BACKEND_PORT:-9090}"
LABEL_STUDIO_URL="${LABEL_STUDIO_URL:-http://127.0.0.1:$LABEL_STUDIO_PORT}"
LABEL_STUDIO_LOCAL_ROOT="${LABEL_STUDIO_LOCAL_ROOT:-$DATA_DIR/media/upload/data_20_11_25}"
ML_BACKEND_PYTHON="${ML_BACKEND_PYTHON:-$ML_BACKEND_DIR/.venv/bin/python}"

find_label_studio_bin() {
  if [[ -n "${LABEL_STUDIO_BIN:-}" && -x "${LABEL_STUDIO_BIN:-}" ]]; then
    printf '%s\n' "$LABEL_STUDIO_BIN"
    return 0
  fi

  if [[ -x /home/ec2-user/.local/bin/label-studio ]]; then
    printf '%s\n' "/home/ec2-user/.local/bin/label-studio"
    return 0
  fi

  if command -v label-studio >/dev/null 2>&1; then
    command -v label-studio
    return 0
  fi

  echo "Unable to find the Label Studio CLI. Set LABEL_STUDIO_BIN or install label-studio." >&2
  return 1
}

require_path() {
  local path="$1"
  local label="${2:-$1}"
  if [[ ! -e "$path" ]]; then
    echo "Missing required path: $label ($path)" >&2
    exit 1
  fi
}
