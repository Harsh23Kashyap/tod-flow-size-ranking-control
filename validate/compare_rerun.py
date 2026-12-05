"""Compare the clean rerun (results/rerun/extension) with the first run (results/extension).

Rules from PROTOCOL.md "Rerun tolerance": every per-domain value within 1e-12, the bootstrap
interval exactly. Other numbers within 1e-12, strings and counts exactly. Writes results/rerun.json.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = 1e-12


def load(run):
    d = os.path.join(PKG, run)
    with open(os.path.join(d, "progress.jsonl")) as f:
        prog = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(d, "summary.json")) as f:
        return prog, json.load(f)


def walk(a, b, path, diffs, compared, exact=False):
    if isinstance(a, dict):
        if set(a) != set(b):
            diffs.append({"path": path, "first": sorted(a), "rerun": sorted(b)})
        for k in sorted(set(a) & set(b)):
            walk(a[k], b[k], f"{path}.{k}", diffs, compared, exact or k == "ci95_bootstrap")
    elif isinstance(a, list):
        if len(a) != len(b):
            diffs.append({"path": path, "first": len(a), "rerun": len(b)})
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", diffs, compared, exact)
    else:
        compared.append(path)
        num = isinstance(a, float) and isinstance(b, float)
        ok = (a == b) if (exact or not num) else abs(a - b) <= TOL
        if not ok:
            diffs.append({"path": path, "first": a, "rerun": b})


def main(cmds):
    p1, s1 = load("results/extension")
    p2, s2 = load("results/rerun/extension")
    diffs, compared = [], []
    walk(p1, p2, "progress", diffs, compared)
    walk(s1, s2, "summary", diffs, compared)
    rec = {
        "label": "clean rerun",
        "environment": "same locked environment/.venv (uv.lock, Python 3.11.15), not rebuilt; env -i with PATH and HOME only, "
                       "PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, python -B -s; new output directory results/rerun/extension",
        "commands": cmds,
        "methods_rerun": ["A compliance with graphs", "B uniform with graphs", "C size-only without graphs (control)", "D uniform without graphs (control)"],
        "compared": ["progress.jsonl: every field of all 26 cells", "summary.json: cohort, cells, per_domain_interaction, primary"],
        "n_values_compared": len(compared),
        "excluded_fields": [],
        "tolerances": {"numeric": TOL, "summary.primary.ci95_bootstrap": "exact", "strings and integers": "exact"},
        "matched": not diffs,
        "differences": diffs,
    }
    with open(os.path.join(PKG, "results/rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print("matched:", rec["matched"], "values compared:", len(compared), "differences:", len(diffs))


if __name__ == "__main__":
    main(sys.argv[1:])
