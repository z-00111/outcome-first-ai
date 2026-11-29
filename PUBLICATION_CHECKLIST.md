# Publication and dissemination checklist

Prepared during the final preservation pass. **Nothing has been published.** Public release
requires the author's explicit decisions below, and an explicit instruction to push.

## 1. Integrity gates (completed)

- [x] Original repository restored with both commits (`b326a73`, `4a77df0`) and clean tree.
- [x] v1.0 programme archived with its 8-commit history and original ZIP.
- [x] All 116 conversation boxes classified; 113 unrelated boxes excluded and documented.
- [x] Report checked against raw JSON; three documentation errors corrected (`ERRATA.md`).
- [x] EXP-2 … EXP-8 re-executed in a fresh container; JSON byte-identical (`REPRODUCIBILITY.md`).
- [x] Secret scan of the repository: no tokens, keys, or private keys.
- [x] Raw conversation transcripts **excluded** (they contain live credentials).

## 2. Decisions needed from the author

| # | Decision | Options / recommendation |
|---|---|---|
| 1 | Repository host and name | e.g. GitHub `outcome-first-ai` under a personal or project account |
| 2 | Visibility | Public (recommended for the stated goal) or private initially |
| 3 | Licence | MIT (code) + CC BY 4.0 (docs/data) proposed; confirm or replace before release |
| 4 | Author identity | CFF currently uses the project name, not a person. Add name/ORCID if desired |
| 5 | Include v1.0 archive? | Recommended: yes, clearly separated (already done) |
| 6 | Include raw transcripts? | Recommended: no (credentials). Keep the conversation IDs as pointers |
| 7 | DOI via Zenodo? | Recommended: yes, for a citable version |
| 8 | arXiv preprint? | Optional; the report is a research report, not a formatted paper |

## 3. Repository setup (once approved)

```bash
# from the repository root
git remote add origin git@github.com:<owner>/outcome-first-ai.git
git push -u origin master
git tag -a v2.0.0 -m "Outcome-First AI v2.0.0 — corrected and reproduced"
git push origin v2.0.0
```

Then:

- [ ] Set the repository description: "Label-free detection of method inadequacy, per-instance
      hypothesis selection, and an honest negative result for a 0.5B LLM."
- [ ] Add topics: `metacognition`, `self-evaluation`, `hypothesis-selection`,
      `distribution-shift`, `reproducibility`, `ai-safety`, `research`.
- [ ] Enable Issues (for replication reports and counter-examples).
- [ ] Add `CITATION.cff` (already present; GitHub renders "Cite this repository").
- [ ] Add a `CONTRIBUTING.md` if external contributions are wanted (not included).

## 4. DOI and archiving

- [ ] Connect the repository to Zenodo (or another DOI provider).
- [ ] Create a release from tag `v2.1.0`; archive it.
- [ ] Put the DOI in `README.md` and `CITATION.cff`.
- [ ] Optionally archive the v1.0 ZIP and history bundle as a separate Zenodo record.

### Release artifacts (prepared 2026-11-29)

| Artifact | Path |
|---|---|
| Full Git history bundle | `/workspace/outcome-first-ai-v2.1-history.bundle` |
| Source archive at HEAD | `/workspace/outcome-first-ai-v2.1-source.zip` |
| SHA-256 manifest | `/workspace/RELEASE_ARTIFACTS.txt` |

Hashes are written to `/workspace/RELEASE_ARTIFACTS.txt` after the final commit, so the manifest
can describe the exact commit it ships with. The v2.0 artifacts are retained unchanged in
`/workspace/` for provenance. The v2.1 bundle contains all commits, including the original two.

## 5. Research visibility (legitimate channels)

Do these only after the repository is public and the licence is confirmed. Follow each venue's
self-promotion rules; do not mass-post.

- [ ] **arXiv** (`cs.AI` or `cs.LG`): condense `REPORT.md` plus EVAL-1 into a 6–10 page preprint.
      Lead with evaluator repair (the strongest continuation result), keep the negative neural
      result and the correction. State clearly that it is not peer reviewed.
- [ ] **Papers with Code / Hugging Face Papers**: link the repo and the arXiv entry.
- [ ] **Alignment Forum / LessWrong**: a technical write-up focused on the mechanistic result
      (per-instance validation vs a bigger space) and the introspection negative result.
- [ ] **r/MachineLearning** `[R]` post: follow the self-promotion ratio; lead with the negative
      result and the reproduction.
- [ ] **Workshops**: look for workshops on self-improving/evaluating agents, model
      metacognition, or reproducibility (NeurIPS/ICML/ICLR workshop cycles).
- [ ] **Semantic Scholar / Google Scholar**: ensure the preprint is indexed.
- [ ] **Direct outreach** to 3–5 researchers working on metacognition or self-improvement, with a
      short, specific ask (replicate EXP-8 or re-run EXP-1 with a capable model).

## 6. Framing rules (important)

- Lead with what was **executed and reproduced**, not with the programme's ambitions.
- Always include the **negative** LLM result and the **corrected** ambiguity claim.
- Never describe EXP-1 as evidence about capable models. It is a 0.5B negative baseline.
- Say "cross-container reproduced by the same agent", never "independently replicated".
- Point readers to `EVIDENCE_LEVELS.md` and `ERRATA.md` before they cite anything.

## 7. What success looks like

Not citations or stars. The intended outcome is:

1. An independent researcher can clone, run `./reproduce.sh`, and get identical JSON.
2. Someone tries to break EXP-8 or restores the E-001 claim with new data.
3. EXP-1 is repeated with a competent model, which is the real open question.

Any of those is a better result than visibility metrics.
