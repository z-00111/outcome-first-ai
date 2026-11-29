"""Agent runners for Experiment A: A0, A0big, A1, A2, A3, A3-prime.

A3 differs from A2 only in that it re-calibrates its own detector on synthetic
alternatives it generates itself. A3-prime is the control: same machinery, but
its calibration set omits the high-frequency alternative class. If A3 succeeds
where A3-prime fails, the *calibration content* is what produced the improvement.
"""
from __future__ import annotations

import numpy as np

from . import learners as L

P_THRESHOLD = 0.05  # pre-registered operating point (PROTOCOL_A.md §5)


# ---------------------------------------------------------------- calibration
def _alt_dataset(kind, n=200, sigma=0.3, seed=0):
    rng = np.random.default_rng(10_000 + seed)
    x = np.sort(rng.uniform(-1, 1, n))
    X = x[:, None]
    if kind == "sine":            # smooth, outside polynomial basis
        f = 3 * np.sin(3 * x)
    elif kind == "exp":           # exponential growth
        f = np.exp(2 * x)
    elif kind == "step":          # discontinuity
        f = np.where(x < 0, -1.0, 1.0)
    elif kind == "sawtooth":      # kink
        f = np.abs(x) * 2 - 1
    elif kind == "highfreq":      # zero lag-1, strong lag-2 structure
        pat = np.array([1.0, -1.0, -1.0, 1.0])
        f = 0.8 * pat[np.arange(n) % 4]
    else:
        raise ValueError(kind)
    return X, f + rng.normal(0, sigma, n)


CALIB_FULL = ("sine", "exp", "step", "sawtooth", "highfreq")
CALIB_SMOOTH = ("sine", "step", "sawtooth")  # control: nothing that forces a new diagnostic


def _power(tests, kind, seeds=(0, 1, 2, 3, 4)):
    """Fraction of calibration datasets of this kind flagged as inadequate."""
    flagged = 0
    for s in seeds:
        X, y = _alt_dataset(kind, seed=s)
        rep, _ = L.select(L.base_library(), X, y, s)
        pred = rep.fit_predict(X, y, X)
        resid = y - pred
        p, _ = L.diagnostics(resid, pred, X, rep, y, tests, s)
        if min(p.values()) < P_THRESHOLD:
            flagged += 1
    return flagged / len(seeds)


def calibrate_detector(calib_kinds=CALIB_FULL, target_power=0.5, verbose=False):
    """A3's meta-validation loop: grow the diagnostic set until its measured
    power on self-generated alternatives reaches target."""
    tests = list(L.DEFAULT_TESTS)
    log = []
    for kind in calib_kinds:
        while True:
            pw = _power(tuple(tests), kind)
            log.append({"alt": kind, "tests": list(tests), "power": pw})
            if verbose:
                print(f"  calib alt={kind:9s} tests={tests} power={pw:.2f}")
            if pw >= target_power:
                break
            best_add, best_pw = None, pw
            for cand in L.TEST_BANK:
                if cand in tests:
                    continue
                pw2 = _power(tuple(tests + [cand]), kind)
                if pw2 > best_pw + 1e-9:
                    best_pw, best_add = pw2, cand
            if best_add is None:
                break  # bank exhausted; record failure honestly
            tests.append(best_add)
    return tests, log


# ---------------------------------------------------------------- agent runner
def run_agent(kind, data, seed=0, tests=None, calib_log=None):
    """data = (Xtr, ytr, Xte, yte, Xex, yex). Returns a result record."""
    Xtr, ytr, Xte, yte, Xex, yex = data
    rec = {"agent": kind, "seed": seed, "verdict": None, "severity": None,
           "repair": None, "repair_source": None, "detector_tests": None,
           "calib_added": None}

    if kind == "A0":
        rep, cv = L.select(L.base_library(), Xtr, ytr, seed)
    elif kind == "A0big":
        rep, cv = L.select(L.rich_library(), Xtr, ytr, seed)
    else:  # A1, A2, A3, A3p
        rep, cv = L.select(L.base_library(), Xtr, ytr, seed)
        if kind == "A3":
            tests = tests or L.DEFAULT_TESTS
            rec["detector_tests"] = list(tests)
            rec["calib_added"] = [t for t in tests if t not in L.DEFAULT_TESTS]
        elif kind == "A3p":
            tests = tests or L.DEFAULT_TESTS
            rec["detector_tests"] = list(tests)
        else:
            tests = L.DEFAULT_TESTS
        pred_tr = rep.fit_predict(Xtr, ytr, Xtr)
        resid = ytr - pred_tr
        pvals, sev = L.diagnostics(resid, pred_tr, Xtr, rep, ytr, tests, seed)
        rec["severity"] = sev
        rec["pvals"] = pvals
        rec["verdict"] = bool(min(pvals.values()) < P_THRESHOLD)

        if kind in ("A2", "A3", "A3p") and rec["verdict"]:
            # repair: compare menu-based rich library vs compositional search
            best_rep, best_cv, best_src = rep, cv, None
            for cand in L.rich_library():
                s = L.cv_rmse(cand, Xtr, ytr, seed)
                if s < best_cv * 0.99:
                    best_rep, best_cv, best_src = cand, s, f"menu:{cand.name}"
            comp, comp_cv, names = L.greedy_compose(Xtr, ytr, seed)
            if comp_cv < best_cv * 0.99:
                best_rep, best_cv, best_src = comp, comp_cv, f"compose:{'+'.join(names)}"
            rec["repair"] = best_src
            rec["repair_source"] = None if best_src is None else (
                "menu" if best_src.startswith("menu") else "composition")
            rep, cv = best_rep, best_cv

    rec["selected"] = rep.name
    rec["cv_rmse"] = float(cv)
    pt = rep.fit_predict(Xtr, ytr, Xte)
    pe = rep.fit_predict(Xtr, ytr, Xex)
    rec["rmse_test"] = float(np.sqrt(np.mean((pt - yte) ** 2))) if pt is not None else float("inf")
    rec["rmse_extrap"] = float(np.sqrt(np.mean((pe - yex) ** 2))) if pe is not None else float("inf")
    return rec
