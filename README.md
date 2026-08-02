# 🤖 LLM Agent Evaluation Pipeline

A reproducible pipeline for **evaluating autonomous LLM coding agents** on real, long-horizon software-engineering tasks — mine a fixed GitHub issue, rebuild the repo at its pre-fix state in a container, let an agent attempt the fix, and score it by **actually running the tests**.

> 🎓 Built as my **B.Tech dissertation project** (Artificial Intelligence & Data Science). It's an independent, educational reimplementation of the ideas behind execution-based agent benchmarks like **[SWE-bench](https://www.swebench.com/)** — everything here uses public / synthetic data and none of it is tied to any employer's systems.

---

## The idea in one line

> Can an AI agent fix a real bug? Don't ask it — **give it the broken repo, take its patch, and run the tests.**

Comparing an agent's patch to the human's fix as *text* is misleading — two very different diffs can both be correct. This pipeline uses **execution-based evaluation**: a task is *resolved* only if the previously-failing test now passes **and** nothing else breaks.

---

## Pipeline architecture

```
┌─────────────┐   ┌─────────────┐   ┌──────────────┐   ┌───────────┐   ┌────────────┐   ┌────────────┐
│ 1. SOURCE   │──▶│ 2. REGISTRY │──▶│ 3. ENVIRONMENT│──▶│ 4. AGENT  │──▶│ 5. EVALUATE│──▶│ 6. SHIP    │
│ mine fixed  │   │ structured  │   │ reproducible │   │ attempts  │   │ run tests, │   │ trajectory │
│ GitHub PRs  │   │ JSON tasks  │   │ Docker image │   │ a patch   │   │ score it   │   │ + result   │
└─────────────┘   └─────────────┘   └──────────────┘   └───────────┘   └────────────┘   └────────────┘
```

| Stage | What it does | Code |
|-------|--------------|------|
| **1–2 · Registry** | Load structured task records (problem, base commit, gold + test patches, target tests) | [`pipeline/registry.py`](pipeline/registry.py) |
| **3 · Environment** | Generate a **multi-arch Dockerfile** pinned to the task's exact deps & commit — the reproducibility core | [`pipeline/environment.py`](pipeline/environment.py) |
| **4 · Agent** | Pluggable interface; the agent sees the problem + repo (never the gold patch) and returns a fix diff | [`pipeline/agent.py`](pipeline/agent.py) |
| **5 · Evaluate** | Apply the patch to a clean copy, run `fail_to_pass` + `pass_to_pass` suites, decide *resolved* | [`pipeline/evaluate.py`](pipeline/evaluate.py) |
| **6 · Ship** | Emit the full trajectory (turns + actions) and result as JSON | [`run_pipeline.py`](run_pipeline.py) |

---

## Key design decisions

- **Execution-based, not text-based.** A task passes only if tests pass — behaviour, not string similarity. This is the single most important choice and mirrors SWE-bench.
- **`fail_to_pass` vs `pass_to_pass`.** The target test must flip from failing → passing (bug fixed), while regression tests must *stay* passing (nothing else broken). A fix that breaks other tests is not a fix.
- **Reproducibility via containers.** Each task generates a Dockerfile pinned to a Python version, exact dependencies, and the pre-fix commit, targeting both `linux/amd64` and `linux/arm64` so results are identical across machines.
- **Pluggable agent.** Swapping the demo agent for a real LLM is a ~15-line change in `agent.py` — call the model, ask for a unified diff, return it.
- **Zero-dependency demo.** The runnable example uses only the Python standard library (`unittest`), so `python run_pipeline.py` works anywhere with no installs.

---

## Run it

```bash
git clone https://github.com/samyak39/llm-agent-eval-pipeline.git
cd llm-agent-eval-pipeline
python run_pipeline.py
```

Expected output:

```
• tiny-calc__divide-by-zero-001
    [5] ✅ RESOLVED (fixed 1/1 target tests, 0 regressions, 4 turns)
• humanize-lite__naturalsize-negative-001
    [5] ✅ RESOLVED (fixed 1/1 target tests, 0 regressions, 4 turns)
--------------------------------------------------------------------
  RESULTS: 2/2 tasks resolved (100%)  ·  trajectories -> trajectory_output.json
```

The demo runs two tasks: a `divide()` that crashes on divide-by-zero ([`examples/tiny-calc`](examples/tiny-calc)), and a `naturalsize()` that mishandles negative byte counts ([`examples/humanize-lite`](examples/humanize-lite), modeled on a real edge case in the MIT-licensed `humanize` library). Generated container specs land in `docker/`.

---

## Plugging in a real LLM

`pipeline/agent.py` defines an `Agent` interface. A real implementation:

```python
class LLMAgent(Agent):
    def solve(self, task, repo_dir):
        prompt = build_prompt(task, repo_dir)      # problem + relevant files
        diff = call_model(prompt)                  # ask the LLM for a unified diff
        return Trajectory(task.task_id, turns=..., actions=..., proposed_patch=diff)
```

Everything downstream (evaluation, scoring, trajectory export) stays identical.

---

## Repository layout

```
llm-agent-eval-pipeline/
├── run_pipeline.py          # orchestrates all 6 stages
├── pipeline/
│   ├── registry.py          # stage 1-2  task loading
│   ├── environment.py       # stage 3    Dockerfile generation
│   ├── agent.py             # stage 4    agent interface + demo agent
│   └── evaluate.py          # stage 5    execution-based scoring
├── tasks/
│   └── example_task.json    # the task schema (SWE-bench-style)
├── examples/
│   ├── tiny-calc/           # buggy divide() the agent fixes
│   └── humanize-lite/       # buggy naturalsize() edge case
└── docs/architecture.md     # deeper design notes
```

---

## What I learned building this

- Why **execution-based** evaluation beats similarity metrics for code
- How to make evaluation **reproducible** with pinned, multi-arch containers
- Designing a **pluggable** agent boundary so any model can be benchmarked
- The `fail_to_pass` / `pass_to_pass` framing that separates *fixing* from *not breaking*

---

**Samyak Jain** · Software Engineer @ Ethara AI · [Portfolio](https://samyak39.github.io) · [LinkedIn](https://linkedin.com/in/samyak39) · [GitHub](https://github.com/samyak39)

*Independent educational project. Not affiliated with or derived from any employer's proprietary systems.*
