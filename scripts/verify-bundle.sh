#!/usr/bin/env bash
set -euo pipefail

source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

echo "Checking required paths..."
require_path "$DATA_DIR" "Label Studio data directory"
require_path "$DATA_DIR/.env" "Label Studio .env"
require_path "$DATA_DIR/label_studio.sqlite3" "Label Studio SQLite database"
require_path "$LABEL_STUDIO_LOCAL_ROOT" "embedded dataset root"
require_path "$ANNOTATION_ARTIFACTS_DIR" "annotation artifacts directory"
require_path "$ML_BACKEND_DIR" "ML backend directory"
require_path "$ML_BACKEND_APP_DIR/_wsgi.py" "ML backend entrypoint"
require_path "$LABEL_STUDIO_API_TOKEN_FILE" "Label Studio API token"

echo
echo "Checking SQLite counts..."
sqlite3 "$DATA_DIR/label_studio.sqlite3" \
  "select 'projects', count(*) from project union all select 'tasks', count(*) from task union all select 'annotations', count(*) from task_completion;"

echo
echo "Checking backend Python environment..."
"$ML_BACKEND_PYTHON" - <<'PY'
import label_studio_ml
import numpy
from PIL import Image
print("ml_backend_python_ok")
PY

echo
echo "Checking Local Files storage roots..."
DATA_DIR="$DATA_DIR" LABEL_STUDIO_LOCAL_ROOT="$LABEL_STUDIO_LOCAL_ROOT" python3 - <<'PY'
import os
import sqlite3
import sys
from pathlib import Path

db_path = Path(os.environ["DATA_DIR"]) / "label_studio.sqlite3"
local_root = Path(os.environ["LABEL_STUDIO_LOCAL_ROOT"])
conn = sqlite3.connect(db_path)
rows = conn.execute(
    """
    select l.id, i.project_id, l.path
    from io_storages_localfilesmixin l
    join io_storages_localfilesimportstorage i
      on i.localfilesmixin_ptr_id = l.id
    order by l.id
    """
).fetchall()

problems = []
for storage_id, project_id, path in rows:
    path_obj = Path(path)
    if "/home/ec2-user/model_training/" in path:
        problems.append(f"storage {storage_id} project {project_id}: stale path {path}")
    if not path_obj.exists():
        problems.append(f"storage {storage_id} project {project_id}: missing path {path}")
    if local_root not in path_obj.parents and path_obj != local_root:
        problems.append(
            f"storage {storage_id} project {project_id}: outside local root {path}"
        )

if problems:
    for problem in problems:
        print(problem)
    sys.exit(1)

print(f"localfiles_storage_ok ({len(rows)} roots)")
PY

echo
echo "Checking Label Studio CLI..."
if LABEL_STUDIO_BIN="$(find_label_studio_bin 2>/dev/null)"; then
  echo "label_studio_cli=$LABEL_STUDIO_BIN"
else
  echo "label_studio_cli=missing"
fi

echo
echo "Bundle summary:"
"$REPO_DIR/scripts/describe-bundle.py"
