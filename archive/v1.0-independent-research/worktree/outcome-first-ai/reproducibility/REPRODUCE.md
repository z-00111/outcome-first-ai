# REPRODUCIBILITY

## Requirements

* Python 3.13 (tested on 3.13.15)
* `numpy scipy pandas scikit-learn matplotlib sympy` — the versions used were
  numpy 2.5.5, scipy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2,
  sympy 1.14.0
* For `G_llm_underdetermination.py` only: access to the local OpenHands agent-server
  at `http://localhost:60000` with `SESSION_API_KEY` in the environment.

## Determinism

All experiments are seeded.

* Experiment A: seeds `0..29` per cell; `KFold(shuffle=True, random_state=seed)`;
  data from `np.random.default_rng(seed)`. **Deterministic.**
* Experiment H / H-2: `np.random.default_rng(1000+…)`, `2000+len(kind)`. Deterministic.
* M1: pure sympy/numeric. Deterministic.
* G-LLM: `temperature=0.0`, and E0 verified 8/8 identical replies at T=0.
  *Nondeterminism can still arise from the hosted model itself*; re-runs may differ
  in individual items.

## Exact commands and expected outputs

```bash
cd outcome-first-ai

python3 experiments/M1_metric_analysis.py
#   -> results/M1_metric_analysis.json ; prints the symbolic/numeric checks
#   expected: EDI 0.8 -> 0.0727 under +100; CD invariant 0.666667

python3 experiments/A_run.py            # ~430 s on 4 cores
#   -> results/A_runs.json (6300 records), A_summary.json, A_usage.json
#   expected headline: A1 AUROC 0.802, visible-only 0.967, P3-only 0.473
#   NOTE: uses multiprocessing.Pool(4); reduce for smaller machines.

python3 experiments/A_analyse.py
#   -> results/A_results_tables.md and stdout

python3 experiments/A2_meta_repair.py
#   -> results/A2_meta_repair.json
#   expected: chosen ['reset','lag1','lag2']; A4 realised FPR 0.117

python3 experiments/A3_ucb_calibration.py
#   -> results/A3_ucb.json
#   expected: no feasible detector at 95% UCB <= 0.05, even with 80 nulls

python3 experiments/H_stopping.py
#   -> results/H_stopping.json
#   expected: H1 rel-utility 0.998/0.975/0.958 on exp/power/trap

python3 experiments/H2_mistuned.py
#   -> results/H2_mistuned.json
#   expected: H3 gains +46.8%/+31.7%/+6.2% vs 10x-too-high threshold,
#             and -0.9%/-1.0%/-0.3% vs 10x-too-low

python3 experiments/G_llm_underdetermination.py
#   -> results/G_llm_underdetermination.json
#   expected: neutral abstention 0.40, accuracy 0.90
```

## Reference verification

```bash
python3 experiments/L1_verify_refs.py      # Crossref; expect heavy HTTP 429
python3 experiments/L2_verify_openalex.py  # OpenAlex; expect 52/58 title matches
```

`literature/ref_titles.txt` holds the query list. 4 entries could not be verified and
are flagged `[UNVERIFIED]` in `literature/REVIEW.md`.

## Known environment dependencies

* The model endpoint ignores `max_tokens` and injects a fixed ~16.4 k-token system
  prompt. Results in `results/E0*.json`. Any re-run elsewhere will not have this
  wrapper, which changes LLM behaviour.
* `experiments/A_run.py` leaves `results/A_runs.json` at ~2.8 MB.

## What a re-run would and would not confirm

A re-run confirms the **classical** results (A, A-2, A-3, H, H-2, M1) exactly, since
they are seeded and deterministic. It does **not** establish generalisation: the
problem families and the diagnostic bank are mine, and the conclusions are scoped to
them.
