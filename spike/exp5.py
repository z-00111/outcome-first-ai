"""EXP-5: does the same procedure transfer to a different task category?

Domain 2 (categorical rule induction) with a *combinatorially generated* hypothesis space
(literals, conjunctions, XOR, parity, thresholds) -- not the hand-written rule list used by
the generator. Procedure reused unchanged from the sequence domain:

    enumerate hypotheses -> keep those consistent with the labelled support
    -> if they disagree on the query, ABSTAIN (information is insufficient)
    -> else answer (with an MDL tie-break among agreeing hypotheses)

Measured against ground truth on three epistemic classes:
  identifiable     : consistent hypotheses agree  -> answering is possible
  ambiguous        : consistent hypotheses disagree -> abstaining is correct
and against the single-cue default method.
"""
import argparse
import itertools
import json
import os
import random
import statistics
from collections import Counter, defaultdict

from .harness import Results, boot_ci, f
from .tasks import (ALL_OBJ, ATTRS, RULE_ALL, RULE_DEV, RULE_MID, RULE_SHIFT,
                    make_rule_item, single_attr_learner)


# ---------------------------------------------------------------- generic hypothesis space
def _lits():
    out = []
    for a, vals in ATTRS.items():
        for v in vals:
            out.append((a, v, True))    # attr == v
            out.append((a, v, False))   # attr != v
    return out


LITERALS = _lits()


def lit_holds(lit, o):
    a, v, pos = lit
    return (o[a] == v) if pos else (o[a] != v)


HYPS = []          # (name, complexity, frozenset of allowed literals for 'and', kind)


def _add(name, complexity, fn):
    HYPS.append((name, complexity, fn))


def build_space():
    HYPS.clear()
    for l in LITERALS:
        _add(f"lit{l}", 1, lambda o, l=l: int(lit_holds(l, o)))
    for l1, l2 in itertools.combinations(LITERALS, 2):
        if l1[0] == l2[0]:
            continue
        _add(f"and{l1},{l2}", 2, lambda o, a=l1, b=l2: int(lit_holds(a, o) and lit_holds(b, o)))
        _add(f"or{l1},{l2}", 2, lambda o, a=l1, b=l2: int(lit_holds(a, o) or lit_holds(b, o)))
        _add(f"xor{l1},{l2}", 2, lambda o, a=l1, b=l2: int(lit_holds(a, o) ^ lit_holds(b, o)))
    # parity / counting over 3- and 4-literal families
    fam3 = [l for l in LITERALS if l[2] and l[0] in ("color", "size", "shape")]
    fam4 = [l for l in LITERALS if l[2]]
    for fam, nm in ((fam3, "parity3"), (fam4, "parity4")):
        _add(nm, 3, lambda o, fam=fam: int(sum(lit_holds(l, o) for l in fam) % 2 == 1))
    for fam, nm, thr in ((fam4, "atleast2", 2), (fam4, "atmost1", 1), (fam3, "atleast2of3", 2)):
        op = (lambda s, t: s >= t) if "least" in nm else (lambda s, t: s <= t)
        _add(nm, 3, lambda o, fam=fam, op=op, thr=thr: int(op(sum(lit_holds(l, o) for l in fam), thr)))


def consistent(support):
    return [h for h in HYPS if all(h[2](o) == y for o, y in support)]


def solve(item, policy="mdl"):
    """policy: 'mdl' = always answer with the simplest consistent hypothesis;
               'abstain' = abstain when consistent hypotheses disagree."""
    cons = consistent(item["support"])
    if not cons:
        return {"pred": None, "abstain": True, "n_cons": 0, "reason": "none_consistent",
                "would_be": 0}
    preds = {h[2](item["query"]) for h in cons}
    h = min(cons, key=lambda x: x[1])
    pick = h[2](item["query"])
    if policy == "abstain" and len(preds) > 1:
        return {"pred": None, "abstain": True, "n_cons": len(cons), "reason": "ambiguous",
                "would_be": pick, "n_preds": len(preds)}
    return {"pred": pick, "abstain": False, "n_cons": len(cons), "reason": h[0],
            "would_be": pick, "n_preds": len(preds)}


def run(n_per_class=70, seed=31):
    build_space()
    rng = random.Random(seed)
    rows = []
    for grp, rules in (("dev", RULE_DEV), ("mid", RULE_MID), ("shift", RULE_SHIFT)):
        for _ in range(n_per_class):
            rule = rng.choice(rules)
            status = rng.choice(["identifiable", "ambiguous"])
            it = make_rule_item(rule, rng, want_status=status)
            if it is None:
                continue
            om = solve(it, "mdl")
            oa = solve(it, "abstain")
            stump = single_attr_learner(it["support"])(it["query"])
            rows.append({"group": grp, "rule": rule, "dsl_status": it["status"],
                         "answer": it["answer"], "stump_ok": stump == it["answer"],
                         "mdl_ok": om["pred"] == it["answer"],
                         "abstain": oa["abstain"],
                         "abstain_ok": (oa["pred"] is not None and oa["pred"] == it["answer"]),
                         "would_be_wrong": oa["would_be"] != it["answer"],
                         "n_cons": oa["n_cons"], "n_preds": oa.get("n_preds", 1),
                         "space_ambiguous": oa.get("n_preds", 1) > 1})
    return rows


def summarize(rows):
    from .harness import auc as _auc
    out = {}
    for grp in ("dev", "mid", "shift"):
        sub = [r for r in rows if r["group"] == grp]
        answered = [r for r in sub if not r["abstain"]]
        amb = [r for r in sub if r["space_ambiguous"]]
        idn = [r for r in sub if not r["space_ambiguous"]]
        out[grp] = {
            "n": len(sub),
            "stump_acc": f(sum(r["stump_ok"] for r in sub) / len(sub)),
            "mdl_acc": f(sum(r["mdl_ok"] for r in sub) / len(sub)),
            "abstain_policy_acc": f(sum(r["abstain_ok"] for r in sub) / len(sub)),
            "abstain_policy_acc_on_answered": f(sum(r["abstain_ok"] for r in answered) / len(answered)) if answered else None,
            "coverage": f(len(answered) / len(sub)),
            "space_ambiguous_rate": f(len(amb) / len(sub)),
            "abstain_given_ambiguous": f(sum(r["abstain"] for r in amb) / len(amb)) if amb else None,
            "false_abstain_given_identifiable": f(sum(r["abstain"] for r in idn) / len(idn)) if idn else None,
            "error_when_answered": f(sum(1 for r in answered if not r["abstain_ok"]) / max(1, len(answered))),
            "none_consistent_rate": f(sum(1 for r in sub if r["n_cons"] == 0) / len(sub)),
            # NON-tautological cross-tabulation: two independent notions of ambiguity
            "dsl_ambig_but_solver_confident": f(
                sum(1 for r in sub if r["dsl_status"] == "ambiguous" and not r["abstain"]) /
                max(1, sum(1 for r in sub if r["dsl_status"] == "ambiguous"))),
            "dsl_ident_but_solver_abstains": f(
                sum(1 for r in sub if r["dsl_status"] == "identifiable" and r["abstain"]) /
                max(1, sum(1 for r in sub if r["dsl_status"] == "identifiable"))),
            "acc_on_dsl_ambig_when_forced": f(
                sum(1 for r in sub if r["dsl_status"] == "ambiguous" and r["mdl_ok"]) /
                max(1, sum(1 for r in sub if r["dsl_status"] == "ambiguous"))),
            "acc_on_dsl_ident": f(
                sum(1 for r in sub if r["dsl_status"] == "identifiable" and r["mdl_ok"]) /
                max(1, sum(1 for r in sub if r["dsl_status"] == "identifiable"))),
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=70)
    ap.add_argument("--seeds", type=int, nargs="+", default=[31, 32, 33, 34, 35])
    ap.add_argument("--out", default="spike/runs/exp5.json")
    args = ap.parse_args()
    res = Results("exp5")
    res.add("hypothesis_space_size", None)
    per_seed = defaultdict(list)
    for s in args.seeds:
        rows = run(args.n, s)
        summ = summarize(rows)
        per_seed["shift_mdl_acc"].append(float(summ["shift"]["mdl_acc"]))
        per_seed["shift_stump_acc"].append(float(summ["shift"]["stump_acc"]))
        per_seed["shift_abstain_acc"].append(float(summ["shift"]["abstain_policy_acc"]))
        per_seed["abstain_given_ambiguous"].append(float(summ["shift"]["abstain_given_ambiguous"] or 0))
        res.add(f"seed{s}", summ["shift"])
    res.add("multi_seed_shift", {k: {"mean": f(statistics.mean(v)), "sd": f(statistics.pstdev(v))}
                                 for k, v in per_seed.items()})
    res.add("detailed_seed31", summarize(run(args.n, 31)))
    res.blobs["hypothesis_space_size"] = len(HYPS)
    os.makedirs("spike/runs", exist_ok=True)
    res.save(args.out)


if __name__ == "__main__":
    main()
