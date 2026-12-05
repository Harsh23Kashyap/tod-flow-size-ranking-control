# Claims

Every sentence and number intended for the site or the email, with its evidence label and pointer. Machine-readable copy: claims.json.

## C1

On 13 SGD domains, the per-domain interaction (graph-based ranking gain minus graph-free ranking gain, averaged over 2 base models) was -0.0031 F1, 95% t interval [-0.0184, 0.0123].

- Label: actual local execution
- Evidence: results/extension/summary.json#/primary/mean, results/extension/summary.json#/primary/ci95_t, results/extension-validation.json#/recomputed/primary

## C2

The registered target, a mean of at least 0.02 with the 95% interval above 0, was missed; 6 of 13 domains were positive.

- Label: actual local execution
- Evidence: results/extension/summary.json#/primary/positive_domains, PROTOCOL.md

## C3

The 90% t interval [-0.0156, 0.0095] lies inside the plus or minus 0.03 equivalence margin, so the protocol verdict is size prior: picking the largest set helps about as much without the graphs as with them.

- Label: actual local execution
- Evidence: results/extension/summary.json#/primary/ci90_t, results/extension/summary.json#/primary/verdict

## C4

The bootstrap 95% interval was [-0.0164, 0.0103] and the achieved 95% half-width was 0.0153, under the 0.02 precision floor.

- Label: actual local execution
- Evidence: results/extension/summary.json#/primary/ci95_bootstrap, results/extension/summary.json#/primary/precision_floor_met

## C5

The t intervals use critical values rounded to 3 decimals (2.179 and 1.782); exact quantiles move the endpoints by at most 2.0e-6 and do not change the verdict.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/recomputed/primary/t_critical_exact, results/extension-validation.json#/recomputed/primary/ci95_t

## C6

FLAN-T5-xxl macro F1 over 13 domains: A 0.832, B 0.758, C 0.442, D 0.340; graph-based gain 0.074 against graph-free gain 0.102; interaction -0.0279, 6 of 13 domains positive.

- Label: actual local execution
- Evidence: results/extension/progress.jsonl, results/extension-validation.json#/recomputed/secondary/flan-t5-xxl

## C7

GPT-3.5 macro F1 over 13 domains: A 0.893, B 0.880, C 0.762, D 0.771; graph-based gain 0.013 against graph-free gain -0.009; interaction +0.0217, 12 of 13 domains positive.

- Label: actual local execution
- Evidence: results/extension/progress.jsonl, results/extension-validation.json#/recomputed/secondary/gpt-turbo

## C8

Mean ground-truth set size was 1.785 acts; the Compliance choice averaged 1.631 (0.154 under) and the Size-only choice 1.993 (0.208 over), which does not match the size-prior prediction of similar overshoot.

- Label: actual local execution
- Evidence: results/extension-validation.json#/recomputed/secondary/mean_gt_size, results/extension-validation.json#/recomputed/secondary/mean_size_compliance, results/extension-validation.json#/recomputed/secondary/mean_size_size_only

## C9

The authors' evaluation script on all 24 SGD domains printed 0.830764 (FLAN-T5-xxl) and 0.892159 (GPT-3.5) against the reported 83.1 and 89.2.

- Label: released-output replay
- Evidence: results/baseline/replay-SGD.receipt.json.gz, BASELINE_FIDELITY.md

## C10

The reimplementation matched the authors' functions on the 4-domain development slice, 8 of 8 cells, maximum difference 0.0.

- Label: actual local execution
- Evidence: results/baseline/dev-slice-agreement.json#/max_abs_diff

## C11

A validator that does not import the analysis code recomputed every cell from 26 raw prediction files and 52 graph files: 16 of 16 checks passed and 10 of 10 planted corruptions were rejected.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests

## C12

A clean rerun matched 377 of 377 compared values (1e-12 tolerance, bootstrap exact).

- Label: clean rerun
- Evidence: results/rerun.json#/n_values_compared, results/rerun.json#/matched

## C13

The paper compares ranking rules with graphs and does not run a no-graph size-only control, so this is a difference in setup, not a change to the paper's reported numbers.

- Label: authored diagnostic
- Evidence: PROTOCOL.md, BASELINE_FIDELITY.md

## C14

The MultiWOZ replay is unrun.

- Label: unrun
- Evidence: PROTOCOL.md
