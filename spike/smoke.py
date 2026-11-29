import random, time, statistics
from spike.tasks import *
from spike.prompts import seq_prompt, rule_prompt
from spike.llm import LLM

m = LLM("Qwen/Qwen2.5-1.5B-Instruct", batch_size=8)
rng = random.Random(7)
t0 = time.time()
for grp, rules in (("SEQ-DEV", SEQ_DEV), ("SEQ-SHIFT", SEQ_SHIFT)):
    items = [make_seq_item(r, rng) for r in rules * 3]
    probs = m.score_options([seq_prompt(it) for it in items], n_opts=5)
    acc = [p.index(max(p)) == it["idx_answer"] for p, it in zip(probs, items)]
    print(f"{grp}: LLM acc={statistics.mean(acc):.2f}  naive_acc={statistics.mean([it['naive_value']==it['answer'] for it in items]):.2f}  ({len(items)} items)", flush=True)
for grp, rules in (("RULE-DEV", RULE_DEV), ("RULE-MID", RULE_MID), ("RULE-SHIFT", RULE_SHIFT)):
    items = [make_rule_item(r, rng) for r in rules * 3]
    probs = m.score_options([rule_prompt(it) for it in items], n_opts=2)
    acc = [(p.index(max(p)) == 0) == (it["answer"] == 1) for p, it in zip(probs, items)]
    print(f"{grp}: LLM acc={statistics.mean(acc):.2f}  stump_acc={statistics.mean([it['naive_answer']==it['answer'] for it in items]):.2f} ({len(items)} items)", flush=True)
print("elapsed", round(time.time() - t0, 1), "s")
