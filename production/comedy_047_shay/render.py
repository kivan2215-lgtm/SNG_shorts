from pathlib import Path
from functools import lru_cache
import json, subprocess, math
import numpy as np
from scipy.signal import butter,sosfilt
from PIL import Image,ImageOps,ImageFont,ImageDraw
from scipy.io import wavfile
from music import mix

blocks=json.load(open('ru.json'))
phrases=Path('phrases.txt').read_text().splitlines()
# Words starting the cuts, picture number, timed graphic or camera setup.
layout=[
 [(0,0,''),(5,1,''),(9,2,''),(13,3,'')],
 [(0,13,''),(9,12,''),(17,5,'')],
 [(0,4,''),(3,13,''),(5,5,'knock'),(9,6,'')],
 [(0,1,'look'),(3,14,''),(9,0,'look'),(12,14,'look')],
 [(0,7,''),(8,2,'look'),(17,15,'')],
 [(0,0,''),(3,8,''),(8,9,''),(13,10,'knock'),(19,11,'')]
]
audio=[];captions=[];shots=[];plan=[]
for i,b in enumerate(blocks):
    sr,x=wavfile.read(f'ru{i}.wav')
    start=sum(map(len,audio))/sr
    plan.append((start,i))
    voice=x.astype(float)
    # A little bandwidth reduction and a short room reflection distinguish the playback.
    if i in (2,5):
        beg,end=((9,len(b['script'])) if i==2 else (13,19))
        l,r=[int(sr*b['times'][idx]) for idx in (beg,end)]
        src=voice[l:r].copy()
        wet=sosfilt(butter(2,[220,3200],fs=sr,btype='bandpass',output='sos'),src)
        delay=round(sr*.057)
        wet[delay:]+=.16*wet[:-delay]
        wet*=min(1.5,np.sqrt(np.mean(src**2)/(np.mean(wet**2)+1)))
        q=np.minimum(1,np.minimum(np.arange(len(wet))/250,np.arange(len(wet))[::-1]/250))*.68
        voice[l:r]=(1-q)*src+q*wet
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
def fares(im,mode,dt):
    d=ImageDraw.Draw(im)
    colors=['#fbc267','#81e0ce','#ff886a']
    nums=['2 000 000 ¥','1 000 000 ¥','100 000 ¥']
    if mode=='amounts':
        im.paste((10,24,30),(0,0,W,H),Image.new('L',(W,H),153))
        for j,(name,amount,fraction) in enumerate(zip(['Первому','Второму','Пятому'],nums,[1,.5,.05])):
            y=322+j*156
            text(d,61,y,name,37,anchor='lm')
            text(d,645,y,amount,38,colors[j],'rm')
            d.rounded_rectangle((64,y+44,644,y+65),9,fill='#454e50')
            dx=int(580*fraction*ease((dt-.18*j)/.36))
            if dx>1:d.rounded_rectangle((64,y+44,64+dx,y+65),min(9,dx//2),fill=colors[j])
        if dt>.94:text(d,350,807,'В 20 раз меньше',42,'#ffcc79')
    else:
        j={'cash1':0,'cash2':1,'cash5':2}[mode]
        y=int(733+(1-ease(dt/.23))*52)
        d.rounded_rectangle((55,y,647,y+103),20,fill='#11272a')
        text(d,84,y+50,['Первому','Второму','Пятому'][j],31,anchor='lm')
        text(d,616,y+50,nums[j],43,colors[j],'rm')
def paint(k,mode,dt):
    im=plate(k,mode=='look').copy()
    im.paste((8,12,18),(0,0,W,H),shade)
    d=ImageDraw.Draw(im)
    if mode.startswith('cash') or mode=='amounts':fares(im,mode,dt)
    elif mode=='message':
        y=int(685+50*(1-ease(dt/.21)))
        d.rounded_rectangle((62,y,650,y+158),26,fill='#163548')
        text(d,96,y+44,'Рабочий чат',30,'#92d4ff','lm')
        text(d,96,y+105,'Игорь отправил фото',37,anchor='lm')
        if dt>.82:
            d.rounded_rectangle((430,y+133,625,y+199),27,fill='#386181')
            text(d,528,y+166,'Принято',31)
    elif mode=='count':
        for j in range(5):
            if dt<.1+.21*j:continue
            x=133+j*111
            d.ellipse((x-38,734,x+38,810),fill='#15363d',outline='#ffbe66',width=3)
            text(d,x,771,str(j+1),38)
    elif mode in ('snap','end'):
        for x,dx in ((62,1),(647,-1)):
            for y,dy in ((146,1),(833,-1)):
                d.line([(x+dx*52,y),(x,y),(x,y+dy*52)],width=5,fill='#fffcde')
        if dt<.13:im=Image.blend(im,Image.new('RGB',im.size,'#fff9dd'),.49*(1-dt/.13))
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
target='SNG_047_SHAY_RU.mp4'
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
