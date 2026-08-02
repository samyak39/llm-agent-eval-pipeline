# Architecture notes

## Why execution-based evaluation?

Text-similarity scoring (BLEU, diff overlap) between a model's patch and the
human "gold" patch is unreliable: two syntactically different patches can be
semantically identical, and a patch that looks similar can still be wrong. The
only trustworthy question is **does the code now behave correctly?** — which we
answer by running the test suite.

## The fail_to_pass / pass_to_pass split

Each task carries two sets of tests:

- **fail_to_pass** — fail on the buggy base commit, pass once the issue is
  fixed. These *define* the task: resolving it means flipping every one of these
  from red to green.
- **pass_to_pass** — pass both before and after. These are the regression guard:
  a "fix" that breaks existing behaviour is rejected, even if it satisfies the
  target test.

A task is **resolved** iff: patch applies cleanly ∧ all fail_to_pass pass ∧ all
pass_to_pass still pass.

## Reproducibility

Non-determinism is the enemy of a benchmark. Two mitigations:

1. **Pinned environments** — exact Python version and dependency versions per
   task, captured in the task record and baked into a generated Dockerfile.
2. **Multi-architecture images** — build for linux/amd64 and linux/arm64 so a
   result on a cloud x86 runner matches a result on an ARM laptop.

## Extension points

- **Agent** (`pipeline/agent.py`) — implement `Agent.solve()` to benchmark any
  model or agent scaffold.
- **Task source** (`pipeline/registry.py`) — replace the on-disk loader with a
  live GitHub PR miner to grow the task set automatically.
- **Metrics** — beyond binary resolved/unresolved, the trajectory records turn
  counts, enabling efficiency analysis (resolved-per-turn, etc.).
