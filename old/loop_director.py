"""Microdrama editor: one spoken beat per shot, evidence inserts and timed sound design."""
import io, json, math, re, shutil, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from loop_queue import topic, checksum
from loop_resume import asset
from loop_media import OUT, RATE, FPS, run, ff, speak, photo

EFFECTS = 'none cut sweep key wood replay pulse paper ping glass shutter bright tap slide pen'.split()

def validate(s):
    shots=s['shots']
    if not 12<=len(shots)<=16 or s['theme'] not in ['warm','tension']:
        raise ValueError("Need 12-16 separate beats and a tone")
    if len({x['voice'] for x in shots})<2:
        raise ValueError("Dialogue required")
    if not 94<=sum(len(x['line'].split()) for x in shots)<=134:
        raise ValueError("Narration needs 94-134 words")
    for k,limit in [('title',90),('logline',500),('cast',1500)]:
        if not isinstance(s[k],str) or not 1<len(s[k])<=limit or re.search(r'[<>\x00-\x1f]',s[k]):
            raise ValueError('Bad '+k)
    for i,x in enumerate(shots):
        if x['voice'] not in ['nova','coral','onyx','echo'] or x['fx'] not in EFFECTS:
            raise ValueError("Unsupported voice or effect")
        if not 2<=len(x['line'].split())<=16:
            raise ValueError(f"Shot {i+1} needs 2-16 words")
        if not isinstance(x['proof'],list) or len(x['proof']) not in (0,3):
            raise ValueError("Proof needs [] or three short strings")
        if not all(isinstance(t,str) and t.strip() and len(t)<=36 for t in x['proof']):
            raise ValueError("Short evidence only")
        for k,maxlen in [('line',140),('visual',1200),('delivery',200)]:
            if not 1<=len(x[k])<=maxlen or re.search(r'[{}<>\x00-\x1f\\]',x[k]):
                raise ValueError('Bad '+k)

def evidence(info):
    layer=Image.new('RGBA',(1080,1920))
    d=ImageDraw.Draw(layer)
    d.rounded_rectangle((86,740,946,1082),38,fill=(10,16,24,238),outline='#938572',width=2)
    d.rounded_rectangle((132,793,151,812),9,fill='#f6bb7c')
    for j,(text,y,size,fill) in enumerate(zip(info,(802,897,993),(33,68,51),('#f8c289','white','#d5e1ec'))):
        fontfile='/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if j!=2 else '')+'.ttf'
        width=704 if j==0 else 760
        while True:
            f=ImageFont.truetype(fontfile,size)
            if d.textlength(text,font=f)<width or size<=21:break
            size-=2
        d.text((174 if not j else 130,y),text,fill,font=f,anchor='lm')
    layer.save(OUT/'proof.png')

def words(line,a):
    # Group at punctuation. Snap internal boundaries to low-energy moments in the real voice.
    phrases=[]; current=[]
    for w in line.split():
        if current and (len(current)==4 or len(' '.join(current+[w]))>20 or
            (len(current)>1 and current[-1][-1] in ',.!?')):
            phrases.append(current);current=[]
        current.append(w)
    if len(current)==1 and phrases and len(phrases[-1])>=3:
        current.insert(0,phrases[-1].pop())
    phrases.append(current)
    weights=[sum(len(w)+3+3*(w[-1] in '.,?!') for w in group) for group in phrases]
    step=RATE//100
    energy=np.sqrt((a[:len(a)//step*step].reshape(-1,step)**2).mean(axis=1)+1e-12)
    energy=np.convolve(energy,np.ones(6)/6,mode='same')
    ends=[0]
    for i in range(1,len(weights)):
        goal=len(energy)*sum(weights[:i])/sum(weights)
        radius=min(26,len(energy)/len(weights)*.4)
        candidates=np.arange(max(ends[-1]+18,int(goal-radius)),int(goal+radius))
        if len(candidates) and candidates[-1]<len(energy):
            loss=energy[candidates]+.05*((candidates-goal)/radius)**2
            pos=int(candidates[loss.argmin()])
        else:pos=round(goal)
        ends.append(max(ends[-1]+1,pos))
    ends.append(len(energy)+6)
    return list(zip(ends,ends[1:],phrases))

def subtitle(line,a):
    def stamp(c):return f"0:{c//6000:02}:{(c//100)%60:02}.{c%100:02}"
    rows=["[Script Info]","ScriptType: v4.00+","PlayResX: 1080","PlayResY: 1920","WrapStyle: 0",
        "[V4+ Styles]","Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
        "Style: Talk,DejaVu Sans,76,&H00FFFFFF,&H00FFFFFF,&H00101018,&H60000000,-1,0,0,0,100,100,0,0,1,5,3,2,80,154,485,1",
        "[Events]","Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for start,end,group in words(line,a):
        text=' '.join(group[:-1])+(' ' if len(group)>1 else '')+r'{\c&H7FCAFF&}'+group[-1]
        rows.append(f'Dialogue: 0,{stamp(start)},{stamp(end)},Talk,,0,0,0,,'+r'{\fad(30,35)}'+text)
    (OUT/'captions.ass').write_text('\n'.join(rows)+'\n')

def sound(story,times,n,voice):
    rng=np.random.default_rng(492+n)
    score=np.zeros(len(voice))
    fx=np.zeros(len(voice))
    def note(track,start,hz,amp,span,attack=.01,sweep=0,noise=False):
        off=round(start*RATE)
        count=min(round(span*RATE),len(track)-off)
        if off<0 or count<=0:return
        t=np.arange(count)/RATE
        wavelet=rng.normal(0,1,count) if noise else np.sin(2*np.pi*(hz*t+.5*sweep*t*t))
        track[off:off+count]+=amp*wavelet*np.minimum(1,t/attack)*np.exp(-4.5*t/span)*np.minimum(1,300*(span-t))
    warm=story['theme']=='warm'
    root=2**(((n*3)%7-3)/12)*110
    chords=([0,4,7,11],[5,9,12,16],[9,12,16,19],[7,11,14,17]) if warm else ([0,3,7,14],[8,12,15,19],[5,8,12,17],[7,10,14,17])
    tempo=(.71 if warm else .57)+.018*(n%4)
    for i,t in enumerate(np.arange(0,times[-1],tempo)):
        ch=chords[(i//6)%4]
        if i%6==0:
            note(score,t,root*2**(ch[0]/12-1),.039,tempo*9,.13)
            for degree in ch[1:]:
                note(score,t,root*2**(degree/12),.017,tempo*8,.45)
        if i%3!=1:
            freq=2*root*2**(ch[[0,1,2,1,3,2][i%6]]/12)
            note(score,t,freq,.031,2.3,.009)
            note(score,t+.017,freq*2.002,.007,1.35)
            note(score,t+.225,freq,.005,1.5)
        if not warm:note(score,t,65,.043,.32,.01,-65)
    for i,shot in enumerate(story['shots']):
        start=times[i];kind=shot['fx']
        def f(freq,amp,d,delta=0,**kw):note(fx,start+delta,freq,amp,d,**kw)
        if kind in ('cut','replay','bright'):
            x=max(0,int((start-.24)*RATE));y=min(len(score),int((start+.8)*RATE))
            score[x:y]*=np.interp(np.arange(y-x),[0,1800,y-x-2800,y-x],[1,.02,.02,1])
        if kind=='cut':f(76,.079,.6,sweep=-52)
        if kind=='pulse':
            for dt in [0,.29]:f(72,.12,.34,dt,sweep=-75)
        if kind=='replay':
            for dt in [0,.11]:f(990,.045,.1,dt)
        if kind=='bright':
            for j,k in enumerate([0,4,7,12]):f(root*2**(k/12+1),.036,1.45,.092*j)
        if kind in ['key','glass','ping']:
            pitches={'key':[2670,4290,6300],'glass':[1215,2438,3530],'ping':[660,988,1320]}[kind]
            for j,k in enumerate(pitches):
                f(k,.046/(j+1),.41 if kind=='key' else .87,.01*j if kind!='ping' else j*.092,attack=.002)
            if kind=='key':
                f(220,.07,.13);f(2770,.043,.23,.085);f(3500,.034,.15,.169)
        if kind in ['wood','tap','shutter']:
            for dt in ([0,.085,.15] if kind=='shutter' else [0,.072]):
                f(150 if kind=='wood' else 480,.065,.13,dt,attack=.001,sweep=-390)
                f(0,.038,.08,dt,noise=True,attack=.001)
        if kind in ['pen','paper','sweep','slide']:
            for dt in ([0,.12,.29] if kind in ['pen','paper'] else [0]):
                f(0,.021,.42 if kind in ['paper','pen'] else .88,dt,noise=True,attack=.04 if kind in ['paper','pen'] else .17)
    if 'beat' in story['shots'][0]:
        # Give the discovery room before the answer. Resolve the minor
        # ostinato into a different motif once we see the consequence.
        pivot=times[9] if n==13 else times[10]
        quiet=times[3] if n==13 else times[6]
        at=np.arange(len(score))/RATE
        score*=np.interp(at,[0,quiet-.28,quiet,quiet+.63,quiet+1.25,pivot-.28,pivot],
                        [.68,.68,.04,.04,.67,.67,0])
        for j,start in enumerate(np.arange(pivot,times[-1],.43)):
            degree=[0,7,12,16,14,7,12,19][j%8]
            note(score,start,root*2**(degree/12),.028,2.1,.025)
            if j%4==0:note(score,start,root*.5,.028,2.4,.06)
        if n==13:
            # Projector motor and a brief scatter of handclaps at the reveal.
            for tick in np.arange(pivot+.32,times[10],1/18):
                note(fx,tick,119,.014,.049,.002,-300)
                note(fx,tick,0,.004,.028,.001,noise=True)
            for dt in rng.uniform(0,1.15,55):
                note(fx,times[10]-.6+dt,0,.011,.078,.002,noise=True)
    score[-RATE:]*=np.linspace(1,0,RATE)
    return np.clip(score+fx+voice,-.98,.98)

def trim(raw):
    a=np.frombuffer(raw,dtype='<i2').astype(float)/32768
    hot=np.flatnonzero(abs(a)>.01)
    if len(hot)<100 or not .25<=len(a)/RATE<=14:raise ValueError("Unexpected voice length")
    return a[max(0,hot[0]-1100):hot[-1]+2200]

def synth(story,fixture,n=None):
    cache={}; tracks=[]; gaps=[]
    for i,s in enumerate(story['shots']):
        key=(s['line'],s['voice'])
        if key not in cache:
            if fixture:
                t=np.arange(round(RATE*len(s['line'].split())*.38))/RATE
                a=.17*np.sin(2*np.pi*270*t)
            else:
                def record():
                    raw=speak(s)
                    trim(raw)
                    return raw
                a=trim(asset(n,[key,s['delivery']],'pcm',record))
            cache[key]=a
        a=cache[key]
        if s['fx']=='replay':
            a=np.diff(a,prepend=0);a=a/(max(abs(a))+.001)*.6
        tracks.append(a)
        gaps.append(.72 if i==len(story['shots'])-1 else .39 if story['shots'][i+1]['fx'] in ['cut','replay','bright'] else .13)
    total=sum(map(len,tracks))/RATE
    if story['shots'][0].get('stick'):
        gaps=[.76 if i==len(gaps)-1 else .34 if s['mood']=='sad' else .26 if s['mood']=='whisper' else .21 if s['line'].endswith('?') else .10 for i,s in enumerate(story['shots'])]
    if 'beat' in story['shots'][0]:
        gaps=[.11 if s['mood'] in ('tense','curious') else .17 for s in story['shots']]
        gaps[2 if n==13 else 5]=.34
        gaps[3 if n==13 else 6]=.36
        gaps[10]=.28
        gaps[-1]=.48
    speed=total/min(52,max(38.2,total))
    if not .76<=speed<=1.36:raise ValueError(f"Abnormal reading length {total:.1f}")
    result=[]
    for a,gap in zip(tracks,gaps):
        raw=ff('-f','f32le','-ar',RATE,'-ac',1,'-i','pipe:0','-af',f'atempo={speed},loudnorm=I=-16:TP=-2:LRA=7',
            '-ar',RATE,'-ac',1,'-f','f32le','pipe:1',stdin=a.astype('<f4').tobytes())
        a=np.frombuffer(raw,dtype='<f4').copy()
        if len(a)<RATE*.24 or not np.isfinite(a).all() or max(abs(a))<.01:raise ValueError("Speech validation failed")
        a[:130]*=np.linspace(0,1,130);a[-260:]*=np.linspace(1,0,260)
        frames=math.ceil((len(a)/RATE+gap)*FPS)
        result.append((a,frames))
    return result

def render(story,n,fixture=False):
    validate(story)
    if OUT.exists():shutil.rmtree(OUT)
    OUT.mkdir()
    shots=story['shots']
    speech=synth(story,fixture,n)
    times=[0]+list(np.cumsum([frames/FPS for a,frames in speech]))
    print('Timeline',times[-1],flush=True)
    if not 38<=times[-1]<=56:raise ValueError("Timing failed")
    voices=np.concatenate([np.pad(a,(0,frames*(RATE//FPS)-len(a))) for a,frames in speech])
    mix=sound(story,times,n,voices)
    with wave.open(str(OUT/'mix.wav'),'wb') as w:
        w.setparams((1,2,RATE,0,'NONE','not compressed'))
        w.writeframes((mix*32767).astype('<i2').tobytes())
    ref=None
    clips=[]
    for i,(s,(a,frames)) in enumerate(zip(shots,speech)):
        print(f'Film {n} shot {i+1} of {len(shots)}, {frames/FPS:.2f}s',flush=True)
        if fixture:img=Image.new('RGB',(1080,1920),(40+11*i,67,93))
        else:
            def shoot():
                b=io.BytesIO()
                photo(story,s,ref).save(b,"PNG")
                return b.getvalue()
            sig=[story['cast'],shots[0]['visual'],s['visual'],s.get('on_camera')]
            img=Image.open(io.BytesIO(asset(n,sig,'png',shoot))).convert("RGB")
        if i==0:
            buf=io.BytesIO()
            img.save(buf,'PNG')
            ref=buf.getvalue()
        ImageOps.fit(img,(1080,1920),method=Image.Resampling.LANCZOS).save(OUT/'frame.png')
        subtitle(s['line'],a)
        progress=f'on/{frames}'
        proof=s['proof']
        # Cut to a tighter detail when the spoken beat is longer than four seconds.
        z=[f'1.015+0.09*{progress}',f'1.12-0.1*{progress}',f'1.03+0.055*{progress}'][i%3]
        if frames>104 and not proof:
            z=f'1.015+0.08*{progress}+0.16*gte(on,{frames//2})'
        x='0.5' if i%3!=2 else progress
        graph=(f"[0:v]scale=2160:3840,zoompan=z='{z}':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*0.36':"
               f"d={frames}:s=1080x1920:fps={FPS},setsar=1")
        more=[]
        if proof:
            evidence(proof)
            more=['-i',OUT/'proof.png']
            graph+="[bg];[bg][1:v]overlay=x=0:y='90*pow(1-min(1,t/0.26),3)':eof_action=repeat"
        if i>0 and s['fx']=='shutter':graph+=",fade=t=in:st=0:d=0.115:color=white"
        graph+=",ass=render/captions.ass,format=yuv420p[v]"
        ff('-i',OUT/'frame.png',*more,'-filter_complex',graph,'-map','[v]','-frames:v',frames,'-an','-c:v','libx264',
           '-preset','veryfast','-crf',19,'-threads',3,OUT/f'{i}.mp4')
        clips.append(f"file '{i}.mp4'")
    (OUT/'concat.txt').write_text('\n'.join(clips)+'\n')
    final=OUT/'short.mp4'
    ff('-f','concat','-safe',0,'-i',OUT/'concat.txt','-i',OUT/'mix.wav','-map','0:v:0','-map','1:a:0',
       '-c:v','copy','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',final)
    v,a=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',final))['streams']
    if (v['width'],v['height'],v['codec_name'],a['codec_name'])!=(1080,1920,'h264','aac') or abs(float(v['duration'])-float(a['duration']))>.12 or abs(float(v['duration'])-times[-1])>.1:
        raise RuntimeError('MP4 validation failed')
    metadata={'title':story['title'],'description':'Original fictional drama by Mystery Loop. All characters and events are fictional. AI-generated images and voices.\n\n#Shorts #Drama #MysteryLoop','synthetic':True}
    item=dict(n=n,topic=topic(n),metadata=metadata,logline=story['logline'],sha256=checksum(final))
    (OUT/'item.json').write_text(json.dumps(item,indent=2))
    (OUT/'story.json').write_text(json.dumps(dict(story,times=times),indent=2))

if __name__=='__main__':
    i=int(sys.argv[1])
    if not 1<=i<=5:raise ValueError(i)
    render(json.loads(Path('first_five.json').read_text())[i-1],i,'--fixture' in sys.argv)
