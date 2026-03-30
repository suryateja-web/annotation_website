# ML Backend Service

This directory contains the preserved Label Studio ML backend used for model-assisted predictions.

## Layout

- `.venv/`: Python environment for the backend
- `app/`: active backend code, model files, Docker files, and the WSGI entrypoint
- `history/prediction_runs/`: preserved request/result payloads from earlier backend sessions
- `legacy/`: older duplicate files kept only for completeness
- `requirements.txt`: preserved top-level dependency snapshot from the original workspace

## Normal Usage

From the repository root, use:

```bash
./scripts/start-ml-backend.sh
```

Compatibility wrappers still exist at:

```bash
./start_ml_backend.sh
./services/ml_backend/start_ml_backend.sh
```

## Runtime Dependencies

The backend expects:

- Label Studio running on `http://127.0.0.1:8080` by default
- the API token file at `secrets/label_studio_access_token.txt`
- the Label Studio data directory at `data/label_studio`

Those paths are set automatically by the root `scripts/` entrypoints.
