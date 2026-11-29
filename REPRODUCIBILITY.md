# Reproducibility

Two layers: (1) the original environment, as recorded by the agent; (2) the verification
actually performed during the final preservation pass.

## 1. Original environment (as recorded in `AGENTS.md`)

- Managed cloud sandbox (k8s pod), user `openhands`.
- 4 vCPU, 15 GB RAM, 25 GB disk, **no GPU**.
- `/workspace` is a persistent volume; the container image's `site-packages` is **not**
  persistent (the pod was recycled once mid-session).
- Python 3.13 (`spike/__pycache__` is `cpython-313`).
- Working environment: `/workspace/.venv`.
- EXP-2 … EXP-8 need **only the Python standard library**.
- EXP-1 additionally needs `torch` and `transformers` and downloads Qwen2.5-0.5B-Instruct
  (~3 GB cache under `/workspace/.cache/huggingface`).

Recorded rebuild:

```bash
python -m venv /workspace/.venv
/workspace/.venv/bin/pip install numpy scipy torch \
  --index-url https://download.pytorch.org/whl/cpu
# install scipy from PyPI separately: the torch index has no scipy
/workspace/.venv/bin/pip install scipy transformers
```

## 2. Verification performed on 2026-11-29 (final preservation pass)

A clean copy of the repository (excluding `.git` and `__pycache__`) was made in a **fresh
container** with Python 3.13 and **no** numpy/scipy/torch installed. The following were run with
the committed defaults:

```bash
python3 -m spike.tasks
python3 -m spike.exp2
python3 -m spike.exp3
python3 -m spike.exp4
python3 -m spike.exp5
python3 -m spike.exp6
python3 -m spike.exp7
python3 -m spike.exp8
```

All completed with exit code 0. The resulting JSON files were compared byte-for-byte with the
committed files:

| File | SHA-256 (committed = reproduced) | Match |
|---|---|---|
| `spike/runs/exp2.json` | `b9b4653a3d6d83bf0580842f827dbb1d347c9d47d1f39636f271dfaae8905a0b` | ✅ |
| `spike/runs/exp3.json` | `396eff478e08253a88aa02549f6b86b0d59913c184cc312427ec498570d76f00` | ✅ |
| `spike/runs/exp4.json` | `aa5c07583e408f102fd01fa127ff9499312190ac2ccb40c0e3ac22f4e5248d10` | ✅ |
| `spike/runs/exp5.json` | `98719dcb0b40d44b58e82497400378d5ffd68c2a4ce08931b9e79d250709f97b` | ✅ |
| `spike/runs/exp6.json` | `7eff46124c6b287f697493ec02716961b6ff9b5f6509c1122b3349ee67a78dd4` | ✅ |
| `spike/runs/exp7.json` | `883d7767a7173da47000c2807129ffa8b40cffdf9782aa66eb54a8fe41ed40f5` | ✅ |
| `spike/runs/exp8.json` | `baa99ad2b3df66494349f4f67b9f83a845b7dce60e058a74d426e84a0ed1f84b` | ✅ |

`spike/runs/exp1_qwen05b.json` (SHA-256 `29fe9fdaf0931ce18d5e02121c6183abe640388d653336752a0916226895e204`)
was **not** re-run: it needs model weights and CPU inference. It remains an executed-but-not-reproduced
result (`EVIDENCE_LEVELS.md`, L1).

Substrate self-test output in the fresh container:

```
seq_dev_naive_acc: 1
seq_dev_backtest_median: 0.0
seq_shift_naive_acc: 0.092
seq_shift_backtest_median: 0.214
rule_dev_naive_acc: 1
rule_dev_supportfit_median: 0.0
rule_mid_naive_acc: 0.667
rule_mid_supportfit_median: 0.143
rule_shift_naive_acc: 0.493
rule_shift_supportfit_median: 0.143
rule_identifiable_achievable: 12/12
rule_ambiguous_achievable: 12/12
```

(The self-test uses its own seeds, so its shift accuracies differ slightly from the
experiment-sampled values; the contract assertions are what matter.)

## 3. How to reproduce from scratch

```bash
git clone <repository-url> outcome-first-ai
cd outcome-first-ai

# EXP-2 .. EXP-8: stdlib only
python3 -m spike.tasks
for e in exp2 exp3 exp4 exp5 exp6 exp7 exp8; do
  python3 -m spike.$e
done
```

Running the experiments **overwrites** `spike/runs/*.json`. To keep the originals, run in a
copy or use the `--out` flag where available (EXP-2, 3, 4, 5, 7, 8 accept `--out`; EXP-6 does
not). `reproduce.sh` runs in a temporary copy for this reason.

### EXP-1 (neural subject)

```bash
pip install torch transformers      # CPU wheels are sufficient
python3 -m spike.exp1 --model Qwen/Qwen2.5-0.5B-Instruct --n 40
```

This downloads ~3 GB of weights and takes ~12 min on 4 CPU cores. Expect the same qualitative
result (accuracy near the constant-predictor base rate; confidence/self-report at chance), not
necessarily identical numbers, because inference is not guaranteed bit-identical across
hardware or library versions.

### Known portability limitation: EXP-6

`spike/exp6.py` launches its child process with a hard-coded `cwd="/workspace/project"`. To run
EXP-6 elsewhere, either place the repository at `/workspace/project` or change that constant to
the repository root. The committed result was produced with that path; the re-run above used the
same path for the child and still matched. This is a code-portability issue, not a result issue.

## 4. Determinism

- Item generation is seeded (`random.Random(seed)`), and the default seeds are in each script.
- Scoring is exact (closed-form answers / exhaustive hypothesis enumeration), not sampled.
- Bootstrap CIs use seeded resampling.
- No wall-clock or environment-dependent values enter the metrics.
- Therefore EXP-2 … EXP-8 are expected to be bit-identical across machines with the same Python
  semantics. They were on 2026-11-29.

## 5. Resource record

| Item | Value |
|---|---|
| v2.0 session window | 2026-11-29 07:50:31 → 08:39:52 UTC (≈49 min) |
| Deterministic experiments | EXP-2 … EXP-8, ≈4 min total CPU |
| Neural probes | ≈40 min CPU (dominant cost) |
| Peak RSS | ≤10 GB (1.5B fp32), ≤5.5 GB (0.5B) |
| Disk | ~3 GB model cache, ~200 KB results |
| External services | PyPI and Hugging Face model weights only; no paid APIs |
| Final preservation pass | 2026-11-29 08:51 → 09:0x UTC, ≈15 min |

## 6. EVAL-1 (continuation, 2026-11-29)

EVAL-1 uses only the Python standard library and does not touch the `spike/` substrate.

```bash
python3 -m experiments.eval1.test_contract
python3 -m experiments.eval1.run --seeds 1001-1010 --items 60 \
  --out experiments/eval1/runs/eval1.json
python3 -m experiments.eval1.analyze experiments/eval1/runs/eval1.json
```

Or run the wrapper: `./experiments/eval1/reproduce.sh` (writes to `/tmp` and compares hashes).

| Item | Value |
|---|---|
| Python | 3.x standard library only (`random`, `itertools`, `math`, `json`, `statistics`) |
| Seeds | 1001–1010, 60 items each (600 items) |
| Conditions | 8 (6 pre-registered + 1 corrected control + 1 exploratory control) |
| Records | 4,800 |
| Runtime | 228–231 s, single process |
| Memory | < 200 MB |
| External services | none |
| Committed JSON SHA-256 | `db22e9960da7435da218533e834bc39e969917d2212272c8bda06cfcefdfd945` |
| Independent re-run SHA-256 | `db22e9960da7435da218533e834bc39e969917d2212272c8bda06cfcefdfd945` |

The match is a determinism check in the same container, not an independent re-implementation.
EVAL-1 remains **L3** in `EVIDENCE_LEVELS.md`.

