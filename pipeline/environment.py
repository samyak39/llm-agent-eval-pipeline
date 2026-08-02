"""
Stage 3 — Reproducible environment.

The hardest, most valuable part of the pipeline: given a task, produce a
*deterministic* environment where the repo can be checked out at exactly the
pre-fix commit and its tests run identically on any machine or CPU architecture.

In production this emits multi-arch Docker images (linux/amd64 + linux/arm64)
pushed to a registry. Here we generate the Dockerfile text so you can see
exactly what that image would contain — and, for the offline demo, we provide a
local runner that reproduces the same steps without needing Docker installed.
"""
from textwrap import dedent
from .registry import Task


def render_dockerfile(task: Task) -> str:
    """Produce a reproducible Dockerfile pinned to the task's environment."""
    env = task.environment
    py = env.get("python_version", "3.11")
    deps = " ".join(env.get("dependencies", []))
    install = env.get("install", "pip install -e .")
    return dedent(f"""\
        # Auto-generated for task: {task.task_id}
        # Multi-arch base so the image builds identically on amd64 and arm64.
        FROM --platform=$TARGETPLATFORM python:{py}-slim

        # Deterministic: no cache, pinned deps, fixed workdir.
        ENV PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1
        WORKDIR /workspace

        # In the real pipeline the repo is cloned and hard-reset to base_commit:
        #   RUN git clone <repo> . && git checkout {task.base_commit}
        COPY repo/ /workspace/

        RUN pip install {deps} && {install}

        # The agent server mounts here and runs its solve loop.
        CMD ["pytest", "-q"]
        """)


def build_plan(task: Task) -> dict:
    """A machine-readable description of how the env would be built (for logs)."""
    return {
        "task_id": task.task_id,
        "base_image": f"python:{task.environment.get('python_version', '3.11')}-slim",
        "platforms": ["linux/amd64", "linux/arm64"],
        "checkout": task.base_commit,
        "reproducible": True,
    }
