"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


CELL_KEYS = ("domain", "model", "n_turns", "compliance", "uniform_graph", "size_only", "uniform_raw", "interaction",
             "gt_size", "size_compliance", "size_uniform_graph", "size_size_only", "size_uniform_raw")
PRIMARY_KEYS = ("n_domains", "mean", "ci95_t", "ci90_t", "ci95_bootstrap", "positive_domains", "verdict")


def cells_from_results():
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "extension", "progress.jsonl")) if line.strip()]
    return [{k: r[k] for k in CELL_KEYS} for r in rows]


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    # Package-specific fields from the validated extension output; build/check_projection.py compares each one back.
    data["cells"] = cells_from_results()
    summary = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))
    data["cohort"] = summary["cohort"]
    data["per_domain_interaction"] = summary["per_domain_interaction"]
    data["primary"] = {k: summary["primary"][k] for k in PRIMARY_KEYS}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
