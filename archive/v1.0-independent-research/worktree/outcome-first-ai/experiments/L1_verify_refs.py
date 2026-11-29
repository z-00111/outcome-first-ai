"""Verify a curated reference list against Crossref. Records only what Crossref returns."""
import json, time, urllib.parse, urllib.request, difflib

REFS = [
 ("Principles of metareasoning", 1991, "Artificial Intelligence"),
 ("Do the right thing: studies in limited rationality", 1991, "MIT Press"),
 ("Using anytime algorithms in intelligent systems", 1996, "AI Magazine"),
 ("Reasoning under varying and uncertain resource constraints", 1988, "AAAI"),
 ("Speculations concerning the first ultraintelligent machine", 1965, "Advances in Computers"),
 ("Godel machines: fully self-referential optimal universal self-improvers", 2009, "Artificial General Intelligence"),
 ("The basic AI drives", 2008, "Artificial General Intelligence"),
 ("The superintelligent will: Motivation and instrumental rationality in advanced artificial agents", 2012, "Minds and Machines"),
 ("Autopoiesis and cognition: the realization of the living", 1980, "Reidel"),
 ("An introduction to cybernetics", 1956, "Chapman and Hall"),
 ("Every good regulator of a system must be a model of that system", 1970, "International Journal of Systems Science"),
 ("Early-warning signals for critical transitions", 2009, "Nature"),
 ("Methods for detecting early warnings of critical transitions in time series illustrated using simulated ecological data", 2012, "PLoS ONE"),
 ("Distilling free-form natural laws from experimental data", 2009, "Science"),
 ("AI Feynman: a physics-inspired method for symbolic regression", 2020, "Science Advances"),
 ("Maximum likelihood estimation of misspecified models", 1982, "Econometrica"),
 ("Tests for specification errors in classical linear least-squares regression analysis", 1969, "Journal of the Royal Statistical Society"),
 ("Generalized information matrix tests for detecting model misspecification", 2016, "Econometrics"),
 ("Science and statistics", 1976, "Journal of the American Statistical Association"),
 ("The Moral Machine experiment", 2018, "Nature"),
 ("Universals and variations in moral decisions made in 42 countries by 70,000 participants", 2020, "Proceedings of the National Academy of Sciences"),
 ("Aligning AI with shared human values", 2021, "International Conference on Learning Representations"),
 ("Prolegomena to any future artificial moral agent", 2000, "Journal of Experimental and Theoretical Artificial Intelligence"),
 ("The nature, importance, and difficulty of machine ethics", 2006, "IEEE Intelligent Systems"),
 ("On the morality of artificial agents", 2004, "Minds and Machines"),
 ("Curiosity-driven exploration by self-supervised prediction", 2017, "International Conference on Machine Learning"),
 ("Formal theory of creativity, fun, and intrinsic motivation", 2010, "IEEE Transactions on Autonomous Mental Development"),
 ("VIME: variational information maximizing exploration", 2016, "Advances in Neural Information Processing Systems"),
 ("On a measure of the information provided by an experiment", 1956, "Annals of Mathematical Statistics"),
 ("Bayesian experimental design: a review", 1995, "Statistical Science"),
 ("Classes of recursively enumerable sets and their decision problems", 1953, "Transactions of the American Mathematical Society"),
 ("Vingean reflection: reliable reasoning about safer self-improvement", 2015, "Machine Intelligence Research Institute"),
 ("Tiling agents for self-modifying AI", 2013, "Machine Intelligence Research Institute"),
 ("Self-modification and mortality in artificial agents", 2011, "Artificial General Intelligence"),
 ("Self-modification of policy and utility function in rational agents", 2016, "Artificial General Intelligence"),
 ("Concrete problems in AI safety", 2016, "arXiv"),
 ("Steps toward robust artificial intelligence", 2017, "AI Magazine"),
 ("Evolving reinforcement learning algorithms", 2021, "International Conference on Learning Representations"),
 ("AutoML-Zero: evolving machine learning algorithms from scratch", 2020, "International Conference on Machine Learning"),
 ("Mathematical discoveries from program search with large language models", 2024, "Nature"),
 ("Large language models cannot self-correct reasoning yet", 2024, "International Conference on Learning Representations"),
 ("On the self-verification limitations of large language models on reasoning and planning tasks", 2024, "arXiv"),
 ("The planning abilities of large language models - a critical investigation", 2023, "Advances in Neural Information Processing Systems"),
 ("The free-energy principle: a unified brain theory?", 2010, "Nature Reviews Neuroscience"),
 ("Interoceptive inference, emotion, and the embodied self", 2013, "Trends in Cognitive Sciences"),
 ("Basic concepts and taxonomy of dependable and secure computing", 2004, "IEEE Transactions on Dependable and Secure Computing"),
 ("Universal artificial intelligence: sequential decisions based on algorithmic probability", 2005, "Springer"),
 ("Universal intelligence: a definition of machine intelligence", 2007, "Minds and Machines"),
 ("On the measure of intelligence", 2019, "arXiv"),
 ("The Measure of All Minds", 2017, "Cambridge University Press"),
 ("Corrigibility", 2015, "AAAI Workshop"),
 ("Safely interruptible agents", 2016, "Uncertainty in Artificial Intelligence"),
 ("The off-switch game", 2016, "arXiv"),
 ("Avoiding side effects in complex environments", 2020, "Advances in Neural Information Processing Systems"),
 ("Avoiding side effects by considering the whole episode", 2020, "International Conference on Machine Learning"),
 ("Voyager: an open-ended embodied agent with large language models", 2023, "arXiv"),
 ("The AI Scientist: towards fully automated open-ended scientific discovery", 2024, "arXiv"),
 ("Evolution through large models", 2022, "arXiv"),
]

def q(title, year):
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode({
        "query.bibliographic": title, "rows": 3,
        "select": "title,author,issued,DOI,container-title,type,score"})
    req = urllib.request.Request(url, headers={"User-Agent": "outcome-first-ai/1.0 (mailto:research@example.org)"})
    last = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)["message"]["items"]
        except Exception as e:
            last = e
            time.sleep(5 * (2 ** attempt))
    raise last

out = []
for title, year, venue in REFS:
    rec = {"query": title, "expected_year": year, "expected_venue": venue}
    try:
        items = q(title, year)
        best, best_s = None, 0.0
        for it in items:
            t = (it.get("title") or [""])[0]
            s = difflib.SequenceMatcher(None, t.lower(), title.lower()).ratio()
            if s > best_s: best_s, best = s, it
        if best:
            rec.update({
                "found_title": (best.get("title") or [""])[0],
                "title_similarity": round(best_s, 3),
                "doi": best.get("DOI"),
                "found_year": (best.get("issued", {}).get("date-parts") or [[None]])[0][0],
                "found_venue": (best.get("container-title") or [""])[0] if best.get("container-title") else "",
                "type": best.get("type"),
                "first_author": (best.get("author") or [{}])[0].get("family", "") if best.get("author") else "",
                "verified": best_s >= 0.90 and best.get("DOI") is not None,
            })
        else:
            rec["verified"] = False; rec["note"] = "no candidates"
    except Exception as e:
        rec["verified"] = False; rec["error"] = f"{type(e).__name__}: {e}"
    out.append(rec)
    time.sleep(1.5)

json.dump(out, open("literature/crossref_verification.json", "w"), indent=1)
n = sum(1 for r in out if r.get("verified"))
print(f"verified {n}/{len(out)}")
for r in out:
    if not r.get("verified"):
        print("UNVERIFIED:", r["query"][:70], "|", r.get("found_title","")[:60], r.get("title_similarity"), r.get("error",""))
