"""
Stage 1-2 — Task sourcing & registry.

In the real world this stage mines merged GitHub PRs that (a) close an issue,
(b) ship a code fix, and (c) include a test that proves the fix. Each becomes a
structured task record. Here we load pre-built example tasks from disk so the
pipeline is runnable offline, but the schema is identical to what a live miner
would emit.
"""
import json
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class Task:
    task_id: str
    repo: str
    language: str
    problem_statement: str
    base_commit: str
    environment: dict
    fail_to_pass: list
    pass_to_pass: list = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
    raw: dict = field(default_factory=dict)

    @classmethod
    def from_json(cls, path: str | Path) -> "Task":
        data = json.loads(Path(path).read_text())
        return cls(
            task_id=data["task_id"],
            repo=data["repo"],
            language=data["language"],
            problem_statement=data["problem_statement"],
            base_commit=data["base_commit"],
            environment=data["environment"],
            fail_to_pass=data.get("fail_to_pass", []),
            pass_to_pass=data.get("pass_to_pass", []),
            metadata=data.get("metadata", {}),
            raw=data,
        )


class Registry:
    """A tiny in-memory registry. Real version = a database keyed by task_id."""

    def __init__(self):
        self._tasks: dict[str, Task] = {}

    def load_dir(self, directory: str | Path) -> "Registry":
        for f in sorted(Path(directory).glob("*.json")):
            task = Task.from_json(f)
            self._tasks[task.task_id] = task
        return self

    def get(self, task_id: str) -> Task:
        return self._tasks[task_id]

    def all(self) -> list[Task]:
        return list(self._tasks.values())

    def __len__(self):
        return len(self._tasks)
