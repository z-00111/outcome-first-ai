import random
import torch
from spike.tasks import *
from spike.prompts import seq_prompt
from spike.llm import LLM

m = LLM("Qwen/Qwen2.5-0.5B-Instruct", batch_size=4)
rng = random.Random(11)
items = [make_seq_item(r, rng) for r in SEQ_DEV[:2]]
prompts = [seq_prompt(it) for it in items]
texts = [m._chat(p) for p in prompts]
enc = m.tok(texts, return_tensors="pt", padding=True)
last = enc["attention_mask"].sum(1) - 1
with torch.no_grad():
    logits = m.model(**enc).logits
for r, it in enumerate(items):
    lp = torch.log_softmax(logits[r, last[r], :].float(), dim=0)
    top = torch.topk(lp, 12)
    print("item correct:", "ABCDE"[it["idx_answer"]], "opts", it["options"])
    print("  top tokens:", [(m.tok.decode([t]), round(p.item(), 2)) for t, p in zip(top.indices, top.values)])
print("letter ids:", m._letter_ids)
print("last real token decoded:", [m.tok.decode([enc['input_ids'][r, last[r]]]) for r in range(len(items))])
print("TAIL OF PROMPT:\n", texts[0][-300:])
