# Outcome-First AI — can a system detect its own inadequacy and build a better method?

An independent research spike, executed by an autonomous agent on 2026-11-29, asking a narrow
and testable version of a large question:

> Can a system notice that its current method is outside its hypothesis class, work out what it
> is missing, build a replacement, validate the replacement **without labels**, and keep
> improving — without each step being prescribed?

**Status:** independent research spike. **Not peer reviewed.** Results are deterministic and
were reproduced byte-for-byte in a second container, but **no third party has replicated them**.
Three documentation errors found during the final audit are corrected in [`ERRATA.md`](ERRATA.md).
Read [`EVIDENCE_LEVELS.md`](EVIDENCE_LEVELS.md) before citing anything.

---

## What was found

The results are mixed, and the most interesting ones are not the ones the programme hoped for.

**Positive, and replicated across seeds:**

- A **label-free internal backtest** separates "my method is adequate" from "my method is
  inadequate" items at **AUC 0.97–0.99**, and drives abstention on a family nothing in the
  library explains (77.5 % abstention).
- Expanding the hypothesis space **with per-instance validation** lifts shifted accuracy from
  **0.113 to 0.738** (DEV stays at 1.000).
- A **bigger space alone is not enough**: the same library with one method chosen globally on
  in-distribution labels scores **0.16**, versus **0.74** with per-instance selection. This is
  the main mechanistic result: transfer under shift did not require anticipating the shift; it
  required validating hypotheses on the current instance.
- A system can **synthesise** part of the missing method from a failure signature: **0.496** vs
  0.738 supplied vs 0.113 baseline — **61 %** of the supplied gain, with high precision and low
  coverage. The bottleneck is **diagnosis**, not search.
- Capability survives a restart only as **executable code** (0.708), not as prose notes (0.133).
- The selection criterion **survives a negative control**: adding interpolating candidates that
  fit the observed terms perfectly does not inflate selection (flat 0.78). But its power depends
  on the fit/hold-out split (0.89 / 0.78 / 0.32 for horizons 1 / 2 / 3), and an MDL penalty hurt.

**Negative and uncomfortable:**

- A **0.5B LLM** shows no usable capability on this substrate: its accuracy equals the
  constant-predictor base rate in every condition. Its confidence and self-report are
  **uninformative** about whether its method is adequate (AUC 0.46–0.54), while a nine-line
  structural check reaches 0.94–0.96. On shifted data it claimed adequacy 92.5 % of the time.
- A self-improvement loop optimising its own metric **saturates at round 1** (DEV 1.000) and
  never notices that shifted accuracy is stuck at 0.427.
- A "better" evaluator built by the system wins **+4.8 points** on shifted data and **halves**
  in-distribution accuracy. Reporting only the winning half would have been metric-shopping.

**Corrected during the final audit:**

- The claim that "information is insufficient is not a property of the data" was supported by a
  **DEV/MID** result, not the SHIFT result it was attributed to. On SHIFT the wider space was
  right only 22–31 % of the time. The strong claim is now a **hypothesis**, not a result. See
  [`ERRATA.md`](ERRATA.md) E-001.

**Honest bottom line.** A system built from explicit hypothesis spaces and internal validation
can detect inadequacy, build and validate replacements, and localise its own diagnosis
bottleneck. **None of the positive results demonstrate that a neural network can do this.** The
LLM evidence here is a negative baseline.

---

## Continuation (2026-11-29): EVAL-1 — can the system repair its own evaluator?

The handover audit (`HANDOVER_AUDIT.md`) found that every positive result above depended on a
designer-supplied evaluator that happened to fit the task. The system had detected inadequate
*methods*, but never inadequate *evaluation*.

**EVAL-1** tested that in a new domain with no shared primitives: discrete structural causal
models, where the system must predict a held-out intervention while choosing between an
observational evaluator (the defective default), an interventional evaluator, and a hybrid,
using only data it collects.

**Result:** the default evaluator was repaired from **0.0817 to 0.0406 mean TV**, recovering
**81 %** of the gap to the oracle structure (0.0309); active data collection after repair reached
**0.0313**. The repair generalised across all six pre-registered mechanism splits.

The honest caveats: the self-diagnostic is only moderately calibrated (AUC 0.77 with ties, 0.70
without), 36 % of items are exact ties where both evaluators pick the same DAG, and one
pre-registered effect threshold (H2) was missed by 0.0007 TV. This is "detect and switch
reliably", not "perfect meta-evaluation". It is a **procedural** result, not a language-model
result, and it is not independently replicated.

Full report: [`experiments/eval1/RESULTS.md`](experiments/eval1/RESULTS.md). Pre-registration:
[`experiments/eval1/PREREGISTRATION.md`](experiments/eval1/PREREGISTRATION.md).


## Repository layout

```
REPORT.md                  the full research report (start here)
HANDOVER_AUDIT.md          resolution of the nine handover gaps + scientific assessment
EVIDENCE_LEVELS.md         executed vs validated vs reproduced vs hypothesis, per claim
ERRATA.md                  every correction made after first publication, with evidence
REPRODUCIBILITY.md         environment, exact commands, hashes, known portability limits
LOG.md                     chronological decisions (narrative clock; see ERRATA E-002)
INCIDENTS.md               tooling, measurement and documentation errors
AGENTS.md                  environment notes and gotchas for whoever runs this next
spike/                     substrate + experiments (stdlib only for EXP-2..8)
  tasks.py                 procedural task families with exact ground truth
  methods.py               hypothesis-space methods and backtesting
  synthesize.py            signature-based method synthesis
  exp1.py .. exp8.py       experiments
  runs/*.json              raw results (never edited)
experiments/eval1/         EVAL-1: recursive evaluator repair (pre-registered, new domain)
  PREREGISTRATION.md       hypotheses and criteria, fixed before implementation
  RESULTS.md               results, verdicts, limitations
  scm.py, inference.py     discrete causal world + evaluators
  run.py, analyze.py       runner and analysis
  runs/*.json              raw per-item records
logs/                      verbatim run logs
provenance/                conversation index, chronology, experiment ledger
archive/v1.0-.../          an earlier, separate programme (preserved, not merged)
reproduce.sh               one-command deterministic reproduction
CITATION.cff               citation metadata
```

## Quick start

```bash
# EXP-2 .. EXP-8 need only the Python standard library
python3 -m spike.tasks
./reproduce.sh          # runs in a temp copy; originals untouched

# EXP-1 (neural subject) needs weights and CPU inference
pip install torch transformers
python3 -m spike.exp1 --model Qwen/Qwen2.5-0.5B-Instruct --n 40
```

Expected: EXP-2 … EXP-8 reproduce the committed JSON byte-for-byte. EXP-1 reproduces the
qualitative result, not necessarily identical numbers.

## Evidence status in one line

Everything here is **executed**; EXP-2 … EXP-8 are **cross-container reproduced** (same agent,
same code, byte-identical); **nothing is independently replicated**. See
[`EVIDENCE_LEVELS.md`](EVIDENCE_LEVELS.md).

## Limitations (short list)

- **Single synthetic domain.** Two task families share one generator. This is not evidence of
  general capability.
- **The library and signature vocabulary are human-designed.** The system instantiates and
  selects; it does not invent new *kinds* of structure.
- **Ground truth is exact only because it was generated.** No real-world ambiguity, noisy
  labels, or self-chosen goals.
- **The experimenter and the subject are the same agent.** Mitigations are deterministic
  scoring, held-out generators, and cross-checks — not independence.
- **The neural baseline is weak (0.5B) and partly inconclusive (1.5B bf16).**

## Provenance

This repository is the **v2.0** programme (Assignment v2.0, conversation
`98b170c57ff24de3abd1c7e55ffe91f8`, 07:50–08:39 UTC). It began from an empty repository.

An **earlier, separate** v1.0 programme (conversation `db0b06c71d7e4e7dba3597007b4e9dbd`,
06:28–07:39 UTC) is preserved under [`archive/v1.0-independent-research/`](archive/v1.0-independent-research/)
with its own 8-commit history and original handover ZIP. It used a different substrate and
reached different conclusions. **Do not merge the two sets of claims.** The full map of all 116
conversation boxes is in [`provenance/CONVERSATION_INDEX.md`](provenance/CONVERSATION_INDEX.md).

## How to challenge this work

The most useful things a reviewer can do, in order:

1. **Re-implement `spike/tasks.py` from its stated contract** without reading the generator, then
   re-run EXP-2/3/4/8. If the effect survives an independent substrate, it is real.
2. **Attack the negative control** (EXP-8): find a candidate family that fits the observed terms
   and still gets selected.
3. **Re-run EXP-1 with a competent model** (≥7B or an API model). The 0.5B result says nothing
   about capable models; this is the single most valuable missing experiment.
4. **Break the correction** (E-001): if the DEV/MID ambiguity result generalises under shift,
   the stronger claim can be restored — with new data, not argument.

Open an issue with a reproducible counter-example. Negative results are welcome and will be
recorded in `INCIDENTS.md`, not deleted.

## Citation

See [`CITATION.cff`](CITATION.cff).

## Licence

Code: MIT ([`LICENSE`](LICENSE)). Reports, data and documentation: CC BY 4.0
([`LICENSE-DOCS.md`](LICENSE-DOCS.md)). These are permissive defaults chosen for open research;
the author may change them before any public release.
