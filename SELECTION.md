# Paper selection: Honglak Lee (University of Michigan)

Checked 2026-12-02. Quick depth: at most 2 candidates, take the first that passes the feasibility gate. Candidate 1 passed, so candidate 2 was listed but not gated.

Gate: CPU-only Apple laptop, free tools, pip-installable code, public data, a primary experiment under about 15 minutes per run (30 minutes counting the clean rerun), at a scale where the reported effect still shows. No GPU training and no local LLM generation of hundreds of completions.

## Candidate 1: TOD-Flow: Modeling the Structure of Task-Oriented Dialogues

- Venue and year: EMNLP 2023 (the repository README says "EMNLP 2023 conference paper" and the arXiv source uses the EMNLP 2023 style). I did not check the ACL Anthology entry.
- arXiv: https://arxiv.org/abs/2312.04668 (v1, the only version)
- Authors from the arXiv source: Sungryull Sohn (LG AI Research, equal contribution), Yiwei Lyu (University of Michigan, equal contribution), Anthony Zhe Liu (University of Michigan), Lajanugen Logeswaran (LG AI Research), Dong-Ki Kim (LG AI Research), Dongsub Shim (LG AI Research), Honglak Lee (LG AI Research and University of Michigan, Ann Arbor). Lee is the last of 7 authors.
- Code: https://github.com/srsohn/TOD-Flow, commit 466550f1c58fe119e10d51e4156c0ee474eda004 (2024-02-07). The repository root has no LICENSE file, and setup.py declares no license. The code therefore stays in private/ and the public work reimplements the mechanism.
- Released artifacts: inferred graphs for SGD and MultiWOZ are in the repository (graphs/, 67 MB). The repo README links two public Google Drive files: datasets.tar (356,259,840 bytes) and outputs.tar (704,399,360 bytes). The second holds the FLAN-T5 and GPT-3.5 next-action predictions, 10 samples per turn. Both answered HTTP 206 to an anonymous range request on 2026-12-02. Neither has a stated license, so they are for private use only, and public files report aggregate numbers.
- Underlying data: Schema-Guided Dialogue (SGD), CC BY-SA 4.0 per its LICENSE.txt (https://github.com/google-research-datasets/dstc8-schema-guided-dialogue). MultiWOZ, MIT per its LICENSE (https://github.com/budzianowski/multiwoz).

Feasibility gate:

| Check | Result |
|---|---|
| Authorship | Pass. Lee is last author with both Michigan and LG AI Research listed. |
| Access | Pass. arXiv PDF and LaTeX source downloaded. |
| Artifact | Pass with a condition. No license, so private-only use. The eval path (src/eval_GCDM_should.py) imports pyeda, which ships no macOS wheel; the functions it calls do not use pyeda, so a private import stub avoids compiling it. Other imports (numpy, pandas, scikit-learn, tqdm, multiprocess, tiktoken, ipython) have pip wheels. |
| Data | Pass. The released predictions and graphs are public downloads. The source datasets are CC BY-SA 4.0 and MIT. |
| Compute fit | Pass, estimated rather than measured. The primary result (graph-conditioned next-action F1, the "Ours" row of Tables 2 and 3 in the PDF) re-scores released LLM samples with released graphs: set filtering plus sklearn F1, with no model inference. My conservative estimate is under 15 minutes per run on CPU; this is unrun. |
| Scale | Pass. The re-scoring runs at full paper scale: 24 SGD domains, 14 MultiWOZ domains, 2 base models. |
| Risk | The graph and prediction files are pickled .npy objects that are loaded with allow_pickle=True. Load them only in a process with no credentials in its environment. |

Substance scores (my judgement):

| Criterion | Max | Score | Reason |
|---|---|---|---|
| Scientific value | 30 | 20 | A transparent, training-free filter that lifts few-shot LLM dialogue policies: 49.9% to 83.1% F1 for FLAN-T5 on SGD (Table 2). |
| Centrality | 25 | 16 | Last author. The work comes from his LG AI Research and Michigan subtask-graph line. |
| Headroom | 20 | 14 | The released samples allow checks the paper does not report: per-domain spread, sensitivity to the number of samples, and whether "Compliance" ranking just prefers longer sets. |
| Scale invariance | 15 | 15 | Full scale, no downscaling needed. |
| Application and fit | 10 | 6 | Agent and dialogue evaluation, close to his current LLM-agent papers. |
| Total | 100 | 71 | |

## Candidate 2: Gaming the Judge: Unfaithful Chain-of-Thought Can Undermine Agent Evaluation

- arXiv: https://arxiv.org/abs/2601.14691 (v2)
- Authors from the arXiv API: Muhammad Khalifa, Lajanugen Logeswaran, Jaekyeom Kim, Sungryull Sohn, Yunxiang Zhang, Moontae Lee, Hao Peng, Lu Wang, Honglak Lee (last of 9). I did not read affiliations.
- Not gated, because candidate 1 passed first. The abstract describes VLM judges scoring 800 web-agent trajectories with rewritten chain-of-thought. Without released judge outputs, that needs many local VLM calls, which probably fails the compute rule. This is unchecked.

## Chosen paper

Chosen paper: TOD-Flow: Modeling the Structure of Task-Oriented Dialogues (arXiv 2312.04668v1). It is the first candidate to pass the gate, and its primary result is a re-scoring of released LLM outputs at full scale on a CPU.
