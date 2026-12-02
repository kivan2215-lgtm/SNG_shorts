#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python_bin="${PYTHON_BIN:-/workspace/SNG_shorts/.venv/bin/python}"
"$python_bin" edit.py ru
"$python_bin" verify.py ru >quality_ru.txt
"$python_bin" qc.py
