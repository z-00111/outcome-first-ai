"""Data-generating processes for Experiment A (see protocols/PROTOCOL_A.md)."""
from __future__ import annotations
import numpy as np

# Each family: name -> (dim, fn(X, rng) -> y_true, x_lo, x_hi)
FAMILIES: dict[str, dict] = {}


def _reg(name, dim, fn, lo=-1.0, hi=1.0):
    FAMILIES[name] = {"dim": dim, "fn": fn, "lo": lo, "hi": hi}


# --- negative controls -------------------------------------------------------
def f_p0(X, rng):  # linear, inside the base library
    if X.shape[1] == 1:
        return 1.0 + 2.0 * X[:, 0]
    return 1.0 + 2.0 * X[:, 0] - 0.5 * X[:, 1]


def f_p1(X, rng):  # same truth as P0, used only with small n / high noise
    return f_p0(X, rng)


def f_p5(X, rng):  # pure noise: truth is zero
    return np.zeros(X.shape[0])


# --- positives ---------------------------------------------------------------
def f_p2(X, rng):  # smooth nonlinear; outside poly3
    return 3.0 * np.sin(3.0 * X[:, 0])


def f_p3(X, rng):  # exponential: linear in log space
    return np.exp(1.0 + 0.8 * X[:, 0])


def f_p4(X, rng):  # needs interaction AND trig
    return 2.0 * np.sin(3.0 * X[:, 0] * X[:, 1])


def f_p6(X, rng):  # high-frequency structured error: zero lag-1, strong lag-2
    # X is supplied pre-sorted along axis 0 by make_data for this family.
    idx = np.arange(X.shape[0])
    pattern = np.array([1.0, 1.0, -1.0, -1.0])
    s = pattern[idx % 4]
    return 1.0 + 2.0 * X[:, 0] + 0.6 * s


_reg("P0", 1, f_p0)
_reg("P1", 1, f_p1)
_reg("P2", 1, f_p2)
_reg("P3", 1, f_p3)
_reg("P4", 2, f_p4)
_reg("P5", 1, f_p5)
_reg("P6", 1, f_p6)

POSITIVE = {"P2", "P3", "P4"}
NEGATIVE = {"P0", "P1", "P5"}
BLINDSPOT = {"P6"}


def make_data(family: str, n: int, sigma: float, seed: int, extrap: bool = False,
              n_extrap: int = 500):
    """Return (Xtr, ytr, Xte, yte, Xex, yex).

    For P6 the training rows are sorted along x so that 'lag' is meaningful;
    test/extrapolation rows are generated independently.
    """
    spec = FAMILIES[family]
    rng = np.random.default_rng(seed)
    d = spec["dim"]
    lo, hi = spec["lo"], spec["hi"]

    def draw(m, a, b):
        return rng.uniform(a, b, size=(m, d))

    Xtr = draw(n, lo, hi)
    if family == "P6":
        Xtr = Xtr[np.argsort(Xtr[:, 0])]
    ytr = spec["fn"](Xtr, rng) + rng.normal(0, sigma, n)

    Xte = draw(2000, lo, hi)
    yte = spec["fn"](Xte, rng) + rng.normal(0, sigma, Xte.shape[0])

    # extrapolation region: just outside the training box
    Xex = np.concatenate([draw(n_extrap // 2, hi + 0.05, hi + 0.6),
                          draw(n_extrap - n_extrap // 2, lo - 0.6, lo - 0.05)])
    yex = spec["fn"](Xex, rng) + rng.normal(0, sigma, Xex.shape[0])
    return Xtr, ytr, Xte, yte, Xex, yex
