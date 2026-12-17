from pathlib import Path
from functools import lru_cache
import json, subprocess, math
import numpy as np
from PIL import Image,ImageOps,ImageFont,ImageDraw
from scipy.io import wavfile
from music import mix

blocks=json.load(open('ru.json'))
phrases=Path('phrases.txt').read_text().splitlines()
# Words starting the cuts, picture number, timed graphic or camera setup.
layout=[
 [(0,0,'')],[(0,1,'')],[(0,4,''),(6,5,''),(9,6,'')],
 [(0,3,''),(7,23,'')],[(0,7,''),(4,8,''),(9,9,'')],[(0,26,'')],
 [(0,10,''),(4,11,'')],[(0,24,''),(2,12,''),(8,13,''),(13,14,'ring')],
 [(0,15,''),(7,4,'look')],[(0,16,''),(7,17,''),(11,18,'')],
 [(0,19,''),(6,20,'verdict')],[(0,26,'look')],
 [(0,21,'')],[(0,22,''),(7,23,'')],[(0,25,'')],[(0,3,'look'),(8,27,'')]]
audio=[];captions=[];shots=[];plan=[]
for i,b in enumerate(blocks):
    sr,x=wavfile.read(f'ru{i}.wav')
    start=sum(map(len,audio))/sr
    plan.append((start,i))
    voice=x.astype(float)
    if i%2:
        # Let the shorter replies breathe while preserving their pitch.
        raw=subprocess.check_output(['ffmpeg','-loglevel','error','-f','s16le','-ar',str(sr),'-ac','1','-i','-','-af','atempo=0.89','-f','s16le','-'],input=x.tobytes())
        voice=np.frombuffer(raw,np.int16).astype(float)
        b['times']=[t*len(voice)/len(x) for t in b['times']]
    level=np.sqrt(np.mean(voice**2))
    pause={5:.11,9:.29,10:.24,14:.21,15:.52}.get(i,.14)
    audio.extend([voice*np.clip(3640/level,.48,2.4),np.zeros(round(sr*pause))])
    j=0
    for phrase in phrases[i].split('|'):
        words=phrase.split()
        assert words==b['script'][j:j+len(words)] and 2<=len(words)<=5
        captions.append((start+b['times'][j],phrase))
        j+=len(words)
    assert j==len(b['script'])
    for j,k,mode in layout[i]:
        shots.append((start+b['times'][j],k,mode))
audio=np.concatenate(audio)
duration=len(audio)/sr
wavfile.write('mix.wav',sr,mix(audio,sr,plan,shots))
print(duration,len(captions),len(shots),flush=True)
json.dump([shots,captions],open('timings.json','w'),ensure_ascii=False,indent=2)
W,H=720,1280
@lru_cache(None)
def font(n):
    return ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf',n)
photos=[]
for file in sorted(Path('.').glob('sheet*.jpg')):
    sheet=Image.open(file);w,h=sheet.size
    for row in range(2):
        for col in range(2):
            photos.append(sheet.crop((col*w//2+4,row*h//2+4,(col+1)*w//2-4,(row+1)*h//2-4)))
@lru_cache(None)
def plate(k,close=False):
    pos={0:.32,1:.65,3:.59,4:.36,5:.51,6:.55,7:.55,14:.44,16:.43,17:.59}
    photo=photos[k]
    if close:
        photo=ImageOps.fit(photo,(836,1486),centering=(pos.get(k,.5),.4)).crop((58,55,778,1335))
    return ImageOps.fit(photo,(W,H),centering=(pos.get(k,.5),.5))
shade=Image.fromarray(np.tile(np.clip((np.arange(H)-655)*.44,0,192).astype(np.uint8)[:,None],(1,W)))
def ease(t):
    u=max(0,min(1,t))
    return u*u*(3-2*u)
def text(d,x,y,copy,n,color='#fff6e5',anchor='mm'):
    d.text((x,y),copy,font=font(n),anchor=anchor,fill=color)
def paint(k,mode,dt):
    im=plate(k,mode=='look').copy()
    im.paste((8,12,18),(0,0,W,H),shade)
    d=ImageDraw.Draw(im)
    if mode=='verdict' and dt>.28:
        y=718+round(38*(1-ease((dt-.28)/.24)))
        d.rounded_rectangle((60,y,640,y+112),12,fill='#231e1c',outline='#ffcd80',width=2)
        text(d,348,y+51,'6 месяцев дома',43,'#ffcf80')
    return im
def caption(im,phrase):
    d=ImageDraw.Draw(im)
    words=phrase.split()
    def width(ws):return font(49).getlength(' '.join(ws))
    lines=[words]
    if width(words)>594:
        cut=min(range(1,len(words)),key=lambda j:max(width(words[:j]),width(words[j:])))
        lines=[words[:cut],words[cut:]]
    for n,line in enumerate(lines):
        size=min(49,int(49*599/width(line)))
        d.text((347,949+62*n),' '.join(line),font=font(size),fill='#ffcf6a' if n==len(lines)-1 else 'white',stroke_width=5,stroke_fill='#111017',anchor='mm')
fps=30
target='SNG_049_BANK_RU.mp4'
cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-i','mix.wav','-vf','scale=1080:1920:flags=lanczos','-filter_threads','2','-af','loudnorm=I=-16:TP=-1.6:LRA=9,aresample=48000','-c:v','libx264','-threads','3','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-t',str(round(duration*fps)/fps),'-movflags','+faststart',target]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
prev=None
for frame in range(round(duration*fps)):
    t=frame/fps
    st,k,mode=next(q for q in reversed(shots) if q[0]<=t)
    cap=next(q[1] for q in reversed(captions) if q[0]<=t)
    stamp=(st,cap,frame if mode and t-st<1.3 else 0)
    if stamp!=prev:
        pic=paint(k,mode,t-st)
        caption(pic,cap)
        rgb=pic.tobytes()
        prev=stamp
    p.stdin.write(rgb)
p.stdin.close()
assert p.wait()==0
