# scripts

- run_extension.py: the sealed runner. Computes cells A to D for the 13 evaluation domains and 2 base models and writes summary.json and progress.jsonl.
- run_extension_receipt.py: runs the sealed runner with only PATH and HOME set and keeps a gzip receipt. Not sealed.
- dev_power.py: the power check on the 4-domain development slice that set the cohort size.
