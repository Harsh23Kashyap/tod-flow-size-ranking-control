# Feasibility

Checked 2026-12-02 on the CPU-only Apple laptop (arm64, macOS Darwin 25.6.0).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.11.15.
- Pinned in environment/pyproject.toml and locked in environment/uv.lock (sha256 51e51b1ece7370038e911279d3cfcc52e48f0467fec3721d5512d0b3b9db0460): numpy 1.26.4, pandas 2.2.3, scikit-learn 1.5.2, scipy 1.14.1, tqdm 4.67.1, multiprocess 0.70.17, tiktoken 0.8.0, ipython 8.29.0, pytest 8.3.3.
- Install commands used: `cd environment && uv lock --python 3.11 && uv sync --python 3.11`.
- pyeda is imported by the authors' utilities but not called on the evaluation path; the private replay uses a two-line import stub instead of building it.

## Pinned inputs

| Input | Location | Revision or sha256 |
|---|---|---|
| TOD-Flow code and inferred graphs | cache/repos/TOD-Flow | commit 466550f1c58fe119e10d51e4156c0ee474eda004 |
| Released LLM samples (outputs.tar, 704,399,360 bytes) | cache/datasets/tod-flow/outputs.tar, extracted to cache/datasets/tod-flow/outputs/ | 6be07ce71fe4d76a9ab44842d011c4c2fbbd2125eec09e54cde3711986e71604 |
| Released preprocessed data (datasets.tar) | cache/datasets/tod-flow/datasets.tar | 7292a18c7dee5d0689850cf7c7163b5edeaefd0a3a265a5dc0792ac3b44eb5c2 (not needed on the evaluation path) |

## Preflight

- Authors' SGD replay: 96 jobs, finished in seconds; receipt results/baseline/replay-SGD.receipt.json.gz.
- Reimplementation agreement on the development slice: 8 of 8 cells, maximum absolute F1 difference 0.0 (results/baseline/dev-slice-agreement.json).
- Unit tests: 6 of 6 passed (`environment/.venv/bin/python -m pytest -q tests`).
- Released .npy files are pickles; every run used `env -i PATH=/usr/bin:/bin HOME=/tmp`, so no credentials were in the environment.
- The extension on 13 domains x 2 models is the same arithmetic as the development check (4 domains in about 17 seconds wall time), so it fits well inside the 15 minute limit. Estimated, not yet run.
