"""Copy only original photo and illustration sources used in the two cut lists."""
from pathlib import Path
from shutil import copy2
import sys,json
from visuals import ASSETS
used=set()
for lang in ('ru','en'):
    for sc in json.loads(Path(lang+'.shots.json').read_text()):
        key=sc['key']
        if key in ASSETS:
            used.add(ASSETS[key]+'.jpg')
        elif key=='splitbill':
            used.add('newart/pizzachat.jpg')
        elif key=='broadcast':
            used.add('punch/coins.jpg')
dest=Path(sys.argv[1])
for arg in sorted(used):
    p=Path(arg);d=dest/p
    d.parent.mkdir(exist_ok=True,parents=True)
    copy2(p,d)
