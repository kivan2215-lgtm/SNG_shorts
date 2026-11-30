from pathlib import Path
import json,subprocess,sys
from PIL import Image,ImageDraw
lang=sys.argv[1]
s=json.loads(Path(lang+'.shots.json').read_text())
w=128;h=228;pad=17
out=Image.new('RGB',(8*w,((len(s)+7)//8)*(h+pad)),(27,29,30));d=ImageDraw.Draw(out)
for i,sc in enumerate(s):
 t=sc['start']+(sc['end']-sc['start'])*.62
 cmd=['ffmpeg','-loglevel','error','-ss',str(t),'-i',f'SNG_COMEDY_027_CHESS_YOGURT_{lang.upper()}_V{3 if lang=="ru" else 2}.mp4','-frames:v','1','-vf',f'scale={w}:{h}','-f','rawvideo','-pix_fmt','rgb24','-']
 raw=subprocess.check_output(cmd);im=Image.frombytes('RGB',(w,h),raw)
 x,y=(i%8)*w,(i//8)*(h+pad)
 out.paste(im,(x,y));d.text((x+3,y+h+1),f"{t:.1f} {sc['key']}",fill='#eee5cc')
out.save('/tmp/yog27-v2-final-'+lang+'.jpg',quality=90)
