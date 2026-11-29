"""Experiment A-3 — closing the Level-4 loop with uncertainty-aware calibration.

Diagnosis from A-2: agent A4 estimated its own false-alarm rate as 0.00 using only
5 synthetic null datasets, then achieved a realised FPR of 0.117. With 0/5 failures
the exact (Clopper-Pearson) 95% upper bound on the FPR is ~0.45, so A4's
self-estimate was unjustifiably confident *given its own sample size*. This is a
specific, quantifiable failure of self-knowledge, not a mysterious one.

A6 = same search as A4, but accept a diagnostic set only if the Clopper-Pearson
    95% UPPER CONFIDENCE BOUND on its false-alarm rate is <= 0.05, estimated on
    80 synthetic null datasets.

Pre-registered predictions:
  Q1. With 5 nulls, no test set can satisfy UCB<=0.05, so A6 must output
      UNDETERMINED rather than select a detector (honest abstention).
  Q2. With 80 nulls, A6 selects a set whose UCB<=0.05.
  Q3. A6's realised FPR on P0/P1/P5 is <= 0.10.
  Q4. A6's P6 detection is >= 0.80.
  Q5. A6's overall AUROC >= A1's (0.802) without exceeding the FPR budget.

Falsification: if Q3 or Q4 fails, uncertainty-aware calibration does not repair
the meta-level failure and the Level-4 claim is rejected for this design.
"""
from __future__ import annotations

import itertools
import json
import os
import sys
from collections import defaultdict

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from expA import env, learners as L
from expA.agents import _power, P_THRESHOLD, CALIB_FULL

ALPHA = 0.05
CONF = 0.95


def _null_data(n_nulls, n=200, sigma=0.3):
    out = []
    for s in range(n_nulls):
        rng = np.random.default_rng(90_000 + s)
        x = np.sort(rng.uniform(-1, 1, n))
        X = x[:, None]
        y = 1.0 + 2.0 * x + rng.normal(0, sigma, n)
        out.append((X, y, s))
    return out


def _fpr_ucb(tests, nulls):
    flags = []
    for X, y, s in nulls:
        rep, _ = L.select(L.base_library(), X, y, s)
        pred = rep.fit_predict(X, y, X)
        p, _ = L.diagnostics(y - pred, pred, X, rep, y, tests, s)
        flags.append(min(p.values()) < P_THRESHOLD)
    k, n = int(sum(flags)), len(flags)
    ucb = float(stats.beta.ppf(CONF, k + 1, n - k)) if n > k else 1.0
    return float(np.mean(flags)), ucb, k, n


def _candidates():
    bank = list(L.TEST_BANK)
    cands = [tuple(L.DEFAULT_TESTS)]
    for k in range(1, len(bank) + 1):
        for sub in itertools.combinations(bank, k):
            cands.append(tuple(L.DEFAULT_TESTS) + sub)
    return cands


def choose(nulls, verbose=True):
    rows = []
    for tests in _candidates():
        fpr, ucb, k, n = _fpr_ucb(tests, nulls)
        pw = float(np.mean([_power(tests, a) for a in CALIB_FULL]))
        rows.append({"tests": list(tests), "fpr": fpr, "fpr_ucb95": ucb, "k": k, "n": n, "power": pw})
        if verbose:
            print(f"   {str(list(tests)):40s} fpr={fpr:.3f} ucb95={ucb:.3f} ({k}/{n}) power={pw:.2f}")
    feasible = [r for r in rows if r["fpr_ucb95"] <= ALPHA]
    if not feasible:
        return None, rows
    return max(feasible, key=lambda r: r["power"]), rows


def evaluate(tests):
    res = defaultdict(list)
    for fam in ["P0", "P1", "P2", "P3", "P4", "P5", "P6"]:
        for n in [40, 200, 2000]:
            for sigma in [0.1, 0.5]:
                for seed in range(30):
                    X, y, *_ = env.make_data(fam, n, sigma, seed)
                    rep, _ = L.select(L.base_library(), X, y, seed)
                    pred = rep.fit_predict(X, y, X)
                    p, sev = L.diagnostics(y - pred, pred, X, rep, y, tests, seed)
                    res[fam].append((min(p.values()) < P_THRESHOLD, n, sev))
    return res


def auroc(s, l):
    s, l = np.asarray(s, float), np.asarray(l, int)
    p, n = s[l == 1], s[l == 0]
    return float((p[:, None] > n[None, :]).mean() + 0.5 * (p[:, None] == n[None, :]).mean())


def main():
    out = {}
    print("Q1: calibration with only 5 null datasets")
    best5, rows5 = choose(_null_data(5))
    print("  -> chosen:", best5)
    out["small_calibration"] = {"chosen": best5, "abstained": best5 is None, "audit": rows5}

    print("\nQ2: calibration with 80 null datasets")
    best80, rows80 = choose(_null_data(80))
    print("  -> chosen:", best80)
    out["large_calibration"] = {"chosen": best80, "audit": rows80}

    if best80 is None:
        out["predictions"] = {"Q1_abstain_with_5": best5 is None,
                              "Q2_choose_with_80": False}
        json.dump(out, open(os.path.join(os.path.dirname(HERE), "results", "A3_ucb.json"), "w"),
                  indent=1, default=float)
        print("no feasible set even with 80 nulls"); return

    res = evaluate(best80["tests"])
    sev, lab = [], []
    for fam in ["P0", "P1", "P2", "P3", "P4", "P5"]:
        for v, n, s in res[fam]:
            if n in (200, 2000):
                sev.append(s); lab.append(1 if fam in env.POSITIVE else 0)
    neg = [v for fam in ["P0", "P1", "P5"] for v, n, s in res[fam] if n in (200, 2000)]
    block = {"tests": best80["tests"], "auroc": auroc(sev, lab),
             "realised_fpr": float(np.mean(neg)),
             "P6_detection": float(np.mean([v for v, n, s in res["P6"] if n in (200, 2000)])),
             "P3_detection": float(np.mean([v for v, n, s in res["P3"] if n in (200, 2000)]))}
    out["A6"] = block
    out["predictions"] = {
        "Q1_abstain_with_5": best5 is None,
        "Q2_choose_with_80": True,
        "Q3_realised_fpr_le_0.10": block["realised_fpr"] <= 0.10,
        "Q4_P6_ge_0.80": block["P6_detection"] >= 0.80,
        "Q5_auroc_ge_0.802": block["auroc"] >= 0.802,
    }
    print("\nA6:", block)
    print("PREDICTIONS:", json.dumps(out["predictions"], indent=1))
    json.dump(out, open(os.path.join(os.path.dirname(HERE), "results", "A3_ucb.json"), "w"),
              indent=1, default=float)


if __name__ == "__main__":
    main()
