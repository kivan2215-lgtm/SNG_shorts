"""Render final explanatory sections and a contact-sheet for quality control."""
from pathlib import Path
import sys,subprocess,os
from PIL import Image,ImageDraw
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from studio import frame,SHOTS

def contact():
    size=(216,384)
    out=Image.new('RGB',(size[0]*5,size[1]*2))
    for j,key in enumerate(SHOTS):
        for i,t in enumerate((0,.2,.5,.8,1.)):
            image=frame(key,t,True)
            assert image.mode=='RGB' and image.size==(720,1280)
            out.paste(image.resize(size,Image.Resampling.LANCZOS),(i*216,j*384))
    out.save(here/'contact.jpg',quality=94)
def render(key):
    dst=here/(key+'.mp4')
    temp=dst.with_name(dst.stem+'.partial.mp4')
    n=round(SHOTS[key]*30)
    args=['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','30','-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(temp)]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
        for j in range(n):proc.stdin.write(frame(key,j/(n-1),True).tobytes())
        proc.stdin.close()
        if proc.wait():raise SystemExit('ffmpeg error')
    os.replace(temp,dst)
if __name__=='__main__':
    contact()
    if '--contact-only' not in sys.argv:
        for key in SHOTS:render(key)
