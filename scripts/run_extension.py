"""Sealed extension runner: ranking-by-graph interaction on the SGD evaluation cohort.

Refuses to start if the seal is broken and refuses to overwrite an existing run directory.
"""
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(PKG, "src"), "../../toolkit"]
import numpy as np
from prt.integrity import append_progress, check_seal, open_new
import todflow_rank as tr

DATA = "../../cache/datasets/tod-flow/outputs/FINAL_SGD_single_multi_sample"
GRAPHS = "../../cache/repos/TOD-Flow/graphs/SGD_final"
T_975 = {12: 2.179}
T_95 = {12: 1.782}


def analyse(per_domain):
    x = np.asarray(per_domain, float)
    n = len(x)
    mean, se = float(x.mean()), float(x.std(ddof=1) / math.sqrt(n))
    ci95 = (mean - T_975[n - 1] * se, mean + T_975[n - 1] * se)
    ci90 = (mean - T_95[n - 1] * se, mean + T_95[n - 1] * se)
    rng = np.random.default_rng(0)
    boot = rng.choice(x, size=(10000, n), replace=True).mean(1)
    if ci95[0] > 0 and mean >= 0.02:
        verdict = "graph-dependent ranking"
    elif ci90[0] > -0.03 and ci90[1] < 0.03:
        verdict = "size prior (equivalent within 0.03)"
    else:
        verdict = "inconclusive"
    return {"n_domains": n, "mean": mean, "se": se, "ci95_t": ci95, "ci90_t": ci90,
            "ci95_bootstrap": [float(np.quantile(boot, 0.025)), float(np.quantile(boot, 0.975))],
            "positive_domains": int((x > 0).sum()), "verdict": verdict,
            "precision_floor_met": (ci95[1] - ci95[0]) / 2 <= 0.02}


def main(out_dir):
    problems = check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    os.makedirs(out_dir, exist_ok=False)
    runs = tr.find_runs(DATA)
    cohort = tr.eval_cohort({d for d, _, _ in runs})
    progress = os.path.join(out_dir, "progress.jsonl")
    cells = []
    for domain, model, path in runs:
        if domain not in cohort:
            continue
        t = np.load(path, allow_pickle=True)
        a = tr.arms(t, tr.load_graph(os.path.join(GRAPHS, "CSILP"), "SGD", domain, "CSILP"),
                    tr.load_graph(os.path.join(GRAPHS, "SHDILP"), "SGD", domain, "SHDILP"))
        a.update(domain=domain, model=model,
                 interaction=(a["compliance"] - a["uniform_graph"]) - (a["size_only"] - a["uniform_raw"]))
        cells.append(a)
        append_progress(progress, a)
    per_domain = [float(np.mean([c["interaction"] for c in cells if c["domain"] == d])) for d in cohort]
    result = {"cohort": cohort, "cells": len(cells), "per_domain_interaction": per_domain,
              "primary": analyse(per_domain)}
    with open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result["primary"], indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension"))
