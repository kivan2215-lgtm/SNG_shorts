set -eu
cd "$(dirname "$0")"
while [ ! -s dry/ru5.wav ] || [ ! -s stress_work/guides.json ];do sleep 1;done
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 /workspace/voice_sample/v4/env/bin/python voice_anchors.py >proncheck/anchor.log 2>&1
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /workspace/SNG_shorts/.venv/bin/python voice_accent.py >proncheck/accent.log 2>&1
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /workspace/SNG_shorts/.venv/bin/python voice_finish.py >proncheck/finish.log 2>&1
