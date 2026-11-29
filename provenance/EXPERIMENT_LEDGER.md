# Experiment ledger

Every experiment that actually ran, where its code and raw output are, whether the report covers
it, and whether it was reproduced in the final pass. This is the audit table for the claim
"the report reflects every experiment actually executed".

## v2.0 (canonical repository) — EXP-1 … EXP-8

| ID | Script | Raw output | Report section | Written (UTC) | Re-run 2026-11-29 | Level |
|---|---|---|---|---|---|---|
| EXP-1 | `spike/exp1.py` (+ `spike/llm.py`, `spike/prompts.py`) | `spike/runs/exp1_qwen05b.json`, `logs/exp1_05b.log` | §0, §3, §4 | 08:38:00 | **No** (needs weights) | L1 |
| EXP-2 | `spike/exp2.py` | `spike/runs/exp2.json` | §0, §2 | 08:17:54; re-run 08:21:42 | **Yes**, byte-identical | L3 |
| EXP-3 | `spike/exp3.py` | `spike/runs/exp3.json` | §0, §2 | 08:18:47 | **Yes**, byte-identical | L3 |
| EXP-4 | `spike/exp4.py` | `spike/runs/exp4.json` | §0, §2 | 08:19:22; re-run 08:21:12 | **Yes**, byte-identical | L3 |
| EXP-5 | `spike/exp5.py` | `spike/runs/exp5.json` | §0, §2 | 08:19:45; re-written 08:20:02 | **Yes**, byte-identical | L3 (see E-001) |
| EXP-6 | `spike/exp6.py` | `spike/runs/exp6.json` | §0, §2 | 08:20:41 | **Yes**, byte-identical | L3 |
| EXP-7 | `spike/exp7.py` | `spike/runs/exp7.json` | §0, §2 | 08:20:56 | **Yes**, byte-identical | L3 |
| EXP-8 | `spike/exp8.py` | `spike/runs/exp8.json` | §0, §2, §4 | 08:24:08 | **Yes**, byte-identical | L3 |

Result hashes (committed = reproduced):

```
29fe9fdaf0931ce18d5e02121c6183abe640388d653336752a0916226895e204  exp1_qwen05b.json
b9b4653a3d6d83bf0580842f827dbb1d347c9d47d1f39636f271dfaae8905a0b  exp2.json
396eff478e08253a88aa02549f6b86b0d59913c184cc312427ec498570d76f00  exp3.json
aa5c07583e408f102fd01fa127ff9499312190ac2ccb40c0e3ac22f4e5248d10  exp4.json
98719dcb0b40d44b58e82497400378d5ffd68c2a4ce08931b9e79d250709f97b  exp5.json
7eff46124c6b287f697493ec02716961b6ff9b5f6509c1122b3349ee67a78dd4  exp6.json
883d7767a7173da47000c2807129ffa8b40cffdf9782aa66eb54a8fe41ed40f5  exp7.json
baa99ad2b3df66494349f4f67b9f83a845b7dce60e058a74d426e84a0ed1f84b  exp8.json
```

### Diagnostic scripts (not counted as experiments)

`spike/diag.py`, `spike/diag2.py`, `spike/diag3.py`, `spike/diag_format.py`, `spike/smoke.py`
are format/feasibility probes. Their logs are in `logs/` (`diag05.log`, `diag2.log`, `diag3.log`,
`diagfmt.log`, `smoke*.log`). The report cites `diag_format` and `diag3` for the format ablations
in §3.1. They are scaffolding, not numbered experiments.

### Mentioned but not fully committed

- **1.5B bf16 probe.** The report notes "A 1.5B model in bf16 showed the same pattern (0.12 on
  SEQ-DEV)" and flags it as inconclusive. That run came from an ad-hoc `/tmp/t15b.py` script and
  has no committed script or JSON. Treat it as an anecdotal note, not a result. This is recorded
  as a limitation.
- **Format ablations** (§3.1: 0.250 / 0.375 / 0.062 / 0.188 / 0.167) come from
  `diag_format.py` and `diag3.py` logs, not from `exp1_qwen05b.json`.

### Coverage check

Every numbered experiment EXP-1 … EXP-8 appears in `REPORT.md`, and every one has a script and a
raw JSON (except the 1.5B note above). The report's §8 list and the files on disk agree. The two
substantive corrections concern how a result is *described*, not whether an experiment is
missing (`ERRATA.md`).

## v1.0 (archived programme) — E0 … G-LLM

Preserved unmodified under `archive/v1.0-independent-research/`. Full register:
`archive/v1.0-independent-research/worktree/outcome-first-ai/experiments/EXPERIMENT_REGISTER.md`.

| ID | Experiment | Raw output | Status |
|---|---|---|---|
| E0 | LLM endpoint characterisation | `results/E0_api_characterisation.json` | executed |
| E0b | Instrument probe | `results/E0b_instrument_probe.json` | executed |
| L1 | Crossref reference verification | `literature/crossref_verification.json` | partial (rate-limited) |
| L2 | OpenAlex reference verification | `literature/openalex_verification.json` | executed |
| M1 | EDI/EPV/REV symbolic analysis | `results/M1_metric_analysis.json` | executed |
| A | Conceptual-inadequacy recognition | `results/A_runs.json`, `A_summary.json` | executed (6,300 runs) |
| A-2 | Two-criterion calibration repair | `results/A2_meta_repair.json` | executed |
| A-3 | Uncertainty-aware calibration | `results/A3_ucb.json` | executed |
| H | Autonomous stopping | `results/H_stopping.json` | executed |
| H-2 | Mis-tuned baseline | `results/H2_mistuned.json` | executed |
| G-LLM | Underdetermination recognition | `results/G_llm_underdetermination.json` | executed (pilot, n=20×2) |

Designed but **not executed** in v1.0: B, C, D, E, F, I, J. They are listed as unrun work in the
v1.0 register and must not be cited as results.

v1.0 was **not** re-executed during this preservation pass. Its JSON is preserved as produced
(level L1 in `EVIDENCE_LEVELS.md`).

---

## EVAL-1 — continuation experiment (2026-11-29)

| ID | Script | Raw output | Report | Written (UTC) | Reproduction |
|---|---|---|---|---|---|
| EVAL-1 | `experiments/eval1/scm.py`, `inference.py`, `run.py`, `analyze.py` | `experiments/eval1/runs/eval1.json`, `runs/eval1_analysis.json` | `experiments/eval1/RESULTS.md` | 2026-11-29, continuation session | 10-item determinism confirmed; full 600-item re-run recorded in `RESULTS.md` §10 |

Design documents: `experiments/eval1/PREREGISTRATION.md` (fixed before implementation),
`DEVIATIONS.md` (D-1 … D-5), `test_contract.py` (contract tests, all passing).

Scope: 10 seeds × 60 items × 8 conditions = 600 items, 4,800 condition records. Pure standard
library, 228 s, no GPU, no external services.

This is a **new domain** (discrete causal SCMs) and a **new question** (evaluator repair), not a
repeat of EXP-1 … EXP-8. It is reported separately and does not alter the v2.0 results.

