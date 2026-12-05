# Protocol: does largest-set ranking need the TOD-Flow graphs?

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal`. Before the seal only the development slice (4 SGD domains) was scored per domain; see results/exposure-ledger.md.

## Question

In TOD-Flow (arXiv 2312.04668v1), the Compliance rule keeps the largest of 10 graph-repaired act sets and beats Uniform by 7.3 F1 points on SGD FLAN-T5 (83.1 against 75.8, Table 3). Is that gain specific to graph-repaired sets, or does picking the largest raw LLM sample help by the same amount with no graph?

## Hypothesis

The graphs make set size informative, so the ranking gain is larger with graphs than without: the per-domain interaction defined below is positive. The competing explanation, a graph-free recall prior, predicts an interaction near 0.

## Data

- Released FLAN-T5-xxl and GPT-3.5 multi-sample predictions for SGD (outputs.tar, sha256 6be07ce71fe4d76a9ab44842d011c4c2fbbd2125eec09e54cde3711986e71604, folder FINAL_SGD_single_multi_sample, runs with temperature above 0), 10 samples per system turn.
- Released inferred graphs CSILP (can and should-not) and SHDILP (should) from the TOD-Flow repository, commit 466550f1c58fe119e10d51e4156c0ee474eda004, graphs/SGD_final.
- Underlying dialogues: Schema-Guided Dialogue, CC BY-SA 4.0.

## Evaluation cohort

- Rule fixed now: order the 24 SGD domain names by sha256 of the name. Positions 1 to 4 are the development slice (Flights_2, Hotels_2, Media_1, Music_2), already used. Positions 5 to 17 (13 domains) are the evaluation cohort (`todflow_rank.eval_cohort`). Positions 18 to 24 are not used.
- Size: 13 is the smallest count for which the 95% interval half-width reaches the 0.02 floor, from the development SD of 0.0355 per domain: ceil((1.96 x 0.0355 / 0.02)^2) = 13 (results/dev-power.json).
- MultiWOZ is excluded from this protocol.

## Methods

For each cohort domain and base model, with the released 10 samples per turn:

- A, Compliance with graphs: repair each sample (add acts whose should condition holds, then keep acts whose can-and-not-should-not condition holds); keep the largest repaired set, ties to the lowest sample index.
- B, Uniform with graphs: F1 pooled over all 10 repaired samples.
- C, Size-only without graphs: keep the largest raw sample, ties to the lowest index.
- D, Uniform without graphs: F1 pooled over all 10 raw samples.

F1 is binary F1 of the predicted-act class over all system turns and system acts of the domain, as in the authors' evaluation. Implementation: src/todflow_rank.py (matches the authors' code exactly on the development slice); runner scripts/run_extension.py.

## Control

The strongest equally informed control for the ranking effect is the same ranking rule on the same 10 samples with no graph (C against D). Both conditions see the same LLM samples; only the graph differs.

## Primary endpoint

Per domain: interaction = (A minus B) minus (C minus D), averaged over the 2 base models. Target: mean interaction at least 0.02 F1 with the 95% t interval above 0.

## Analysis plan

- Independent unit: domain (13). The 2 base models are averaged within a domain because they share dialogues and graphs.
- Method: one-sample t interval on the 13 per-domain interactions (95% and 90%), plus a percentile bootstrap (10,000 resamples, numpy seed 0) as a check. Sign count reported.
- Minimum detectable effect at 13 domains, 80% power, two-sided 0.05: about 2.8 x 0.0355 / sqrt(13) = 0.028 F1, using the development SD.
- Discordant-pair floor: not applicable (continuous endpoint).
- Equivalence margin for a tie: plus or minus 0.03 F1; tie if the 90% interval lies inside it.
- Decision: "graph-dependent ranking" if the 95% interval is above 0 and the mean is at least 0.02; "size prior" if the tie rule holds; otherwise "inconclusive". If the achieved 95% half-width exceeds 0.02 this is reported; no domains are added.
- Deterministic: no seeds except the bootstrap.

## Secondary measures

- Per base model interaction (13 values each), and A, B, C, D macro means.
- Mechanism check: mean chosen set size in A and C against the mean ground-truth set size. A size prior predicts that both overshoot the ground truth by similar amounts; graph-dependent ranking predicts that A sits closer to the ground-truth size than C.

## Costs

CPU only, no inference, no paid service. The development check scored 4 domains in about 17 seconds; 13 domains are expected under 2 minutes. Disk: none beyond the shared cache.

## Rerun tolerance

The computation is deterministic. A clean rerun must reproduce every per-domain value to within 1e-12 and the bootstrap interval exactly.

## Failure handling

- A broken seal or an existing output directory stops the runner before any scoring.
- A missing or duplicated graph file raises and the run is kept with its log; a fix is written as AMENDMENT-1.md with a new run directory.
- A domain with no multi-sample run for a base model is reported and the domain is averaged over the available model only.

## Validation scope

A separate validator, written from this protocol and the paper's metric and not importing src/todflow_rank.py, should recompute A to D for at least 3 cohort cells from the raw .npy files. It is not part of this stage.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- /usr/bin/env -i PATH=/usr/bin:/bin HOME=/tmp ./environment/.venv/bin/python ./scripts/run_extension.py`
- MultiWOZ replay: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ./private/run_replay.py MultiWOZ`
- Independent validator (later stage).
