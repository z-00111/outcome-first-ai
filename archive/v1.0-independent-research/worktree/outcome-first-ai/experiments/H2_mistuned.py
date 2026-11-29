"""Experiment H-2 — when does revising the stopping policy actually pay?

H found that a fixed VOC threshold tuned on class A transfers near-oracle to
classes B and C (0.958-0.998 of oracle), while the online-model agents H2/H3 were
worse (H3: 0.933-0.968) or catastrophic (H2: 0.685-0.826). So policy revision did
not beat a well-tuned fixed rule.

That leaves the obvious question: does revision pay *when the fixed rule is
mis-tuned*? H1's threshold was tuned with knowledge of the cost lambda and the gain
scale. An agent deployed with a threshold that is wrong by an order of magnitude is
the realistic failure case.

Pre-registered prediction
  S1. On class B, H3's utility exceeds H1's by >= 10% when H1's threshold is
      mis-set by a factor of 10 in either direction.
  S2. H3's utility is within 10% of the best fixed threshold for that class
      (i.e. revision recovers most of what perfect tuning would give).
  S3. On class A (where H1 is correctly tuned) H3 does NOT beat H1 by >= 10%
      (revision should not help when the base policy is already right).

Falsification: S1 or S2 failing means the revision mechanism is not compensating
for misspecification, and the metareasoning claim is rejected.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from H_stopping import profile, oracle_k, utility, run_H1, run_H3, KMAX, LAM, SIGMA


def best_fixed_c(g_list):
    best_c, best_u = 0.0, -1e9
    for c in np.linspace(0.0, 0.6, 61):
        u = np.mean([utility(g, run_H1(g, c)) for g in g_list])
        if u > best_u:
            best_u, best_c = u, c
    return float(best_c), float(best_u)


def main():
    out = {"lambda": LAM, "sigma": SIGMA, "classes": {}}
    N = 300
    for kind in ["exp", "power", "trap"]:
        r = np.random.default_rng(2000 + len(kind))
        gs = [profile(kind, r) + r.normal(0, SIGMA, KMAX) for _ in range(N)]
        c_best, u_best = best_fixed_c(gs)
        u_or = float(np.mean([utility(g, oracle_k(profile(kind, np.random.default_rng(0)))) for g in gs]))
        u_h3 = float(np.mean([utility(g, run_H3(g)[0]) for g in gs]))
        row = {"c_best": c_best, "u_best_fixed": u_best, "u_H3": u_h3, "u_oracle": u_or,
               "mis_tuned": {}}
        for mult in (0.1, 10.0):
            c_bad = max(c_best * mult, 1e-3)
            u_bad = float(np.mean([utility(g, run_H1(g, c_bad)) for g in gs]))
            row["mis_tuned"][f"c*{mult}"] = {
                "c": c_bad, "u_H1": u_bad,
                "H3_rel_gain_vs_mistuned": (u_h3 - u_bad) / abs(u_bad) if u_bad else float("nan"),
            }
        row["H3_vs_best_fixed_rel"] = (u_h3 - u_best) / u_best
        out["classes"][kind] = row
        print(f"\n=== {kind} ===")
        print(json.dumps(row, indent=1))

    B = out["classes"]["power"]
    A = out["classes"]["exp"]
    out["predictions"] = {
        "S1_H3_beats_mistuned_H1_by_10pct_on_B": bool(all(
            B["mis_tuned"][k]["H3_rel_gain_vs_mistuned"] >= 0.10 for k in B["mis_tuned"])),
        "S2_H3_within_10pct_of_best_fixed_on_B": bool(B["H3_vs_best_fixed_rel"] >= -0.10),
        "S3_H3_not_10pct_better_on_A": bool(A["H3_vs_best_fixed_rel"] < 0.10),
    }
    print("\nPREDICTIONS:", json.dumps(out["predictions"], indent=1))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                     "results", "H2_mistuned.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
