"""Discriminating-power check on the development slice only (run before the seal)."""
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import numpy as np
import todflow_rank as tr

DATA = "../../cache/datasets/tod-flow/outputs/FINAL_SGD_single_multi_sample"
GRAPHS = "../../cache/repos/TOD-Flow/graphs/SGD_final"

runs = tr.find_runs(DATA)
dev = tr.dev_slice({d for d, _, _ in runs})
cells = []
for domain, model, path in runs:
    if domain not in dev:
        continue
    t = np.load(path, allow_pickle=True)
    a = tr.arms(t, tr.load_graph(os.path.join(GRAPHS, "CSILP"), "SGD", domain, "CSILP"),
                tr.load_graph(os.path.join(GRAPHS, "SHDILP"), "SGD", domain, "SHDILP"))
    a.update(domain=domain, model=model,
             interaction=(a["compliance"] - a["uniform_graph"]) - (a["size_only"] - a["uniform_raw"]))
    cells.append(a)
per_domain = [float(np.mean([c["interaction"] for c in cells if c["domain"] == d])) for d in dev]
sd = float(np.std(per_domain, ddof=1))
floor = 0.02
n_needed = math.ceil((1.96 * sd / floor) ** 2)
out = {"dev_slice": dev, "cells": cells, "per_domain_interaction": per_domain, "sd_per_domain": sd,
       "precision_floor_halfwidth": floor, "domains_needed": n_needed,
       "domains_available_after_dev": 24 - len(dev),
       "mde_80pct_at_20": 2.8 * sd / math.sqrt(20)}
path = os.path.join(PKG, "results", "dev-power.json")
with open(path, "x") as f:
    json.dump(out, f, indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "cells"}, indent=1))
for c in cells:
    print(c["domain"], c["model"], {k: round(c[k], 3) for k in ("compliance", "uniform_graph", "size_only", "uniform_raw", "interaction")})
