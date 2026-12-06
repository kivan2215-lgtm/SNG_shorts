"""Remove the isolated non-speech sound following the island name in the approved master."""
from pathlib import Path
import json, subprocess
src=Path('../pig37')
before,after=279,349
delta=(after-before)/30
original='SNG_COMEDY_037_PIG_WAR_RU.mp4'
out=original.replace('.mp4','_V2.mp4')
for suffix in ['shots','cues']:
 rows=json.loads((src/f'ru.{suffix}.json').read_text())
 for row in rows:
  for k in ('start','end'):
   t=row[k]
   assert not before/30<t<after/30
   row[k]=t-delta if t>=after/30 else t
 Path(f'ru.{suffix}.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
# Keep a 12 ms audio-only blend under the static archive image.
f=(f"[0:v]select='not(between(n,{before},{after-1}))',setpts=N/(30*TB)[v];"
   f"[0:a]asplit[a][b];[a]atrim=end_sample={before*1600+576},asetpts=PTS-STARTPTS[pre];"
   f"[b]atrim=start_sample={after*1600},asetpts=PTS-STARTPTS[post];"
   "[pre][post]acrossfade=ns=576:c1=tri:c2=tri[aout]")
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-i',str(src/original),'-filter_complex',f,'-map','[v]','-map','[aout]','-c:v','libx264','-threads','3','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
