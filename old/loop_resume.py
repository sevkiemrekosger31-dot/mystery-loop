"""Only cache unfinished creative assets, never tokens, uploads or production state."""
import hashlib
import json
from pathlib import Path

PARTIAL = Path("unfinished_film")

def key(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()[:24]

def fetch(path,generate):
    if path.is_file() and path.stat().st_size:
        print("Resuming",path.name,flush=True)
        return path.read_bytes()
    data=generate()
    if not isinstance(data,bytes) or not data:
        raise ValueError("Empty asset")
    path.parent.mkdir(exist_ok=True,parents=True)
    temp=path.with_suffix(".tmp")
    temp.write_bytes(data)
    temp.replace(path)
    return data

def draft(state,generate):
    folder=PARTIAL/str(state['next'])
    signature=key([state['next'],[s['logline'] for s in (state['published']+state['ready'])[-10:]]])
    return json.loads(fetch(folder/(signature+'.json'),lambda:json.dumps(generate(state)).encode()))

def asset(n,sig,kind,generate):
    if kind not in ('pcm','png'):
        raise ValueError('Unsupported media')
    return fetch(PARTIAL/str(n)/(key(sig)+'.'+kind),generate)
