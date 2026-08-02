#!/usr/bin/env python3
"""
LLM Agent Evaluation Pipeline — end-to-end demo runner.

Ties the six stages together across a small task set:

    1-2  load tasks from the registry
    3    generate the reproducible (Docker) environment spec
    4    run an agent to produce a fix patch  (demo agent by default)
    5    evaluate by executing the test suites
    6    emit trajectories + a results table

Run:  python run_pipeline.py
"""
import json
from pathlib import Path

from pipeline.registry import Registry
from pipeline.environment import render_dockerfile, build_plan
from pipeline.agent import DemoAgent
from pipeline.evaluate import evaluate

ROOT = Path(__file__).parent

# which example repo backs each task
REPO_FOR_TASK = {
    "tiny-calc__divide-by-zero-001": ROOT / "examples" / "tiny-calc",
    "humanize-lite__naturalsize-negative-001": ROOT / "examples" / "humanize-lite",
}


def main():
    print("=" * 68)
    print("  LLM AGENT EVALUATION PIPELINE  ·  end-to-end demo")
    print("=" * 68)

    reg = Registry().load_dir(ROOT / "tasks")
    agent = DemoAgent()
    (ROOT / "docker").mkdir(exist_ok=True)

    results = []
    trajectories = []
    for task in reg.all():
        repo = REPO_FOR_TASK.get(task.task_id)
        if repo is None:
            continue
        # [3] environment
        (ROOT / "docker" / f"Dockerfile.{task.task_id}").write_text(render_dockerfile(task))
        # [4] agent
        traj = agent.solve(task, str(repo))
        # [5] evaluate
        result = evaluate(task, traj, repo)
        results.append(result)
        trajectories.append({
            "task_id": task.task_id,
            "resolved": result.resolved,
            "turns": traj.turns,
            "trajectory": traj.actions,
        })
        print(f"\n• {task.task_id}")
        print(f"    [3] env: {build_plan(task)['base_image']} (multi-arch)")
        print(f"    [4] agent: patch in {traj.turns} turns")
        print(f"    [5] {result.summary()}")

    # [6] ship trajectories + results table
    (ROOT / "trajectory_output.json").write_text(json.dumps(trajectories, indent=2))
    resolved = sum(r.resolved for r in results)
    print("\n" + "-" * 68)
    print(f"  RESULTS: {resolved}/{len(results)} tasks resolved "
          f"({100 * resolved // max(len(results), 1)}%)  ·  trajectories -> trajectory_output.json")
    print("-" * 68 + "\n")


if __name__ == "__main__":
    main()
