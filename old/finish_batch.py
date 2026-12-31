"""Validate the initial five films. The opening of film three withholds Renee until she arrives."""
from pathlib import Path
import json,sys,subprocess,shutil
import numpy as np
from loop_queue import checksum,topic
from loop_director import subtitle
from loop_media import ff, OUT, run, RATE, FPS

def third(src,story):
    old=Path("prior/short.mp4")
    if checksum(old)!=json.loads(Path("prior/item.json").read_text())["sha256"]:
        raise RuntimeError("Wrong archival footage")
    # Wide chapel, chair detail, Ray's warning, Dana's response, the sealed envelope.
    # Keep the existing dialogue, room tone and score intact.
    assert [round(t*25) for t in story['times'][:5]]==[0,118,213,276,346]
    ff('-i',old,'-vf',"select=eq(n\\,865)",'-frames:v',1,OUT/'wide.png')
    ff('-i',src,'-vf',"select='eq(n,0)+eq(n,213)+eq(n,276)'",'-fps_mode','vfr','-frames:v',3,OUT/'new%d.png')
    a=np.frombuffer(ff('-i',src,'-vn','-ar',RATE,'-ac',1,'-f','f32le','pipe:1'),dtype='<f4')
    pieces=[
        (0,62,'wide',1.02,.48,.51,'Dad reserved an empty chair'),
        (62,118,'new1',1.73,.38,.77,'at his own funeral.'),
        (118,213,'new3',2.55,.801,.215,story['shots'][1]['line']),
        (213,276,'new2',2.09,.24,.252,story['shots'][2]['line']),
        (276,346,'new3',1.68,.621,.67,story['shots'][3]['line'])]
    manifest=[]
    for start,end,name,z,x,y,line in pieces:
        subtitle(line,a[start*960:end*960])
        length=end-start
        filt=(f"scale=2160:3840,zoompan=z='{z}+0.048*on/{length}':x='iw*{x}-iw/(2*zoom)':"
              f"y='ih*{y}-ih/(2*zoom)':d={length}:s=1080x1920:fps=25,setsar=1,ass=render/captions.ass,format=yuv420p")
        ff('-i',OUT/(name+'.png'),'-vf',filt,'-frames:v',length,'-c:v','libx264','-preset','veryfast','-crf',17,'-threads',3,OUT/f'{start}.mp4')
        manifest.append(f"file '{start}.mp4'")
    ff('-i',src,'-an','-vf','trim=start_frame=346,setpts=PTS-STARTPTS,format=yuv420p','-c:v','libx264','-threads',3,'-preset','veryfast','-crf',16,OUT/'rest.mp4')
    manifest.append("file 'rest.mp4'")
    (OUT/'join.txt').write_text('\n'.join(manifest)+'\n')
    ff('-f','concat','-safe',0,'-i',OUT/'join.txt','-i',src,'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',OUT/'short.mp4')
    story['shots'][:4]=[dict(line=x[-1],framing=fr) for x,fr in zip(pieces,['Chapel','Chair','Ray','Dana','Sealed letter'])]
    story['times'].insert(1,62/25)

def main(n):
    source=Path("source")
    film=source/"short.mp4"
    item=json.loads((source/"item.json").read_text())
    story=json.loads((source/"story.json").read_text())
    if item['n']!=n or item['topic']!=topic(n) or item['sha256']!=checksum(film):
        raise RuntimeError("Input does not match its receipt")
    OUT.mkdir(exist_ok=True)
    if n==3:third(film,story)
    else:shutil.copyfile(film,OUT/'short.mp4')
    target=OUT/'short.mp4'
    info=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',target))
    v,a=info['streams']
    if (v['width'],v['height'],v['codec_name'],a['codec_name'])!=(1080,1920,'h264','aac') or abs(float(v['duration'])-float(a['duration']))>.12 or abs(float(v['duration'])-story['times'][-1])>.1:
        raise RuntimeError("Final validation failed")
    item['sha256']=checksum(target)
    (OUT/'story.json').write_text(json.dumps(story,indent=2))
    (OUT/'item.json').write_text(json.dumps(item,indent=2))
    print(n,item['topic'],v['duration'],item['sha256'])
if __name__=='__main__':main(int(sys.argv[1]))
