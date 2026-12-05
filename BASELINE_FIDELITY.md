# Baseline fidelity: TOD-Flow graph-conditioned next-action F1

Written 2026-12-02 before any baseline run. The Verdict section is filled after the runs.

## Reported

Source: arXiv 2312.04668v1, Table 2 (tab:dm) and Table 3 (tab:dmablation). Metric: F1 of the predicted system dialog acts against the ground truth, per domain, then averaged over the 24 SGD domains.

| Setting | SGD FLAN-T5 | SGD GPT-3.5 |
|---|---|---|
| No graph, greedy (Table 2) | 49.9 | 78.8 |
| Both graphs, Compliance ranking, 10 samples (Tables 2 and 3, "Ours") | 83.1 | 89.2 |
| Both graphs, Uniform over 10 samples (Table 3) | 75.8 | 88.0 |
| Both graphs, Greedy (Table 3) | 80.9 | 88.5 |

## Ours

- No retraining and no model inference. The authors released their LLM samples (outputs.tar, sha256 6be07ce71fe4d76a9ab44842d011c4c2fbbd2125eec09e54cde3711986e71604) and their inferred graphs (repository graphs/, commit 466550f1). The baseline re-scores those files.
- Check 1, released-output replay: the authors' own script src/eval_GCDM_should.py SGD, run unmodified from a private copy, with a private import stub for pyeda (not on the eval path). It prints one mean F1 per base model over all 24 SGD domains, for the Compliance ("max") postprocess only.
- Check 2, our reimplementation against the authors' functions on the development slice only: 4 of 24 SGD domains, chosen by the rule "the 4 domain names with the lowest sha256 of the name" (Flights_2, Hotels_2, Media_1, Music_2). Our public module src/todflow_rank.py computes the Compliance and Uniform F1 per domain and base model; a private script computes the same with the authors' dact_traj_multi_sample_metrics_report. 4 domains x 2 base models = 8 cells per arm.
- MultiWOZ is not replayed at this stage (time box). The authors' script hard-codes MultiWOZ base F1 values that differ from Table 2, an open question kept from the reading stage.

## Tolerance

- Check 1: each printed SGD mean within 0.5 F1 points of the reported 83.1 (FLAN-T5) and 89.2 (GPT-3.5). The tables round to 0.1, and the replay uses the same files, so a larger gap means a different file set or a code path change.
- Check 2: every one of the 8 dev-slice cells for Compliance and for Uniform agrees with the authors' function to within 1e-9 absolute F1. Both compute the same arithmetic on the same arrays, so any difference is a reimplementation bug.

## Verdict

Filled 2026-12-02 after the runs. Within tolerance on both checks.

- Check 1 (released-output replay, actual local execution): the authors' script printed 0.830764 for FLAN-T5 and 0.892159 for GPT-3.5, against reported 83.1 and 89.2; differences 0.02 and 0.02 points, inside the 0.5 point tolerance. It also printed the hard-coded no-graph values 0.499 and 0.788, which match Table 2. Receipt: results/baseline/replay-SGD.receipt.json.gz.
- Check 2 (reimplementation against the authors' functions): 8 of 8 dev-slice cells agree for Compliance and for Uniform, maximum absolute difference 0.0, inside the 1e-9 tolerance. Record: results/baseline/dev-slice-agreement.json.
- The dev slice also shows the paper's ordering in 8 of 8 cells: Compliance with graphs is at least Uniform with graphs, and both exceed the graph-free arms (results/dev-power.json).
- Not checked: MultiWOZ, and the Table 3 Uniform row at full scale (only the dev slice was scored for Uniform).
