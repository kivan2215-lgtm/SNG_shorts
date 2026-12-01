"""Use acoustic word boundaries returned with these specific voiced takes."""
import json, re, subprocess
from pathlib import Path
blocks=[]
for i,para in enumerate(Path('en.txt').read_text().strip().split('\n\n')):
    words=para.split()
    stamps=[json.loads(line) for line in Path(f'voice/en{i}.jsonl').read_text().splitlines()]
    normalize=lambda w: re.sub(r'[^a-z0-9]','',w.lower())
    assert [normalize(w) for w in words]==[normalize(u['text']) for u in stamps]
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',f'en{i}.mp3','-ac','1','-ar','24000','-f','s16le','-'])
    end=len(raw)/48000
    times=[u['offset']/10000000 for u in stamps]+[end]
    assert 0<=times[0]<.2 and times[-1]>times[-2]
    blocks.append(dict(script=words,times=times,duration=end))
Path('en.json').write_text(json.dumps(blocks,ensure_ascii=False))
