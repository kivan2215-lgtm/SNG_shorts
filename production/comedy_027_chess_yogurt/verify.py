"""Validate delivered pictures, timeline and stream integrity including transmitted audio."""
import json,re,subprocess,sys
from pathlib import Path
import numpy as np
def run(cmd):
    return subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
for lang in sys.argv[1:] or ('ru','en'):
    target=f'SNG_COMEDY_027_CHESS_YOGURT_{lang.upper()}_V{3 if lang=="ru" else 2}.mp4'
    meta=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',target]).stdout)
    v,a=meta['streams']
    assert (v['width'],v['height'],v['r_frame_rate'],v['codec_name'],a['codec_name'])==(1080,1920,'30/1','h264','aac')
    assert abs(float(v['duration'])-float(a['duration']))<.07
    dur=float(meta['format']['duration'])
    cap=json.loads(Path(f'{lang}.cues.json').read_text());shots=json.loads(Path(f'{lang}.shots.json').read_text())
    assert all(len(c['text'].split()) in range(2,6) and 0<=c['start']<c['end']<=dur+.01 for c in cap)
    assert all(b['start']>=a['end']-.011 for a,b in zip(cap,cap[1:]))
    assert max(c['end']-c['start'] for c in cap)<4.5
    assert shots[0]['start']==0 and abs(shots[-1]['end']-dur)<.08 and cap[0]['start']<.3
    assert dur-cap[-1]['end']<.65
    r=run(['ffmpeg','-nostdin','-v','error','-xerror','-i',target,'-f','null','-'])
    assert not r.stderr,r.stderr
    lg=run(['ffmpeg','-nostdin','-hide_banner','-i',target,'-af','loudnorm=print_format=json','-f','null','-']).stderr.decode()
    level=json.loads(lg[lg.rfind('{'):lg.rfind('}')+1])
    assert -18<float(level['input_i'])<-14 and float(level['input_tp'])<=-1
    proc=run(['ffmpeg','-loglevel','error','-i',target,'-vf','fps=4,scale=36:64,format=gray','-f','rawvideo','-'])
    bright=np.frombuffer(proc.stdout,dtype=np.uint8).reshape(-1,64,36)
    assert bright.max(axis=(1,2)).min()>50
    line=f"{lang.upper()} {dur:.2f} s · {v['nb_frames']} frames · {len(cap)} subtitles · {len(shots)} shots · {level['input_i']} LUFS, {level['input_tp']} dBTP · full MP4 decode OK"
    print(line)
