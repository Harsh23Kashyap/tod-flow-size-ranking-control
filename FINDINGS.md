# Findings: does largest-set ranking in TOD-Flow need the graphs?

Paper: TOD-Flow (arXiv 2312.04668v1). Data: the authors' released FLAN-T5-xxl and GPT-3.5 samples for Schema-Guided Dialogue (SGD), 10 samples per system turn, and their released inferred graphs. No model was run; every number below is rescored from released files on this laptop.

## Primary result

The paper's Compliance rule keeps the largest of 10 graph-repaired act sets. We asked whether it gains more over Uniform pooling than keeping the largest raw sample gains with no graph.

On the 13 sealed evaluation domains, the per-domain interaction, (A minus B) minus (C minus D) averaged over the 2 base models, was -0.0031 F1. The 95% t interval was [-0.0184, 0.0123] and the bootstrap 95% interval was [-0.0164, 0.0103]. 6 of 13 domains were positive. The registered target was a mean of at least 0.02 with the 95% interval above 0, and it was missed. The 90% t interval, [-0.0156, 0.0095], lies inside the registered equivalence margin of plus or minus 0.03, so the protocol verdict is "size prior": on average, picking the largest set helps about as much without the graphs as with them. The achieved 95% half-width was 0.0153, under the 0.02 precision floor.

The intervals use t critical values rounded to 3 decimals (2.179 and 1.782). With exact quantiles the endpoints move by at most 2.0e-6; the verdict does not change.

## The control beside it

The control is the same ranking rule on the same 10 samples with no graph: C (largest raw sample) against D (Uniform over raw samples). Macro means over the 13 domains:

- FLAN-T5-xxl: A 0.832, B 0.758, C 0.442, D 0.340. The graph-based ranking gain (A minus B) is 0.074; the graph-free gain (C minus D) is 0.102. Interaction -0.0279, 6 of 13 domains positive.
- GPT-3.5: A 0.893, B 0.880, C 0.762, D 0.771. The graph-based gain is 0.013; the graph-free gain is -0.009. Interaction +0.0217, 12 of 13 domains positive.

The two base models disagree in sign. The averaged primary result hides this. For GPT-3.5, ranking by size helps only once the graphs are applied, while for FLAN-T5-xxl the raw size ranking gains more than the graph-based one.

## What failed or did not fit

- The hypothesis (a positive interaction of at least 0.02) failed on the primary endpoint.
- The registered mechanism check does not support the size-prior reading either. Mean ground-truth set size was 1.785 acts; the Compliance choice averaged 1.631 and the Size-only choice 1.993. A undershoots the ground truth by 0.153 and C overshoots it by 0.209, so the two do not overshoot by similar amounts as a size prior predicts.

## Baseline and checks

- Baseline (released-output replay, actual local execution): the authors' evaluation script on all 24 SGD domains printed 0.830764 (FLAN-T5-xxl) and 0.892159 (GPT-3.5) against the reported 83.1 and 89.2 in Tables 2 and 3.
- The reimplementation matched the authors' functions on the 4-domain development slice, 8 of 8 cells, maximum difference 0.0.
- Separately implemented local validation: a validator that does not import the analysis code recomputed every cell from the 26 raw prediction files and 52 graph files. 16 of 16 checks passed and 10 of 10 planted corruptions were rejected.
- Clean rerun: 377 of 377 compared values matched (1e-12 tolerance, bootstrap exact).

## Limits

- 13 domains of one dataset (SGD), 2 base models, one sampling temperature setting as released. The domain-level SD came from a 4-domain development slice.
- This is a different setup from the paper's: the paper compares ranking rules with graphs, and does not run a no-graph size-only control. The result does not change the paper's reported numbers, which the replay reproduced.
- The base models disagree in sign, so the averaged verdict says little about either model alone. The per-model results are secondary and were not powered.
- MultiWOZ is excluded from this protocol.
- 7 of 24 SGD domains (sha256 positions 18 to 24) were not used.

## Unrun

- MultiWOZ replay: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./private/run_replay.py MultiWOZ`
- The script's hard-coded MultiWOZ no-graph F1 values (0.446 and 0.304) differ from Table 2 No Graph (40.8 and 21.6); this was not resolved.
- Extending the cohort to the 7 unused domains or to MultiWOZ, which would need a new sealed protocol.

## Evidence

results/extension/summary.json, results/extension/progress.jsonl, results/extension-validation.json, results/rerun.json, results/baseline/replay-SGD.receipt.json.gz, results/baseline/dev-slice-agreement.json, PROTOCOL.md, results/freeze.json.
