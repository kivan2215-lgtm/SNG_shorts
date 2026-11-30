"""Voice-led bilingual master. Render each language from its own acoustic timings."""
from pathlib import Path
import hashlib,json,math,os,re,subprocess,sys
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt
from PIL import ImageFont
from shots import RU,EN
from visuals import draw,DYNAMIC
from music import score

lang=sys.argv[1]
ru=lang=='ru'
assert lang in ('ru','en')
blocks=json.loads(Path(f'{lang}.json').read_text())
phrases=Path(f'{lang}_phrases.txt').read_text().strip().split('\n\n')
plan=RU if ru else EN
assert len(blocks)==len(phrases)==len(plan)==6
sr=48000
fps=30
def sound(i):
    ext='wav' if ru else 'mp3'
    raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',f'{lang}{i}.{ext}','-ar',str(sr),'-ac','1','-f','f32le','-'])
    return np.frombuffer(raw,np.float32).copy()
def shorten(a,times):
    # Retain real punctuation and breaths. Only remove the middles of long quiet spans.
    hop=480
    env=np.sqrt(np.mean(np.pad(a,(0,(-len(a))%hop)).reshape(-1,hop)**2,axis=1))
    quiet=env<.0045
    runs=np.where(np.diff(np.r_[False,quiet,False].astype(int)))[0].reshape(-1,2)
    cuts=[]
    for l,r in runs:
        leading=l==0; trailing=r==len(env)
        if r-l<(22 if leading or trailing else 57):continue
        start=0 if leading else hop*(l+(6 if trailing else 13))
        end=min(len(a),r*hop) if trailing else hop*(r-(6 if leading else 15))
        if end>start:cuts.append((start,end))
    def adjusted(t):
        return t-sum(max(0,min(t*sr,r)-l) for l,r in cuts)/sr
    parts=[];last=0
    for l,r in cuts:
        part=a[last:l].copy();k=min(len(part),110)
        if k:part[-k:]*=np.linspace(1,0,k)
        parts.append(part);k=min(len(a)-r,110)
        if k:a[r:r+k]*=np.linspace(0,1,k)
        last=r
    parts.append(a[last:])
    return np.concatenate(parts),np.maximum.accumulate([max(0,adjusted(t)) for t in times]),cuts
strip=lambda s:re.sub(r'[^\w]+','',s.lower()).replace('ё','е')
def at(words,anchor):
    if not anchor:return 0
    a=list(map(strip,anchor.split()))
    norm=list(map(strip,words))
    found=[i for i in range(1+len(words)-len(a)) if norm[i:i+len(a)]==a]
    if not found:
        raise ValueError((anchor,words))
    return found[0]
voice=[];scenes=[];titles=[];clock=0.;diagnostic=[]
for i,(b,phs,keys) in enumerate(zip(blocks,phrases,plan)):
    a,times,cuts=shorten(sound(i),b['times'])
    # The year was transcribed as a single token. Set the following name to its verified onset in the trimmed read.
    if lang=='en' and i==1:
        times[at(b['script'],'Champion Anatoly')]=3.18
    a=sosfilt(butter(2,65,fs=sr,btype='highpass',output='sos'),a)
    strong=a[abs(a)>.018]
    assert strong.size
    a*=np.clip(.132/(np.sqrt(np.mean(strong**2))+1e-12),.85,1.2)
    words=b['script']
    for anchor,key in keys:
        wi=at(words,anchor)
        t=clock+(times[wi] if wi else 0)
        scenes.append({'start':float(t),'key':key,'anchor':anchor,'block':i})
    j=0
    for phr in phs.split('|'):
        n=len(phr.split());assert 2<=n<=5,(lang,phr)
        assert words[j:j+n]==phr.split(),(lang,i,words[j:j+n],phr)
        titles.append({'start':clock+times[j],'end':clock+times[j+n],'text':phr})
        j+=n
    assert j==len(words)
    pad=round((.11 if i<5 else .23)*sr);voice.extend([a,np.zeros(pad)])
    diagnostic.append(dict(block=i,trim=round(sum(r-l for l,r in cuts)/sr,3),seconds=round(len(a)/sr,3)))
    clock+=(len(a)+pad)/sr
assert all(a['start']<b['start'] for a,b in zip(scenes,scenes[1:]))
for idx,sc in enumerate(scenes):sc['end']=scenes[idx+1]['start'] if idx+1<len(scenes) else clock
# Guard short, unspeakably fast consecutive cue changes. Bound adjustments to a few frames.
for i in range(1,len(titles)):
    a,b=titles[i-1:i+1]
    if a['end']-a['start']<.46:
        ext=min(.46+a['start']-a['end'],.11,max(0,b['end']-b['start']-.48))
        a['end']+=ext;b['start']=max(a['end'],b['start'])

def timestamp(t):
    n=round(t*100);return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Sub,Open Sans,67,&H00FFFFFF,&H00FFFFFF,&H00141A20,&H800B1520,-1,0,0,0,100,100,0,0,1,5,1.5,2,88,108,373,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
font=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf',66)
highlights={'конь','йогурт','йогурту','шахматах','фиолетовый','карпов','корчной','протест','шифр','цвет','сообщений','официанту','ложку','пятнадцать','судью','диспетчер','титул','ферзём','камеры','yogurt','purple','championship','dessert','karpov','korchnoi','protest','coded','message','fridge','blueberry','delivery','arbiter','queen','strawberry','title','director'}
def lines(phrase):
    w=phrase.split()
    if font.getlength(phrase)<840:return [w]
    # Balance weight and keep each line inside the safe width.
    k=min(range(1,len(w)),key=lambda z:max(font.getlength(' '.join(w[:z])),font.getlength(' '.join(w[z:]))))
    return [w[:k],w[k:]]
def paint(w):
    if strip(w) in highlights:return '{\\c&H0077D8FF&}'+w+'{\\c&H00FFFFFF&}'
    return w
for cue in titles:
    label='\\N'.join(' '.join(map(paint,row)) for row in lines(cue['text']))
    header+=f"Dialogue: 0,{timestamp(cue['start'])},{timestamp(cue['end'])},Sub,,0,0,0,,{label}\n"
Path(lang+'.ass').write_text(header)
Path(lang+'.shots.json').write_text(json.dumps(scenes,ensure_ascii=False,indent=2))
Path(lang+'.cues.json').write_text(json.dumps(titles,ensure_ascii=False,indent=2))
v=np.concatenate(voice)
if ru:
    audio_file='SNG_COMEDY_027_CHESS_YOGURT_RU_V4_VOICE.mp3'
    tmp_voice=audio_file.replace('.mp3','.work.mp3')
    subprocess.run(['ffmpeg','-y','-nostdin','-loglevel','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-',
                    '-af','highpass=f=60,equalizer=f=290:t=q:w=1.2:g=-0.9,equalizer=f=2900:t=q:w=1.1:g=1,loudnorm=I=-16:TP=-1.5:LRA=10',
                    '-ar','48000','-c:a','libmp3lame','-b:a','192k',tmp_voice],
                   input=v.astype('<f4').tobytes(),check=True)
    os.replace(tmp_voice,audio_file)
music=score(len(v),sr,[(s['start'],s['key']) for s in scenes],v,ru)
mix=v+music
write(lang+'mix.wav',sr,np.int16(np.clip(mix,-.992,.992)*32767))
print('timeline',lang,round(clock,3),len(scenes),len(titles),diagnostic,'peak',max(abs(mix)),flush=True)
if '--audio' in sys.argv:sys.exit()
out=f'SNG_COMEDY_027_CHESS_YOGURT_{lang.upper()}_V{4 if lang=="ru" else 2}.mp4'
tmp=out[:-4]+'.work.mp4'
cmd=['ffmpeg','-nostdin','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-', '-i',lang+'mix.wav','-vf','scale=1080:1920:flags=lanczos,ass='+lang+'.ass','-af','highpass=f=60,equalizer=f=290:t=q:w=1.2:g=-0.9,equalizer=f=2900:t=q:w=1.1:g=1.0,loudnorm=I=-16:TP=-1.5:LRA=10'+f',aresample=48000,atrim=end={round(clock*fps)/fps:.8f}','-c:v','libx264','-threads','3','-preset','veryfast','-crf','23','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',tmp]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
    for shot in scenes:
        key=shot['key'];start=shot['start'];end=shot['end'];n=round(end*fps)-round(start*fps)
        if key in DYNAMIC:
            # Reveal time and colour when the narrator reaches them, then leave the ruling legible.
            bends=None
            if key=='rule' and ru:
                pivots=['Семь пятнадцать вечера.','Хочешь другой цвет?','Заранее предупреди судью.']
                marks=[next(c['start'] for c in titles if c['text']==p) for p in pivots]
                if start<marks[0]<marks[1]<marks[2]<end:
                    bends=([start,*marks,end],[0,.24,.53,.75,1.])
            for j in range(n):
                u=float(np.interp(start+j/fps,*bends)) if bends else j/max(1,n-1)
                frame=draw(key,u,ru);p.stdin.write(frame.convert('RGB').tobytes())
        else:
            plate=draw(key,0,ru).convert('RGB');assert plate.size==(720,1280)
            raw=plate.tobytes()
            for j in range(n):p.stdin.write(raw)
        print(key,n,flush=True)
    p.stdin.close()
    if p.wait()!=0:raise RuntimeError('FFmpeg failed')
except BaseException:
    p.kill();p.wait();raise
os.replace(tmp,out)
