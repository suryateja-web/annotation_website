#!/usr/bin/env python3

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Iterable


REPO_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = REPO_DIR / "data" / "label_studio"
ARTIFACTS_DIR = REPO_DIR / "data" / "annotation_artifacts"
DB_PATH = DATA_DIR / "label_studio.sqlite3"


def count_files(path: Path) -> int:
    return sum(1 for p in path.rglob("*") if p.is_file())


def human_size(num_bytes: int) -> str:
    value = float(num_bytes)
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if value < 1024.0 or unit == "TB":
            return f"{value:.1f}{unit}"
        value /= 1024.0
    return f"{num_bytes}B"


def file_size(path: Path) -> str:
    return human_size(path.stat().st_size)


def query_projects(con: sqlite3.Connection) -> Iterable[tuple[int, str, int, int, int, int, int]]:
    rows = []
    for project_id, title, label_config in con.execute(
        "select id, title, label_config from project order by id"
    ):
        tasks, annotations, predictions = con.execute(
            """
            select count(*), coalesce(sum(total_annotations), 0), coalesce(sum(total_predictions), 0)
            from task
            where project_id = ?
            """,
            (project_id,),
        ).fetchone()
        label_count = label_config.count("<Label value=") if label_config else 0
        choice_count = label_config.count("<Choice value=") if label_config else 0
        rows.append((project_id, title, tasks, annotations, predictions, label_count, choice_count))
    return rows


def main() -> None:
    if not DB_PATH.exists():
        raise SystemExit(f"Missing database: {DB_PATH}")

    con = sqlite3.connect(DB_PATH)

    project_count = con.execute("select count(*) from project").fetchone()[0]
    task_count = con.execute("select count(*) from task").fetchone()[0]
    annotation_count = con.execute("select count(*) from task_completion").fetchone()[0]

    print("Repository")
    print(f"  root: {REPO_DIR}")
    print(f"  label_studio_data: {DATA_DIR}")
    print(f"  annotation_artifacts: {ARTIFACTS_DIR}")
    print()

    print("Counts")
    print(f"  projects: {project_count}")
    print(f"  tasks: {task_count}")
    print(f"  annotations: {annotation_count}")
    print(f"  label_studio_files: {count_files(DATA_DIR)}")
    print(f"  artifact_files: {count_files(ARTIFACTS_DIR)}")
    print()

    print("Projects")
    for project_id, title, tasks, annotations, predictions, labels, choices in query_projects(con):
        schema = f"{labels} labels"
        if choices:
            schema += f", {choices} choices"
        print(
            f"  [{project_id}] {title}: tasks={tasks}, annotations={annotations}, "
            f"predictions={predictions}, schema={schema}"
        )
    print()

    print("Artifacts")
    for artifact_path in sorted(ARTIFACTS_DIR.iterdir()):
        if artifact_path.is_file():
            print(f"  {artifact_path.name}: {file_size(artifact_path)}")
    print()

    import_bundle = DATA_DIR / "ls_import_yolo.json"
    if import_bundle.exists():
        obj = json.loads(import_bundle.read_text())
        print("Standalone Import Bundle")
        print(f"  ls_import_yolo.json items: {len(obj)}")
        print(f"  ls_import_yolo.json size: {file_size(import_bundle)}")


if __name__ == "__main__":
    main()
