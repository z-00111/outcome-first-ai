import random, statistics, sys
from spike.tasks import *
from spike.prompts import seq_prompt
from spike.llm import LLM

name = sys.argv[1] if len(sys.argv) > 1 else "Qwen/Qwen2.5-0.5B-Instruct"
m = LLM(name, batch_size=6)
rng = random.Random(11)
items = [make_seq_item(r, rng) for r in SEQ_DEV * 2]
probs = m.score_options([seq_prompt(it) for it in items], n_opts=5)
gens = m.generate([seq_prompt(it) for it in items], max_new_tokens=12, batch_size=6)
for it, p, g in list(zip(items, probs, gens))[:6]:
    print("shown", it["shown"], "opts", it["options"], "correct", "ABCDE"[it["idx_answer"]])
    print("   probs", [round(x, 2) for x in p], "pick", "ABCDE"[p.index(max(p))])
    print("   gen:", repr(g))
acc = [p.index(max(p)) == it["idx_answer"] for p, it in zip(probs, items)]
print(name, "acc", round(statistics.mean(acc), 2))
