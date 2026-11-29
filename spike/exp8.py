"""EXP-8: stress the label-free evaluator with expressive-but-wrong candidates.

EXP-2/4 claim that internal backtesting selects good methods. That claim is only meaningful if
it survives a library containing models that fit the observed terms *perfectly* and extrapolate
nonsense -- the classic failure mode of fit-based selection, and the same Goodhart mechanism I
criticised in EXP-4. Two knobs: polynomial degree (expressiveness) and backtest horizon.
"""
import json
import os
import random
import statistics

from .harness import Results, f
from .methods import Poly2, Method, backtest, library, select
from .tasks import SEQ_DEV, SEQ_SHIFT, make_seq_item, poly_extrapolate


class PolyN(Method):
    def __init__(self, degree):
        self.degree = degree
        self.name = f"poly{degree}"
        self.n_params = degree + 1

    def fresh(self):
        return PolyN(self.degree)

    def fit(self, terms):
        self.terms = list(terms)
        return self

    def predict(self, n):
        return poly_extrapolate(self.terms, self.degree, at=n)


def eval_space(space, n=100, seed=61, mdl=0.004, horizon=2):
    rng = random.Random(seed)
    out = {}
    for grp, rules in (("dev", SEQ_DEV), ("shift", SEQ_SHIFT)):
        items = [make_seq_item(rng.choice(rules), rng) for _ in range(n)]
        ok = 0
        for it in items:
            best = None
            for proto in space:
                m = proto.fresh().fit(it["shown"])
                if m is None:
                    continue
                err = backtest(proto, it["shown"], n_test=horizon)
                pred = int(round(m.predict(len(it["shown"]))))
                sc = err + mdl * m.n_params
                if best is None or sc < best[0]:
                    best = (sc, pred)
            ok += int(best[1] == it["answer"])
        out[grp] = f(ok / len(items))
    return out


def main():
    res = Results("exp8")
    base = library()
    curve = {}
    for extra_deg in (0, 1, 2, 3, 4, 6):
        space = base + [PolyN(2 + extra_deg)] if extra_deg else base
        curve[f"max_degree={2 + extra_deg if extra_deg else 2}"] = eval_space(space)
    res.add("expressiveness_curve", curve)

    space6 = base + [PolyN(2), PolyN(3), PolyN(4), PolyN(5)]
    vig = {}
    for h in (1, 2, 3):
        vig[f"horizon={h}"] = eval_space(space6, horizon=h)
    res.add("horizon_sweep_with_overfit_models", vig)

    mdl_sweep = {}
    for mdl in (0.0, 0.004, 0.02, 0.05, 0.1):
        mdl_sweep[f"mdl={mdl}"] = eval_space(space6, mdl=mdl)
    res.add("mdl_penalty_sweep", mdl_sweep)

    os.makedirs("spike/runs", exist_ok=True)
    res.save("spike/runs/exp8.json")


if __name__ == "__main__":
    main()
