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
 [(0,18,'open'),(5,8,'sky'),(8,9,'scan'),(16,6,'snap')],
 [(0,10,'date'),(4,28,'pilot'),(8,11,'jets'),(11,14,'rise'),(14,19,'group')],
 [(0,0,'hero'),(7,1,'smoke'),(14,2,'boss')],
 [(0,12,'plaque'),(8,12,'quote'),(12,13,'obit'),(16,13,'strip')],
 [(0,11,'blast'),(2,22,'cheer'),(5,9,'reverse'),(11,6,'lens')],
 [(0,3,'reveal'),(7,3,'cut'),(10,4,'case'),(14,5,'cap'),(17,8,'fire'),(21,5,'smile')],
 [(0,12,'sign'),(4,7,'brush'),(7,3,'snap'),(9,9,'scan'),(14,12,'final')]]
audio=[];captions=[];shots=[];plan=[]
for i,b in enumerate(blocks):
    sr,x=wavfile.read(f'ru{i}.wav')
    start=sum(map(len,audio))/sr
    plan.append((start,i))
    voice=x.astype(float)
    level=np.sqrt(np.mean(voice**2))
    audio.extend([voice*np.clip(3730/level,.83,1.19),np.zeros(round(sr*(.12 if i<6 else .52)))])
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
from PIL import ImageSequence,ImageEnhance
gif=[a.convert('RGB') for a in ImageSequence.Iterator(Image.open('ar02.gif'))]
def img(s):return Image.open(s).convert('RGB')
sky=img('ar00.jpg')
arc=img('ar08.jpg')
group=img('group.jpg')
n=group.width
sign=group.crop(tuple(round(i*n/500) for i in [327,188,440,270]))
jet=img('ar05.jpg')
def film(i):return img('frames/%04d.jpg'%i)
gold='#ffcb61'
def paint(k,mode,dt):
    u=ease(dt/2.85)
    def crop(a,w=W,h=H,c=.5,v=.5,z=1):
        x,y=a.size;ww=min(x,y*w/h)/z;hh=ww*h/w
        l=(x-ww)*c;t=(y-hh)*v
        return a.resize((w,h),Image.Resampling.BILINEAR,box=(max(0,l),max(0,t),min(x,l+ww),min(y,t+hh)))
    def split(a,b,top=350,bt=710,c=.5,c2=.5,v=.5):
        im=Image.new('RGB',(W,H),'#141820')
        im.paste(crop(a,W,top,c), (0,0))
        im.paste(crop(b,W,bt,c2,v),(0,top+5))
        im.paste(crop(a,W,H-top-bt-10,c,.93),(0,top+bt+10))
        return im
    if k<8:
        im=crop(photos[k],c={2:.24,3:.75,5:.45}.get(k,.5),z=1.22 if mode in ('cut','smile') else 1+.054*u)
    if mode=='open':
        im=split(jet,film(478+min(49,int(dt*21))),250,706,.5,.22)
    if mode in ('sky','fire'):
        im=crop(sky,z=1+.18*u)
    if mode=='scan':
        im=crop(arc,c=.02+.96*u,v=.12,z=1.09)
    if mode=='date':
        im=split(film(693+min(59,int(dt*23))),img('ar03.jpg'),550,650)
    if mode=='pilot':im=crop(film(334+min(63,int(dt*23))),c=.71)
    if mode=='jets':
        im=split(gif[min(48,int(dt*29))],img('ar04.jpg'),405,580)
    if mode=='rise':im=crop(img('ar01.jpg'),z=1+.09*u)
    if mode=='group':im=split(img('ar06.jpg'),arc,310,663,.45,.46,.17)
    if mode=='plaque':
        im=split(arc,gif[55+min(78,int(dt*24))],385,464,.45,.60)
    if mode=='full':im=crop(photos[7],z=1+.19*u,c=.28)
    if mode in ('sign','quote','final'):
        im=split(group if mode!='final' else photos[6],sign,347,527)
        d=ImageDraw.Draw(im)
        if mode!='sign':
            ang=360*ease(dt/.45)
            d.arc((225,684,457,875),-100,-100+ang,fill='#d44225',width=9)
    if mode=='obit':
        im=crop(film(503),c=.25+.5*u,z=1.21)
        im=ImageOps.colorize(im.convert('L'),'#121820','#f6e4c1')
    if mode=='strip':
        im=Image.new('RGB',(W,H),'#161818')
        d=ImageDraw.Draw(im)
        step=int(603*ease(dt/.48))
        for j,ix in enumerate([495,520,570,592]):
            y=j*603-350-step
            if -595<y<H:
                f=ImageOps.colorize(film(ix).convert('L'),'#11151a','#fce6b8')
                im.paste(crop(f,624,580,.33),(48,y))
        for x in [9,682]:
            for y in range(-58+step%60,1280,60):
                d.rounded_rectangle((x,y,x+28,y+33),5,fill='#e5d6b7')
    if mode=='blast':
        im=crop(gif[190+min(60,int(dt*24))])
    if mode=='cheer':
        im=split(img('ar01.jpg'),film(531+min(78,int(dt*24))),334,664)
    if mode=='reverse':
        im=split(jet,film(519-min(40,int(dt*23))),250,706,.5,.22)
    im.paste((8,12,18),(0,0,W,H),shade)
    d=ImageDraw.Draw(im)
    if mode=='date':
        d.rounded_rectangle((85,466,635,567),14,fill='#121c23')
        text(d,360,514,'НЕВАДА   /   19.07.1957',40,gold)
    if mode in ('reverse','lens','snap'):
        for x,xs in [(56,1),(664,-1)]:
            for y,ys in [(180,1),(868,-1)]:
                d.line([(x+xs*55,y),(x,y),(x,y+ys*55)],fill='white',width=4)
        d.ellipse((83,206,106,229),fill='#f04425')
    if mode=='blast':
        im=Image.blend(im,Image.new('RGB',im.size,'#fff7df'),max(0,.82-5*dt))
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
target='SNG_051_JOHN_RU.mp4'
cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-i','mix.wav','-vf','scale=1080:1920:flags=lanczos','-filter_threads','2','-af','loudnorm=I=-16:TP=-1.6:LRA=9,aresample=48000','-c:v','libx264','-threads','3','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-t',str(round(duration*fps)/fps),'-movflags','+faststart',target]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
prev=None
for frame in range(round(duration*fps)):
    t=frame/fps
    st,k,mode=next(q for q in reversed(shots) if q[0]<=t)
    cap=next(q[1] for q in reversed(captions) if q[0]<=t)
    stamp=(st,cap,frame)
    if stamp!=prev:
        pic=paint(k,mode,t-st)
        caption(pic,cap)
        rgb=pic.tobytes()
        prev=stamp
    p.stdin.write(rgb)
p.stdin.close()
assert p.wait()==0
