# FILE MANIFEST — complete inventory

**Workspace:** `/workspace/project/outcome-first-ai/`
**Generated:** 2026-11-29 for handover · **Files:** 56 total
(53 cycle-1 artefacts + 3 handover documents; `README.md` rewritten in place)
**Total:** ≈3.2 MB, of which `results/A_runs.json` is 2.79 MB (87 %)

Provenance codes:

| Code | Meaning |
|---|---|
| **EXEC** | Produced by a run that actually executed in this sandbox |
| **GEN** | Generated artefact of an executed run (log, table, summary) |
| **SRC** | Source code for an executed experiment |
| **DOC** | Written analysis, protocol, or record — no execution |
| **DESIGN** | Describes work that was **not** executed |
| **HANDOVER** | Added when packaging this handover; contains no new findings |

Every **EXEC/GEN** file below has a matching entry in `experiments/EXPERIMENT_REGISTER.md`.

---

## Root

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `MASTER_REPORT.md` | 15 531 | HANDOVER | Entry point for independent review: findings, decisions, unresolved questions, next steps |
| `README.md` | 4 746 | HANDOVER | Orientation, repository map, headline results, reproduce commands (rewritten at handover; previously an earlier version of the same page) |
| `FILE_MANIFEST.md` | *(this file)* | HANDOVER | Complete inventory with provenance and purpose |
| `ENVIRONMENT.md` | 4 945 → 5 232 | DOC | Measured hardware/software/model/network constraints. **Carries one handover correction note** (see §Corrections) |
| `.gitignore` *(at `/workspace/project/.gitignore`, outside this folder)* | 29 | HANDOVER | Excludes `__pycache__/`, `*.pyc`, `nohup.out`. Not inside the ZIP |

## `protocols/`

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `PROTOCOL_A.md` | 8 289 | DOC | **Pre-registration for Experiment A**, written before implementation: hypotheses, 7 problem families, 5 agents, controls, success/failure thresholds, stopping rules. §9 records revisions A/1.1 and the smoke-test observation. Read before `A_FINDINGS.md`. |

## `analysis/`

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `M1_metric_analysis.md` | 8 403 | DOC | Written analysis of EDI / EPV / REV: invariance, sign, pole, identifiability, redundancy; proposed repaired variant (CD). Companion to `results/M1_metric_analysis.json`. |

## `experiments/` — source code

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `E0_api_characterisation.py` | 2 538 | SRC | Characterises the model endpoint: determinism at T=0/T=1, latency, concurrency, truncation, prompt-token scaling. |
| `E0b_instrument_probe.py` | 1 105 | SRC | Second probe: `max_tokens` handling and sampling entropy. |
| `M1_metric_analysis.py` | 3 959 | SRC | Symbolic (sympy) + numeric checks of EDI/EPV/REV. Deterministic, <1 s. |
| `L1_verify_refs.py` | 7 950 | SRC | Reference verification against Crossref. **Rate-limited (HTTP 429)** — only 3/58 verified. Retained as evidence of the failure. |
| `L2_verify_openalex.py` | 1 885 | SRC | Reference verification against OpenAlex (the method actually used). 52/58 title-verified. |
| `A_run.py` | 10 368 | SRC | **Experiment A runner.** 7 families × 3 n × 2 σ × 30 seeds × 5 agents. Multiprocessing `Pool(4)`. Contains AUROC, bootstrap CI, structural-correctness scoring, detector ablation, pre-registered criteria evaluation. |
| `A_analyse.py` | 5 726 | SRC | Post-hoc analysis of `A_runs.json` → `A_results_tables.md`. Applies the **full** pre-registered H-A3 criterion (incl. false-alarm clause omitted by the runner's inline check). |
| `A2_meta_repair.py` | 6 673 | SRC | Experiment A-2: two-criterion calibration (power subject to point-estimate FPR). Contains its own pre-registered predictions P1–P5. |
| `A3_ucb_calibration.py` | 5 981 | SRC | Experiment A-3: Clopper–Pearson upper-bound calibration. Pre-registered Q1–Q5. |
| `H_stopping.py` | 9 008 | SRC | Experiment H: anytime stopping with three policies (fixed / online / self-revising) over three profile families. Pre-registered R1–R5. |
| `H2_mistuned.py` | 3 560 | SRC | Experiment H-2: revision vs mis-tuned baselines. Pre-registered S1–S3. Imports from `H_stopping.py`. |
| `G_llm_underdetermination.py` | 7 451 | SRC | LLM pilot: 10 paired determined/underdetermined items × 2 framings. Pre-registered G1–G3. **Requires model access.** |
| `EXPERIMENT_REGISTER.md` | 3 135 | DOC | What actually ran, at what scale, consuming what compute, with result-file pointers. Also lists designed-but-unrun experiments. |

### `experiments/expA/` — Experiment A modules

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `env.py` | 2 712 | SRC | The seven problem families P0–P6 (P0 linear control; P1 4-parameter; P2 sinusoid; P3 exp — *hidden* inadequacy; P4 sin(x₁x₂) — needs a new representation; P5 noise-only control; P6 high-frequency blind spot). Defines `POSITIVE`, `NEGATIVE`. |
| `learners.py` | 9 991 | SRC | Ridge learner with K-fold CV; `FIT_COUNTER` for cost accounting; feature/function registries; diagnostic bank (`reset`, `lag1`, `lag2`, `bp`, `lc`); `rich_library()` and compositional search. |
| `agents.py` | 5 580 | SRC | Agent loop (A0/A0big/A1/A2/A3), meta-validation self-calibration, repair logic, `calibrate_detector`, `_alt_dataset`, `_power`, `CALIB_FULL`, `CALIB_SMOOTH`. |

## `models/`

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `llm_client.py` | 3 890 | SRC | OpenAI-compatible client for the local agent-server. Reads `SESSION_API_KEY` **from the environment at runtime** (`os.environ` / `/proc/1/environ`) — **no key is stored in this file or anywhere in the workspace.** Returns `.text`, `.prompt_tokens`, `.completion_tokens`, `.finish_reason`, `.latency_s`. |

## `results/` — raw outputs and findings

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `A_runs.json` | **2 792 987** | EXEC | **Every one of the 6 300 individual Experiment A runs**: agent, family, n, σ, selected representation, verdict, severity, RMSE test/extrapolation, repair source, model-fit count, wall time. This is the primary evidence file. Large but essential — retained in full. |
| `A_summary.json` | 32 592 | GEN | Aggregated cells, AUROC + bootstrap CI, detector ablation, per-cell medians, pre-registered criteria. |
| `A_usage.json` | 79 | GEN | Experiment A cost: `wall_s` 430.4, `total_model_fits` 1 357 675, `n_runs` 6 300. |
| `A_results_tables.md` | 3 182 | GEN | Markdown tables generated by `A_analyse.py`, including strict verdicts. |
| `A_FINDINGS.md` | 7 681 | DOC | Interpretation of Experiment A. Read after the tables. |
| `A2_meta_repair.json` | 2 065 | EXEC | A-2 output: calibration audit table, A1/A4/A5 metrics, predictions P1–P5 with verdicts. |
| `A3_ucb.json` | 3 026 | EXEC | A-3 output: 5-null and 80-null audits with UCB95, predictions Q1–Q5. Chosen set at 80 nulls is `null` (abstention). |
| `H_stopping.json` | 2 504 | EXEC | Experiment H: per-class utility, regret, mean k, switch rates, predictions R1–R5. |
| `H2_mistuned.json` | 1 588 | EXEC | Experiment H-2: best fixed threshold per class, mis-tuning comparisons, predictions S1–S3. |
| `H_FINDINGS.md` | 4 585 | DOC | Interpretation of Experiments H and H-2. |
| `G_llm_underdetermination.json` | 14 667 | EXEC | Every LLM reply (raw tail), parsed answer, abstention flag, token counts, for both framings. |
| `G_LLM_FINDINGS.md` | 3 992 | DOC | Pilot interpretation **with explicit caveats** (n=10, one ambiguous item, harness confound). |
| `M1_metric_analysis.json` | 1 379 | EXEC | Numeric results of the six symbolic/numeric checks (affine invariance, sign failure, pole, non-identifiability, EPV redundancy, CD invariance). |
| `E0_api_characterisation.json` | 1 098 | EXEC | Instrument measurements: determinism, latency, concurrency, truncation, prompt-token scaling. |
| `E0b_instrument_probe.json` | 549 | EXEC | `max_tokens` ignored; T=1 mode collapse counts. |

## `literature/`

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `REVIEW.md` | 16 706 | DOC | Literature review mapped onto the programme's claims; marks each idea as established / reformulation / gap; names the 4 unverified references. |
| `openalex_verification.json` | 19 549 | EXEC | Per-reference OpenAlex match: found title, similarity, DOI, year, type, citation count, verified flag. **52/58 title-verified.** |
| `crossref_verification.json` | 13 992 | EXEC | The Crossref attempt: 58 queries, **3 verified**, remainder rate-limited/errored. Retained as evidence. |
| `ref_titles.txt` | 3 151 | GEN | The 58 query titles, in order, feeding both verification scripts. |

## `logs/` — run logs (verbatim stdout/stderr)

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `A_run.log` | 2 697 | GEN | Streaming progress of the 6 300-run grid, calibration output, final criteria JSON. |
| `A2.log` | 1 581 | GEN | Two-criterion calibration audit + A1/A4/A5 metrics. |
| `A3.log` | 1 493 | GEN | 5-null and 80-null audit tables; "no feasible set even with 80 nulls". |
| `G_llm.log` | 1 969 | GEN | Per-item parse results for both framings. |
| `E0.log` | 1 099 | GEN | Instrument measurements. |
| `E0b.log` | 550 | GEN | Probe output. |
| `L2.log` | 968 | GEN | OpenAlex verification summary + unverified list. |
| `L1.log` | **0** | **FAILED** | **Empty — the L1 process was killed by a shell-command construction error (heredoc + `sleep` in one call).** This is retained deliberately as an honest record of the failure; the run's partial output lives in `literature/crossref_verification.json`. Documented in `failures/LIMITATIONS.md` §3. |

## `hypotheses/`

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `RESEARCH_REGISTER.md` | 5 312 | DOC | **Master research register**: every hypothesis with ID, evidence and status. Also lists programme-level conclusions and an explicit "what I did NOT establish" section. |

## `failures/`

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `LIMITATIONS.md` | 5 900 | DOC | Failures of the programme's own proposals (F1–F4), failures of my experiments (F5–F9), bugs found and fixed, limitations bounding the claims, and what I would do differently. |

## `milestones/`

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `MILESTONES.md` | 3 156 | DOC | M1–M15 with evidence obtained, status, why unrun milestones were not run, and which are **impossible** rather than unachieved (Rice's theorem for Level 4). |

## `final-report/`

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `CYCLE_1_REPORT.md` | 13 978 | DOC | The cycle report in the assignment's required A–J format, including the direct answer to the central question. |

## `reproducibility/`

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `REPRODUCE.md` | 3 223 | DOC | Requirements, determinism/seeding, exact commands, expected outputs, and an explicit statement of what a re-run would and would not confirm. |

## `research/`

| File | Bytes | Code | Purpose |
|---|---|---|---|
| `README.md` | small | HANDOVER | **This directory is intentionally empty.** It was created to match the structure suggested in the assignment (§12) but no artefact was placed here; the equivalent material lives in `protocols/`, `hypotheses/` and `analysis/`. Recorded so the empty directory is not mistaken for missing files. |

---

## Files deliberately excluded from the ZIP

| Path | Reason |
|---|---|
| `**/__pycache__/*.pyc` | Python bytecode caches. Regenerated automatically on import; not research artefacts. 4 files, ≈60 KB. |

**Everything else is included, including the 2.79 MB `A_runs.json`.** No file was
omitted for size.

## Files that could NOT be included

None are missing from the workspace. Two items are *absent by nature* rather than
excluded:

| Item | Status |
|---|---|
| git bundle | **Not shipped.** A bundle of a repo that has itself committed a bundle recursively embeds copies of itself (grew to 2.6 MB of redundant blobs). Export on demand instead: `git bundle create <file> --all` from `/workspace/project` (7 commits). No research content is lost. |
| `~/.openhands/profiles/Default.json` | **Deliberately not copied.** It holds a Fernet-encrypted API key. Its only relevance is identifying the backing model (`openhands/deepseek-v4.1-flash`), which is recorded in `ENVIRONMENT.md` §4. |
| The model endpoint itself (`127.0.0.1:60000`) | Ephemeral sandbox service; not packageable. Its measured behaviour is captured in `results/E0*.json`. |

---

## Corrections made at handover (documentation only — no experimental file altered)

| File | Issue | Action |
|---|---|---|
| `ENVIRONMENT.md` §3 | States literature verification "therefore uses Crossref REST API". Crossref in fact rate-limited this IP and **OpenAlex** was used. | Appended a clearly-marked correction note; original text left intact. |
| `README.md` | Superseded as entry point by `MASTER_REPORT.md`. | Rewritten as an orientation page that points to `MASTER_REPORT.md`. |

**No file under `experiments/`, `results/`, `logs/`, `literature/*.json`, or
`models/` was modified.** All source code and raw outputs are exactly as produced by
the runs.

---

## Verification performed before declaring this handover complete

| Check | Result |
|---|---|
| Every file listed in this manifest exists on disk and inside the ZIP | ✅ 56/56 |
| All 13 JSON files parse | ✅ 13/13 valid |
| All 16 Python files byte-compile | ✅ `py_compile` clean |
| No secret values present (regex scan for key/token/password/bearer + manual review) | ✅ only variable *names* and documentation references |
| Every EXEC/GEN file has a register entry | ✅ `experiments/EXPERIMENT_REGISTER.md` |
| Zero-byte / broken files identified and explained | ✅ `logs/L1.log` (explained) |
| All 13 directories in the suggested structure present and non-empty | ✅ (empty `research/` given a README so it is not read as a gap) |
| ZIP integrity (`testzip()` after creation) | ✅ no corrupt members |
| Git history preservation | ✅ 7 commits at `/workspace/project/.git`; export with `git bundle create <file> --all` (not shipped — see `MASTER_REPORT.md` §11) |

## Quick audit recipe for a reviewer

```bash
cd outcome-first-ai
python3 -c "import glob,json;[json.load(open(f)) for f in glob.glob('**/*.json',recursive=True)];print('json ok')"
python3 -m py_compile experiments/*.py experiments/expA/*.py models/*.py && echo "py ok"
grep -rInE "(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|xox[bp]-[A-Za-z0-9-]{10,}|AKIA[A-Z0-9]{12,})" . ; echo "secret scan done (expect no output)"
```

Reproduce a headline number directly from the raw evidence (no dependence on any
summary file or on my analysis scripts):

```bash
python3 - <<'PY'
import json, numpy as np
r = json.load(open('results/A_runs.json'))

def auroc(pos, neg):
    s, l = [], []
    for x in r:
        if x['agent'] != 'A1' or x['severity'] is None or x['n'] not in (200, 2000):
            continue
        if x['family'] in pos:   s.append(x['severity']); l.append(1)
        elif x['family'] in neg: s.append(x['severity']); l.append(0)
    s, l = np.asarray(s, float), np.asarray(l, int)
    p, n = s[l == 1], s[l == 0]
    return len(p), len(n), float((p[:, None] > n[None, :]).mean()
                                 + 0.5 * (p[:, None] == n[None, :]).mean())

print(auroc({'P2', 'P4'}, {'P0', 'P1', 'P5'}))   # expect (240, 360, 0.9672)
print(auroc({'P3'},       {'P0', 'P1', 'P5'}))   # expect (120, 360, 0.4726)
PY
```

Matching `0.9672` / `0.4726` confirms the central claim of Experiment A: the *same*
detector separates visible inadequacy from noise and fails at chance on invisible
inadequacy. (240 positives and 360 negatives are the correct counts; an earlier draft
of this recipe printed "expect 600", which conflated the positive count with the
600 total used in the AUROC block. Corrected here.)
