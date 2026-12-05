# Substance

## What an expert learns

On 13 SGD domains, keeping the largest of 10 samples gains about as much over Uniform pooling without the TOD-Flow graphs as with them (interaction -0.0031 F1, 95% interval [-0.0184, 0.0123]), but the two base models split: GPT-3.5 gains only with graphs (+0.0217, 12 of 13 domains positive) and FLAN-T5-xxl gains more without them (-0.0279).

## Strongest objection

Averaging over two base models that disagree in sign can manufacture a tie: the "size prior" verdict may be a cancellation, not an absence of graph dependence. The registered mechanism check points the same way, since the graph-repaired choice undershoots the ground-truth set size (1.631 against 1.785) while the raw size choice overshoots it (1.993), which a pure size prior does not predict. The per-model results were not powered, and 13 domains from one dataset is a small cohort.

## Auditor verdict

Accept. The baseline reproduces the paper's SGD figures from the released outputs (0.830764 and 0.892159 against 83.1 and 89.2), the no-graph control ran on all 13 sealed domains for both base models (26 of 26 cells), a validator that does not import the analysis code recomputed every cell (16 of 16 checks, 10 of 10 corruptions rejected), and a clean rerun matched 377 of 377 values. The strongest objection above is stated on the site and in FINDINGS.md, so the verdict is not thin. Two audit corrections: the C8 set sizes were misrounded (1.632, 0.153 and 0.209 are 1.631, 0.154 and 0.208 from the recomputed means), and the email quoted the replay figures at 3 decimals that were not in claims.json; both are fixed.
