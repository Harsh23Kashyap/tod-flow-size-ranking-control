# Exposure ledger

What outcome data was seen before the seal, and on which domains.

| When (2026-12-02) | What ran | Domains | Outcomes seen |
|---|---|---|---|
| Baseline check 1 | Authors' eval_GCDM_should.py SGD | all 24 SGD | Only the Compliance F1 mean over 24 domains per base model (0.8308, 0.8922). No per-domain values, no Uniform or graph-free arms. |
| Baseline check 2 | private/compare_dev.py | dev slice: Flights_2, Hotels_2, Media_1, Music_2 | Compliance and Uniform F1 per cell. |
| Power check | scripts/dev_power.py | dev slice only | All four arms, interaction per domain, set sizes. |

The 13 evaluation-cohort domains had no per-domain value of any arm seen before the seal. The aggregate Compliance mean seen in check 1 includes them.
