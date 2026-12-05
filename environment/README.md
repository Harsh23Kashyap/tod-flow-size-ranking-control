# Environment setup on a fresh machine

1. Install uv (0.11.31 used) and CPython 3.11.
2. `cd environment && uv sync --python 3.11` installs the locked set from uv.lock into environment/.venv.
3. Fetch the inputs into the shared cache (the paths the scripts expect):
   - `git clone https://github.com/srsohn/TOD-Flow cache/repos/TOD-Flow && git -C cache/repos/TOD-Flow checkout 466550f1c58fe119e10d51e4156c0ee474eda004`
   - `curl -L "https://drive.usercontent.google.com/download?id=1NC7lmnG2Oc4uZQmI3x7flXKPUX8RBO4i&export=download&confirm=t" -o cache/datasets/tod-flow/outputs.tar`, check sha256 6be07ce71fe4d76a9ab44842d011c4c2fbbd2125eec09e54cde3711986e71604, then `tar -xf outputs.tar -C outputs`.
4. The .npy inputs are pickles. Run every script with no credentials in the environment, for example `env -i PATH=/usr/bin:/bin HOME=/tmp environment/.venv/bin/python scripts/run_extension.py`.
5. The TOD-Flow repository has no license, so its code is used only under private/ and is not redistributed. src/todflow_rank.py is an independent reimplementation.
