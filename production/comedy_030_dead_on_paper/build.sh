#!/usr/bin/env bash
# The package ships with all final paragraph recordings and their word alignments.
set -euo pipefail
cd "$(dirname "$0")"
python_bin="${PYTHON_BIN:-/workspace/SNG_shorts/.venv/bin/python}"
if [ "$#" -eq 0 ]; then set -- ru en; fi
for lang in "$@"; do
    OPENBLAS_NUM_THREADS=1 "$python_bin" edit.py "$lang"
    OPENBLAS_NUM_THREADS=1 "$python_bin" verify.py "$lang"
done
