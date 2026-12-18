"""Local speech and animated ink cutouts. No hosted media APIs."""
from functools import lru_cache
import math, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from loop_media import RATE, ff

VOICES = {'nova':'af_sarah','coral':'af_heart','onyx':'am_michael','echo':'am_fenrir'}
@lru_cache(maxsize=1)
def engine():
    try:
        from kokoro_onnx import Kokoro
        return Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
    except Exception as e:
        print('Local Flite fallback:',type(e).__name__)
        return None

def speak(s):
    v=s['voice']
    if engine() is not None:
        try:
            speed=.91 if re.search('slow|whisper|sad|soft',s['delivery'],re.I) else 1.02
            samples,rate=engine().create(s['line'],voice=VOICES[v],speed=speed,lang='en-us')
            if rate==RATE and len(samples)>RATE/4:
                return (np.clip(samples,-1,1)*32767).astype('<i2').tobytes()
        except Exception as e:
            print('Local speech fallback:',type(e).__name__)
    Path('render/dialogue.txt').write_text(s['line'].replace('’',"'").replace('—',', '))
    voice=dict(nova='slt',coral='slt',onyx='rms',echo='awb')[v]
    return ff('-f','lavfi','-i','flite=textfile=render/dialogue.txt:voice='+voice,
              '-ar',RATE,'-ac',1,'-f','s16le','pipe:1')

def animate(story,i,frames,a):
    shot=story['shots'][i]
    context=(shot['line']+' '+shot['visual']).lower()
    warm=story['theme']=='warm'
    ink='#18213a'
    gold='#ffc457'
    paper='#fff3d7'
    colors=dict(nova='#ff7968',coral='#ed93d5',onyx='#55d8c2',echo='#86baff')
    base=Image.new('RGB',(540,960),'#794055' if warm else '#243653')
    d=ImageDraw.Draw(base)
    light='#ffb16b' if warm else '#85b6d7'
    d.rounded_rectangle((34,107,506,565),32,light,ink,8)
    sun=120 if i%2 else 400
    d.ellipse((sun-68,165,sun+68,301),paper)
    for j in range(11):
        x=39+j*42
        y=320+(j*73+i*13)%110
        d.rectangle((x,y,x+41,548),'#ab6462' if warm else '#49688b')
        for k in range(3):
            d.rectangle((x+8,y+9+24*k,x+16,y+20+24*k),gold)
    for x in (172,365):d.line((x,110,x,560),ink,7)
    d.rectangle((0,536,540,960),'#554360')
    d.ellipse((30,624,510,667),'#10172a')
    obj='phone' if re.search('phone|text|call|screen|video',context) else 'ring' if 'ring' in context else 'key' if 'key' in context else 'letter'
    solo=shot.get('on_camera','').lower()=='objects only'
    def frame(t):
        im=base.copy()
        d=ImageDraw.Draw(im)
        def stroke(points,w=8,c=ink):
            d.line(points,c,w,joint='curve')
        def disk(x,y,r,c):
            d.ellipse((x-r,y-r,x+r,y+r),c)
        def actor(v,x,y,u,side,active):
            bob=math.sin(t*5+i)*4
            def pt(h,k):return (int(x+side*u*h),int(y+u*(k+bob)))
            def limb(*p):stroke([pt(*q) for q in p],int(10*u))
            for sign in (-1,1):
                limb((0,91),(sign*22,133),(sign*30,173),(sign*45,173))
            d.rounded_rectangle((*pt(-side*27,20),*pt(side*27,102)),16,colors[v],ink,6)
            reach=math.sin(t*6)*18 if active else 0
            limb((-22,37),(-46,71),(-32,98))
            limb((22,37),(50,63),(77,25+reach if active else 88))
            disk(*pt(77,25+reach if active else 88),8*u,paper)
            disk(*pt(0,-22),61*u,ink)
            disk(*pt(0,-22),55*u,paper)
            for h in (-9,27):
                if (t+i*.3)%2.7<.10:limb((h-4,-26),(h+4,-26))
                else:disk(*pt(h,-26),5*u,ink)
                tilt=5 if warm else -6
                stroke([pt(h-9,-42),pt(h+7,-42+(1 if h>0 else -1)*tilt)],4)
            if active and abs(a[int(t*RATE):int(t*RATE)+960]).max(initial=0)>.02:
                disk(*pt(12,0),u*(4+5*abs(math.sin(t*19))),ink)
            else:stroke([pt(2,0),pt(12,5 if warm else -3),pt(22,0)],4)
        v=shot['voice']
        side=1 if list(VOICES).index(v)%2==0 else -1
        if not solo:
            if i%3==1 and ',' in shot.get('on_camera',''):
                other=next((s['voice'] for s in story['shots'] if s['voice']!=v),v)
                actor(other,270+side*135,446,1.1,-side,False)
            actor(v,270-side*(120 if i%3 else 55)+side*10*math.sin(t*2),419 if i%3 else 420,1.22 if i%3 else 1.70,side,True)
        x=270 if solo else 270+side*130
        y=int((434 if solo else 280)+8*math.sin(3*t))
        r=103 if solo else 44
        disk(x,y,r+12,ink);disk(x,y,r+6,gold)
        if obj=='ring':
            disk(x,y,r*.62,ink);disk(x,y,r*.51,gold);disk(x,y-r*.6,r*.2,paper)
        elif obj=='key':
            disk(x-r*.43,y,r*.35,ink);disk(x-r*.43,y,r*.2,gold)
            stroke([(x-r*.2,y),(x+r*.62,y),(x+r*.62,y+r*.3)],10)
        elif obj=='phone':
            d.rounded_rectangle((x-r*.45,y-r*.78,x+r*.45,y+r*.78),8,ink)
            for j in range(3):stroke([(x-r*.28,y-r*.4+j*r*.33),(x+r*.28,y-r*.4+j*r*.33)],5,paper)
        else:
            d.rectangle((x-r*.78,y-r*.5,x+r*.78,y+r*.5),paper,ink,4)
            stroke([(x-r*.78,y-r*.5),(x,y+r*.1),(x+r*.78,y-r*.5)],4)
        return im.tobytes()
    return b''.join(frame(k/12) for k in range(math.ceil(frames*12/25)+1))
