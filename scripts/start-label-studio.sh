#!/usr/bin/env bash
set -euo pipefail

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

require_path "$DATA_DIR" "Label Studio data directory"
require_path "$DATA_DIR/label_studio.sqlite3" "Label Studio SQLite database"
require_path "$LABEL_STUDIO_LOCAL_ROOT" "embedded local-files dataset root"

LABEL_STUDIO_BIN="$(find_label_studio_bin)"
mkdir -p "$LOG_DIR"

export LABEL_STUDIO_BASE_DATA_DIR="$DATA_DIR"
export LABEL_STUDIO_LOCAL_FILES_SERVING_ENABLED=true
export LABEL_STUDIO_LOCAL_FILES_DOCUMENT_ROOT="$LABEL_STUDIO_LOCAL_ROOT"
export LABEL_STUDIO_PORT
export DEBUG="${DEBUG:-false}"
export DOMAIN_FROM_REQUEST=true

exec "$LABEL_STUDIO_BIN" start \
  --data-dir "$DATA_DIR" \
  --internal-host 0.0.0.0 \
  --port "$LABEL_STUDIO_PORT"
