# src

todflow_rank.py reimplements the graph filter and the ranking rules (Compliance, Uniform, size-only) from the paper's description, written without copying the unlicensed TOD-Flow code. It is sealed in results/freeze.json. Its inputs are pickled .npy files, so load them only in a process with no credentials in its environment.
