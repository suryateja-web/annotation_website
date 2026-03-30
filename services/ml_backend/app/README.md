# TFLite Backend App

This directory contains the runnable Label Studio ML backend application.

## Important Files

- `_wsgi.py`: app bootstrap
- `rooter_model.py`: TFLite inference adapter
- `models/best_float16_7_oct.tflite`: preserved model
- `models/metadata_7_oct.yaml`: class metadata
- `Dockerfile`, `docker-compose.yml`, `requirements.txt`: preserved runtime/container assets

## Running It

Use the repository-level scripts instead of invoking this directory directly:

```bash
../../scripts/start-ml-backend.sh
```

That ensures the correct paths are exported for:

- Label Studio URL
- API token
- Label Studio data directory
- local upload directory
