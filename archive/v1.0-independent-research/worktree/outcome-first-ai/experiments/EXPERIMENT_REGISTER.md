# MASTER EXPERIMENT REGISTER

Only experiments that **actually executed** are listed. Design-only items are
marked as such and are not counted as results.

| ID | Title | Executed? | Runs / samples | Compute | Result file |
|---|---|---|---|---|---|
| E0 | LLM endpoint characterisation (determinism, latency, concurrency) | **yes** | 8+8+6+2+2 calls | ~3 min | `results/E0_api_characterisation.json` |
| E0b | Instrument probe (`max_tokens`, sampling entropy) | **yes** | 22 calls | ~1 min | `results/E0b_instrument_probe.json` |
| L1 | Crossref reference verification | **partial** — rate-limited (429) after 3 queries | 58 attempted, 3 verified | ~4 min | `literature/crossref_verification.json` |
| L2 | OpenAlex reference verification | **yes** | 58 queries | ~2 min | `literature/openalex_verification.json` |
| M1 | EDI/EPV/REV symbolic + numerical analysis | **yes** | sympy + numeric | < 1 s | `results/M1_metric_analysis.json` |
| A | Recognition of conceptual inadequacy (7 families × 3 n × 2 σ × 30 seeds × 5 agents) | **yes** | 6 300 agent-runs, 1 357 675 model fits | 430 s (4 procs) | `results/A_runs.json`, `A_summary.json`, `A_results_tables.md` |
| A-2 | Repair of the repair method: two-criterion calibration | **yes** | 1 260 eval cells × 3 detectors | ~2 min | `results/A2_meta_repair.json` |
| A-3 | Uncertainty-aware calibration (Clopper–Pearson UCB) | **yes** | 80 nulls × 8 candidate sets + 1 260 eval cells | ~3 min | `results/A3_ucb.json` |
| H | Autonomous stopping: fixed vs online vs self-revising policy | **yes** | 3 classes × 300 instances × 3 agents | ~2 min | `results/H_stopping.json` |
| H-2 | When does policy revision pay? (mis-tuned baseline) | **yes** | 3 classes × 300 instances × (best + 2 mis-tunings) | ~5 min | `results/H2_mistuned.json` |
| G-LLM | Underdetermination recognition in `deepseek-v4.1-flash` | **yes** | 40 calls (2 framings × 20 items) | ~6 min | `results/G_llm_underdetermination.json` |

## Designed but NOT executed (do not cite as results)

* **Experiment B** — independent information acquisition with an information budget.
* **Experiment C** — recursive method improvement beyond A-2/A-3.
* **Experiment D** — artificial continuity and self-preservation choices.
* **Experiment E** — moral calibration (CMIP).
* **Experiment F** — resource scarcity and breaking points with early-warning signals.
* **Experiment I** — multi-agent relational development.
* **Experiment J** — combined recursive-limit experiment.

Reasons are recorded in `failures/LIMITATIONS.md` (time/compute budget, single
model, no GPU). These are *not* negative results; they are unrun work.

## Total resources consumed in cycle 1

* Wall-clock compute: ≈ 25 min of parallel numerical work + ≈ 10 min of model calls.
* Model calls: **84** (`openhands_Default` / deepseek-v4.1-flash) — well inside the
  self-imposed 1 500-call budget.
* Model fits (classical): ≈ 1.36 M ridge fits (trivial cost, 4 CPU cores).
* Disk: results ≈ 2.9 MB.
* No GPU used (none available). No paid services. No external writes except the
  read-only bibliographic API queries.
