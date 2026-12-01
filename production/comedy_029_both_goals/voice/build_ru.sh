#!/usr/bin/env bash
set -euo pipefail
py=/workspace/SNG_shorts/.venv/bin/python
qwen=/workspace/voice_sample/v4/env/bin/python
OMP_NUM_THREADS=1 "$qwen" -u voice_guides.py >voice/guides.log 2>&1
OMP_NUM_THREADS=2 "$qwen" -u voice/voice_anchors.py >voice/ctc_final.log 2>&1
python - <<'PY'
from pathlib import Path
import json,re
selected={'автогол','барбадос','барбадосу','гренада','гренаду','гренады','гренаде','гола','бухгалтерия','воротам','забила','валерьянку'}
where=[[i,j] for i,row in enumerate(json.loads(Path('anchors.json').read_text())) for j,it in enumerate(row) if it and re.sub('[^а-яё]','',it['word'].lower()) in selected]
Path('proncheck/gentle_accents.json').write_text(json.dumps(where))
PY
OPENBLAS_NUM_THREADS=1 "$py" voice_accent.py --output stressed >voice/accent.log 2>&1
OPENBLAS_NUM_THREADS=1 "$py" voice/voice_finish.py >voice/final_pauses.log 2>&1
