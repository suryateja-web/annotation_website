# Component Guide

This repository contains three kinds of preserved assets: runtime state, analysis artifacts, and historical support files.

## Runtime State

### `data/label_studio/`

This is the active Label Studio data directory.

Important files:

- `.env`: runtime configuration for the moved bundle
- `label_studio.sqlite3`: projects, tasks, annotations, users, imports
- `label_config.xml`: standalone schema for the large BGMI HUD label set
- `ls_import_yolo.json`: imported annotation bundle with 2527 annotated items
- `media/upload/`: uploaded JSON imports, uploaded images, and the embedded `data_20_11_25` dataset copy

### `services/ml_backend/app/`

This is the code and model directory for the TFLite Label Studio ML backend.

Important files:

- `_wsgi.py`: Flask / Label Studio ML bootstrap
- `rooter_model.py`: TFLite inference adapter used by Label Studio
- `models/best_float16_7_oct.tflite`: preserved inference model
- `models/metadata_7_oct.yaml`: class metadata and input-size metadata
- `Dockerfile`, `docker-compose.yml`, `requirements.txt`: preserved container/runtime files

### `services/ml_backend/.venv/`

Python environment used by the backend. The verification script checks that it can still import the backend dependencies.

## Analysis Artifacts

### `data/annotation_artifacts/`

These are preserved exports and post-processing outputs.

- `bgmi_hud_backup_20260217_051751.json`: full project-style export with 2549 items
- `bgmi_hud_backup_before_dedupe_20260217_213434.json`: 100-item snapshot from a pre-dedupe stage
- `bgmi_hud_backup_modified_iou50_20260217_215106.json`: merge/dedupe output with `modified_annotations` and an IOU threshold of `0.50`
- `bgmi_hud_class_distribution_20260217_221354.csv`: class counts
- `bgmi_hud_class_distribution_20260217_221354.json`: class-count summary plus project metadata
- `bgmi_hud_class_distribution_prob.csv`: class probabilities
- `frame_marks_all_20260216_204409.json`: frame/screen-state mapping that appears to support the smaller screen-type labeling workflow

## Historical Support Files

### `services/ml_backend/history/prediction_runs/`

Preserved backend run payloads. These directories contain files such as:

- `event.json`
- `job_result.json`

They appear to be saved request/result payloads from earlier prediction sessions. They are useful for forensics and historical debugging, but they are not required to run the backend now.

### `logs/`

- `label_studio.out`: historical Label Studio console output
- `ml_backend.log`: historical backend console output, including an old missing-token failure from before the current refactor

### `services/ml_backend/legacy/`

Preserved duplicates and generated cache files that are not part of the current runtime path.

## Recommended Entry Points

Use these scripts from the repository root:

- `./scripts/start-label-studio.sh`
- `./scripts/start-ml-backend.sh`
- `./scripts/verify-bundle.sh`
- `./scripts/describe-bundle.py`
