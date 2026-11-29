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
