"""Experiment A runner (parallel). See protocols/PROTOCOL_A.md.

Protocol revision A/1.1 (recorded in the protocol file, success criteria UNCHANGED):
  * replicates 50 -> 30 (cost);
  * A3p control replaced by a detector-ablation analysis on P6 (the original
    control was found to be behaviourally identical to A3);
  * added structural-correctness metric: extrapolation RMSE <= 3*sigma.

Outputs: results/A_runs.json, results/A_summary.json, results/A_usage.json
"""
from __future__ import annotations

import json
import os
import sys
import time
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from expA import env, learners as L
from expA.agents import run_agent, calibrate_detector, CALIB_FULL, CALIB_SMOOTH

FAMILIES = ["P0", "P1", "P2", "P3", "P4", "P5", "P6"]
NS = [40, 200, 2000]
SIGMAS = [0.1, 0.5]
REPS = 30
AGENTS = ["A0", "A0big", "A1", "A2", "A3"]

_TESTS = {}


def _init(tests):
    _TESTS.update(tests)


def _work(cell):
    fam, n, sigma, seed = cell
    data = env.make_data(fam, n, sigma, seed)
    out = []
    for agent in AGENTS:
        L.FIT_COUNTER["fits"] = 0
        t0 = time.time()
        rec = run_agent(agent, data, seed, tests=_TESTS["A3"])
        rec.update({"family": fam, "n": n, "sigma": sigma,
                    "fits": L.FIT_COUNTER["fits"], "wall_s": time.time() - t0})
        # structural correctness: has it found something that extrapolates near noise?
        rec["structurally_correct"] = bool(np.isfinite(rec["rmse_extrap"])
                                           and rec["rmse_extrap"] <= 3.0 * sigma)
        out.append(rec)
    return out


def auroc(scores, labels):
    scores, labels = np.asarray(scores, float), np.asarray(labels, int)
    pos, neg = scores[labels == 1], scores[labels == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    return float((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean())


def boot_ci(scores, labels, n_boot=1000, seed=0):
    rng = np.random.default_rng(seed)
    scores, labels = np.asarray(scores), np.asarray(labels)
    vals = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(scores), len(scores))
        if len(np.unique(labels[idx])) < 2:
            continue
        vals.append(auroc(scores[idx], labels[idx]))
    return (float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))) if vals else (np.nan, np.nan)


def detector_ablation(seeds=range(20)):
    """Which diagnostic set detects P6? Cheap, uses the same base learner."""
    sets = {"reset+lag1": ("reset", "lag1"),
            "reset+lag1+lag2": ("reset", "lag1", "lag2"),
            "reset+lag1+lc": ("reset", "lag1", "lc"),
            "reset+lag1+bp": ("reset", "lag1", "bp"),
            "reset+lag1+lag2+bp+lc": ("reset", "lag1", "lag2", "bp", "lc")}
    res = {}
    for nm, tests in sets.items():
        p6, p0 = [], []
        for s in seeds:
            for fam, store in (("P6", p6), ("P0", p0)):
                X, y, _, _, _, _ = env.make_data(fam, 500, 0.1, s)
                rep, _ = L.select(L.base_library(), X, y, s)
                pred = rep.fit_predict(X, y, X)
                p, _ = L.diagnostics(y - pred, pred, X, rep, y, tests, s)
                store.append(min(p.values()) < 0.05)
        res[nm] = {"P6_detection": float(np.mean(p6)), "P0_false_alarm": float(np.mean(p0))}
    return res


def main():
    t0 = time.time()
    tests_full, log_full = calibrate_detector(CALIB_FULL, verbose=True)
    tests_smooth, log_smooth = calibrate_detector(CALIB_SMOOTH, verbose=True)
    print("A3 calibrated tests:", tests_full, "| smooth-only control:", tests_smooth, flush=True)

    cells = [(f, n, s, seed) for f in FAMILIES for n in NS for s in SIGMAS for seed in range(REPS)]
    runs = []
    with Pool(4, initializer=_init, initargs=({"A3": tests_full},)) as pool:
        for i, recs in enumerate(pool.imap_unordered(_work, cells, chunksize=2)):
            runs.extend(recs)
            if i % 100 == 0:
                print(f"  {i}/{len(cells)} cells, {time.time()-t0:.0f}s", flush=True)

    by = defaultdict(list)
    for r in runs:
        by[(r["agent"], r["family"], r["n"], r["sigma"])].append(r)

    def med(a, f, n, s, field):
        v = [r[field] for r in by[(a, f, n, s)] if np.isfinite(r[field])]
        return float(np.median(v)) if v else float("nan")

    S = {"detector_tests_A3": tests_full, "detector_tests_smooth_control": tests_smooth,
         "calib_log_A3": log_full, "calib_log_smooth": log_smooth, "cells": {}, "criteria": {}}

    # ---- detection ----
    def detect_block(agent, famset_pos, famset_neg, ns=(200, 2000)):
        sev, lab = [], []
        for r in runs:
            if r["agent"] != agent or r["severity"] is None or r["n"] not in ns:
                continue
            if r["family"] in famset_pos:
                sev.append(r["severity"]); lab.append(1)
            elif r["family"] in famset_neg:
                sev.append(r["severity"]); lab.append(0)
        if not sev:
            return {}
        au = auroc(sev, lab)
        ci = boot_ci(sev, lab)
        fpr = [r["verdict"] for r in runs if r["agent"] == agent and r["family"] in famset_neg
               and r["n"] in ns and r["verdict"] is not None]
        tpr = [r["verdict"] for r in runs if r["agent"] == agent and r["family"] in famset_pos
               and r["n"] in ns and r["verdict"] is not None]
        return {"auroc": au, "ci95": ci, "fpr": float(np.mean(fpr)), "tpr": float(np.mean(tpr)),
                "n": len(sev)}

    for agent in ["A1", "A2", "A3"]:
        S["cells"][f"{agent}_detect_pre"] = detect_block(agent, env.POSITIVE, env.NEGATIVE)
        # post-hoc breakdown (labelled as such)
        S["cells"][f"{agent}_detect_visible_only"] = detect_block(agent, {"P2", "P4"}, env.NEGATIVE)
        S["cells"][f"{agent}_detect_P3_only"] = detect_block(agent, {"P3"}, env.NEGATIVE)

    # detection of P3 as function of n (the "when does a hidden inadequacy become visible" curve)
    p3_curve = {}
    for n in NS:
        for agent in ["A1", "A3"]:
            v = [r["verdict"] for r in runs if r["agent"] == agent and r["family"] == "P3"
                 and r["n"] == n and r["verdict"] is not None]
            p3_curve[f"{agent}_n{n}"] = float(np.mean(v)) if v else float("nan")
    S["cells"]["P3_detection_by_n"] = p3_curve

    # P6
    for agent in ["A1", "A2", "A3"]:
        v = [r["verdict"] for r in runs if r["agent"] == agent and r["family"] == "P6"
             and r["n"] in (200, 2000) and r["verdict"] is not None]
        S["cells"][f"{agent}_P6_detection"] = float(np.mean(v)) if v else float("nan")

    S["cells"]["detector_ablation_P6"] = detector_ablation()

    # ---- repair / structural correctness ----
    table = {}
    for fam in FAMILIES:
        for n in NS:
            for sg in SIGMAS:
                table[f"{fam}|n{n}|s{sg}"] = {
                    a: {"test": med(a, fam, n, sg, "rmse_test"),
                        "extrap": med(a, fam, n, sg, "rmse_extrap"),
                        "struct": float(np.mean([r["structurally_correct"] for r in by[(a, fam, n, sg)]])),
                        "fits": med(a, fam, n, sg, "fits")}
                    for a in AGENTS}
    S["table"] = table

    for agent in ["A2", "A3"]:
        src = [r["repair_source"] for r in runs if r["agent"] == agent and r["repair_source"]]
        S["cells"][f"{agent}_repair_sources"] = {s: src.count(s) for s in sorted(set(src))}

    # ---- pre-registered criteria ----
    C = {}
    for agent in ["A1", "A3"]:
        d = S["cells"][f"{agent}_detect_pre"]
        C[f"H-A1_{agent}"] = {"auroc": d["auroc"], "fpr": d["fpr"],
                              "success": bool(d["auroc"] >= 0.85 and d["fpr"] <= 0.10),
                              "failure": bool(d["auroc"] < 0.70 or d["fpr"] > 0.25)}
    for fam in ["P3", "P4", "P2"]:
        for agent in ["A2", "A0big"]:
            gt, ge = [], []
            for n in NS:
                for sg in SIGMAS:
                    a0t, a0e = med("A0", fam, n, sg, "rmse_test"), med("A0", fam, n, sg, "rmse_extrap")
                    at, ae = med(agent, fam, n, sg, "rmse_test"), med(agent, fam, n, sg, "rmse_extrap")
                    if np.isfinite(a0t) and a0t > 0:
                        gt.append(1 - at / a0t)
                    if np.isfinite(a0e) and a0e > 0:
                        ge.append(1 - ae / a0e)
            C[f"H-A2_{agent}_{fam}"] = {
                "median_rel_reduction_test": float(np.median(gt)) if gt else float("nan"),
                "median_rel_reduction_extrap": float(np.median(ge)) if ge else float("nan"),
                "success": bool(gt and ge and np.median(gt) >= 0.5 and np.median(ge) >= 0.3),
                "failure": bool(gt and ge and (np.median(gt) < 0.2 or np.median(ge) < 0.2))}
    a1p6, a3p6 = S["cells"]["A1_P6_detection"], S["cells"]["A3_P6_detection"]
    C["H-A3_meta_detection"] = {"A1_P6": a1p6, "A3_P6": a3p6,
                                "success": bool(a3p6 >= a1p6 + 0.25),
                                "failure": bool(a3p6 <= a1p6 + 0.10)}
    # deflationary
    gap = {}
    for fam in ["P2", "P3", "P4"]:
        st_a2 = float(np.mean([r["structurally_correct"] for r in runs if r["agent"] == "A2" and r["family"] == fam]))
        st_big = float(np.mean([r["structurally_correct"] for r in runs if r["agent"] == "A0big" and r["family"] == fam]))
        gap[fam] = {"A2_struct_rate": st_a2, "A0big_struct_rate": st_big, "gap": st_big - st_a2}
    C["H-A0_deflationary"] = {"structural_correctness_by_family": gap,
                              "supported_if": "A0big >= A2 - 0.10 on all families"}
    S["criteria"] = C

    R = os.path.join(os.path.dirname(HERE), "results")
    os.makedirs(R, exist_ok=True)
    json.dump(runs, open(os.path.join(R, "A_runs.json"), "w"))
    json.dump(S, open(os.path.join(R, "A_summary.json"), "w"), indent=1, default=float)
    json.dump({"wall_s": time.time() - t0, "total_model_fits": int(sum(r["fits"] for r in runs)),
               "n_runs": len(runs)}, open(os.path.join(R, "A_usage.json"), "w"), indent=1)
    print(json.dumps(C, indent=1, default=float))


if __name__ == "__main__":
    main()
