"""EVAL-1 runner: recursive evaluator repair in discrete causal systems.

Usage:
    python3 -m experiments.eval1.run --seeds 1001-1010 --items 60 --out experiments/eval1/runs/eval1.json
    python3 -m experiments.eval1.run --seeds 1001 --items 5 --out /tmp/smoke.json
"""

import argparse
import json
import math
import os
import random
import statistics
import time

from .inference import (
    DAGS, active_choose, fit, meta_loio, predict, rank_norm, scores_int,
    scores_obs, select,
)
from .scm import (
    descendants, has_collider, interventional_dist, mean_cpt_entropy, n_edges,
    random_scm, sample,
)

CONDITIONS = (
    "obs_passive", "obs_active", "int_passive", "meta_passive",
    "meta_active", "random_eval", "random_structure", "oracle_structure",
)

N_OBS = 400
N_OBS_FIT = 300
N_INT = 200
N_INT_FIT = 150
BUDGET = 3


def _tv(p, q):
    return 0.5 * sum(abs(a - b) for a, b in zip(p, q))


def _ce(true, pred):
    return -sum(t * math.log(max(p, 1e-6)) for t, p in zip(true, pred))


def _argmax(p):
    return max(range(len(p)), key=lambda i: (p[i], -i))


def make_ints(scm, selection, rng):
    out = []
    for (v, val) in selection:
        s = sample(scm, N_INT, rng, {v: val})
        out.append({"v": v, "val": val, "fit": s[:N_INT_FIT], "score": s[N_INT_FIT:]})
    return out


def build(obs_fit, obs_score, ints, s_obs):
    ints_fit = [(e["v"], e["val"], e["fit"]) for e in ints]
    ints_score = [(e["v"], e["val"], e["score"]) for e in ints]
    s_int = scores_int(obs_fit, ints_fit, ints_score)
    s_hyb = [0.5 * a + 0.5 * b for a, b in zip(rank_norm(s_obs), rank_norm(s_int))]
    sel = {"obs": select(s_obs), "int": select(s_int), "hybrid": select(s_hyb)}
    cpt = {k: fit(DAGS[d], obs_fit, ints_fit) for k, d in sel.items()}
    return {"sel": sel, "cpt": cpt, "s_int": s_int, "s_hyb": s_hyb}


def pred(b, target, name):
    tv, tval, tt = target
    d = b["sel"][name]
    return predict(b["cpt"][name], DAGS[d], tv, tval, tt)


def run_item(seed, item):
    rng = random.Random(seed * 1_000_003 + item)
    scm = random_scm(rng)
    dag = scm[0]
    obs = sample(scm, N_OBS, rng)
    obs_fit, obs_score = obs[:N_OBS_FIT], obs[N_OBS_FIT:]

    tv = rng.randrange(3)
    tval = rng.randrange(3)
    tt = rng.choice([i for i in range(3) if i != tv])
    target = (tv, tval, tt)
    menu = [(v, val) for v in range(3) for val in range(3) if (v, val) != (tv, tval)]

    passive_sel = rng.sample(menu, BUDGET)
    passive_ints = make_ints(scm, passive_sel, rng)

    rng_a = random.Random(seed * 1_000_003 + item + 777)
    active_ints, used = [], set()
    for _ in range(BUDGET):
        choice = active_choose(obs_fit, active_ints, used, rng_a)
        active_ints.append({
            "v": choice[0], "val": choice[1],
            "fit": sample(scm, N_INT_FIT, rng_a, {choice[0]: choice[1]}),
            "score": sample(scm, N_INT - N_INT_FIT, rng_a, {choice[0]: choice[1]}),
        })
        used.add(choice)

    true_dist = interventional_dist(scm, tv, tval, tt)
    s_obs = scores_obs(obs_fit, obs_score)
    bp = build(obs_fit, obs_score, passive_ints, s_obs)
    ba = build(obs_fit, obs_score, active_ints, s_obs)
    meta_p, loio_p = meta_loio(obs_fit, obs_score, passive_ints, s_obs)
    meta_a, loio_a = meta_loio(obs_fit, obs_score, active_ints, s_obs)

    rng_r = random.Random(seed * 1_000_003 + item + 555)
    rand_name = ("obs", "int", "hybrid")[rng_r.randrange(3)]
    rand_d = rng_r.randrange(len(DAGS))
    rand_cpt = fit(DAGS[rand_d], obs_fit, [(e["v"], e["val"], e["fit"]) for e in passive_ints])
    oracle_cpt = fit(dag, obs_fit, [(e["v"], e["val"], e["fit"]) for e in passive_ints])

    preds = {
        "obs_passive": pred(bp, target, "obs"),
        "obs_active": pred(ba, target, "obs"),
        "int_passive": pred(bp, target, "int"),
        "meta_passive": pred(bp, target, meta_p),
        "meta_active": pred(ba, target, meta_a),
        "random_eval": pred(bp, target, rand_name),
        "random_structure": predict(rand_cpt, DAGS[rand_d], tv, tval, tt),
        "oracle_structure": predict(oracle_cpt, dag, tv, tval, tt),
    }

    chosen = {
        "obs_passive": "obs", "obs_active": "obs", "int_passive": "int",
        "meta_passive": meta_p, "meta_active": meta_a,
        "random_eval": rand_name, "random_structure": "random_dag",
        "oracle_structure": "oracle",
    }

    records = []
    for cond in CONDITIONS:
        p = preds[cond]
        records.append({
            "seed": seed, "item": item, "condition": cond,
            "tv": _tv(true_dist, p), "ce": _ce(true_dist, p),
            "correct": int(_argmax(p) == _argmax(true_dist)),
            "chosen": chosen[cond],
        })

    item_rec = {
        "seed": seed, "item": item,
        "features": {
            "has_collider": int(has_collider(dag)),
            "n_edges": n_edges(dag),
            "cpt_entropy": mean_cpt_entropy(scm),
            "target_descendant": int(tt in descendants(dag, tv)),
            "tv_is_root": int(len(dag[tv]) == 0),
            "n_parents_target": len(dag[tt]),
        },
        "target": {"v": tv, "val": tval, "t": tt},
        "passive_interventions": [[v, val] for (v, val) in passive_sel],
        "active_interventions": [[e["v"], e["val"]] for e in active_ints],
        "true_dist": list(true_dist),
        "tv_obs": _tv(true_dist, preds["obs_passive"]),
        "tv_int": _tv(true_dist, preds["int_passive"]),
        "meta_passive_choice": meta_p,
        "meta_active_choice": meta_a,
        "loio_passive": loio_p,
        "loio_active": loio_a,
        "loio_diff": loio_p["int"] - loio_p["obs"],
    }
    return item_rec, records


def parse_seeds(s):
    if "-" in s:
        a, b = s.split("-")
        return list(range(int(a), int(b) + 1))
    return [int(x) for x in s.split(",")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="1001-1010")
    ap.add_argument("--items", type=int, default=60)
    ap.add_argument("--out", default="experiments/eval1/runs/eval1.json")
    args = ap.parse_args()

    seeds = parse_seeds(args.seeds)
    items, records = [], []
    t0 = time.time()
    for seed in seeds:
        ts = time.time()
        for i in range(args.items):
            ir, rr = run_item(seed, i)
            items.append(ir)
            records.extend(rr)
        print(f"seed {seed}: {args.items} items in {time.time()-ts:.1f}s", flush=True)

    summary = {}
    for cond in CONDITIONS:
        vals = [r for r in records if r["condition"] == cond]
        summary[cond] = {
            "n": len(vals),
            "mean_tv": round(statistics.mean(v["tv"] for v in vals), 6),
            "median_tv": round(statistics.median(v["tv"] for v in vals), 6),
            "mean_ce": round(statistics.mean(v["ce"] for v in vals), 6),
            "argmax_acc": round(statistics.mean(v["correct"] for v in vals), 6),
        }

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    payload = {
        "name": "eval1",
        "config": {
            "seeds": seeds, "items_per_seed": args.items,
            "n_obs": N_OBS, "n_obs_fit": N_OBS_FIT,
            "n_int": N_INT, "n_int_fit": N_INT_FIT, "budget": BUDGET,
            "conditions": list(CONDITIONS),
        },
        "summary": summary,
        "items": items,
        "records": records,
    }
    with open(args.out, "w") as fh:
        json.dump(payload, fh, indent=1)
    print(f"wrote {args.out} ({len(items)} items, {len(records)} records) in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
