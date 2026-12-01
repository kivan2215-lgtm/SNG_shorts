#!/usr/bin/env bash
# Reconstruct the chosen RU performance from saved takes on the production machine.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p dry proncheck
python - <<'PY'
import json,os
from pathlib import Path
for i,name in enumerate(json.loads(Path('voice/selection.json').read_text())):
    target=Path('dry')/f'ru{i}.wav';source=Path('takes')/name
    if not source.is_file():raise FileNotFoundError(source)
    if target.is_symlink():target.unlink()
    target.symlink_to(os.path.relpath(source,target.parent))
PY
bash voice/build_ru.sh
