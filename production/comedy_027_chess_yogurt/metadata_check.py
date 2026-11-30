from pathlib import Path
import json
for lang in ('ru','en'):
    s=Path(lang+'.txt').read_text().split()
    b=' '.join(c['text'] for c in json.loads(Path(lang+'.cues.json').read_text())).split()
    assert s==b, (lang,'subtitle mismatch')
