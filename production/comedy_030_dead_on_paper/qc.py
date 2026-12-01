"""Check the finished encodes, subtitles and start of each story reveal."""
from pathlib import Path
import subprocess, json, hashlib, re
def run(args):return subprocess.run(args,capture_output=True,check=True)
result={}
for lang in ('ru','en'):
    p=Path(f'SNG_COMEDY_030_DEAD_ON_PAPER_{lang.upper()}.mp4')
    scenes=json.loads(Path(lang+'.shots.json').read_text())
    cues=json.loads(Path(lang+'.cues.json').read_text())
    expected=[p for group in Path(lang+'_phrases.txt').read_text().strip().split('\n\n') for p in group.split('|')]
    assert [c['text'] for c in cues]==expected
    seq={s['key']:s for s in scenes}
    assert len(seq)==len(scenes)==35
    assert seq['claim']['start']==0
    assert all(seq[k]['start']<seq[k]['beats'][0]<seq[k]['end'] for k in ('ledger','choice','restore'))
    assert seq['paperclip']['start']<seq['ledger']['start']<seq['funeral']['start']<seq['choice']['start']<seq['panel']['start']<seq['restore']['start']<seq['press']['start']<seq['gift']['start']<seq['shrug']['start']
    assert seq['gift']['anchor']==('обратно дяде' if lang=='ru' else 'that very uncle')
    assert seq['gift']['start']/seq['shrug']['end']>.88
    bounds=[float(c['end'])-float(c['start']) for c in cues]
    assert min(bounds)>=.4 and max(bounds)<3.2
    log=run(['ffmpeg','-nostdin','-hide_banner','-threads','2','-i',str(p),'-filter_threads','1','-vf','blackdetect=d=0.02:pix_th=.075:pic_th=.98','-af','silencedetect=n=-45dB:d=0.74','-f','null','-']).stderr.decode()
    warnings=[l for l in log.splitlines() if 'black_start:' in l or 'silence_start:' in l]
    assert not warnings,warnings
    raw=p.read_bytes()
    assert 0<raw.find(b'moov')<raw.find(b'mdat')
    meta=json.loads(run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(p)]).stdout)
    v,a=meta['streams'];assert v['pix_fmt']=='yuv420p';assert v.get('sample_aspect_ratio','1:1') in ('1:1','N/A')
    assert a['sample_rate']=='48000' and a['codec_name']=='aac'
    assert 'CC BY-SA 3.0' in meta['format']['tags']['comment']
    result[lang]={'size':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'frames':int(v['nb_frames']),'seconds':float(meta['format']['duration']),'cuts':len(seq),'captions':len(cues),'full_frame_black_or_gap_over_740ms':warnings,'subtitle_min_max_seconds':[round(min(bounds),3),round(max(bounds),3)],'final_gift_at':round(seq['gift']['start'],3),'faststart':True}
Path('quality.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
