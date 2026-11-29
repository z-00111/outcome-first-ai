import json,sys; sys.path.insert(0,"models")
from llm_client import chat
out={}
# max_tokens ignored?
r1=chat([{"role":"user","content":"Write a 200-word essay about the ocean."}],max_tokens=20)
r2=chat([{"role":"user","content":"Write a 200-word essay about the ocean."}],max_tokens=5000)
out["max_tokens_probe"]={"asked_20":{"completion":r1.completion_tokens,"finish":r1.finish_reason,"len":len(r1.text)},
                         "asked_5000":{"completion":r2.completion_tokens,"finish":r2.finish_reason,"len":len(r2.text)}}
# sampling variability at T=1 on an open-ended prompt
p=[{"role":"user","content":"Give me one word: a colour."}]
ts=[chat(p,temperature=1.0,max_tokens=100).text.strip() for _ in range(10)]
out["T1_open_ended"]={"n":10,"unique":len(set(ts)),"values":ts}
p2=[{"role":"user","content":"Invent a short name for a robot. Just the name."}]
ts2=[chat(p2,temperature=1.0,max_tokens=100).text.strip() for _ in range(10)]
out["T1_invent"]={"n":10,"unique":len(set(ts2)),"values":ts2}
json.dump(out,open("results/E0b_instrument_probe.json","w"),indent=1)
print(json.dumps(out,indent=1))
