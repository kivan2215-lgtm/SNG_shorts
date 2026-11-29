from pathlib import Path
import sys,json,math,subprocess,functools
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageEnhance
from scipy.io.wavfile import write
from scipy.signal import butter, sosfilt
L=sys.argv[1]; ru=L=='ru'; blocks=json.load(open(L+'.json'))
W,H=720,1280; tau=math.tau
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(n):return ImageFont.truetype(font,n)
pick=lambda a,b:a if ru else b
phrase_blocks = Path(L+"_phrases.txt").read_text().strip().split("\n\n")
from art import draw,animated
from extras import extra, EXTRAS
from revision_art import draw_new, new_keys
from revision_plates import plate_keys,revision_plate
if ru:
 opening=blocks[0]['script']
 when=lambda token:opening.index(token)
 plan=[[(0,'form'),(when('Что'),'claim_blank'),(when('Озеро.'),'claim_first'),(when('Там,'),'claim_second'),(when('анкета'),'claim_jammed'),(when('буксира')-1,'tug')],
       [(0,'map'),(5,'shore'),(9,'mine'),(13,'drill'),(17,'alert'),(21,'seep')],
       [(0,'seep'),(4,'cutaway'),(11,'plumber'),(16,'fisher'),(20,'plumber')],
       [(0,'sinking'),(4,'tug'),(8,'loss'),(12,'barge'),(17,'fork')],
       [(0,'escape'),(2,'headcount'),(4,'report'),(12,'carpet')],
       [(0,'reversal'),(10,'canal'),(13,'falls'),(15,'invoice_drill'),(21,'invoice_planet'),(24,'invoice')],
       [(0,'rise'),(2,'refund'),(5,'fishing'),(10,'bow'),(14,'tug'),(17,'sinking'),(21,'release')]]
else:
 plan=[[(0,'form'),(4,'phone'),(10,'sofa'),(14,'archive')],
       [(0,'map'),(2,'rig_hook'),(6,'mine'),(10,'cross_ready'),(18,'cross_warning')],
       [(0,'seep'),(4,'cutaway'),(11,'vortex'),(15,'bath'),(23,'rating')],
       [(0,'sinking'),(6,'tug'),(8,'loss'),(13,'booking')],
       [(0,'escape'),(3,'headcount'),(7,'drillbrief'),(16,'tug')],
       [(0,'reversal'),(4,'falls'),(10,'canal'),(15,'captain')],
       [(0,'rise'),(3,'refund'),(6,'drill'),(12,'fisher'),(16,'specimen')]]
def stamp(t):
 n=round(100*t);return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
head='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Main,DejaVu Sans,66,&H00FFFFFF,&H00FFFFFF,&H00101518,&H00101518,-1,0,0,0,100,100,0,0,1,5,1,2,85,125,325,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''
shots=[];voice=[];offset=0;sr=48000
for i,b in enumerate(blocks):
 a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'{L}{i}.'+('wav' if ru else 'mp3'),'-ar',str(sr),'-ac','1','-f','f32le','-']),np.float32);  
 # Inspect 10 ms RMS windows before music is mixed in.
 a=a.copy()
 block=480
 levels=np.sqrt(np.mean(np.pad(a,(0,(-len(a))%block)).reshape(-1,block)**2,axis=1))
 quiet=levels<.0045
 bounds=np.where(np.diff(np.r_[False,quiet,False].astype(int)))[0].reshape(-1,2)
 cuts=[]
 for l,r in bounds:
  leading=l==0; trailing=r==len(levels)
  if (r-l)<(28 if leading or trailing else 69):continue
  start=0 if leading else l*block+(6 if trailing else 16)*block
  end=min(len(a),r*block) if trailing else r*block-(7 if leading else 17)*block
  if end>start:cuts.append((start,end))
 ts=[t-sum(max(0,min(t*sr,end)-start) for start,end in cuts)/sr for t in b['times']]
 parts=[];prev=0
 for start,end in cuts:
  part=a[prev:start].copy()
  fade=min(144,len(part))
  if fade:part[-fade:]*=np.linspace(1,0,fade)
  parts.append(part);a[end:end+144]*=np.linspace(0,1,len(a[end:end+144]));prev=end
 parts.append(a[prev:]);a=np.concatenate(parts)
 print(L,i,[(round(l/sr,2),round((r-l)/sr,2)) for l,r in cuts],flush=True)
 if ru:
  a=sosfilt(butter(2,65,fs=sr,btype='highpass',output='sos'),a)
  active=a[np.abs(a)>.018]
  if active.size:
   gain=np.clip(.13/(np.sqrt(np.mean(active*active))+1e-8),.84,1.20)
   a=a*gain
 voice.extend([a,np.zeros(6000)]); words=b['script']
 if i==5:reverse_beat=offset+ts[8 if ru else 3]
 for j,k in plan[i]:shots.append((offset+(ts[j] if j else 0),k))
 j=0
 for phrase in phrase_blocks[i].split('|'):
  end=j+len(phrase.split())
  assert words[j:end]==phrase.split()
  txt=' '.join(words[j:end]); size=60 if len(txt)>31 else 66
  for term in ('озеро','шахту','соль','буксир','одиннадцать','барж','живы','водопад','девять','lake','mine','barges','alive','waterfall','backwards'):
   txt=txt.replace(term,'{\\c&H006DDCFF&}'+term+'{\\r}')
  # Deliver the single-word reply on the actor's cue, not while the question is spoken.
  if ru and i==0 and phrase=='Что пропало? Озеро.':
   delay=max(1,round((ts[j+2]-ts[j])*1000))
   txt='Что пропало? {\\alpha&HFF&\\t('+str(delay)+','+str(delay+1)+',\\alpha&H00&)}Озеро.'
  head+=f'Dialogue: 0,{stamp(offset+ts[j])},{stamp(offset+ts[end])},Main,,0,0,0,,{{\\fs{size}}}{txt}\n';j=end
 assert j==len(words)
 offset+=(len(a)+6000)/sr
Path(L+'.shots.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2));Path(L+'.ass').write_text(head);v=np.concatenate(voice);t=np.arange(len(v))/sr
from mix import score
m=score(len(v),sr,shots,v,ru)
write(L+'mix.wav',sr,np.int16(np.clip(v+m,-.98,.98)*32767))
out='SNG_COMEDY_025_LAKE_PEIGNEUR_'+L.upper()+'_V2.mp4'
cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-i',L+'mix.wav','-vf',f'scale=1080:1920,ass={L}.ass','-af','highpass=f=60,equalizer=f=290:t=q:w=1.1:g=-1,equalizer=f=2900:t=q:w=1:g=1.2,loudnorm=I=-16:TP=-1.5:LRA=10','-c:v','libx264','-threads','2','-preset','veryfast','-crf','24','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',out]
import os
final=out
out=final[:-4]+'.'+str(os.getpid())+ '.mp4'
cmd[-1]=out
p=subprocess.Popen(cmd,stdin=subprocess.PIPE);shots.append((offset,None))
for (a,k),(b,_) in zip(shots,shots[1:]):
 n=round(b*30)-round(a*30)
 if k in ('cutaway','reversal'):
  frames=sorted(Path(k+'_frames').glob('*.jpg'))
  assert len(frames)>=60,'Missing model frames: '+k
  for j in range(n):
   elapsed=j/max(1,n-1)
   if k=='reversal':
    anchor=np.clip((reverse_beat-a)/(b-a),.12,.82)
    elapsed=float(np.interp(elapsed,[0,anchor,1],[0,.67,1]))
   idx=round(elapsed*(len(frames)-1))
   with Image.open(frames[idx]) as img:
    pose=img.convert('RGB')
    from model_captions import annotate
    annotate(pose,k,elapsed,ru)
    p.stdin.write(pose.tobytes())
 elif k in new_keys:
  for j in range(n):p.stdin.write(draw_new(k,j/max(n-1,1),ru).tobytes())
 elif k in plate_keys:
  raw=revision_plate(k).tobytes()
  for j in range(n):p.stdin.write(raw)
 elif k in animated:
  for j in range(n):p.stdin.write(draw(k,j/max(n-1,1),ru).tobytes())
 else:
  raw=(extra(k) if k in EXTRAS else draw(k,1,ru)).tobytes()
  for j in range(n):p.stdin.write(raw)
p.stdin.close();assert p.wait()==0

os.replace(out,final)
