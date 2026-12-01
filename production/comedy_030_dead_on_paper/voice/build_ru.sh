#!/usr/bin/env bash
set -euo pipefail
qwen=/workspace/voice_sample/v4/env/bin/python
media=/workspace/SNG_shorts/.venv/bin/python
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 "$qwen" voice_guides.py
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 "$qwen" voice/voice_anchors.py
OPENBLAS_NUM_THREADS=1 "$media" voice_accent.py --output stressed
OPENBLAS_NUM_THREADS=1 "$media" voice/voice_finish.py
