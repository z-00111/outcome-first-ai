# AGENTS.md — repository memory

## What this repo is

An independent research spike on "Outcome-First AI": can a system detect its own inadequacy,
develop new methods, validate them without labels, and improve. Started from an empty repo on
2026-11-29. Read `REPORT.md` first (findings), `LOG.md` (decision history), `INCIDENTS.md`
(errors, including one that invalidated a published-looking result).

## Environment facts (verified, save yourself the time)

- This is a managed cloud sandbox (k8s pod), user `openhands`. `/workspace` is a **persistent
  volume**; the container image's `site-packages` is **not** persistent — the pod was recycled
  once mid-session and all pip installs vanished while `/workspace` survived.
- Therefore: use the venv at **`/workspace/.venv/bin/python`**, never bare `python` for
  torch/transformers work. Rebuild with:
  `python -m venv /workspace/.venv && /workspace/.venv/bin/pip install numpy scipy torch
  --index-url https://download.pytorch.org/whl/cpu` (note: **install scipy from PyPI, not from
  the torch index — the torch index has no scipy and the whole install aborts**), then
  `transformers`.
- `spike/__init__.py` pins `HF_HOME=/workspace/.cache/huggingface` so model weights persist.
- 4 vCPU / 15 GB RAM / no GPU. Qwen2.5-1.5B in fp32 peaks at 9.8 GB RSS (risky); bf16 may be
  numerically unreliable on this CPU (no AVX-512 BF16) — treat bf16 numbers as inconclusive.
- Long jobs: `nohup ... > logs/x.log 2>&1 &`, and **use `flush=True`** or you will see nothing
  for minutes because stdout is block-buffered when redirected.

## Gotchas that already cost me time

- `transformers` with `padding=True` right-pads; `logits[:, -1]` then reads the **padding**
  position. Index with `attention_mask.sum(1) - 1`.
- The `Method` classes in `spike/methods.py` are **stateful**. Always `proto.fresh().fit(...)`.
  Reusing an object after `backtest()`/`probe_score()` silently mixes fit states (INC-003).
- Qwen2.5 chat templates end with `assistant\n`, so the readout position predicts the first
  answer token — that part is correct, and was verified against free generation.
- 0.5B models answer "A" regardless of content on MC tasks; always compare against the **base
  rate**, not chance, before concluding anything.

## Conventions

- Every experiment: deterministic seeds, held-out shifted distribution, bootstrap CIs, raw JSON
  to `spike/runs/`, and a printed one-line summary.
- Do not tune thresholds on the evaluation seeds. Report coverage alongside accuracy — accuracy
  "on answered" alone is gameable by abstaining.
- Never delete or overwrite a failed result. Append to `LOG.md` and add an entry to
  `INCIDENTS.md` if it was an error.

## Repository state after the final preservation pass (2026-11-29)

- The two original commits are intact: `b326a73` (spike) and `4a77df0` (EXP-8 + closure).
  Later work is added on top; history is not rewritten.
- Read `REPORT.md` first, then `EVIDENCE_LEVELS.md` (what is executed / reproduced / hypothesis),
  `ERRATA.md` (corrections, including E-001 which downgrades the EXP-5 ambiguity claim), and
  `REPRODUCIBILITY.md` (exact commands and hashes).
- `./reproduce.sh` re-runs EXP-2 … EXP-8 in place, compares byte-for-byte, and restores
  `spike/runs/` on exit. It passed on 2026-11-29.
- EXP-1 is not reproducible without weights. It is a 0.5B negative baseline, not evidence about
  capable models.
- `spike/exp6.py` hard-codes `cwd="/workspace/project"` for its child process. Run the repo at
  that path, or patch the constant, if reproducing EXP-6 elsewhere.
- `archive/v1.0-independent-research/` is a **separate** earlier programme (Assignment v1.0,
  8 commits, own substrate). Do not merge its claims with this repository's claims.
- Raw conversation transcripts contain credentials and are deliberately not committed. See
  `provenance/CONVERSATION_INDEX.md` for the conversation IDs.
- Nothing has been pushed to a public remote. Publication decisions are in
  `PUBLICATION_CHECKLIST.md`.


## EVAL-1 (continuation, 2026-11-29)

- Run contract tests first: `python3 -m experiments.eval1.test_contract`.
- Full run: `python3 -m experiments.eval1.run --seeds 1001-1010 --items 60 --out experiments/eval1/runs/eval1.json`
  (≈4 min, stdlib only). Analysis: `python3 -m experiments.eval1.analyze experiments/eval1/runs/eval1.json`.
- The pre-registration (`experiments/eval1/PREREGISTRATION.md`) is frozen. Do not edit hypotheses
  or thresholds after seeing results; append to `DEVIATIONS.md` instead.
- `random_eval` must choose among evaluators, **not** DAGs. The first run got this wrong and was
  discarded (INC-007). The random-DAG case is `random_structure`, exploratory only.
- 36 % of items are exact ties where both evaluators select the same DAG. Any choice-accuracy or
  AUC statistic must report ties separately; see `RESULTS.md` §4.
- The world generator floors mechanism probabilities at 5 % so every CPT row is identifiable
  (INC-009). Do not remove the floor without re-running the contract tests.

