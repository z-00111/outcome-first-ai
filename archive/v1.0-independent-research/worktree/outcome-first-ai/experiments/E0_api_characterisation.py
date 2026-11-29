"""E0: characterise the LLM endpoint as a scientific instrument.
Determinism at T=0, latency, throughput, concurrency behaviour, truncation.
Outputs JSON to results/E0_api_characterisation.json
"""
import json, sys, time, statistics
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "models")
from llm_client import chat, list_models

out = {"models": list_models()}

# 1. determinism at temperature 0: same prompt x8
prompt = [{"role": "user", "content": "Name the capital of Australia. One word."}]
texts, lat, ptok = [], [], []
for _ in range(8):
    r = chat(prompt, temperature=0.0, max_tokens=100)
    texts.append(r.text.strip()); lat.append(r.latency_s); ptok.append(r.prompt_tokens)
out["determinism_T0"] = {
    "n": 8, "unique_texts": len(set(texts)), "texts": texts,
    "prompt_tokens_constant": len(set(ptok)) == 1, "prompt_tokens": ptok[0],
    "latency_median_s": statistics.median(lat), "latency_max_s": max(lat),
}

# 2. determinism at temperature 1.0: same prompt x8
texts1 = []
for _ in range(8):
    r = chat(prompt, temperature=1.0, max_tokens=100)
    texts1.append(r.text.strip())
out["determinism_T1"] = {"n": 8, "unique_texts": len(set(texts1)), "texts": texts1}

# 3. concurrency: 6 parallel requests
t0 = time.time()
with ThreadPoolExecutor(max_workers=6) as ex:
    res = list(ex.map(lambda i: chat([{"role": "user", "content": f"What is {i}+1? One integer."}],
                                     max_tokens=50), range(6)))
out["concurrency_6"] = {
    "wall_s": round(time.time() - t0, 2),
    "errors": sum(1 for r in res if r.error),
    "ok": sum(1 for r in res if not r.error),
    "latencies": [round(r.latency_s, 2) for r in res],
    "sample_replies": [r.text.strip()[:20] for r in res],
}

# 4. truncation behaviour: force a long answer into a small max_tokens
r = chat([{"role": "user", "content": "Count from 1 to 200, comma separated."}], max_tokens=60)
out["truncation"] = {"finish_reason": r.finish_reason, "completion_tokens": r.completion_tokens,
                     "text_len": len(r.text)}

# 5. prompt_tokens growth: does a long user prompt add linearly?
base = chat([{"role": "user", "content": "hi"}], max_tokens=5).prompt_tokens
longp = chat([{"role": "user", "content": "x " * 5000}], max_tokens=5).prompt_tokens
out["prompt_token_scaling"] = {"base": base, "with_10000_char_user_msg": longp,
                               "delta": longp - base}

json.dump(out, open("results/E0_api_characterisation.json", "w"), indent=1)
print(json.dumps(out, indent=1)[:2500])
