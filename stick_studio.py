"""Low cost, two-character Mystery Loop studio. No image service."""
import json, subprocess, wave, math, os, shutil
from functools import lru_cache
from math import sin, cos, pi
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import loop_queue as q
from loop_resume import draft
from loop_director import words, sound, synth
from loop_media import RATE, FPS, OUT, run

MOODS={
 'sad':'Hold back tears. Low, fragile, slight catch in the middle. Leave air at the end.',
 'whisper':'Actual close-mic breathy whisper throughout, unvoiced and conspiratorial, articulate consonants.',
 'tense':'Urgent, controlled tension. Stress the discovery, then stop short.',
 'gentle':'Soft, thoughtful, compassionate. Let the last words settle.',
 'relief':'Exhale in relief, then a small audible smile. Underplay it.',
 'curious':'Quiet disbelief. Lift the key word as if putting clues together.'}
ROOMS='lounge cafe office'.split()
PROPS='letter key phone cup photo'.split()
MOVES='enter offer read point listen sit nod'.split()
def reserve(state):
    # Under the workflow concurrency lock. Push BEFORE incurring any charges.
    month=q.utc().strftime('%Y-%m')
    ledger=state.setdefault('stick_attempts',{})
    if ledger.get(month,0)>=80:
        raise RuntimeError('Monthly studio allocation exhausted. No API call made.')
    ledger[month]=ledger.get(month,0)+1
    q.save(state)
    subprocess.run(['bash','loop_save.sh','reserve studio attempt'],check=True)
    q.note(f"Studio {month}: {ledger[month]}/80 attempts including failures")

PSYCHOLOGY = (
    "A man gets home after a long shift. His partner thinks he wants to be alone. He misses their evenings and has only ten minutes before bed. Set in the lounge.",
    "He keeps answering work messages during their time together because he fears letting coworkers down.",
    "She quietly plans every family detail and wishes someone would notice before she has to ask.",
    "A man jokes whenever his friend asks how he is. Today he tries an honest answer.",
    "Two partners mistake a need to be heard for a request to solve the problem.",
    "A man feels guilty resting while a list of unfinished chores grows.",
    "Someone in a busy cafe feels lonely and hesitates to reach out to an old friend.",
    "A father is afraid that admitting uncertainty will disappoint his grown daughter.",
    "Two people living together miss each other because their shifts barely overlap.",
    "A man keeps saying yes at work because saying no feels like letting someone down.",
    "A woman reading an unanswered message imagines rejection. She asks instead of guessing.",
    "After a promotion, a man hides his fear that everyone else belongs more than he does.",
    "A couple notices that the little ritual they took for granted has disappeared.",
)

def story_brief(n):
    if q.topic(n)!=q.TOPICS['P']:
        return ("Build a fair puzzle around ONE recurring physical prop, plant a clue, "
                "change what it means, reveal the truth by shot 10.")
    cycle,pos=divmod(n-1,len(q.ORDER))
    index=cycle*q.ORDER.count('P')+q.ORDER[:pos].count('P')
    return ("Everyday psychology microdrama. Premise: "+PSYCHOLOGY[index%len(PSYCHOLOGY)]+
            " The mystery is an ordinary gesture that someone misreads. Show the inner conflict "
            "through ONE recurring physical prop. By shot 10 a vulnerable admission changes its meaning. "
            "Keep the stakes intimate. No crime, betrayal twist, diagnoses, gender generalizations, "
            "clinical advice or pop psychology claims. Let both people have a point of view. "
            "End on a small achievable act of connection, without pretending it fixes everything.")

def write(state):
    from anthropic import Anthropic
    def field(options=None):
        return dict(type='string',**({'enum':options} if options else {}))
    def obj(**kw):
        return dict(type='object',properties=kw,required=list(kw),additionalProperties=False)
    shot=obj(line=field(),actor=field(['man','woman']),mood=field(list(MOODS)),
             room=field(ROOMS),move=field(MOVES),prop=field(PROPS))
    schema=obj(title=field(),logline=field(),shots=dict(type='array',items=shot))
    recent=[s['title'] if 'title' in s else s['metadata']['title'] for s in (state['published']+state['ready'])[-12:]]
    prompt=f"""Write one original standalone US animated short in exactly 12 spoken shots, 100-116 words total, 5-13 words each. Two adult actors only: mustached man and woman. Alternate natural direct dialogue with first person recollection; no labels or stage directions. Hook immediately with a strange concrete detail. {story_brief(state['next'])} Show a small kind choice in shot 11. Last line is a memorable personal, uplifting human insight tied to that specific prop and event. No generic lesson or call to action. Use both voices and at least three moods including a real whispered secret and a sad beat, ending gentle or relieved. Block gestures to match the lines. Stay in one or two rooms. Include a walking entrance (enter) in shot 1 and at least three distinct moves. The active actor holds the prop. Title under 75 characters. """
    prompt+="\nGenre: "+q.topic(state["next"])+"\n"
    client=Anthropic(max_retries=0,timeout=100)
    r=client.messages.create(model='claude-haiku-4-5',max_tokens=1650,
        tools=[dict(name='film',description='Submit the final short',input_schema=schema)],
        tool_choice={'type':'tool','name':'film','disable_parallel_tool_use':True},
        messages=[dict(role='user',content=prompt+"Avoid these earlier hooks: "+json.dumps(recent,ensure_ascii=False)[:900])])
    story=next(b.input for b in r.content if b.type=='tool_use')
    # Full editing pass before any speech calls. No uncontrolled retry loop.
    schema=obj(title=field(),logline=field(),shots=dict(type='array',items=shot),
               teaser=field(),question=field())
    prompt+=("For the YouTube description, write a teaser in natural US English, 12-25 words. "
             "Use a specific detail from the opening, without the twist or ending. "
             "Write a short question inviting viewers to share what they would do in this situation. "
             "No spoilers, hashtags, links or labels in either field.")
    revision=client.messages.create(model='claude-haiku-4-5',max_tokens=1650,
        tools=[dict(name='film',description='Submit edited short',input_schema=schema)],
        tool_choice={'type':'tool','name':'film','disable_parallel_tool_use':True},
        messages=[dict(role='user',content=prompt+'\nEdit this draft. Preserve its best lines. Fix continuity, prop, blocking, emotion, and earned payoff. Return all 12 shots.\n'+json.dumps(story,ensure_ascii=False)[:4200])])
    story=next(b.input for b in revision.content if b.type=='tool_use')
    shots=story['shots']
    if len(shots)!=12 or not 1<=len(story['title'])<=95 or story['title'] in recent or not story['logline']:
        raise ValueError('Invalid script')
    if not 90<=sum(len(s['line'].split()) for s in shots)<=128 or any(not 1<=len(s['line'].split())<=18 for s in shots):
        raise ValueError('Check pace')
    if not {'sad','whisper'}<={s['mood'] for s in shots} or shots[-1]['mood'] not in ('gentle','relief') or len({s['actor'] for s in shots})!=2 or len({s['move'] for s in shots})<3:
        raise ValueError('Missing performance beats')
    if not any(s['move']=='enter' for s in shots): shots[0]['move']='enter'
    for s in shots:
        if s['room'] not in ROOMS or s['prop'] not in PROPS or s['move'] not in MOVES or s['actor'] not in ('man','woman'):
            raise ValueError('Invalid blocking')
        s.update(stick=True,voice='ash' if s['actor']=='man' else 'coral',delivery=MOODS[s['mood']],
                 fx={'read':'paper','enter':'wood','offer':'slide'}.get(s['move'],'none'))
    shots[-1]['fx']='bright'
    return dict(story,theme='warm')

INK='#202238'
GOLD='#ffc364'
CREAM='#fff3d9'
@lru_cache(None)
def font(size):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)

@lru_cache(6)
def room(kind,n):
    wall,wood,cloth=[('#374460','#995644','#438583'),('#734554','#a86444','#335971'),('#295062','#996246','#ad5352')][ROOMS.index(kind)]
    im=Image.new('RGB',(720,1280),wall)
    d=ImageDraw.Draw(im)
    def box(x,y,w,h,c,r=6):d.rounded_rectangle((x,y,x+w,y+h),r,c)
    for x in range(0,720,60):box(x,0,2,925,'#42455e')
    box(0,900,720,380,'#372d42',0)
    for y in range(920,1280,45):box(0,y,720,3,INK)
    box(155,133,410,440,INK,18)
    box(169,148,382,410,'#526792')
    for y in range(380):
        box(169,148+y,382,1,(82+y//3,103+y//6,146+y//18),0)
    d.ellipse((393,195,467,269),CREAM)
    for j in range(10):
        x=170+38*j
        y=328+(j*71+n*41)%135
        box(x,y,38,555-y,'#303651',0)
        for k in range(3):
            for l in range(2):box(x+6+15*l,y+10+k*24,7,10,GOLD if (l+j*k+n)%3==0 else wall,1)
    for x in (275,438):box(x,145,10,414,INK)
    box(166,303,388,9,INK)
    box(142,552,436,16,wood)
    d.ellipse((48,872,675,1030),'#785053',outline='#c88768',width=6)
    if kind=='lounge':
        box(88,658,544,225,INK,45)
        for x in (98,363):box(x,668,259,150,cloth,32)
        box(95,805,530,65,'#68a19a',19)
        for x in (54,580):box(x,742,86,153,cloth,25)
    else:
        for x in (104,452):
            box(x,658,160,155,cloth,22)
            box(x-8,798,176,23,wood)
            for a in (x,x+138):box(a,818,16,107,INK)
        if kind=='office':
            for i in range(4):
                box(10,290+i*77,128,10,wood)
                for j in range(6):box(15+j*20,235+i*77,16,55,[cloth,CREAM,INK][(i+j)%3])
    for x in (75,645):
        box(x,0,4,176,INK)
        d.ellipse((x-22,180,x+22,228),CREAM)
        d.polygon([(x-25,155),(x+25,155),(x+57,205),(x-57,205)],GOLD)
    for j in range(-3,4):
        x=646+j*19
        y=546+abs(j)*32
        d.line((646,790,x,y),'#79ad85',5)
        d.ellipse((x-17,y-42,x+17,y+12),'#70aa88' if j%2 else '#3b826e')
    box(596,776,100,124,wood,18)
    return im

def actor(d,x,side,active,s,t,p,talking,n):
    man=side==1
    mood=s['mood'] if active else ('gentle' if s['mood']=='relief' else 'curious')
    move=s['move'] if active else 'listen'
    hair=['#422536','#332339','#633636','#453a48'][(n+man)%4]
    coat=['#e16e49','#419c9e','#db9c36','#a46dba'][(n+2*man)%4]
    skin=['#ffe4bf','#f4bf97','#ffe9cc'][(n+man)%3]
    walk=min(1,t/1.44) if move=='enter' else 1
    x-=side*315*(1-walk)
    phase=walk*5
    bob=7*sin(pi*phase)**2
    seated=move=='sit'
    hip=800 if seated else 751-bob
    breath=3*sin(t*3+side)
    lean=(12 if mood in ['sad','whisper'] else 3)+4*sin(t*2)
    neck=hip-154+breath
    cx=x+side*lean
    cy=neck-85+(11 if mood=='sad' else 0)+(13*sin(4*pi*p) if move=='nod' else 0)
    def line(points,c=INK,w=13):
        d.line(points,c,w,joint='curve')
        for a,b in points:
            d.ellipse((a-w/2,b-w/2,a+w/2,b+w/2),c)
    def oval(a,b,w,h,c,edge=None):
        d.ellipse((a-w,b-h,a+w,b+h),c,outline=edge,width=4)
    # Alternating planted feet. Swing foot eases into contact, two-link knees.
    for j in range(2):
        step=int(phase)
        u=phase-step
        swing=(step+j)%2==0
        if walk==1: swing=bool(j)
        offset=(126*u*u*(3-2*u)-63*u-31.5 if swing else 31.5-63*u)
        foot=x+side*offset
        fy=940-(31*sin(pi*u)**2 if swing else 0)
        if seated:foot=x+side*(64+j*39)
        dx,dy=foot-x,fy-hip
        dist=math.hypot(dx,dy)
        bend=math.sqrt(max(0,97**2-dist**2))/dist
        knee=(x+dx/2+side*dy*bend,hip+dy/2-side*dx*bend)
        line([(x,hip),knee,(foot,fy)],INK if j else '#34354a',16)
        line([(foot,fy),(foot+side*20,fy+2)],INK,21)
        line([(foot-side*6,fy+10),(foot+side*28,fy+10)],CREAM,4)
    if not man:
        oval(cx,cy+21,94,111,hair,INK)
        if n%2:oval(cx+49,cy-75,44,41,hair,INK)
    line([(cx,neck-12),(x,hip)],INK,20)
    shoulder=neck+23
    for arm in (-1,1):
        ax=cx+arm*side*33
        reach=sin(pi*min(1,p*1.4)) if active else 0
        hx=ax+arm*side*27
        hy=shoulder+138+breath
        if walk<1:
            hx+=side*arm*47*cos(phase*pi)*min(1,(1-walk)*5)
            hy-=17*abs(sin(phase*pi))
        elif arm==1 and active:
            hx=cx+side*(91+(50 if move in ('offer','point') else 12)*reach)
            hy=shoulder+49-35*reach+6*sin(5*t)
            if move=='read':hy-=50
            if move=='point':line([(hx,hy),(hx+side*27,hy-9)],INK,8)
        elif seated: hx+=side*47;hy-=24
        elbow=((ax+hx)/2-arm*side*15,(shoulder+hy)/2+33)
        line([(ax,shoulder),elbow,(hx,hy)])
        line([(ax,shoulder),elbow],coat,23)
        oval(hx,hy,12,12,skin,INK)
    d.polygon([(cx-40,neck+5),(cx+40,neck+5),(x+33,hip+3),(x-33,hip+3)],coat,outline=INK,width=5)
    if man:
        d.polygon([(cx-22,neck+7),(cx+22,neck+7),(x,hip-39)],CREAM)
        line([(cx,neck+24),(x,hip-42)],INK,8)
        for k in range(2):oval(x+18,hip-22-k*15,3,3,GOLD)
    else:
        d.polygon([(x-32,hip-46),(x+32,hip-46),(x+55,hip+9),(x-55,hip+9)],coat,outline=INK,width=4)
        line([(x-29,hip-43),(x+29,hip-43)],INK,8)
        line([(cx-23,neck+10),(cx,neck+39),(cx+23,neck+10)],GOLD,5)
    oval(cx,cy,86,90,skin,INK)
    oval(cx-side*81,cy+12,15,19,skin,INK)
    if not man:oval(cx+83,cy+31,7,11,GOLD)
    for j in range(7):
        a=cx+side*(j*20-64)
        b=cy-58-18*sin(j*pi/6)+((j+n)%3)*4
        oval(a,b,24,26 if man else 33,hair)
    if man and n%2:line([(cx-69,cy-58),(cx-80,cy+1)],hair,20)
    if not man:line([(cx+63,cy-54),(cx+77,cy-10),(cx+86,cy+51)],hair,23)
    for j in (-1,1):
        a=cx+side*13+29*j
        b=cy+2
        if (t+side*.51)%3.4<.13:line([(a-8,b),(a+8,b)],INK,5)
        else:
            oval(a+side*3,b,7,11,INK)
            oval(a+side*5,b-4,2,3,'white')
        angle=j*({'sad':8,'tense':-7}.get(mood,2))
        line([(a-11,b-22-angle),(a+11,b-22+angle)],hair,6)
        if man and n%3==0:oval(a,b,23,21,None,INK)
    if mood=='sad':oval(cx-side*24,cy+18+39*((t*.55)%1),4,8,'#64b3d1')
    mx=cx+side*16
    if man:
        for j in (-1,1):oval(mx+12*j,cy+28,16,8,hair)
    if talking:oval(mx,cy+47,9,4+9*abs(sin(t*18)),INK)
    elif mood=='sad':d.arc((mx-15,cy+43,mx+15,cy+61),190,350,INK,5)
    else:d.arc((mx-15,cy+32,mx+15,cy+51),5,175,INK,5)
    if active and walk==1:
        if s['prop']=='key':
            oval(hx,hy-21,14,14,GOLD,INK)
            line([(hx,hy-7),(hx,hy+29),(hx+12,hy+29)],GOLD,7)
        elif s['prop']=='letter':
            d.rectangle((hx-36,hy-31,hx+36,hy+14),CREAM,INK,4)
            line([(hx-33,hy-27),(hx,hy-4),(hx+33,hy-27)],INK,3)
            oval(hx,hy-4,7,7,'#ce4538')
        elif s['prop']=='cup':
            oval(hx+20,hy-4,14,15,None,CREAM)
            d.rounded_rectangle((hx-21,hy-26,hx+21,hy+18),8,CREAM,INK,3)
            for j in (-1,1):line([(hx+j*7,hy-34),(hx+j*7+5*sin(t*5),hy-52)],CREAM,3)
        else:
            photo=s['prop']=='photo'
            d.rounded_rectangle((hx-24,hy-54,hx+24,hy+20),6,CREAM if photo else INK)
            d.rectangle((hx-19,hy-47,hx+19,hy+6),'#84cddd')
            if photo:
                oval(hx,hy-29,10,11,skin,INK)
                line([(hx,hy-17),(hx,hy)],coat,13)
            else:oval(hx,hy+13,3,3,CREAM)

def frame(s,i,n,t,p,talking,caption):
    im=room(s['room'],n).copy()
    d=ImageDraw.Draw(im)
    side=1 if s['actor']=='man' else -1
    for who in (-side,side):
        actor(d,360-166*who,who,who==side,s,t,p,talking and who==side,n)
    if s['room']!='lounge':
        for x in (277,432):d.rectangle((x,809,x+14,956),INK)
        d.rounded_rectangle((239,778,480,815),12,'#be7757',INK,6)
        if s['room']=='office':
            d.polygon([(295,771),(282,704),(389,704),(405,771)],'#616882',outline=INK,width=5)
            d.ellipse((329,730,348,749),CREAM)
        else:
            d.rounded_rectangle((337,716,381,776),10,'#fff2c9')
            for j in range(-1,2):
                d.line((360,721,360+j*21,679+8*j),'#69aa69',5)
                d.ellipse((350+j*21,669+j*8,370+j*21,689+j*8),GOLD)
    zoom=1+.05*p if i%3==0 or i==11 or s['move']=='enter' else (1.24+.1*p if i%3==1 else 1.57-.12*p)
    w,h=720/zoom,1280/zoom
    left=(720-w)*(.5-side*.44)
    top=(1280-h)*(.55 if s['move']=='read' else .33)
    im=im.resize((720,1280),Image.Resampling.BILINEAR,box=(left,top,min(720,left+w),min(1280,top+h)))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((216,85,504,130),21,INK)
    d.text((360,107),'M Y S T E R Y   L O O P',font=font(19),fill=GOLD,anchor='mm')
    size=44
    while size>12 and d.textlength(caption,font=font(size))>586:size-=2
    width=d.textlength(caption,font=font(size))/2+22
    d.rounded_rectangle((344-width,978,344+width,1057),18,INK)
    d.text((344,1015),caption,font=font(size),fill=GOLD if i==11 else CREAM,anchor='mm')
    return im

TOPIC_TAGS = dict(J='Justice', B='Betrayal', F='FamilySecrets', S='SecretLives',
                  E='EmotionalStories', P='Psychology')

def description(story,n):
    def clean(value):
        return ' '.join(str(value or '').translate(str.maketrans('', '', '<>#')).split())
    teaser=clean(story.get('teaser'))
    if not teaser or len(teaser)>220:
        teaser=clean(story['shots'][0]['line'])
    question=clean(story.get('question'))
    if not question.endswith('?') or len(question)>140:
        question='What would you have done in their shoes?'
    tag=TOPIC_TAGS[q.ORDER[(n-1)%len(q.ORDER)]]
    return '\n\n'.join([teaser,question,
        'Mystery Loop tells original animated stories about secrets, relationships and the little things we misunderstand. Subscribe for more short stories.',
        'Fictional story with AI-generated voices.',
        f'#Shorts #StickFigureAnimation #{tag} #MysteryLoop'])

def render(story,n,fixture=False):
    if OUT.exists():shutil.rmtree(OUT)
    OUT.mkdir()
    tracks=synth(story,fixture,n)
    times=[0]+list(np.cumsum([frames/FPS for a,frames in tracks]))
    voices=np.concatenate([np.pad(a*(.75 if s['mood']=='whisper' else 1),(0,frames*(RATE//FPS)-len(a)))
                            for (a,frames),s in zip(tracks,story['shots'])])
    mix=sound(story,times,n,voices)
    with wave.open(str(OUT/'mix.wav'),'wb') as w:
        w.setparams((1,2,RATE,0,'NONE','not compressed'))
        w.writeframes((mix*32767).astype('<i2').tobytes())
    final=OUT/'short.mp4'
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r',str(FPS),
         '-i','pipe:0','-i',str(OUT/'mix.wav'),'-vf','scale=1080:1920:flags=bicubic,format=yuv420p',
         '-c:v','libx264','-threads','3','-preset','veryfast','-crf','18','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',str(final)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        for i,(s,(a,count)) in enumerate(zip(story['shots'],tracks)):
            groups=words(s['line'],a)
            for f in range(count):
                t=f/FPS
                phrase=next((' '.join(g) for start,end,g in groups if t*100<end),' '.join(groups[-1][2]))
                samples=a[f*(RATE//FPS):(f+1)*(RATE//FPS)]
                speaking=bool(len(samples) and np.mean(abs(samples))>.014)
                enc.stdin.write(frame(s,i,n,t,f/count,speaking,phrase).tobytes())
        enc.stdin.close()
        if enc.wait():raise RuntimeError('Video encoding failed')
    v,a=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',final))['streams']
    if (v['width'],v['height'],v['codec_name'],a['codec_name'])!=(1080,1920,'h264','aac') or abs(float(v['duration'])-float(a['duration']))>.12 or abs(float(v['duration'])-times[-1])>.1 or not 38<=times[-1]<=60:
        raise RuntimeError('Invalid master')
    metadata=dict(title=story['title'],description=description(story,n),synthetic=True)
    item=dict(n=n,topic=q.topic(n),metadata=metadata,logline=story['logline'],sha256=q.checksum(final))
    (OUT/'item.json').write_text(json.dumps(item,indent=2))
    (OUT/'story.json').write_text(json.dumps(dict(story,times=times),indent=2))

def produce():
    state=q.load()
    if state['pending'] or len(state['ready'])>=q.TARGET:raise RuntimeError('Queue unavailable')
    reserve(state)
    # Separate signature so a cached photographic screenplay cannot be used.
    story=draft(dict(state,next='stick-'+str(state['next'])),lambda _:write(state))
    render(story,state['next'])
