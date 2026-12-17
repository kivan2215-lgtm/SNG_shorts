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
 [(0,0,''),(8,1,''),(11,2,''),(18,3,'busy')],
 [(0,0,'look'),(4,4,''),(10,5,''),(13,6,''),(19,7,'')],
 [(0,8,''),(6,9,''),(11,10,''),(18,11,'three')],
 [(0,12,''),(3,13,''),(7,14,'')],
 [(0,15,''),(10,16,''),(15,17,''),(20,18,'')],
 [(0,20,''),(8,19,''),(15,21,''),(16,22,''),(22,23,'last')]]
audio=[];captions=[];shots=[];plan=[]
for i,b in enumerate(blocks):
    sr,x=wavfile.read(f'ru{i}.wav')
    start=sum(map(len,audio))/sr
    plan.append((start,i))
    voice=x.astype(float)
    level=np.sqrt(np.mean(voice**2))
    audio.extend([voice*np.clip(3730/level,.83,1.19),np.zeros(round(sr*(.12 if i<6 else .59)))])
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
    if mode in ('busy','last') and dt>(.68 if mode=='last' else .53):
        y=740+round(40*(1-ease((dt-.53)*5)))
        d.rounded_rectangle((122,y,574,y+102),40,fill='#19252b')
        d.ellipse((150,y+18,216,y+84),fill='#d73e35')
        d.arc((162,y+42,204,y+72),196,344,fill='white',width=8)
        text(d,377,y+49,'Занято',40)
    if mode=='three':
        for j,x in enumerate([136,353,566]):
            if dt<.45+j*.3:continue
            d.ellipse((x-35,702,x+35,772),fill='#ffca70',outline='#1e282c',width=4)
            text(d,x,735,str(j+1),38,'#19252b')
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
target='SNG_048_MUTLU_RU.mp4'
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
