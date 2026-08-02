"""
Stage 4 — Agent attempt.

The agent receives the problem statement + repo state and must produce a fix
patch. It NEVER sees the gold patch. This module defines a clean interface so
any model can be plugged in; the demo ships a deterministic 'oracle-ish' agent
so the pipeline runs end-to-end offline without an API key.

Swapping in a real LLM is a ~15-line change inside `LLMAgent.solve()` — call the
model with the prompt, ask it for a unified diff, return that as the patch.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from .registry import Task


@dataclass
class Trajectory:
    """The full record of an agent's attempt — what we ship to clients."""
    task_id: str
    turns: int
    actions: list          # step-by-step transcript
    proposed_patch: str    # the model's fix, as a unified diff


class Agent(ABC):
    @abstractmethod
    def solve(self, task: Task, repo_dir: str) -> Trajectory: ...


class DemoAgent(Agent):
    """
    A stand-in that produces a known-good patch for the example task, so the
    pipeline is runnable with zero external dependencies. Represents the slot
    where a real coding agent (or LLM) would go.
    """
    def solve(self, task: Task, repo_dir: str) -> Trajectory:
        from pathlib import Path
        actions = [
            {"turn": 1, "thought": "Read problem statement and locate divide()."},
            {"turn": 2, "thought": "Reproduce the failing test to confirm the bug."},
            {"turn": 3, "thought": "Guard against divisor == 0; return None."},
            {"turn": 4, "thought": "Re-run tests; all green."},
        ]
        # The demo agent emits a known-good unified diff (produced by `git diff`,
        # so the hunk headers are valid). A real LLM would generate this here.
        patch = (Path(repo_dir) / "gold.patch").read_text()
        return Trajectory(
            task_id=task.task_id,
            turns=len(actions),
            actions=actions,
            proposed_patch=patch,
        )
