set -e
OPENBLAS_NUM_THREADS=1 /workspace/voice_sample/v4/env/bin/python voice/select.py
OPENBLAS_NUM_THREADS=1 /workspace/voice_sample/v4/env/bin/python voice_anchors.py >proncheck/anchor.log 2>&1
OPENBLAS_NUM_THREADS=1 /workspace/SNG_shorts/.venv/bin/python voice_accent.py >proncheck/accent.log 2>&1
OPENBLAS_NUM_THREADS=1 /workspace/SNG_shorts/.venv/bin/python voice_finish.py >proncheck/finish.log 2>&1
OPENBLAS_NUM_THREADS=1 /workspace/SNG_shorts/.venv/bin/python voice/tone.py >proncheck/tone.log 2>&1
OPENBLAS_NUM_THREADS=1 /workspace/SNG_shorts/.venv/bin/python check_asr.py ru0.wav ru1.wav ru2.wav ru3.wav ru4.wav ru5.wav >proncheck/final_asr.log 2>&1
