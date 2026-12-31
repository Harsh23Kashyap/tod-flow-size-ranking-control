# TOD-Flow: a no-graph control for largest-set ranking

A replay and one controlled extension of TOD-Flow: Modeling the Structure of Task-Oriented Dialogues (Sohn, Lyu, Liu, Logeswaran, Kim, Shim and Lee; arXiv 2312.04668v1, EMNLP 2023). No model was run. Every number is rescored from the authors' released FLAN-T5-xxl and GPT-3.5 samples (10 per system turn) and their released inferred graphs for Schema-Guided Dialogue (SGD).

- [Live study and interactive explorer](https://harsh23kashyap.github.io/tod-flow-size-ranking-control/)
- [GitHub repository](https://github.com/Harsh23Kashyap/tod-flow-size-ranking-control)

## Question
The paper's Compliance rule keeps the largest of 10 graph-repaired act sets. Does it gain more over Uniform pooling than keeping the largest raw sample gains with no graph?

## Finding
- On 13 sealed SGD evaluation domains, the interaction (A minus B) minus (C minus D), averaged over 2 base models, was -0.0031 F1. 95% t interval [-0.0184, 0.0123]; bootstrap 95% [-0.0164, 0.0103]; 6 of 13 domains positive.
- The control is C (largest raw sample, no graph) against D (Uniform over raw samples, no graph).
- The registered target (at least +0.02 with the 95% interval above 0) was missed. The 90% interval [-0.0156, 0.0095] lies inside plus or minus 0.03, so the registered verdict is "size prior".
- The two base models disagree: GPT-3.5 +0.0217 (12 of 13 domains positive), FLAN-T5-xxl -0.0279 (6 of 13).
- The set-size check does not fit a size prior: ground-truth sets average 1.785 acts, the Compliance choice 1.631 and the size-only choice 1.993.

## What was reproduced, extended and built
- Reproduced (released-output replay, actual local execution): the authors' script on all 24 SGD domains printed 0.830764 and 0.892159 against the reported 83.1 and 89.2 (Tables 2 and 3).
- Extended and measured: the no-graph control above, under PROTOCOL.md, sealed in results/freeze.json before the run.
- Checked: a separately implemented validator (validate/) recomputed all 26 cells from the raw files, 16 of 16 checks passed and 10 of 10 planted corruptions were rejected. A clean rerun matched 377 of 377 values.
- The site in website/ shows the four cells for a chosen domain and base model and exports the shown values with their provenance.

## Run it
- Environment: see environment/README.md (`cd environment && uv sync --python 3.11`), then fetch the released inputs it lists.
- Tests: `environment/.venv/bin/python -m pytest -q tests` (6 tests).
- Extension: `env -i PATH=/usr/bin:/bin HOME="$(mktemp -d)" environment/.venv/bin/python scripts/run_extension.py "$(mktemp -d)/extension"`.
- Validator: `environment/.venv/bin/python validate/validate_extension.py results/extension "$(mktemp -d)/validation.json"` (it refuses to overwrite an existing record, so give it a fresh path).
- Rerun comparison: validate/compare_rerun.py wrote results/rerun.json and refuses to overwrite it; first results are kept as written.
- Site: `cd website && npm ci && npm run build && npm run check && npm run preview` (serves on 127.0.0.1).

The scripts read the released inputs from a shared cache folder two levels above this one (cache/datasets/tod-flow and cache/repos/TOD-Flow). The sealed runner holds the absolute path used on the original machine; place the inputs there or read environment/README.md.

## Evidence labels
released-output replay; actual local execution; locally frozen; separately implemented local validation; clean rerun; locally QA checked; awaiting deployment. The MultiWOZ replay is unrun.

## Limits
- One dataset (SGD), 13 of 24 domains, 2 base models, the single released sampling setting. The domain-level SD came from a 4-domain development slice.
- The paper does not run a no-graph size-only control, so this is a different setup, not a correction. The replay reproduces the paper's numbers.
- The averaged verdict says little about either model alone; the per-model results are secondary and not powered.
- Intervals use t critical values rounded to 3 decimals (2.179 and 1.782); exact quantiles move the endpoints by at most 2.0e-6.

## Licenses and credits
Our code is MIT (LICENSE). The TOD-Flow repository has no license, so none of its code is included; src/todflow_rank.py is an independent reimplementation. SGD is CC BY-SA 4.0. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Written by Harsh Kashyap with help from AI coding and writing tools; every number was produced by the scripts here and checked by the validator. This is independent work, not affiliated with or endorsed by the paper's authors, the University of Michigan or LG AI Research.
