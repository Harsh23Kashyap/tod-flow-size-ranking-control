# Data and licenses

| Item | Source | Version or hash | License | In this package |
|---|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/src, website/build, website/tools) | this package | n/a | MIT (LICENSE) | yes |
| TOD-Flow paper | https://arxiv.org/abs/2312.04668v1 | PDF sha256 7bcd4c0b...6e54 | arXiv default distribution license | no; cited only |
| TOD-Flow code and released graphs | https://github.com/srsohn/TOD-Flow | commit 466550f1c58fe119e10d51e4156c0ee474eda004 | no license file | no; used privately, mechanism reimplemented |
| Released LLM predictions (outputs.tar) | https://drive.google.com/file/d/1NC7lmnG2Oc4uZQmI3x7flXKPUX8RBO4i/view | 704,399,360 bytes; sha256 6be07ce71fe4d76a9ab44842d011c4c2fbbd2125eec09e54cde3711986e71604 | none stated | no; only aggregate F1 values and set sizes are reported |
| Released preprocessed data (datasets.tar) | https://drive.google.com/file/d/1RQbHcjt3LHyrbvnYiIz37b_dwDg7Nyb_/view | 356,259,840 bytes; sha256 7292a18c7dee5d0689850cf7c7163b5edeaefd0a3a265a5dc0792ac3b44eb5c2 | none stated | no |
| Schema-Guided Dialogue | https://github.com/google-research-datasets/dstc8-schema-guided-dialogue | default branch, read 2026-12-02 | CC BY-SA 4.0 | no dialogue text; aggregates only |
| Python dependencies | environment/uv.lock | pinned | per each package's PyPI metadata (not reviewed one by one at this depth) | installed, not shipped |
| Website build tools | website/package-lock.json | pinned | Vite MIT, TypeScript Apache-2.0 (read from their package.json) | installed, not shipped in dist |

The results/ files hold per-domain aggregate scores computed here, not copies of the released predictions.
