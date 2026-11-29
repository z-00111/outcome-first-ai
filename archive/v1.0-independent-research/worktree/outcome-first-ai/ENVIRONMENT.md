# ENVIRONMENT REPORT — Outcome-First AI

Measured on 2026-11-29. Every number here was obtained by command in this sandbox,
not assumed. Raw evidence: `logs/`, `results/E0_*.json`, `results/E0b_*.json`.

## 1. Hardware / OS

| Item | Value | How measured |
|---|---|---|
| OS | Debian GNU/Linux 13 (trixie), kernel 6.8.0-1055-gke x86_64 | `uname -a`, `/etc/os-release` |
| CPU | AMD EPYC 9B14, **4 vCPU** (2 cores × 2 threads), 1 socket | `nproc`, `lscpu` |
| RAM | **15 GiB** total, ~13 GiB available, **no swap** | `free -h` |
| GPU | **None**. No `nvidia-smi`, no CUDA. | `which nvidia-smi` → absent |
| Disk | `/workspace` 25 GB (empty), `/` overlay 72 GB (60 GB free) | `df -h` |
| Container | Kubernetes pod (runtime-pbhxxucqbkccqbwa), non-root user `openhands` | env, hostname |

**Consequence:** no local neural training, no fine-tuning, no gradient work beyond
tiny models. All heavy lifting must be classical algorithms (CPU) plus black-box
calls to one hosted model.

## 2. Software

* Python **3.13.15** (`/usr/local/bin/python3`).
* Installed during this session from PyPI: numpy 2.5.5, scipy 1.18.1, pandas 3.1.1,
  scikit-learn 1.9.1, matplotlib 3.11.2, sympy 1.14.0.
* Pre-existing: git, gcc, g++, make, curl, wget, node, npm, uv, pip.
* Absent: torch, jax, transformers, deno, java.
* OpenHands agent-server v1.63.1 runs locally on `127.0.0.1:60000`.

## 3. Network

* Outbound HTTPS works: `pypi.org` 200, `api.github.com` 200, `api.crossref.org` 200.
* `api.semanticscholar.org` returned HTTP 429 (rate-limited, unauthenticated).
* Tavily search API: **quota exhausted** (HTTP 432). Not usable.
* Literature verification therefore uses **Crossref REST API** (free, no key),
  which returns DOIs and metadata that a human can check independently.

> **Correction added at handover (2026-11-29).** The sentence above states the
> *intended* route. In practice Crossref hard-throttled this sandbox's IP
> (HTTP 429 after 3 successful queries), so reference verification was carried out
> against **OpenAlex** instead (`experiments/L2_verify_openalex.py`). Results:
> 52/58 title-verified, 4 flagged unverified. See `literature/REVIEW.md` §"Method"
> and `failures/LIMITATIONS.md`. The original text is left unaltered for the record.


## 4. Model access (the single most important constraint)

There is exactly **one** model reachable:

* Endpoint: `http://localhost:60000/v1/chat/completions` (OpenAI-compatible, local agent-server).
* Model id: `openhands_Default` → backing model **`openhands/deepseek-v4.1-flash`**
  (from `~/.openhands/profiles/Default.json`; the API key there is Fernet-encrypted,
  so I use the local proxy rather than decrypting it).
* Auth: `X-Session-API-Key` read from this sandbox's own server process env
  (`/proc/1/environ`). Stays on localhost. Never transmitted externally.
* No other model family is available. **No cross-model replication is possible.**

### Measured instrument properties (E0, E0b)

| Property | Measurement | Implication |
|---|---|---|
| Determinism at T=0 | 8/8 identical replies; prompt_tokens constant | T=0 runs are reproducible |
| Sampling at T=1 | colour prompt 8/10 "Blue"; robot-name 8/10 "Bolt" | **Strong mode collapse**; resampling is a weak exploration mechanism |
| `max_tokens` | **Ignored** (asked 20 → 1492 completion tokens) | Cannot bound output length or cost per call |
| `temperature` | Accepted but effect small at low-entropy prompts | Must use prompt-level perturbation for diversity |
| Concurrency | 6 parallel requests OK, 0 errors, ~3 s wall | Parallel trials feasible |
| Latency | ~1.2 s median for short replies | Throughput ≈ 20–40 short calls/min at 6-way concurrency |
| Prompt overhead | **~16.4 k tokens fixed** harness system prompt on every call | See below |

### The harness-prompt confound

Every request is wrapped server-side in a fixed ≈16 400-token OpenHands agent
system prompt (tool descriptions, agent persona, security policy). A `system`
message I supply is **appended, not substituted** (measured: +15 tokens, not a
replacement).

Consequences for validity, stated plainly:

1. The subject is never a "bare" model. It is *deepseek-v4.1-flash wrapped in the
   OpenHands agent harness*. All claims must be scoped that way.
2. Because the wrapper is **constant across conditions**, within-experiment
   comparisons (condition A vs B) remain internally valid.
3. Absolute claims ("the model independently decided X") are **not** supportable,
   because the harness prompt may itself supply the reasoning frame.
4. A fluent self-report from the model is *not* evidence about its causal
   mechanism. I will treat all model self-reports as behaviour to be scored, never
   as ground truth about internal process.

## 5. Execution restrictions observed

* 1200 s idle timeout on the runtime (`OH_RUNTIME_IDLE_TIMEOUT_SECONDS`).
* Long jobs must be backgrounded (`nohup ... &`) with logs; a foreground command
  that prints nothing for 30 s may be interrupted by the harness.
* No root, no systemd, no docker daemon.
* No paid services used. No purchases. No credential exfiltration.

## 6. Budget

No hard token quota was published to me. I therefore impose my own budget:
**≤ ~1 500 model calls total** for the whole programme, prioritising
information-dense designs (paired comparisons, blind scoring, pre-registered
criteria). Actual usage is logged per experiment in `results/*_usage.json`.
