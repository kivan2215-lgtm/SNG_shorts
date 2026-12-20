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
 [(0,0,''),(6,1,''),(10,4,''),(15,2,'rank')],
 [(0,3,'id'),(7,5,''),(15,6,''),(18,7,'')],
 [(0,20,''),(4,3,'pam'),(6,21,''),(9,22,''),(13,23,''),(20,23,'debt'),(23,1,'look')],
 [(0,9,''),(6,8,''),(10,9,'decoy'),(18,9,'target')],
 [(0,10,''),(3,11,''),(9,12,''),(12,14,''),(22,13,''),(25,15,'')],
 [(0,16,''),(5,17,''),(16,18,''),(21,19,'end')]]
audio=[];captions=[];shots=[];plan=[]
layout.append([(0,3,''),(6,7,'cv'),(19,7,'correct')])
for i in [0,6,1,2,3,4,5]:
    b=blocks[i]
    sr,x=wavfile.read(f'ru{i}.wav')
    start=sum(map(len,audio))/sr
    plan.append((start,i))
    voice=x.astype(float)
    level=np.sqrt(np.mean(voice**2))
    audio.extend([voice*np.clip(3730/level,.83,1.19),np.zeros(round(sr*(.12 if i!=5 else .59)))])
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
map_bg=Image.open('med.png').convert('RGB')
@lru_cache(None)
def archive(idx):
    return ImageOps.contain(Image.open(f'archive{idx}.jpg').convert('RGB'),(640,625),Image.Resampling.LANCZOS)
def paint(k,mode,dt):
    im=plate(k,mode=='look').copy()
    if mode in ('decoy','target'):
        im=map_bg.copy()
    im.paste((8,12,18),(0,0,W,H),shade)
    d=ImageDraw.Draw(im)
    if mode in ('decoy','target'):
        target=mode=='target'
        d.rounded_rectangle((116,247,604,327),15,fill='#142e37')
        text(d,360,285,'Настоящая цель' if target else 'По легенде',38)
        pins=[(338,697,'Сицилия',347,804)] if target else [(568,574,'Греция',551,465),(181,526,'Сардиния',174,416)]
        for j,(x,y,name,lx,ly) in enumerate(pins):
            u=ease((dt-j*.53)*3.6)
            if u<=0: continue
            color='#fb6544' if target else '#ffce66'
            radius=int(16+21*(1-u))
            d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=color,outline='#1d2b30',width=4)
            d.line((x,y,lx,ly),fill='#1d2b30',width=3)
            d.rounded_rectangle((lx-111,ly-33,lx+111,ly+33),11,fill='#192c31')
            text(d,lx,ly,name,34,'#fff4cb')
    if mode in ('id','pam'):
        pic=archive(int(mode=='pam'))
        y=526-pic.height//2+int(42*(1-ease(dt*4)))
        x=(W-pic.width)//2
        d.rectangle((x-7,y-7,x+pic.width+7,y+pic.height+7),fill='#fff2cf')
        im.paste(pic,(x,y))
        d.rounded_rectangle((99,y+pic.height+6,621,y+pic.height+79),8,fill='#13272a')
        text(d,360,y+pic.height+41,'Невеста «Пэм»' if mode=='pam' else 'Майор Уильям Мартин',33)
    if mode in ('cv','correct'):
        d.rounded_rectangle((52,435,658,821),20,fill='#f9f6ea')
        text(d,98,496,'РЕЗЮМЕ',29,'#226d67','lm')
        d.line((97,543,612,543),fill='#adbabc',width=2)
        text(d,350,600,'Готовность к переезду',39,'#273840')
        d.rounded_rectangle((91,663,615,780),15,outline='#278578',width=4)
        answer='Ногами вперёд' if mode=='correct' else 'Да'
        count=min(len(answer),int(dt*19)+1)
        text(d,353,718,answer[:count],46,'#1f393c')
    if mode=='debt':
        y=625+int(55*(1-ease(dt*6)))
        d.rounded_rectangle((57,y,661,y+144),13,fill='#fcf1d6')
        text(d,359,y+43,'Долг перед банком',32,'#362a24')
        text(d,359,y+99,'79 £  19 шилл.  2 пенса',37,'#90281f')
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
target='SNG_050_MINCEMEAT_RU.mp4'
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
