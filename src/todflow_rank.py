"""Independent reimplementation of the TOD-Flow graph filter and sample rankings.

Written from the paper (arXiv 2312.04668v1, Algorithm 1 and Section 4) and the released
file formats. Inputs are the released DM_mapped_prediction_S<seed>.npy tuples and the
released CSILP (can and should-not) and SHDILP (should) graph files. These are pickles:
load them only in a process with no credentials in its environment.
"""
import hashlib
import json
from pathlib import Path

import numpy as np

AGENT = "SYSTEM"
DEV_SLICE_SIZE = 4
COHORT_SIZE = 13


def _hash_order(domains):
    return sorted(domains, key=lambda d: hashlib.sha256(d.encode()).hexdigest())


def dev_slice(domains, k=DEV_SLICE_SIZE):
    """The k domain names with the lowest sha256 of the name."""
    return sorted(_hash_order(domains)[:k])


def eval_cohort(domains, k=DEV_SLICE_SIZE, n=COHORT_SIZE):
    """The n domains that follow the development slice in sha256 order."""
    return sorted(_hash_order(domains)[k:k + n])


def _norm(names):
    return [s.replace("system", "SYSTEM").replace("user", "USER") for s in names]


def graph_terms(raw, statuses, acts, empty_value):
    """Per act: a bool (always or never satisfied) or an int matrix of AND terms over statuses.

    A term row holds +1 (status must be true), -1 (must be false) or 0 (ignored); the act's
    condition is the OR over its rows.
    """
    and_mat, or_mat = raw["CAN"]["AndMat"], raw["CAN"]["OrMat"]
    g_status, g_acts = _norm(raw["Subtask_list"]), _norm(raw["Option_list"])
    if and_mat is None and or_mat is None:
        return [empty_value] * len(acts)
    and_mat = and_mat[:, [g_status.index(s) for s in statuses]]
    or_mat = or_mat[[g_acts.index(a) for a in acts]]
    out = []
    for row in or_mat:
        on = row > 1e-4
        out.append(and_mat[on].astype(np.int64) if on.any() else empty_value)
    return out


def satisfied(terms, completion):
    """Bool per turn: does the completion vector satisfy the OR of AND terms."""
    if isinstance(terms, (bool, np.bool_)):
        return np.full(completion.shape[0], bool(terms))
    signed = completion.astype(np.int64) * 2 - 1
    return ((signed @ terms.T) >= np.abs(terms).sum(1)).any(1)


def masks(pred_tuple, can_raw, should_raw):
    """Can-and-not-should-not mask and should mask, restricted to system turns and system acts."""
    _, _, y_agent, x_gt, is_agent_act, acts, statuses = pred_tuple
    can = [True] + graph_terms(can_raw, statuses, acts, empty_value=True)
    shd = [False] + graph_terms(should_raw, statuses, acts, empty_value=False)
    elig = np.stack([satisfied(t, x_gt) for t in can], axis=1)
    must = np.stack([satisfied(t, x_gt) for t in shd], axis=1)
    rows = y_agent == AGENT
    return elig[rows][:, is_agent_act], must[rows][:, is_agent_act]


def f1(gt, pred):
    gt, pred = np.asarray(gt, bool).ravel(), np.asarray(pred, bool).ravel()
    tp = int((gt & pred).sum())
    denom = 2 * tp + int((~gt & pred).sum()) + int((gt & ~pred).sum())
    return 0.0 if denom == 0 else 2 * tp / denom


def pick_largest(samples):
    """samples: [turns x K x acts] bool. Largest set per turn; ties go to the lowest sample index."""
    sizes = samples.sum(2)
    idx = sizes.argmax(1)
    return samples[np.arange(samples.shape[0]), idx]


def arms(pred_tuple, can_raw, should_raw):
    """F1 and mean predicted set size for the four arms on one domain and base model."""
    gt = pred_tuple[0] > 0
    raw = pred_tuple[1] > 0
    elig, must = masks(pred_tuple, can_raw, should_raw)
    filtered = (raw | must[:, None, :]) & elig[:, None, :]
    k = raw.shape[1]
    gt_rep = np.repeat(gt[:, None, :], k, axis=1)
    chosen = {
        "compliance": pick_largest(filtered),
        "size_only": pick_largest(raw),
    }
    out = {
        "compliance": f1(gt, chosen["compliance"]),
        "size_only": f1(gt, chosen["size_only"]),
        "uniform_graph": f1(gt_rep, filtered),
        "uniform_raw": f1(gt_rep, raw),
        "n_turns": int(gt.shape[0]),
        "gt_size": float(gt.sum(1).mean()),
        "size_compliance": float(chosen["compliance"].sum(1).mean()),
        "size_size_only": float(chosen["size_only"].sum(1).mean()),
        "size_uniform_graph": float(filtered.sum(2).mean()),
        "size_uniform_raw": float(raw.sum(2).mean()),
    }
    return out


def find_runs(pred_dir):
    """Multi-sample runs only (temperature > 0): (domain, model, path to the mapped .npy)."""
    runs = []
    for cfg_path in sorted(Path(pred_dir).glob("*/config*.json")):
        cfg = json.loads(cfg_path.read_text())
        if float(cfg.get("temperature", 0.0)) <= 0 or "repeat" in cfg.get("sampling", "multi"):
            continue
        name = cfg["traj_path"].rsplit("/", 1)[-1]
        domain = name.split("_trajectories.json")[0] if "_trajectories.json" in name else name.split(".json")[0]
        for seed in cfg["seed"]:
            p = cfg_path.parent / f"DM_mapped_prediction_S{seed}.npy"
            if p.exists():
                runs.append((domain, cfg["model"], p))
    return runs


def load_graph(graph_root, dataset, domain, alg):
    hits = sorted(Path(graph_root).glob(f"{dataset}_{domain}/*{alg}*.npy"))
    if len(hits) != 1:
        raise ValueError(f"expected one {alg} graph for {domain}, found {len(hits)}")
    return np.load(hits[0], allow_pickle=True).item()
