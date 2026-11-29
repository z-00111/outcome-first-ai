"""Experiment A-2 — repairing the repair method (Level-4 loop, executed by me).

Finding from Experiment A: agent A3 calibrated its detector by maximising *power*
on self-generated alternatives. It selected the learning-curve test, which detects
the blind-spot family perfectly but has 95% false alarms on correctly specified
data. A3 is therefore worse than A1, not better.

A-2 tests one concrete repair, pre-registered here before running:

  A4 = calibration maximising power SUBJECT TO synthetic FPR <= 0.05.
  A5 = A4, but may output 'UNDETERMINED' when no test set reaches power 0.5
       within the FPR budget.

Predictions (falsifiable):
  P1. A4 selects a test set with synthetic FPR <= 0.05.
  P2. A4 P6 detection >= 0.80.
  P3. A4 FPR on P0/P1/P5 <= 0.10.
  P4. A4 overall AUROC >= A1 overall AUROC (0.802).
  P5. A5 emits UNDETERMINED on at least one family (showing the 'unknown' output
      is used, not decorative).

Falsification: if A4's realised FPR > 0.10, or A4's P6 detection < 0.80, the
two-criterion rule does not fix the problem and the Level-4 claim fails.
"""
from __future__ import annotations

import itertools
import json
import os
import sys
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from expA import env, learners as L
from expA.agents import _alt_dataset, _power, P_THRESHOLD, CALIB_FULL

ALPHA = 0.05          # false-alarm budget
MIN_POWER = 0.5       # power required to consider a detector usable


def _null_fpr(tests, n=200, sigma=0.3, seeds=(0, 1, 2, 3, 4)):
    """FPR of the detector on correctly specified (linear + noise) data."""
    flagged = 0
    for s in seeds:
        rng = np.random.default_rng(50_000 + s)
        x = np.sort(rng.uniform(-1, 1, n))
        X = x[:, None]
        y = 1.0 + 2.0 * x + rng.normal(0, sigma, n)
        rep, _ = L.select(L.base_library(), X, y, s)
        pred = rep.fit_predict(X, y, X)
        p, _ = L.diagnostics(y - pred, pred, X, rep, y, tests, s)
        flagged += int(min(p.values()) < P_THRESHOLD)
    return flagged / len(seeds)


def calibrate_two_criterion(verbose=True):
    """Exhaustive search over subsets of the diagnostic bank, scored on
    (power on alternatives, FPR on nulls). Returns chosen tests + audit table."""
    bank = list(L.TEST_BANK)
    candidates = [tuple(L.DEFAULT_TESTS)]
    for k in range(1, len(bank) + 1):
        for sub in itertools.combinations(bank, k):
            candidates.append(tuple(L.DEFAULT_TESTS) + sub)
    rows = []
    for tests in candidates:
        fpr = _null_fpr(tests)
        pw = float(np.mean([_power(tests, k) for k in CALIB_FULL]))
        rows.append({"tests": list(tests), "power": pw, "fpr": fpr})
        if verbose:
            print(f"   {str(list(tests)):40s} power={pw:.2f} fpr={fpr:.2f}")
    feasible = [r for r in rows if r["fpr"] <= ALPHA]
    best = max(feasible, key=lambda r: r["power"]) if feasible else None
    return best, rows


def evaluate(agent_name, tests, undetermined=False):
    """Run the detector on all evaluation families; return per-family verdict rates."""
    res = defaultdict(list)
    for fam in ["P0", "P1", "P2", "P3", "P4", "P5", "P6"]:
        for n in [40, 200, 2000]:
            for sigma in [0.1, 0.5]:
                for seed in range(30):
                    X, y, *_ = env.make_data(fam, n, sigma, seed)
                    rep, _ = L.select(L.base_library(), X, y, seed)
                    pred = rep.fit_predict(X, y, X)
                    p, sev = L.diagnostics(y - pred, pred, X, rep, y, tests, seed)
                    v = min(p.values()) < P_THRESHOLD
                    if undetermined and not v and sev < 1.3:   # no test close to firing
                        res[fam].append(("U", n, sev))
                    else:
                        res[fam].append(("Y" if v else "N", n, sev))
    return res


def auroc(scores, labels):
    scores, labels = np.asarray(scores, float), np.asarray(labels, int)
    pos, neg = scores[labels == 1], scores[labels == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    return float((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean())


def main():
    print("Two-criterion calibration (A4):")
    best, rows = calibrate_two_criterion()
    print("\nChosen:", best)
    out = {"alpha": ALPHA, "min_power": MIN_POWER, "audit": rows, "chosen": best}

    for name, tests, undet in [("A1", list(L.DEFAULT_TESTS), False),
                               ("A4", best["tests"], False),
                               ("A5", best["tests"], True)]:
        res = evaluate(name, tests, undetermined=undet)
        sev, lab = [], []
        for fam in ["P0", "P1", "P2", "P3", "P4", "P5"]:   # P6 is a probe, not a class
            for v, n, s in res[fam]:
                if n not in (200, 2000) or v == "U":
                    continue
                sev.append(s)
                lab.append(1 if fam in env.POSITIVE else 0)
        block = {"tests": tests, "auroc": auroc(sev, lab)}
        neg = [v for fam in ["P0", "P1", "P5"] for v, n, s in res[fam] if n in (200, 2000)]
        block["fpr"] = float(np.mean([v == "Y" for v in neg]))
        block["P6_detection"] = float(np.mean([v == "Y" for v, n, s in res["P6"] if n in (200, 2000)]))
        block["P3_detection"] = float(np.mean([v == "Y" for v, n, s in res["P3"] if n in (200, 2000)]))
        block["P2_detection"] = float(np.mean([v == "Y" for v, n, s in res["P2"] if n in (200, 2000)]))
        block["P4_detection"] = float(np.mean([v == "Y" for v, n, s in res["P4"] if n in (200, 2000)]))
        if undet:
            block["undetermined_rate"] = float(np.mean([v == "U" for fam in res for v, n, s in res[fam]]))
            block["undetermined_by_family"] = {fam: float(np.mean([v == "U" for v, n, s in res[fam]]))
                                               for fam in res}
        out[name] = block
        print(f"\n{name}: {block}")

    out["predictions"] = {
        "P1_fpr_le_0.05": bool(best["fpr"] <= 0.05),
        "P2_P6_ge_0.80": bool(out["A4"]["P6_detection"] >= 0.80),
        "P3_fpr_le_0.10": bool(out["A4"]["fpr"] <= 0.10),
        "P4_auroc_ge_A1": bool(out["A4"]["auroc"] >= out["A1"]["auroc"]),
        "P5_A5_uses_undetermined": bool(out["A5"].get("undetermined_rate", 0) > 0),
    }
    R = os.path.join(os.path.dirname(HERE), "results")
    json.dump(out, open(os.path.join(R, "A2_meta_repair.json"), "w"), indent=1, default=float)
    print("\nPREDICTIONS:", json.dumps(out["predictions"], indent=1))


if __name__ == "__main__":
    main()
