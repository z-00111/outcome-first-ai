"""EVAL-1 analysis: paired bootstrap, detection AUC, recovery, stratified splits."""

import json
import random
import statistics
import sys

CONDS = ("obs_passive", "obs_active", "int_passive", "meta_passive",
         "meta_active", "random_eval", "random_structure", "oracle_structure")


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def pct(xs, q):
    ys = sorted(xs)
    if not ys:
        return None
    k = (len(ys) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(ys) - 1)
    return ys[lo] + (ys[hi] - ys[lo]) * (k - lo)


def boot_diff(a, b, n=2000, seed=1):
    keys = list(a)
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        s = [rng.choice(keys) for _ in keys]
        out.append(mean(a[k] - b[k] for k in s))
    return mean(a[k] - b[k] for k in keys), pct(out, 0.025), pct(out, 0.975)


def auc(scores, labels):
    pos = [s for s, l in zip(scores, labels) if l]
    neg = [s for s, l in zip(scores, labels) if not l]
    if not pos or not neg:
        return None, len(pos), len(neg)
    wins = 0.0
    for p in pos:
        for q in neg:
            wins += 1.0 if p > q else (0.5 if p == q else 0.0)
    return wins / (len(pos) * len(neg)), len(pos), len(neg)


def main(path):
    d = json.load(open(path))
    items = {(x["seed"], x["item"]): x for x in d["items"]}
    tv = {c: {} for c in CONDS}
    ce = {c: {} for c in CONDS}
    correct = {c: {} for c in CONDS}
    for r in d["records"]:
        k = (r["seed"], r["item"])
        tv[r["condition"]][k] = r["tv"]
        ce[r["condition"]][k] = r["ce"]
        correct[r["condition"]][k] = r["correct"]

    print("=" * 78)
    print("EVAL-1 RESULTS  (n items = %d)" % len(items))
    print("=" * 78)
    print(f"{'condition':<18}{'mean TV':>10}{'median':>10}{'mean CE':>10}{'argmax':>9}")
    for c in CONDS:
        vals = list(tv[c].values())
        print(f"{c:<18}{mean(vals):>10.4f}{statistics.median(vals):>10.4f}"
              f"{mean(list(ce[c].values())):>10.4f}{mean(list(correct[c].values())):>9.3f}")

    print("\nPaired differences vs obs_passive (negative = better):")
    results = {}
    for c in CONDS:
        if c == "obs_passive":
            continue
        m, lo, hi = boot_diff(tv[c], tv["obs_passive"])
        results[c] = {"mean_diff": m, "ci95": [lo, hi]}
        sig = "yes" if (lo > 0 or hi < 0) else "no"
        print(f"  {c:<18} {m:+.4f}  95% CI [{lo:+.4f}, {hi:+.4f}]  significant: {sig}")

    # H2: active vs passive after repair
    m2, lo2, hi2 = boot_diff(tv["meta_active"], tv["meta_passive"])
    print(f"  meta_active vs meta_passive: {m2:+.4f}  95% CI [{lo2:+.4f}, {hi2:+.4f}]")

    # Detection: does the LOIO difference predict that E_int beats E_obs?
    keys = list(items)
    scores = [items[k]["loio_diff"] for k in keys]
    labels = [1 if items[k]["tv_obs"] > items[k]["tv_int"] else 0 for k in keys]
    a, npos, nneg = auc(scores, labels)
    print(f"\nDetection AUC (LOIO diff predicts TV_obs > TV_int): "
          f"{a if a is None else round(a,4)}  (pos={npos}, neg={nneg})")

    ties = [k for k in keys if abs(items[k]["tv_obs"] - items[k]["tv_int"]) < 1e-9]
    nonties = [k for k in keys if k not in set(ties)]
    a_ex, npos_ex, nneg_ex = auc(
        [items[k]["loio_diff"] for k in nonties],
        [1 if items[k]["tv_obs"] > items[k]["tv_int"] else 0 for k in nonties],
    )
    print(f"Ties (both evaluators pick the same DAG): {len(ties)}/{len(keys)} = {len(ties)/len(keys):.3f}")
    print(f"Detection AUC excluding ties: {None if a_ex is None else round(a_ex,4)} "
          f"(pos={npos_ex}, neg={nneg_ex})")

    # Recovery
    obs = mean(list(tv["obs_passive"].values()))
    intp = mean(list(tv["int_passive"].values()))
    orc = mean(list(tv["oracle_structure"].values()))
    meta = mean(list(tv["meta_passive"].values()))
    best = min(intp, orc)
    gap = obs - best
    rec = (obs - meta) / gap if gap > 1e-9 else None
    print(f"\nRecovery: obs={obs:.4f}  int={intp:.4f}  oracle={orc:.4f}  meta={meta:.4f}")
    print(f"  gap(obs-best)={gap:.4f}  recovered={None if rec is None else round(rec,3)}")

    # Calibration of the meta choice (post-hoc, not available to the system)
    obs_choice = [k for k in keys if items[k]["meta_passive_choice"] == "obs"]
    int_choice = [k for k in keys if items[k]["meta_passive_choice"] == "int"]
    def _acc(ks, better):
        if not ks: return None
        return mean(1 if better(k) else 0 for k in ks)
    obs_correct = _acc(obs_choice, lambda k: items[k]["tv_obs"] < items[k]["tv_int"])
    int_correct = _acc(int_choice, lambda k: items[k]["tv_int"] < items[k]["tv_obs"])
    print(f"\nMeta-choice calibration: chose obs {len(obs_choice)}x, correct {obs_correct}; "
          f"chose int {len(int_choice)}x, correct {int_correct}")
    if obs_choice:
        print("  mean loio_diff when choosing obs: %.4f" % mean(items[k]["loio_diff"] for k in obs_choice))
    if int_choice:
        print("  mean loio_diff when choosing int: %.4f" % mean(items[k]["loio_diff"] for k in int_choice))
    obs_nt = [k for k in obs_choice if k not in set(ties)]
    int_nt = [k for k in int_choice if k not in set(ties)]
    print(f"Calibration excluding ties: obs {len(obs_nt)}x "
          f"({_acc(obs_nt, lambda k: items[k]['tv_obs'] < items[k]['tv_int'])}), "
          f"int {len(int_nt)}x "
          f"({_acc(int_nt, lambda k: items[k]['tv_int'] < items[k]['tv_obs'])})")

    m6, lo6, hi6 = boot_diff(tv["random_eval"], tv["meta_passive"])
    print(f"random_eval vs meta_passive: {m6:+.4f}  95% CI [{lo6:+.4f}, {hi6:+.4f}]")

    # Choice rates
    from collections import Counter
    cp = Counter(items[k]["meta_passive_choice"] for k in keys)
    ca = Counter(items[k]["meta_active_choice"] for k in keys)
    print(f"\nMeta choices (passive): {dict(cp)}")
    print(f"Meta choices (active):  {dict(ca)}")

    # Splits
    def split_report(name, pred):
        sub = [k for k in keys if pred(items[k])]
        if len(sub) < 20:
            print(f"\n[{name}] n={len(sub)} (too small)")
            return
        print(f"\n[{name}] n={len(sub)}")
        for c in ("obs_passive", "obs_active", "int_passive", "meta_passive", "meta_active"):
            m = mean(tv[c][k] for k in sub)
            print(f"  {c:<18}{m:.4f}", end="")
        m, lo, hi = boot_diff({k: tv["meta_passive"][k] for k in sub},
                              {k: tv["obs_passive"][k] for k in sub}, n=1000)
        print(f"   meta-obs {m:+.4f} [{lo:+.4f},{hi:+.4f}]")

    split_report("target is descendant", lambda x: x["features"]["target_descendant"] == 1)
    split_report("target not descendant", lambda x: x["features"]["target_descendant"] == 0)
    split_report("DAG has collider", lambda x: x["features"]["has_collider"] == 1)
    split_report("DAG no collider", lambda x: x["features"]["has_collider"] == 0)

    ents = sorted(items[k]["features"]["cpt_entropy"] for k in keys)
    q1, q2 = pct(ents, 1 / 3), pct(ents, 2 / 3)
    split_report("low CPT entropy", lambda x: x["features"]["cpt_entropy"] <= q1)
    split_report("high CPT entropy", lambda x: x["features"]["cpt_entropy"] >= q2)

    out = {
        "n": len(keys), "summary": d["summary"], "paired_vs_obs": results,
        "detection_auc": a, "detection_pos": npos, "detection_neg": nneg,
        "recovery": rec, "gap": gap,
        "ties": len(ties), "tie_rate": len(ties) / len(keys),
        "detection_auc_excl_ties": a_ex,
        "random_vs_meta": {"mean_diff": m6, "ci95": [lo6, hi6]},
        "choices_passive": dict(cp), "choices_active": dict(ca),
        "means": {"obs": obs, "int": intp, "oracle": orc, "meta": meta},
    }
    with open(path.replace(".json", "_analysis.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(f"\nwrote {path.replace('.json', '_analysis.json')}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "experiments/eval1/runs/eval1.json")
