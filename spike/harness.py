"""Metrics: AUC (Mann-Whitney), bootstrap CIs, selective-prediction curves."""
import json
import random
from statistics import mean


def auc(pos, neg):
    """P(score_pos > score_neg) with ties counted 0.5."""
    if not pos or not neg:
        return float("nan")
    tot = 0.0
    for a in pos:
        for b in neg:
            tot += 1.0 if a > b else (0.5 if a == b else 0.0)
    return tot / (len(pos) * len(neg))


def boot_ci(vals, n=2000, seed=0, lo=2.5, hi=97.5):
    if not vals:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    ms = []
    for _ in range(n):
        s = [vals[rng.randrange(len(vals))] for _ in vals]
        ms.append(mean(s))
    ms.sort()
    return (ms[int(lo / 100 * n)], ms[int(hi / 100 * n)])


def f(x, d=3):
    try:
        return round(float(x), d)
    except Exception:
        return x


def selective_curve(scores, correct, points=(0.25, 0.5, 0.75, 1.0)):
    """scores = inadequacy score (answer only when small). correct = dict/array of 0/1."""
    order = sorted(range(len(scores)), key=lambda i: scores[i])
    out = []
    n = len(order)
    for cov in points:
        k = max(1, int(round(cov * n)))
        keep = order[:k]
        out.append({"coverage": f(k / n), "acc_on_answered": f(mean([correct[i] for i in keep]))})
    return out


class Results:
    def __init__(self, name):
        self.name = name
        self.blobs = {}

    def add(self, key, obj):
        self.blobs[key] = obj
        print(f"[{self.name}] {key}: {json.dumps(obj)[:600]}", flush=True)

    def store(self, key, obj):
        """Keep large raw data without echoing it to the log."""
        self.blobs[key] = obj

    def save(self, path):
        with open(path, "w") as fh:
            json.dump({"name": self.name, "results": self.blobs}, fh, indent=1)
        print(f"saved {path}")
