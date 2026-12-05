"""Check an exported comparison file against the bundled data.json: provenance, claim ids and every cell value.

Usage: python3 website/tools/check_export.py <export.json>
Exit 0 when the file matches; exit 1 with one line per problem otherwise.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def load_data():
    for path in CANDIDATES:
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("FAIL no bundled data.json found")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if digest != data["data_sha256"]:
        problems.append("bundled data.json does not match its own sha256")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from the bundled data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("export package_version differs")
    ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= ids:
        problems.append(f"claim ids {exp.get('claim_ids')} not all in data.json")
    for role in ("selected", "compared"):
        cell = exp.get(role)
        if not isinstance(cell, dict):
            problems.append(f"{role} cell missing")
            continue
        match = [c for c in data["cells"] if c["domain"] == cell.get("domain") and c["model"] == cell.get("model")]
        if len(match) != 1:
            problems.append(f"{role} cell {cell.get('domain')}/{cell.get('model')} not in data.json")
        elif match[0] != cell:
            problems.append(f"{role} cell values differ from data.json")
        else:
            c = cell
            inter = (c["compliance"] - c["uniform_graph"]) - (c["size_only"] - c["uniform_raw"])
            if abs(inter - c["interaction"]) > 1e-12:
                problems.append(f"{role} interaction does not equal (A minus B) minus (C minus D)")
    if exp.get("selected", {}).get("model") != exp.get("compared", {}).get("model"):
        problems.append("selected and compared cells use different base models")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
