from pathlib import Path
import json,numpy as np,soundfile as sf,torch
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(3)
p=Path('/workspace/yog27v3')
modelroot=Path('/workspace/voice_sample/v4')
m=Qwen3TTSModel.from_pretrained(str(modelroot/'model'),device_map='cpu',dtype=torch.bfloat16,attn_implementation='sdpa')
script=json.loads((p/'ru.json').read_text())[3]['script']
x,s=sf.read(p/'ru3.wav',dtype='float32')
lead=m.create_voice_clone_prompt(ref_audio=(x[:round(5.13*s)],s),ref_text=' '.join(script[:11]))
series=m.create_voice_clone_prompt(ref_audio=sf.read(modelroot/'ref.wav',dtype='float32'),ref_text='НАСА отправило аппарат к Марсу и потеряло его из-за единиц измерения. Не пришельцы, не чёрная дыра, а ёбаная путаница в числах.')
for seed,prompt in [(127,lead),(455,series),(723,lead),(189,series)]:
 torch.manual_seed(seed)
 w,sr=m.generate_voice_clone(text=' '.join(script),language='Russian',voice_clone_prompt=prompt,temperature=.56,top_p=.86,max_new_tokens=245)
 dest=Path(f'take{seed}.wav')
 sf.write('pending.wav',w[0],sr);Path('pending.wav').replace(dest)
 print(dest, len(w[0])/sr,flush=True)
