# validate

- validate_extension.py: independent check of results/extension. It uses numpy and scipy only, does not import src/ or scripts/, recomputes every cell from the raw files and runs 10 planted corruptions. Usage: `python validate/validate_extension.py [run_dir] [record_out]`.
- compare_rerun.py: compares a clean rerun against the first run value by value and writes results/rerun.json.
