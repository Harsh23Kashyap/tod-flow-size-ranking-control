"""Independent validator for the sealed extension (results/extension).

Written from PROTOCOL.md and the paper's metric (binary F1 of the predicted-act class over
system turns and system acts). It does not import src/todflow_rank.py or the runner. It
recomputes A to D for all 26 cohort cells from the raw .npy predictions and graphs, then
checks every reported value, count, split and hash, and runs planted corruptions.

Usage: python validate/validate_extension.py [run_dir] [record_out]
"""
import copy
import glob
import hashlib
import json
import os
import sys

import numpy as np
from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
PRED_DIR = os.path.join(ROOT, "cache", "datasets", "tod-flow", "outputs", "FINAL_SGD_single_multi_sample")
GRAPH_DIR = os.path.join(ROOT, "cache", "repos", "TOD-Flow", "graphs", "SGD_final")
DEV_SLICE = ["Flights_2", "Hotels_2", "Media_1", "Music_2"]
TOL = 1e-12


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def all_domains():
    return sorted(os.path.basename(p)[4:] for p in glob.glob(os.path.join(GRAPH_DIR, "CSILP", "SGD_*")))


def cohort_split(domains):
    order = sorted(domains, key=lambda d: hashlib.sha256(d.encode()).hexdigest())
    return sorted(order[:4]), sorted(order[4:17]), sorted(order[17:])


def load_cell(domain, model):
    hits = []
    for cfg_path in glob.glob(os.path.join(PRED_DIR, f"{domain}_*", "config*.json")):
        with open(cfg_path) as f:
            cfg = json.load(f)
        traj = cfg["traj_path"].rsplit("/", 1)[-1].replace("_trajectories.json", "")
        if traj == domain and cfg["model"] == model and float(cfg.get("temperature", 0)) > 0 and cfg.get("sampling", "multi") == "multi":
            for seed in cfg["seed"]:
                hits.append(os.path.join(os.path.dirname(cfg_path), f"DM_mapped_prediction_S{seed}.npy"))
    if len(hits) != 1:
        raise ValueError(f"{domain}/{model}: expected 1 multi-sample file, found {len(hits)}")
    return hits[0], np.load(hits[0], allow_pickle=True)


def graph_terms(path, statuses, acts, empty):
    """Sum-of-products form per act: an int matrix of AND terms, or a constant."""
    files = glob.glob(path)
    if len(files) != 1:
        raise ValueError(f"expected 1 graph file at {path}, found {len(files)}")
    g = np.load(files[0], allow_pickle=True).item()
    sub = [s.replace("system", "SYSTEM").replace("user", "USER") for s in g["Subtask_list"]]
    opt = [s.replace("system", "SYSTEM").replace("user", "USER") for s in g["Option_list"]]
    and_m, or_m = g["CAN"]["AndMat"], g["CAN"]["OrMat"]
    if and_m is None and or_m is None:
        return [empty] * len(acts), files[0]
    and_m = and_m[:, [sub.index(s) for s in statuses]]
    or_m = or_m[[opt.index(a) for a in acts]]
    terms = [and_m[or_m[k] > 1e-4].astype(int) if or_m[k].sum() > 1e-4 else empty for k in range(len(acts))]
    return terms, files[0]


def holds(term, X):
    """True where some AND term is fully satisfied by the status vector (+1 needs true, -1 needs false)."""
    if isinstance(term, (bool, np.bool_)):
        return np.full(X.shape[0], bool(term))
    signed = X.astype(int) * 2 - 1
    return (signed @ term.T >= np.abs(term).sum(1)).any(1)


def f1(gt, pred):
    gt, pred = gt.astype(bool).ravel(), pred.astype(bool).ravel()
    tp = int((gt & pred).sum())
    denom = int(gt.sum()) + int(pred.sum())
    return 0.0 if denom == 0 else 2.0 * tp / denom


def pick_largest(samples):
    """samples: turns x 10 x acts. Largest set per turn, ties to the lowest sample index."""
    idx = samples.sum(2).argmax(1)
    return samples[np.arange(samples.shape[0]), idx]


def score_cell(domain, model):
    path, t = load_cell(domain, model)
    gt, pred, who, X, agent_act, acts, statuses = t
    can, can_file = graph_terms(os.path.join(GRAPH_DIR, "CSILP", f"SGD_{domain}", "*CSILP*.npy"), statuses, acts, True)
    shd, shd_file = graph_terms(os.path.join(GRAPH_DIR, "SHDILP", f"SGD_{domain}", "*SHDILP*.npy"), statuses, acts, False)
    sys_rows = who == "SYSTEM"
    can_mask = np.stack([np.ones(X.shape[0], bool)] + [holds(c, X) for c in can], 1)[sys_rows][:, agent_act]
    shd_mask = np.stack([np.zeros(X.shape[0], bool)] + [holds(s, X) for s in shd], 1)[sys_rows][:, agent_act]
    raw = pred > 0
    repaired = (raw | shd_mask[:, None, :]) & can_mask[:, None, :]
    gt_b = gt > 0
    gt10 = np.repeat(gt_b[:, None, :], raw.shape[1], 1)
    a_set, c_set = pick_largest(repaired), pick_largest(raw)
    cell = {
        "domain": domain, "model": model,
        "compliance": f1(gt_b, a_set), "uniform_graph": f1(gt10, repaired),
        "size_only": f1(gt_b, c_set), "uniform_raw": f1(gt10, raw),
        "n_turns": int(gt.shape[0]), "gt_size": float(gt_b.sum(1).mean()),
        "size_compliance": float(a_set.sum(1).mean()), "size_size_only": float(c_set.sum(1).mean()),
        "size_uniform_graph": float(repaired.sum(2).mean()), "size_uniform_raw": float(raw.sum(2).mean()),
        "n_samples": int(raw.shape[1]),
    }
    cell["interaction"] = (cell["compliance"] - cell["uniform_graph"]) - (cell["size_only"] - cell["uniform_raw"])
    return cell, [path, can_file, shd_file]


def primary(x):
    x = np.asarray(x, float)
    n, m = len(x), float(x.mean())
    se = float(x.std(ddof=1) / np.sqrt(n))
    t95, t90 = stats.t.ppf(0.975, n - 1), stats.t.ppf(0.95, n - 1)
    boot = np.random.default_rng(0).choice(x, size=(10000, n), replace=True).mean(1)
    ci95, ci90 = [m - t95 * se, m + t95 * se], [m - t90 * se, m + t90 * se]
    if ci95[0] > 0 and m >= 0.02:
        verdict = "graph-dependent ranking"
    elif ci90[0] > -0.03 and ci90[1] < 0.03:
        verdict = "size prior (equivalent within 0.03)"
    else:
        verdict = "inconclusive"
    return {"n_domains": n, "mean": m, "se": se, "ci95_t": ci95, "ci90_t": ci90,
            "ci95_bootstrap": [float(np.quantile(boot, 0.025)), float(np.quantile(boot, 0.975))],
            "positive_domains": int((x > 0).sum()), "verdict": verdict,
            "precision_floor_met": bool((ci95[1] - ci95[0]) / 2 <= 0.02),
            "t_critical_exact": [float(t95), float(t90)],
            "ci95_t_rounded3": [m - round(t95, 3) * se, m + round(t95, 3) * se],
            "ci90_t_rounded3": [m - round(t90, 3) * se, m + round(t90, 3) * se]}


# Reported t intervals use critical values rounded to 3 decimals (2.179, 1.782), about 2e-6 off exact.
T_INTERVAL_TOL = 1e-5


def close(a, b):
    if isinstance(a, str) or isinstance(b, str) or isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (list, tuple)):
        return isinstance(b, (list, tuple)) and len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    return abs(float(a) - float(b)) <= TOL


def check(progress, summary, truth, cohort, dev, unused):
    """Compare a reported run against the recomputed truth. Returns a list of checks."""
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    keys = [(r.get("domain"), r.get("model")) for r in progress]
    add("cell count is 26 (13 domains x 2 models)", len(progress) == 26 and len(set(keys)) == 26, f"{len(progress)} rows, {len(set(keys))} unique")
    add("cell membership equals cohort x {gpt-turbo, flan-t5-xxl}",
        set(keys) == {(d, m) for d in cohort for m in ("gpt-turbo", "flan-t5-xxl")})
    order_ok = keys == [(d, m) for d in cohort for m in ("gpt-turbo", "flan-t5-xxl")]
    add("cell order follows the cohort order", order_ok)
    bad = []
    for r in progress:
        t = truth.get((r.get("domain"), r.get("model")))
        if t is None:
            bad.append(f"{r.get('domain')}/{r.get('model')}: not a cohort cell")
            continue
        for k, v in r.items():
            if k in t and not close(v, t[k]):
                bad.append(f"{r['domain']}/{r['model']}.{k}: reported {v}, recomputed {t[k]}")
    add("every per-cell value (A to D, sizes, n_turns, interaction) within 1e-12", not bad, "; ".join(bad[:5]))
    ident = [r for r in progress if not close(r.get("interaction", 0.0), (r["compliance"] - r["uniform_graph"]) - (r["size_only"] - r["uniform_raw"]))]
    add("identity: interaction = (A - B) - (C - D) in each row", not ident, f"{len(ident)} rows break it")
    per_dom = [float(np.mean([truth[(d, m)]["interaction"] for m in ("gpt-turbo", "flan-t5-xxl")])) for d in cohort]
    add("summary cohort list equals sha256 positions 5 to 17", summary.get("cohort") == cohort, str(summary.get("cohort")))
    add("summary cells field equals 26", summary.get("cells") == 26)
    add("per-domain interaction = mean of the 2 model cells, in cohort order",
        close(summary.get("per_domain_interaction", []), per_dom))
    rec = primary(per_dom)
    rep = summary.get("primary", {})
    exact_keys = ["n_domains", "mean", "se", "ci95_bootstrap", "positive_domains", "verdict", "precision_floor_met"]
    pbad = [k for k in exact_keys if not close(rep.get(k), rec[k])]
    add("primary endpoint (mean, se, bootstrap interval, positive count, verdict, floor) within 1e-12", not pbad, f"mismatched: {pbad}")
    tdiff = [abs(a - b) for k in ("ci95_t", "ci90_t") for a, b in zip(rep.get(k, [9, 9]), rec[k])]
    add(f"t intervals within {T_INTERVAL_TOL} of exact t quantiles (12 df)", len(tdiff) == 4 and max(tdiff) <= T_INTERVAL_TOL,
        f"max abs difference {max(tdiff):.3g}; exact t = {rec['t_critical_exact'][0]:.6f} and {rec['t_critical_exact'][1]:.6f}")
    add("t intervals equal, within 1e-12, intervals built from t rounded to 3 decimals (2.179, 1.782)",
        close(rep.get("ci95_t"), rec["ci95_t_rounded3"]) and close(rep.get("ci90_t"), rec["ci90_t_rounded3"]),
        "explains the difference above; the verdict and precision floor do not change")
    add("split: development slice is sha256 positions 1 to 4 and is the registered list", dev == DEV_SLICE, str(dev))
    add("split: cohort, development slice and unused positions are disjoint and cover 24 domains",
        not (set(cohort) & set(dev)) and not (set(cohort) & set(unused)) and len(cohort) + len(dev) + len(unused) == 24)
    add("every cell uses 10 samples per turn", all(truth[k]["n_samples"] == 10 for k in truth))
    return out, rec, per_dom


def secondary(truth, cohort):
    res = {}
    for m in ("gpt-turbo", "flan-t5-xxl"):
        cells = [truth[(d, m)] for d in cohort]
        res[m] = {"mean_interaction": float(np.mean([c["interaction"] for c in cells])),
                  "positive_domains": int(sum(c["interaction"] > 0 for c in cells)),
                  **{k: float(np.mean([c[k] for c in cells])) for k in ("compliance", "uniform_graph", "size_only", "uniform_raw")}}
    allc = list(truth.values())
    res["mean_gt_size"] = float(np.mean([c["gt_size"] for c in allc]))
    res["mean_size_compliance"] = float(np.mean([c["size_compliance"] for c in allc]))
    res["mean_size_size_only"] = float(np.mean([c["size_size_only"] for c in allc]))
    return res


def corruptions(progress, summary, truth, cohort, dev, unused):
    tests = []

    def run(name, p, s):
        res, _, _ = check(p, s, truth, cohort, dev, unused)
        tests.append({"name": name, "rejected": not all(c["ok"] for c in res),
                      "failed_checks": [c["name"] for c in res if not c["ok"]]})

    p = copy.deepcopy(progress); p[0], p[2] = p[2], p[0]
    run("reorder: swap two cells of different domains", p, summary)
    s = copy.deepcopy(summary); v = s["per_domain_interaction"]; v[0], v[1] = v[1], v[0]
    run("reorder: swap two per-domain interactions", progress, s)
    p = copy.deepcopy(progress); p[3]["compliance"] += 1e-4
    run("score change: A of one cell + 1e-4", p, summary)
    s = copy.deepcopy(summary); s["primary"]["mean"] += 1e-6
    run("score change: primary mean + 1e-6", progress, s)
    p = copy.deepcopy(progress); p[5] = dict(p[5], domain=unused[0])
    run("membership change: one cell relabelled to an unused domain", p, summary)
    p = copy.deepcopy(progress)[:-1]
    run("membership change: one cell dropped", p, summary)
    s = copy.deepcopy(summary); s["cohort"] = s["cohort"][:-1] + [dev[0]]
    run("membership change: development domain swapped into the cohort", progress, s)
    p = copy.deepcopy(progress); p[0]["model"], p[1]["model"] = p[1]["model"], p[0]["model"]
    run("label flip: swap base-model labels within one domain", p, summary)
    s = copy.deepcopy(summary); s["primary"]["verdict"] = "graph-dependent ranking"
    run("label flip: verdict changed", progress, s)
    # label flip in the raw ground truth: one act label of one turn flipped, then recomputed
    d0, m0 = cohort[0], "gpt-turbo"
    path, t = load_cell(d0, m0)
    t2 = list(t); g2 = t2[0].copy(); g2[0, 0] = 0 if g2[0, 0] > 0 else 1; t2[0] = g2
    orig = globals()["load_cell"]
    globals()["load_cell"] = lambda d, m: (path, t2) if (d, m) == (d0, m0) else orig(d, m)
    try:
        flipped, _ = score_cell(d0, m0)
    finally:
        globals()["load_cell"] = orig
    truth2 = dict(truth); truth2[(d0, m0)] = flipped
    res, _, _ = check(progress, summary, truth2, cohort, dev, unused)
    tests.append({"name": "label flip: one raw ground-truth act label flipped, cell recomputed", "rejected": not all(c["ok"] for c in res),
                  "failed_checks": [c["name"] for c in res if not c["ok"]]})
    return tests


def main(run_dir, out_path, write_corruptions=True):
    domains = all_domains()
    dev, cohort, unused = cohort_split(domains)
    prog_path, sum_path = os.path.join(run_dir, "progress.jsonl"), os.path.join(run_dir, "summary.json")
    with open(prog_path) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    with open(sum_path) as f:
        summary = json.load(f)
    truth, raw_files = {}, []
    for d in cohort:
        for m in ("gpt-turbo", "flan-t5-xxl"):
            truth[(d, m)], files = score_cell(d, m)
            raw_files += files
    checks, rec, per_dom = check(progress, summary, truth, cohort, dev, unused)
    seal_bad = []
    with open(os.path.join(PKG, "results/freeze.json")) as f:
        seal = json.load(f)
    for rel, want in seal.get("files", {}).items():
        want = want.get("sha256") if isinstance(want, dict) else want
        if sha(os.path.join(PKG, rel)) != want:
            seal_bad.append(rel)
    checks.append({"name": "hash: every sealed file matches results/freeze.json", "ok": not seal_bad and bool(seal.get("files")), "detail": f"{len(seal.get('files', {}))} files, mismatched {seal_bad}"})
    checks.append({"name": "hash: 26 raw prediction files and 52 graph files read, all distinct per cell", "ok": len(raw_files) == 78 and len(set(raw_files[0::3])) == 26, "detail": f"{len(raw_files)} file reads"})
    sec = secondary(truth, cohort)
    record = {
        "validator": "validate/validate_extension.py",
        "inputs": {os.path.relpath(p, PKG): sha(p) for p in (prog_path, sum_path)},
        "raw_inputs": {os.path.relpath(p, ROOT): sha(p) for p in sorted(set(raw_files))},
        "passed": all(c["ok"] for c in checks),
        "checks": checks,
        "recomputed": {"primary_endpoint": rec["mean"], "primary": rec, "per_domain_interaction": dict(zip(cohort, per_dom)), "secondary": sec},
    }
    if write_corruptions:
        record["corruption_tests"] = corruptions(progress, summary, truth, cohort, dev, unused)
        record["passed"] = record["passed"] and all(t["rejected"] for t in record["corruption_tests"])
    if out_path:
        with open(out_path, "x") as f:
            json.dump(record, f, indent=1)
    return record


if __name__ == "__main__":
    run_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results/extension")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results/extension-validation.json")
    r = main(run_dir, out)
    for c in r["checks"]:
        print(("ok   " if c["ok"] else "FAIL ") + c["name"] + (f" ({c['detail']})" if c["detail"] and not c["ok"] else ""))
    for t in r.get("corruption_tests", []):
        print(("rejected  " if t["rejected"] else "ACCEPTED  ") + t["name"])
    print("passed:", r["passed"], "primary mean:", r["recomputed"]["primary_endpoint"])
