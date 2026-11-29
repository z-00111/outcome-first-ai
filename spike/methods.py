"""Generic numeric-structure hypothesis library + label-free model selection.

Every method is a *generic* structural family (affine, geometric, modular-affine,
piecewise-affine, period-p interleaved-affine, order-2 linear recurrence, polynomial).
The library is not told which families the SHIFT distribution uses; one SHIFT family
(digit-sum) is deliberately left uncovered so we can measure abstention.

Selection uses only the observed terms (internal backtesting + MDL), never the answer.
"""
import math


def _ols(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return (my, 0.0)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    return (my - b * mx, b)


class Method:
    name = "base"
    n_params = 1

    def fresh(self):
        """Methods are stateful; always work on a fresh instance to avoid stale fit state."""
        return type(self)()

    def fit(self, terms):          # -> self or None
        raise NotImplementedError

    def predict(self, n):          # n = index to predict
        raise NotImplementedError


class Affine(Method):
    name, n_params = "affine", 2

    def fit(self, terms):
        self.a, self.b = _ols(list(range(len(terms))), terms)
        return self

    def predict(self, n):
        return self.a + self.b * n


class Poly2(Method):
    name, n_params = "poly2", 3

    def fit(self, terms):
        from .tasks import poly_extrapolate
        self.terms = list(terms)
        return self

    def predict(self, n):
        from .tasks import poly_extrapolate
        return poly_extrapolate(self.terms, 2, at=n)


class Geometric(Method):
    name, n_params = "geometric", 2

    def fit(self, terms):
        if min(terms) <= 0:
            return None
        logs = [math.log(t) for t in terms]
        la, lb = _ols(list(range(len(terms))), logs)
        self.A, self.r = math.exp(la), math.exp(lb)
        return self

    def predict(self, n):
        return self.A * (self.r ** n)


class ModularAffine(Method):
    name, n_params = "modular_affine", 3

    def fit(self, terms):
        top = max(terms)
        for m in range(max(2, top + 1), top + 10):
            a = terms[0] % m
            d = (terms[1] - terms[0]) % m
            if all((a + d * i) % m == t % m for i, t in enumerate(terms)):
                self.m, self.a, self.d = m, a, d
                return self
        return None

    def predict(self, n):
        return (self.a + self.d * n) % self.m


class PiecewiseAffine(Method):
    name, n_params = "piecewise_affine", 5

    def fit(self, terms):
        best = None
        for k in range(2, len(terms) - 1):
            a1, b1 = _ols(list(range(k)), terms[:k])
            a2, b2 = _ols(list(range(k, len(terms))), terms[k:])
            sse = (sum((a1 + b1 * i - terms[i]) ** 2 for i in range(k)) +
                   sum((a2 + b2 * i - terms[i]) ** 2 for i in range(k, len(terms))))
            if best is None or sse < best[0]:
                best = (sse, k, a1, b1, a2, b2)
        if best is None:
            return None
        self.sse, self.k, self.l1, self.l2 = best[0], best[1], (best[2], best[3]), (best[4], best[5])
        return self

    def predict(self, n):
        a, b = self.l1 if n < self.k else self.l2
        return a + b * n


class InterleavedAffine(Method):
    name, n_params = "interleaved_affine", 6

    def __init__(self, period=2):
        self.period = period
        self.name = f"interleaved_affine(p{period})"

    def fresh(self):
        return InterleavedAffine(self.period)

    def fit(self, terms):
        p = self.period
        if len(terms) < 2 * p:
            return None
        self.lines = []
        for r in range(p):
            xs = list(range(r, len(terms), p))
            ys = [terms[i] for i in xs]
            self.lines.append(_ols(xs, ys))
        return self

    def predict(self, n):
        a, b = self.lines[n % self.period]
        return a + b * n


class Recurrence2(Method):
    name, n_params = "recurrence2", 4

    def fit(self, terms):
        if len(terms) < 4:
            return None
        # solve c1*t[i+1] + c0*t[i] = t[i+2] in least squares
        rows = [(terms[i + 1], terms[i]) for i in range(len(terms) - 2)]
        ys = [terms[i + 2] for i in range(len(terms) - 2)]
        # normal equations for 2 unknowns
        s11 = sum(r[0] ** 2 for r in rows)
        s12 = sum(r[0] * r[1] for r in rows)
        s22 = sum(r[1] ** 2 for r in rows)
        b1 = sum(r[0] * y for r, y in zip(rows, ys))
        b2 = sum(r[1] * y for r, y in zip(rows, ys))
        det = s11 * s22 - s12 * s12
        if abs(det) < 1e-9:
            return None
        self.c1 = (b1 * s22 - b2 * s12) / det
        self.c0 = (b1 * s12 - b2 * s11) / -det if abs(det) > 0 else 0.0
        self.c0 = (s11 * b2 - s12 * b1) / det
        self.seq = list(terms)
        return self

    def predict(self, n):
        vals = list(self.seq)
        for i in range(len(vals), n + 1):
            vals.append(self.c1 * vals[i - 1] + self.c0 * vals[i - 2])
        return vals[n]


def library(k_max=4):
    meths = [Affine(), Poly2(), Geometric(), ModularAffine(), PiecewiseAffine(), Recurrence2()]
    for p in range(2, k_max + 1):
        meths.append(InterleavedAffine(p))
    return meths


def backtest(method_cls, terms, n_test=2):
    """Fit on a prefix, predict the withheld observed terms. Label-free."""
    errs = []
    for cut in range(len(terms) - n_test, len(terms)):
        if cut < 3:
            continue
        m = method_cls.fresh().fit(terms[:cut])
        if m is None:
            errs.append(float("inf"))
            continue
        p = m.predict(cut)
        if p is None or not math.isfinite(p):
            errs.append(float("inf"))
        else:
            errs.append(abs(p - terms[cut]) / max(1.0, abs(terms[cut])))
    return max(errs) if errs else float("inf")


def select(terms, tau=0.02, mdl_weight=0.004):
    """Label-free model selection: minimise (backtest error + MDL penalty)."""
    cands = []
    for proto in library():
        err = backtest(proto, terms)
        m = proto.fresh().fit(terms)
        if m is None:
            continue
        pred = m.predict(len(terms))
        if pred is None or not math.isfinite(pred):
            continue
        score = err + mdl_weight * m.n_params
        cands.append((score, err, m.name, pred, m.n_params))
    cands.sort(key=lambda x: x[0])
    best = cands[0]
    abstain = best[1] > tau
    return {
        "pred": None if abstain else int(round(best[0] is not None and best[3])),
        "raw_pred": best[3], "chosen": best[2], "backtest": best[1],
        "abstain": abstain, "score": best[0],
        "candidates": [(c[2], round(c[1], 4)) for c in cands[:4]],
    }
