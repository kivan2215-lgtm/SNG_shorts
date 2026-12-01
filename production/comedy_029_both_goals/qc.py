"""Inspect transport, staged reveals, subtitle timing and physical direction after export."""
from pathlib import Path
import subprocess,json,hashlib,re
import numpy as np
import parselmouth as pm
from scipy.io import wavfile
results={}
for l in ['ru','en']:
    p=Path(f'SNG_COMEDY_029_BOTH_GOALS_{l.upper()}.mp4')
    s=json.loads(Path(l+'.shots.json').read_text())
    subs=json.loads(Path(l+'.cues.json').read_text())
    caps=sum((g.split('|') for g in Path(l+'_phrases.txt').read_text().strip().split('\n\n')),[])
    assert [c['text'] for c in subs]==caps
    a={x['key']:x for x in s}
    assert s[0]['key']=='opening' and s[0]['start']==0
    assert a['report3']['start']<a['report3']['beats'][0]<a['report3']['end']
    assert a['rule']['start']<a['rule']['beats'][0]<a['rule']['end']
    assert a['owngoal']['end']<=a['toleft']['start']<a['toright']['start']<a['defend']['start']<a['winner']['start']<a['accountant']['start']
    assert a['tally']['end']==a['accountant']['start']
    proc=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',str(p),'-vf','blackdetect=d=0.015:pix_th=0.08:pic_th=.98','-af','silencedetect=n=-45dB:d=0.7','-f','null','-'],capture_output=True,check=True)
    warnings=[r for r in proc.stderr.decode().splitlines() if 'black_start:' in r or 'silence_start:' in r]
    assert not warnings,warnings
    data=p.read_bytes();assert data.find(b'moov')<data.find(b'mdat')
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(p)]))
    assert 'CC BY-SA 4.0' in meta['format']['tags']['comment']
    assert meta['streams'][0]['pix_fmt']=='yuv420p'
    results[l]={'file':p.name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'runtime':float(meta['format']['duration']),
                'shots':len(s),'subtitle_groups':len(subs),'min_caption_seconds':round(min(c['end']-c['start'] for c in subs),3),'max_caption_seconds':round(max(c['end']-c['start'] for c in subs),3),
                'image_black_frames_or_silence_over_700ms':warnings,'mp4_faststart':True}
Path('quality.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))

register=[]
for i in range(6):
    sr,pcm=wavfile.read(f'ru{i}.wav')
    wave=pcm.astype(float)/32768
    tones=pm.Sound(wave,sr).to_pitch(pitch_floor=62,pitch_ceiling=440).selected_array['frequency']
    active=wave[wave**2>.00035]
    register.append({'block':i,'seconds':round(len(wave)/sr,3),
                     'median_pitch_hz':round(float(np.median(tones[tones>0])),1),
                     'active_dbfs':round(float(20*np.log10(np.sqrt(np.mean(active**2)))),2)})
Path('proncheck/register.json').write_text(json.dumps(register,ensure_ascii=False,indent=2))
