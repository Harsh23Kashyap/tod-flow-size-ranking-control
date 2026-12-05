"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "extension", "progress.jsonl")) if line.strip()]
    if len(rows) != len(data["cells"]):
        problems.append(f"cells: {len(data['cells'])} projected, {len(rows)} in progress.jsonl")
    for i, (row, cell) in enumerate(zip(rows, data["cells"])):
        for k, v in cell.items():
            if row.get(k) != v:
                problems.append(f"cell {i} field {k} differs from progress.jsonl")
    summary = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))
    for k in ("cohort", "per_domain_interaction"):
        if summary[k] != data[k]:
            problems.append(f"{k} differs from summary.json")
    for k, v in data["primary"].items():
        if summary["primary"][k] != v:
            problems.append(f"primary.{k} differs from summary.json")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
