# Ideas

## Candidates

1. Ranking-by-graph interaction: compare the gain of largest-set ranking over Uniform with the graphs and without them, per SGD domain. Uses only released files.
2. Sample-count sensitivity: Compliance F1 when only the first K of 10 samples are kept, K in 1, 2, 5, 10. Tests how much of the gain needs many samples.
3. Per-domain spread of the Table 2 gain, with domain as the unit and a confidence interval, which the paper does not report.
4. Should-graph contribution per act: which acts the should graph adds and how often those additions are correct.
5. MultiWOZ no-graph discrepancy: recompute the no-graph F1 from released greedy outputs and compare with Table 2 and with the script's hard-coded values.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the TOD-Flow paper itself (arXiv 2312.04668v1), whose Table 3 ablates the ranking rule only with both graphs present. The graph baseline MSG2 (Jang et al. 2023) is cited there and was not read.

## Chosen hypothesis

Candidate 1. Mechanism: Compliance keeps the largest repaired set. If the graphs make set size a signal of correctness (repaired sets are large because the should graph adds required acts that the samples agree with), then largest-set ranking should help more with graphs than without them. If size is a generic recall prior, it should help about equally in both conditions.

- Endpoint per domain: interaction = (Compliance minus Uniform with graphs) minus (largest raw sample minus Uniform without graphs), averaged over the 2 base models.
- Distinguishable outcomes: 95% interval above 0 with mean at least 0.02 means graph-dependent ranking; 90% interval inside plus or minus 0.03 means size prior; anything else is inconclusive.
- Mechanism check: mean chosen set size against mean ground-truth set size in each arm.
