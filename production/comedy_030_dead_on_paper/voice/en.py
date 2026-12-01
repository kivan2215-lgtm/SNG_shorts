import asyncio, os, ssl, json, sys
from pathlib import Path
import edge_tts
from edge_tts import communicate
ca=os.environ.get('SSL_CERT_FILE') or os.environ.get('CODEX_PROXY_CERT') or '/etc/ssl/certs/ca-certificates.crt'
if hasattr(communicate,'_SSL_CTX'): communicate._SSL_CTX.load_verify_locations(cafile=ca)
old=ssl.create_default_context
def trusted(*args,**kwargs):
    c=old(*args,**kwargs)
    c.load_verify_locations(cafile=ca)
    return c
ssl.create_default_context=trusted
async def synth(i,t):
    for attempt in range(5):
        try:
            c=edge_tts.Communicate(t,'en-US-GuyNeural',rate='+2%',boundary='WordBoundary',proxy=os.environ.get('HTTPS_PROXY'))
            await c.save(f'en{i}.part.mp3',f'voice/en{i}.jsonl')
            Path(f'en{i}.part.mp3').replace(f'en{i}.mp3')
            print(i,Path(f'en{i}.mp3').stat().st_size,flush=True)
            return
        except Exception as e:
            print(str(e)[:240],flush=True)
            await asyncio.sleep(1+attempt*2)
    raise RuntimeError(i)
async def main():
    for i,t in enumerate(Path('en.txt').read_text().strip().split('\n\n')):
        if len(sys.argv)==1 or str(i) in sys.argv[1:]:await synth(i,t)
asyncio.run(main())
