"""Run the sealed extension runner once, in a clean environment, and keep a gzip receipt.

The runner loads pickled .npy files, so the child process gets only PATH and HOME.
"""
import json
import os
import sys
import time

sys.path.insert(0, "../../toolkit")
from prt.integrity import run_with_receipt

PKG = "."
cmd = [os.path.join(PKG, "environment/.venv/bin/python"), os.path.join(PKG, "scripts/run_extension.py")]
started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
r = run_with_receipt(cmd, os.path.join(PKG, "results/extension.receipt.json.gz"), cwd=PKG, timeout=1800,
                     env={"PATH": "/usr/bin:/bin", "HOME": "/tmp"})
finished = time.strftime("%Y-%m-%dT%H:%M:%S%z")
print(json.dumps({"started": started, "finished": finished, "returncode": r["returncode"],
                  "seconds": r["seconds"], "timed_out": r["timed_out"]}))
print(r["stdout"][-4000:])
print(r["stderr"][-2000:])
