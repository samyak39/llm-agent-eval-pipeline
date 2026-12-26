"""Validate the two documented demo fixtures after running run_pipeline.py."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXPECTED = {"tiny-calc__divide-by-zero-001", "humanize-lite__naturalsize-negative-001"}


def validate(records):
    if not isinstance(records, list) or len(records) != len(EXPECTED):
        raise ValueError("Expected one result per demo task")
    if {row["task_id"] for row in records} != EXPECTED:
        raise ValueError("Missing or duplicated demo task")
    for row in records:
        if row["resolved"] is not True:
            raise ValueError(f"Task failed: {row['task_id']}")
        if not isinstance(row["turns"], int) or row["turns"] < 1 or not row["trajectory"]:
            raise ValueError(f"Missing trace: {row['task_id']}")


if __name__ == "__main__":
    validate(json.loads((ROOT / "trajectory_output.json").read_text()))
    for task in sorted(EXPECTED):
        if not (ROOT / "docker" / f"Dockerfile.{task}").read_text().strip():
            raise SystemExit(f"No Dockerfile for {task}")
    print("Verified both demo results, traces and generated Dockerfiles.")
