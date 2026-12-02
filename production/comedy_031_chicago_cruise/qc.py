"""QA of the delivered Russian encode and editorial beats."""
from pathlib import Path
import hashlib, json, subprocess
import numpy as np

ROOT=Path(__file__).resolve().parent
NAME='SNG_COMEDY_031_CHICAGO_CRUISE_RU.mp4'
def cmd(*args):return subprocess.run(args,cwd=ROOT,check=True,capture_output=True)
def read(name):return json.loads((ROOT/name).read_text())

def main():
    meta=json.loads(cmd('ffprobe','-v','error','-show_streams','-show_format','-of','json',NAME).stdout)
    streams=meta['streams'];assert len(streams)==2
    v,a=streams
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['r_frame_rate'])==('h264',1080,1920,'yuv420p','30/1')
    assert a['codec_name']=='aac' and a['sample_rate']=='48000'
    assert abs(float(v['duration'])-float(a['duration']))<.08
    scenes=read('ru.shots.json');captions=read('ru.cues.json')
    seq={s['key']:s for s in scenes}
    assert len(seq)==len(scenes) and scenes[0]['start']==0
    assert all(abs(i['end']-j['start'])<.001 for i,j in zip(scenes,scenes[1:]))
    assert all(.33 < s['end']-s['start'] < 6.2 for s in scenes),[(s['key'],s['end']-s['start']) for s in scenes if s['end']-s['start']>=6.2 or s['end']-s['start']<=.33]
    assert seq['archive_grate']['start']<seq['bridge_model']['start']<seq['colander']['start']<seq['helmet']['start']<seq['soup']['start']<seq['hose']['start']<seq['camera_model']['start']<seq['plaque']['start']
    assert seq['soup']['start']<seq['soup']['beats'][0]<seq['soup']['end']
    assert seq['rating']['start']<seq['rating']['beats'][0]<seq['rating']['end']
    assert [c['text'] for c in captions]==[p for paragraph in (ROOT/'ru_phrases.txt').read_text().strip().split('\n\n') for p in paragraph.split('|')]
    assert all(2<=len(c['text'].split())<=5 and c['end']>c['start'] for c in captions)
    assert all(b['start']+.011>=a['end'] for a,b in zip(captions,captions[1:]))
    p=cmd('ffmpeg','-hide_banner','-nostdin','-threads','2','-i',NAME,'-filter_threads','1','-vf','blackdetect=d=0.022:pix_th=0.08:pic_th=0.98','-af','silencedetect=n=-44dB:d=0.75','-f','null','-')
    defects=[s for s in p.stderr.decode().splitlines() if 'black_start:' in s or 'silence_start:' in s];assert not defects,defects
    model_delta={}
    for key in ('bridge_model','camera_model'):
        s=seq[key];delta=s['end']-s['start']
        def frame(u):
            r=cmd('ffmpeg','-nostdin','-v','error','-threads','1','-ss',str(s['start']+u*delta),'-i',NAME,'-filter_threads','1','-vframes','1','-vf','scale=180:320,format=gray','-f','rawvideo','-')
            return np.frombuffer(r.stdout,np.uint8).reshape(320,180).astype(float)[30:234]
        diffs=[round(float(abs(frame(u)-frame(w)).mean()),2) for u,w in ((.1,.5),(.5,.9))]
        assert max(diffs)>.65,(key,diffs)
        model_delta[key]=diffs
    data=(ROOT/NAME).read_bytes()
    assert 0<data.find(b'moov')<data.find(b'mdat')
    result={'seconds':float(meta['format']['duration']),'frames':int(v['nb_frames']),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'shots':len(scenes),'captions':len(captions),'model_mean_pixel_differences':model_delta,'black_or_extended_silence':defects,'stream_verification':(ROOT/'quality_ru.txt').read_text().strip()}
    (ROOT/'quality.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(result)
if __name__=='__main__':main()
