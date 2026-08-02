"""
Stage 5 — Execution-based evaluation.

We do NOT compare the model's patch to the gold patch as text — two very
different diffs can both be correct. Instead we apply the model's patch to a
fresh copy of the repo and *run the tests*. A task is 'resolved' iff:

  - every fail_to_pass test now PASSES  (the bug is actually fixed), and
  - every pass_to_pass test STILL passes (no regressions introduced).

This behaviour-based check is the same principle SWE-bench uses and is far more
trustworthy than string similarity.
"""
import subprocess
import tempfile
import shutil
from pathlib import Path
from dataclasses import dataclass
from .registry import Task
from .agent import Trajectory


@dataclass
class Result:
    task_id: str
    resolved: bool
    fail_to_pass_passed: list
    fail_to_pass_failed: list
    pass_to_pass_passed: list
    pass_to_pass_failed: list
    turns: int

    def summary(self) -> str:
        status = "✅ RESOLVED" if self.resolved else "❌ NOT RESOLVED"
        return (f"{self.task_id}: {status} "
                f"(fixed {len(self.fail_to_pass_passed)}/"
                f"{len(self.fail_to_pass_passed) + len(self.fail_to_pass_failed)} target tests, "
                f"{len(self.pass_to_pass_failed)} regressions, {self.turns} turns)")


def _apply_patch(repo: Path, patch_text: str) -> bool:
    # Work from a clean, git-free tree so patch application is deterministic
    # and independent of any repo index state.
    gitdir = repo / ".git"
    if gitdir.exists():
        shutil.rmtree(gitdir)
    patch_file = repo / "_model.patch"
    patch_file.write_text(patch_text)
    proc = subprocess.run(
        ["patch", "-p1", "--forward", "-i", str(patch_file)],
        cwd=repo, capture_output=True, text=True
    )
    return proc.returncode == 0


def _run_test(repo: Path, test_id: str) -> bool:
    """
    Run one test by id (path::TestCase::method) with the stdlib unittest runner
    and the SAME interpreter running the pipeline — no external deps, portable
    to any machine. test_id form: 'tests/test_calc.py::test_divide_by_zero...'
    """
    import sys
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "-q", test_id],
        cwd=repo, capture_output=True, text=True,
        env={**_env(), "PYTHONPATH": str(repo)},
    )
    return proc.returncode == 0


def _env() -> dict:
    import os
    return dict(os.environ)


def evaluate(task: Task, trajectory: Trajectory, repo_template: str | Path) -> Result:
    """Apply the model patch to a clean repo copy and run the test suites."""
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "repo"
        shutil.copytree(repo_template, repo)

        applied = _apply_patch(repo, trajectory.proposed_patch)

        f2p_pass, f2p_fail = [], []
        for t in task.fail_to_pass:
            (f2p_pass if applied and _run_test(repo, t) else f2p_fail).append(t)

        p2p_pass, p2p_fail = [], []
        for t in task.pass_to_pass:
            (p2p_pass if _run_test(repo, t) else p2p_fail).append(t)

        resolved = applied and not f2p_fail and not p2p_fail
        return Result(
            task_id=task.task_id,
            resolved=resolved,
            fail_to_pass_passed=f2p_pass,
            fail_to_pass_failed=f2p_fail,
            pass_to_pass_passed=p2p_pass,
            pass_to_pass_failed=p2p_fail,
            turns=trajectory.turns,
        )
