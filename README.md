# Annotation Workspace Bundle

This repository is a preserved BGMI annotation workspace built around Label Studio.

It is not a custom frontend application. The bundle exists to:

- open and inspect the existing annotation projects in Label Studio
- keep the local image/label assets that those projects depend on
- optionally run a TFLite ML backend for model-assisted labeling and predictions
- preserve exports, merge artifacts, class distributions, and prior backend run history

## What Is In This Bundle

- `data/label_studio/`: the Label Studio state directory, including the SQLite database, config, imports, uploads, and the embedded `data_20_11_25` dataset copy used by local-file tasks
- `services/ml_backend/`: the TFLite prediction backend, its virtual environment, model files, and preserved history from earlier backend runs
- `data/annotation_artifacts/`: JSON and CSV exports, backups, merge outputs, and class-distribution summaries
- `logs/`: captured logs from earlier Label Studio and ML backend sessions
- `secrets/`: the Label Studio API token file used by the ML backend
- `scripts/`: the canonical operational entrypoints and verification helpers

## Quick Start

Verify the bundle first:

```bash
./scripts/verify-bundle.sh
```

Start Label Studio:

```bash
./scripts/start-label-studio.sh
```

Start the ML backend only if you want model-assisted predictions:

```bash
./scripts/start-ml-backend.sh
```

Then open `http://127.0.0.1:8080/projects`.

## Current Bundle Summary

- Label Studio projects: `6`
- Tasks: `13,541`
- Annotations: `13,541`
- Main local-file dataset root: `data/label_studio/media/upload/data_20_11_25`
- Embedded image tree: `images/train`, `images/val`, `labels/train`, `labels/val`

Project inventory:

- `BGMI HUD`: `1,654` tasks, `674` rectangle labels
- `bgmi_small_15`: `1,664` tasks, `15` rectangle labels plus `9` screen-type choices
- `bgmi_model_training`: `874` tasks, `15` rectangle labels plus `9` screen-type choices
- `bgmi_hud_small15_merged`: `4,213` tasks, merged full-HUD plus small-15 schema
- `bgmi_hud_small15_merged_by_filename`: `2,568` tasks
- `bgmi_hud_small15_merged_by_filename_iou70`: `2,568` tasks

More detail lives in:

- `docs/project_inventory.md`
- `docs/component_guide.md`

## Repository Layout

```text
annotation_website/
├── data/
│   ├── annotation_artifacts/
│   └── label_studio/
├── docs/
├── logs/
├── scripts/
├── secrets/
├── services/
│   └── ml_backend/
├── start_label_studio.sh
├── start_ml_backend.sh
└── start_ml_backend_foreground.sh
```

## Operational Notes

- The Label Studio database is `data/label_studio/label_studio.sqlite3`.
- The Label Studio runtime config is `data/label_studio/.env`.
- The ML backend code is in `services/ml_backend/app/`.
- Historical backend webhook/prediction payloads are in `services/ml_backend/history/prediction_runs/`.
- `services/ml_backend/legacy/` contains an older duplicate `rooter_model.py` snapshot and preserved bytecode, kept only for completeness.

## Compatibility Wrappers

Canonical entrypoints are under `scripts/`.

The following wrappers are kept so older commands still work:

- `./start_label_studio.sh`
- `./start_ml_backend.sh`
- `./start_ml_backend_foreground.sh`
- `./services/ml_backend/start_ml_backend.sh`
- `./services/ml_backend/start_ml_backend_foreground.sh`

## Useful Commands

Print a live summary of the bundle:

```bash
./scripts/describe-bundle.py
```

Check the preserved project counts directly:

```bash
sqlite3 data/label_studio/label_studio.sqlite3 \
  "select count(*) from project; select count(*) from task; select count(*) from task_completion;"
```
