"""Learners for Experiment A. See protocols/PROTOCOL_A.md.

Agents (all deterministic given data):
  A0     fixed small library, CV selection. No detection, no repair.
  A0big  rich fixed library, CV selection. Deflationary baseline.
  A1     A0 + residual diagnostics -> 'framework inadequate' verdict.
  A2     A1 + compositional feature construction (representation change).
  A3     A2 + meta-validation of its own detector (adds diagnostics when blind).

Honesty note: every primitive and diagnostic below was written by me. Nothing
'invents' a representation from an empty space; only composition and
self-calibration extend what a fixed menu achieves (PROTOCOL_A.md §10).
"""
from __future__ import annotations

import itertools
import warnings

import numpy as np
from scipy import stats
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold

warnings.filterwarnings("ignore")
EPS = 1e-6

# instrumentation: number of model fits performed (cost accounting)
FIT_COUNTER = {"fits": 0}


# ---------------------------------------------------------------- primitives
def _safe(f):
    def g(v):
        with np.errstate(all="ignore"):
            out = f(np.asarray(v, dtype=float))
        return np.nan_to_num(out, nan=0.0, posinf=1e6, neginf=-1e6)
    return g


UNARY = {
    "sq": _safe(lambda v: v ** 2),
    "cube": _safe(lambda v: v ** 3),
    "sqrt": _safe(lambda v: np.sqrt(np.abs(v))),
    "log": _safe(lambda v: np.log(np.abs(v) + EPS)),
    "inv": _safe(lambda v: 1.0 / (np.abs(v) + EPS)),
    "sin": _safe(np.sin),
    "cos": _safe(np.cos),
    "exp": _safe(lambda v: np.exp(np.clip(v, -20, 20))),
    "tanh": _safe(np.tanh),
}


def poly_design(X, deg):
    n, d = X.shape
    cols = [np.ones(n)]
    for k in range(1, deg + 1):
        for combo in itertools.combinations_with_replacement(range(d), k):
            c = np.ones(n)
            for j in combo:
                c = c * X[:, j]
            cols.append(c)
    return np.column_stack(cols)


def fourier_design(X, K=3):
    cols = [np.ones(len(X))]
    for j in range(X.shape[1]):
        for k in range(1, K + 1):
            cols += [np.sin(k * X[:, j]), np.cos(k * X[:, j])]
    return np.column_stack(cols)


# ---------------------------------------------------------------- representations
class Rep:
    """featuriser(X)->Phi, optional target transform. Ridge on Phi."""

    def __init__(self, name, feat, y_fwd=None, y_inv=None, alpha=1e-3):
        self.name, self.feat = name, feat
        self.y_fwd = y_fwd or (lambda y: y)
        self.y_inv = y_inv or (lambda y: y)
        self.alpha = alpha

    def fit_predict(self, Xtr, ytr, Xte):
        yt = np.asarray(self.y_fwd(np.asarray(ytr, float)), float)
        if not np.all(np.isfinite(yt)):
            return None
        Phi, Phi_te = self.feat(Xtr), self.feat(Xte)
        if not (np.all(np.isfinite(Phi)) and np.all(np.isfinite(Phi_te))):
            return None
        m = Ridge(alpha=self.alpha, fit_intercept=False).fit(Phi, yt)
        out = np.asarray(self.y_inv(m.predict(Phi_te)), float)
        return out if np.all(np.isfinite(out)) else None


def _logy(name, base_feat):
    def fwd(y):
        return np.log(y) if np.all(y > 0) else np.full_like(y, np.nan)
    return Rep(name, base_feat, y_fwd=_safe(fwd),
               y_inv=_safe(lambda p: np.exp(np.clip(p, -30, 30))))


def _sqrty(name, base_feat):
    def fwd(y):
        return np.sqrt(y) if np.all(y >= 0) else np.full_like(y, np.nan)
    return Rep(name, base_feat, y_fwd=_safe(fwd),
               y_inv=_safe(lambda p: np.clip(p, 0, None) ** 2))


def base_library():
    return [
        Rep("lin", lambda X: poly_design(X, 1)),
        Rep("poly2", lambda X: poly_design(X, 2)),
        Rep("poly3", lambda X: poly_design(X, 3)),
    ]


def rich_library():
    lib = base_library()
    lib += [
        Rep("poly5", lambda X: poly_design(X, 5)),
        Rep("poly8", lambda X: poly_design(X, 8)),
        Rep("fourier3", lambda X: fourier_design(X, 3)),
        Rep("poly2+fourier3", lambda X: np.column_stack([poly_design(X, 2), fourier_design(X, 3)])),
    ]
    for nm, fn in UNARY.items():
        lib.append(Rep(f"poly3+{nm}(x)", lambda X, fn=fn: np.column_stack(
            [poly_design(X, 3)] + [fn(X[:, j])[:, None] for j in range(X.shape[1])])))
    lib.append(_logy("logy+poly2", lambda X: poly_design(X, 2)))
    lib.append(_logy("logy+fourier2", lambda X: fourier_design(X, 2)))
    lib.append(_sqrty("sqrty+poly2", lambda X: poly_design(X, 2)))
    return lib


# ---------------------------------------------------------------- CV selection
def cv_rmse(rep, X, y, seed=0, k=5):
    if len(y) < k + 2:
        k = max(2, len(y) // 5)
    kf = KFold(n_splits=k, shuffle=True, random_state=seed)
    errs, w = [], []
    for tr, te in kf.split(X):
        FIT_COUNTER["fits"] += 1
        p = rep.fit_predict(X[tr], y[tr], X[te])
        if p is None:
            return np.inf
        errs.append(np.mean((p - y[te]) ** 2))
        w.append(len(te))
    return float(np.sqrt(np.average(errs, weights=w)))


def select(library, X, y, seed=0):
    scored = sorted(((cv_rmse(r, X, y, seed), r) for r in library), key=lambda t: t[0])
    return scored[0][1], scored[0][0]


# ---------------------------------------------------------------- diagnostics
def _reset_p(resid, yhat):
    Z = np.column_stack([np.ones_like(yhat), yhat, yhat ** 2, yhat ** 3])
    beta, *_ = np.linalg.lstsq(Z, resid, rcond=None)
    pred = Z @ beta
    ss_res = np.sum((resid - pred) ** 2)
    ss_tot = np.sum((resid - resid.mean()) ** 2)
    if ss_tot <= 0:
        return 1.0
    r2 = max(0.0, 1 - ss_res / ss_tot)
    q, n = 3, len(resid)
    if r2 >= 1 or n - q - 1 <= 0:
        return 1e-6
    F = (r2 / q) / ((1 - r2) / (n - q - 1))
    return float(stats.f.sf(F, q, n - q - 1))


def _autocorr_p(resid, lag):
    r = resid - resid.mean()
    den = np.sum(r ** 2)
    if den <= 0 or len(r) <= lag + 2:
        return 1.0
    rho = float(np.sum(r[:-lag] * r[lag:]) / den)
    return float(2 * stats.norm.sf(abs(rho * np.sqrt(len(r)))))


def _bp_p(resid, X):
    r2 = resid ** 2
    Z = np.column_stack([np.ones(len(X)), X])
    beta, *_ = np.linalg.lstsq(Z, r2, rcond=None)
    pred = Z @ beta
    ss_res = np.sum((r2 - pred) ** 2)
    ss_tot = np.sum((r2 - r2.mean()) ** 2)
    if ss_tot <= 0:
        return 1.0
    lm = len(X) * max(0.0, 1 - ss_res / ss_tot)
    return float(stats.chi2.sf(lm, X.shape[1]))


def _lcslope_p(rep, X, y, seed=0):
    n = len(y)
    if n < 24:
        return 1.0
    half = n // 2
    idx = np.random.default_rng(seed).permutation(n)
    Xs, ys = X[idx], y[idx]
    e_small = cv_rmse(rep, Xs[:half], ys[:half], seed, k=3)
    e_full = cv_rmse(rep, Xs, ys, seed, k=3)
    if not np.isfinite(e_small) or not np.isfinite(e_full) or e_full <= 0:
        return 1.0
    ratio = e_small / e_full
    return 0.001 if ratio <= 1.05 else (0.05 if ratio <= 1.3 else 0.5)


TEST_BANK = ("lag2", "bp", "lc")
DEFAULT_TESTS = ("reset", "lag1")


def diagnostics(resid, yhat, X, rep, y, tests, seed=0):
    p = {}
    if "reset" in tests:
        p["reset"] = _reset_p(resid, yhat)
    if "lag1" in tests:
        p["lag1"] = _autocorr_p(resid, 1)
    if "lag2" in tests:
        p["lag2"] = _autocorr_p(resid, 2)
    if "bp" in tests:
        p["bp"] = _bp_p(resid, X)
    if "lc" in tests:
        p["lc"] = _lcslope_p(rep, X, y, seed)
    sev = max(-np.log10(max(v, 1e-12)) for v in p.values()) if p else 0.0
    return p, float(sev)


# ---------------------------------------------------------------- composition
def feature_pool(d):
    """(name, fn(X)->1d). Bounded grammar: unary ops, pairwise products,
    and depth-2 compositions of the two."""
    pool = []
    for j in range(d):
        for nm, fn in UNARY.items():
            pool.append((f"{nm}(x{j})", (lambda X, j=j, fn=fn: fn(X[:, j]))))
    for i in range(d):
        for j in range(i, d):
            pool.append((f"x{i}*x{j}", (lambda X, i=i, j=j: X[:, i] * X[:, j])))
    for i in range(d):
        for j in range(i, d):
            for nm in ("sin", "cos", "sq", "exp", "tanh"):
                pool.append((f"{nm}(x{i}*x{j})",
                             (lambda X, i=i, j=j, nm=nm: UNARY[nm](X[:, i] * X[:, j]))))
    for j in range(d):
        for n1 in ("log", "sqrt", "sq", "inv"):
            for n2 in ("sin", "cos", "tanh", "sq"):
                pool.append((f"{n2}({n1}(x{j}))",
                             (lambda X, j=j, n1=n1, n2=n2: UNARY[n2](UNARY[n1](X[:, j])))))
    return pool


class ComposedRep:
    """Linear model on [intercept, x..., chosen composed features]."""

    def __init__(self, fns, name="composed"):
        self.fns = fns
        self.name = name

    def feat(self, X):
        cols = [np.ones(len(X)), X]
        for f in self.fns:
            cols.append(f(X)[:, None])
        return np.column_stack(cols)

    def fit_predict(self, Xtr, ytr, Xte):
        Phi, Phi_te = self.feat(Xtr), self.feat(Xte)
        m = Ridge(alpha=1e-3, fit_intercept=False).fit(Phi, ytr)
        out = m.predict(Phi_te)
        return out if np.all(np.isfinite(out)) else None


def greedy_compose(X, y, seed=0, rounds=6, max_features=6):
    pool = feature_pool(X.shape[1])
    chosen_fns, chosen_names = [], []
    best = cv_rmse(ComposedRep([]), X, y, seed)
    for _ in range(rounds):
        if len(chosen_fns) >= max_features:
            break
        cand_best, cand_name, cand_fn = np.inf, None, None
        for nm, fn in pool:
            if nm in chosen_names:
                continue
            s = cv_rmse(ComposedRep(chosen_fns + [fn]), X, y, seed)
            if s < cand_best:
                cand_best, cand_name, cand_fn = s, nm, fn
        if cand_best < best - 1e-9:
            chosen_fns.append(cand_fn)
            chosen_names.append(cand_name)
            best = cand_best
        else:
            break
    return ComposedRep(chosen_fns, "composed:" + "+".join(chosen_names)), best, chosen_names
