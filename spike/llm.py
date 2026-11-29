"""LLM subject: batched, deterministic, likelihood-scored multiple choice.

No sampling -> every measurement is exactly reproducible given the model weights.
Answers are read from logits over option letters, so we get both a decision and a
calibrated-ish distribution (used later as a confidence/adequacy signal).
"""
import math

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

LETTERS = "ABCDE"


class LLM:
    _cache = {}

    def __init__(self, name="Qwen/Qwen2.5-0.5B-Instruct", batch_size=8, max_len=1024):
        self.name = name
        torch.set_num_threads(4)
        if name not in LLM._cache:
            tok = AutoTokenizer.from_pretrained(name)
            model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32)
            model.eval()
            LLM._cache[name] = (tok, model)
        self.tok, self.model = LLM._cache[name]
        self.batch_size = batch_size
        self.max_len = max_len
        self._letter_ids = self._collect_letter_ids()

    def _collect_letter_ids(self):
        ids = {}
        for L in LETTERS:
            cand = []
            for variant in (L, " " + L):
                for enc in (self.tok(variant, add_special_tokens=False)["input_ids"],):
                    if len(enc) == 1:
                        cand.append(enc[0])
            ids[L] = sorted(set(cand))
        return ids

    def _chat(self, msgs):
        return self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)

    @torch.no_grad()
    def score_options(self, prompts, n_opts=5):
        """prompts: list of chat-message lists. Returns list of normalized prob vectors."""
        out = []
        for s in range(0, len(prompts), self.batch_size):
            chunk = prompts[s:s + self.batch_size]
            texts = [self._chat(m) for m in chunk]
            enc = self.tok(texts, return_tensors="pt", padding=True, truncation=True,
                           max_length=self.max_len)
            # right padding -> read logits at each row's own last real token
            last = enc["attention_mask"].sum(dim=1) - 1
            logits = self.model(**enc).logits
            for r in range(len(chunk)):
                row = logits[r, last[r], :].float()
                vals = []
                for i in range(n_opts):
                    L = LETTERS[i]
                    vals.append(torch.logsumexp(row[self._letter_ids[L]], dim=0).item())
                vals = torch.tensor(vals)
                vals = vals - vals.max()
                p = torch.softmax(vals, dim=0).tolist()
                out.append(p)
        return out

    @torch.no_grad()
    def generate(self, prompts, max_new_tokens=64, batch_size=None):
        bs = batch_size or self.batch_size
        outs = []
        self.tok.padding_side = "left"
        for s in range(0, len(prompts), bs):
            chunk = prompts[s:s + bs]
            texts = [self._chat(m) for m in chunk]
            enc = self.tok(texts, return_tensors="pt", padding=True, truncation=True,
                           max_length=self.max_len)
            g = self.model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False,
                                    pad_token_id=self.tok.eos_token_id)
            for r in range(len(chunk)):
                new = g[r][enc["input_ids"].shape[1]:]
                outs.append(self.tok.decode(new, skip_special_tokens=True))
        self.tok.padding_side = "right"
        return outs


def entropy(p):
    return -sum(x * math.log(max(x, 1e-12)) for x in p)
