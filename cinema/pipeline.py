"""Local-only speech and compositing. Never request a paid voice or image."""
from pathlib import Path
import subprocess, json, shutil
import numpy as np
import loop_queue as q
from loop_resume import draft
from stick_studio import reserve, description
from daylight import setpiece
from . import story as script, audio
OUT=Path("render")

def verify(path,story):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
    v,a=data['streams']
    if ((v['width'],v['height'],v['codec_name'],a['codec_name'],v['r_frame_rate'])!=(1080,1920,'h264','aac','30/1')
        or int(v['nb_frames'])!=story['frames'] or abs(float(a['duration'])-float(v['duration']))>.1
        or not 38<=float(v['duration'])<=59):
        raise RuntimeError('Bad master')
    check=subprocess.run(['ffmpeg','-xerror','-hide_banner','-nostats','-i',str(path),
        '-vf','scale=256:-2,blackdetect=d=0.35:pix_th=0.06,freezedetect=n=-65dB:d=1.5',
        '-af','silencedetect=noise=-50dB:d=0.9,volumedetect','-f','null','-'],capture_output=True,text=True)
    if check.returncode or any(k in check.stderr for k in ('black_start:', 'freeze_start:', 'silence_start:')):
        raise RuntimeError('Playback QC: '+check.stderr[-1500:])
    print('QC passed:',v['nb_frames'],'frames;',v['duration'],'seconds at 1080x1920.')
    for row in check.stderr.splitlines():
        if 'volume:' in row: print(row)

def render(story,raw=None):
    if OUT.exists():shutil.rmtree(OUT)
    OUT.mkdir()
    tracks=audio.record(story) if raw is None else raw
    levels=audio.mix(story,tracks,OUT/'master.wav')
    if len(levels)!=story['frames']:raise ValueError("Mismatched voice timing")
    for s in story['shots']:
        if ' '.join(' '.join(g[1] for g in s['caps']).split())!=' '.join(s['line'].split()):
            raise ValueError('Caption mismatch')
    for i in range(4):
        im=setpiece(story['rooms'][i%2],4 if i>=2 else .27).resize((780,1387))
        if np.std(im)<16: raise ValueError('Missing illustrated background')
        im.save(OUT/f'bg{i}.png')
    (OUT/'levels.json').write_text(json.dumps(levels))
    (OUT/'story.json').write_text(json.dumps(story,indent=2))
    subprocess.run(['bash','cinema/encode.sh',str(story['frames'])],check=True)
    verify(OUT/'short.mp4',story)
    n=story['n']
    desc=description(story,n).replace('Fictional story with AI-generated voices.', 'Original animated fiction. Narrated with Kokoro AI.')
    item=dict(n=n,topic=q.topic(n),metadata=dict(title=story['title'],description=desc,synthetic=True),
              logline=story['logline'],sha256=q.checksum(OUT/'short.mp4'),format=script.VERSION,voice='kokoro-local')
    (OUT/'item.json').write_text(json.dumps(item,indent=2))
    print('Finished',item['metadata']['title'],item['sha256'])

def produce():
    state=q.load()
    if state['pending'] or len(state['ready'])>=q.TARGET:raise RuntimeError('Queue unavailable')
    n=state['next']
    if script.authored(n):
        # No network request or paid script reservation for an authored episode.
        story=script.write(state)
    else:
        def generate(_):
            reserve(state)
            return script.write(state)
        story=draft(dict(state,next=script.VERSION+'-'+str(n)),generate)
    if story['n']!=n or story['topic']!=q.topic(n) or story['format']!=script.VERSION:
        raise ValueError("Unexpected script")
    render(story)

