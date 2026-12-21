"""Upgrade an unpublished illustrated episode without changing the story or upload order."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import loop_queue as q
from .check import check, VERSION


def rebuild():
    from .pipeline import verify
    from daylight import setpiece
    import numpy as np
    state=q.load()
    old=state['ready'][0]
    if state['pending'] or old['format']!='illustrated-1':
        raise ValueError('Unexpected migration')
    src=Path('delivery')
    check(old,src,legacy=True)
    story=json.loads((src/'story.json').read_text())
    story['format']=VERSION
    dst=Path('render')
    dst.mkdir(exist_ok=True)
    for i in range(4):
        setpiece(story['rooms'][i%2],4 if i>=2 else .27).resize((780,1387)).save(dst/f'bg{i}.png')
    # The original final mix is the clock. Do not re-synthesize or change any dialogue.
    audio=subprocess.check_output(['ffmpeg','-v','error','-i',str(src/'short.mp4'),'-vn',
        '-ac','1','-ar','24000','-f','f32le','-'])
    size=story['frames']*800
    a=np.frombuffer(audio,'<f4')[:size]
    if abs(size-len(a))>2400 or not np.isfinite(a).all():raise ValueError('Missing audio')
    levels=np.sqrt(np.mean(np.pad(a,(0,size-len(a))).reshape(-1,800)**2,axis=1))
    (dst/'levels.json').write_text(json.dumps(np.clip(levels/max(.02,np.percentile(levels,92)),0,1).tolist()))
    (dst/'story.json').write_text(json.dumps(story,indent=2))
    subprocess.run(['bash','cinema/encode.sh',str(story['frames']),'remaster'],check=True)
    verify(dst/'short.mp4',story)
    item={k:v for k,v in old.items() if k not in ('run','artifact','created')}
    item.update(format=VERSION,sha256=q.checksum(dst/'short.mp4'))
    (dst/'item.json').write_text(json.dumps(item,indent=2))
    check(item,dst)


def replace():
    state=q.load()
    old=state['ready'][0]
    item=json.loads(Path('render/item.json').read_text())
    check(item,'render')
    if (state['pending'] or old['format']!='illustrated-1' or
        str(old['artifact'])!=os.environ['OLD_ARTIFACT'] or
        any(old[k]!=item[k] for k in ('n','voice','metadata','topic','logline'))):
        raise ValueError('Refusing to change a different episode')
    item.update(artifact=int(os.environ['ARTIFACT']),run=int(os.environ['GITHUB_RUN_ID']),
                created=q.utc().isoformat())
    state['ready'][0]=item
    q.save(state)
    shutil.copytree('render','delivery',dirs_exist_ok=True)
    check(item,'delivery')


if __name__=='__main__':
    import sys
    {'rebuild':rebuild,'replace':replace}[sys.argv[1]]()
