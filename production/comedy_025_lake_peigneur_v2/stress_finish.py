"""Finalize punctuated narrator from corrected input without changing any raw block.

Run this script after stress_correct.py. It executes the project's punctuation
processor in stress_render/, using the corrected block copies and new anchors.
"""
from pathlib import Path
from shutil import copyfile
import subprocess,sys,os,json,re
ROOT=Path(__file__).resolve().parent
def main():
 fixed=ROOT/'stress_fixed';out=ROOT/'stress_render';out.mkdir(exist_ok=True)
 for p in ['ru.txt','punctuate.py']:copyfile(ROOT/p,out/p)
 copyfile(fixed/'anchors.json',out/'anchors.json')
 # Remove the explicit Praat re-accent for locations already corrected so the voice is not processed twice.
 report=json.loads((fixed/'accent_report.json').read_text())
 done={re.sub('[^а-яё]','',r['word'].lower()) for r in report if 'skipped' not in r}
 (out/'stress.txt').write_text(' '.join(w for w in (ROOT/'stress.txt').read_text().split() if w.lower() not in done))
 dry=out/'dry'
 if not dry.exists():dry.symlink_to(fixed,target_is_directory=True)
 subprocess.run([sys.executable,'punctuate.py'],cwd=out,check=True)
 print(out)
if __name__=='__main__':main()
