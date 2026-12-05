# Gap: TOD-Flow graph-conditioned next-action prediction

## Demonstrated

- Paper: arXiv 2312.04668v1, Tables 2 and 3. Few-shot FLAN-T5-xxl and GPT-3.5 propose 10 candidate system act sets per turn; learned should and can-and-should-not graphs repair each set; the largest repaired set ("Compliance") is kept.
- On 24 SGD domains, F1 rises from 49.9 to 83.1 (FLAN-T5) and from 78.8 to 89.2 (GPT-3.5). On 14 MultiWOZ domains, from 21.6 to 35.0 and 40.8 to 48.2.
- Assumptions: dialog-act annotations exist for graph inference, one graph per domain or domain combination, and the evaluation is turn-level act prediction with the true dialogue history.

## Reproducible here

- Released LLM samples and released graphs allow re-scoring at full paper scale on a CPU with no inference. The authors' script reproduced the SGD Compliance row (83.08 and 89.22 against 83.1 and 89.2, see BASELINE_FIDELITY.md).
- Our reimplementation matched the authors' functions exactly on a 4-domain development slice (8 of 8 cells, maximum absolute difference 0.0).

## Weakness

- Table 3 shows that the ranking rule matters: with both graphs, Compliance gives 83.1 and Uniform 75.8 on SGD FLAN-T5. Compliance keeps the largest set. The paper does not test whether a largest-set rule helps just as much with no graph, which would make part of the gain a set-size prior rather than graph information.
- No variance or per-domain spread is reported for Tables 2 and 3. The unit of analysis (domain) is not stated as such.
- The authors' script hard-codes MultiWOZ no-graph values (44.6 and 30.4) that differ from Table 2 (40.8 and 21.6). Unresolved.

## Prior work

- No novelty search was run (quick depth). Within the reading, the closest work is MSG2 (Jang et al. 2023), the can-only graph baseline in Table 2, and the paper's own Table 3 ranking ablation (Greedy, Majority, Violation, Uniform, Compliance). Neither crosses the ranking rule with the presence of the graph.

## Outcomes

- Useful: the gain from largest-set ranking over Uniform is larger with the graphs than without them (95% interval above 0) (graph information makes size ranking work), or it is the same with and without them (the ranking is a size prior that a graph-free system could use).
- Tie: the interaction lies within plus or minus 0.03 F1 at the 90% level; reported as "size prior".
- Failure: the interval is too wide to tell either way at 13 domains, reported as inconclusive with the achieved width.
