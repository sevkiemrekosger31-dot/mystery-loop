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
 'sad':'Speak quietly through a difficult thought. Keep the hurt small, with a natural breath.',
 'whisper':'Take the listener into your confidence in a hushed, intelligible whisper. Do not exaggerate.',
 'tense':'Urgent, controlled tension. Stress the discovery, then stop short.',
 'gentle':'Soft, thoughtful, compassionate. Let the last words settle.',
 'relief':'Exhale in relief, then a small audible smile. Underplay it.',
 'curious':'Quiet disbelief. Lift the key word as if putting clues together.'}
SETS = [('platform','train'), ('pier','lighthouse'), ('bookshop','alley'),
        ('greenhouse','garden'), ('cinema','projection booth'), ('laundromat','bus stop')]
ROOMS = [place for pair in SETS for place in pair]
ROLES = [('Noah','June','former neighbors'), ('Ellis','Mae','siblings'),
         ('Leon','Ivy','old classmates'), ('Sam','Rosa','colleagues'),
         ('Max','Zoe','lifelong friends'), ('Joel','Nina','cousins')]
def locations(n):
    pair=SETS[(n-9)%len(SETS)]
    return pair[::-1] if ((n-9)//len(SETS))%2 else pair

def casting(n):
    return ROLES[(n-9+(n-9)//len(SETS)*2)%len(ROLES)]

def stage(n,i):
    return locations(n)[int(i>=5)]

PROPS='letter key phone cup photo'.split()
MOVES='enter offer read point listen nod'.split()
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
    "A man gets home after a long shift. His partner thinks he wants to be alone. He misses their evenings and has only ten minutes before bed.",
    "He keeps answering work messages during their time together because he fears letting coworkers down.",
    "She quietly plans every family detail and wishes someone would notice before she has to ask.",
    "A man jokes whenever his friend asks how he is. Today he tries an honest answer.",
    "Two partners mistake a need to be heard for a request to solve the problem.",
    "A man feels guilty resting while a list of unfinished chores grows.",
    "Someone in a crowd feels lonely and hesitates to reach out to an old friend.",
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
    if state["next"]==11:
        from opening import bookstore
        return bookstore(stage,finish_story)
    if state["next"]==10:
        from opening import lighthouse
        return lighthouse(stage,finish_story)
    if state['next']!=9:return generated_story(state)
    rows=[
        ("June, why is Mom's eviction notice in your handwriting?",'tense','enter'),
        ("Turn it over, Noah. Look at the date.",'whisper','point'),
        ("Tuesday. The day they changed my mother's locks.",'sad','read'),
        ("I was working the night shift at the copy shop.",'tense','nod'),
        ("Get on the train. Tell me what happened.",'curious','offer'),
        ("Your landlord brought in thirty blank eviction forms.",'whisper','read'),
        ("But he swore Mom was the only one behind.",'tense','point'),
        ("Nobody was behind. He wanted the whole building empty.",'sad','nod'),
        ("So you copied his orders onto the back?",'curious','read'),
        ("On every notice. Thirty tenants had the same evidence.",'gentle','offer'),
        ("Mom won her case. She saved you a seat.",'relief','point'),
        ("All those months, I thought she'd never want me there.",'relief','nod')]
    shots=[dict(line=line,actor='woman' if i%2 else 'man',mood=mood,move=move,
                room=stage(9,i),prop='letter') for i,(line,mood,move) in enumerate(rows)]
    story=dict(title="The Handwriting on the Eviction Notice",
               teaser="On a train platform, Noah recognizes a friend's handwriting on the notice that cost his mother her home.",
               question="Would you have trusted June enough to hear her out?",
               logline="Two former neighbors uncover why thirty eviction notices carried a handwritten message.",shots=shots)
    return finish_story(story,9,[])

def generated_story(state):
    from anthropic import Anthropic
    def field(options=None):
        return dict(type='string',**({'enum':options} if options else {}))
    def obj(**kw):
        return dict(type='object',properties=kw,required=list(kw),additionalProperties=False)
    n=state['next']
    first,second=locations(n)
    male,female,bond=casting(n)
    prop=PROPS[(n-9)%len(PROPS)]
    shot=obj(line=field(),actor=field(['man','woman']),mood=field(list(MOODS)),
             room=field([first,second]),move=field(MOVES),prop=field([prop]))
    schema=obj(title=field(),logline=field(),shots=dict(type='array',items=shot))
    recent=[s['title'] if 'title' in s else s['metadata']['title'] for s in (state['published']+state['ready'])[-12:]]
    prompt=f"""Write one original standalone US animated short in exactly 12 spoken shots, 100-116 words total, 5-13 words each. Two adult actors only: {male} (man) and {female} (woman), {bond} unless premise or genre needs another relationship. Alternate natural direct dialogue with first person recollection; no labels or stage directions. Hook immediately with a strange concrete detail. {story_brief(state['next'])} Show a small kind choice in shot 11. Let the last exchange change the meaning of the first. No generic lesson or call to action. Use both voices and at least three moods including a real whispered secret and a sad beat, ending gentle or relieved. Block gestures to match the lines. Shots 1-5 at the {first}, 6-12 at the {second}. Motivate the move in line 5. The {prop} links both places. Use a specific sound or feature of each setting as a clue. Include a walking entrance (enter) in shot 1 and at least three distinct moves. The active actor holds the prop. Title under 75 characters. """
    prompt+=" Start line one with the actual prop and an impossible detail visible on it. Make the title a concrete contradiction, not a noun. No greetings. Use ordinary contractions and uneven sentence lengths. Use the close-up in shot 8 to overturn an early assumption. End with a line of dialogue paying off the opening, never summarize the lesson. "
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
    counts=[len(s['line'].split()) for s in story['shots']]
    prompt+=f" Draft has {len(counts)} shots, {sum(counts)} words, counts by shot {counts}. Revise to exactly twelve lines. Target 104 words, usually 8 or 9 words per line. "
    revision=client.messages.create(model='claude-haiku-4-5',max_tokens=1650,
        tools=[dict(name='film',description='Submit edited short',input_schema=schema)],
        tool_choice={'type':'tool','name':'film','disable_parallel_tool_use':True},
        messages=[dict(role='user',content=prompt+'\nEdit this draft. Preserve its best lines. Fix continuity, prop, blocking, emotion, and earned payoff. Return all 12 shots.\n'+json.dumps(story,ensure_ascii=False)[:4200])])
    revised=next((b.input for b in revision.content if b.type=='tool_use'),None)
    return choose_edit(revised,story,n,recent)

def choose_edit(revised,original,n,recent):
    for name,candidate in (('edited',revised),('draft',original)):
        if not candidate:continue
        try:
            return finish_story(candidate,n,recent)
        except (KeyError,TypeError,ValueError) as e:
            print('Rejected',name,str(e)[:80],flush=True)
    raise ValueError('No usable script. Audio has not been requested.')

def finish_story(story,n,recent):
    shots=story['shots']
    if len(shots)!=12 or not 1<=len(story['title'])<=95 or story['title'] in recent or not story['logline']:
        raise ValueError('Invalid script')
    if not 86<=sum(len(s['line'].split()) for s in shots)<=128 or any(not 1<=len(s['line'].split())<=18 for s in shots):
        raise ValueError('Check pace, line lengths '+str([len(s['line'].split()) for s in shots]))
    if not {'sad','whisper'}<={s['mood'] for s in shots} or shots[-1]['mood'] not in ('gentle','relief') or len({s['actor'] for s in shots})!=2 or len({s['move'] for s in shots})<3:
        raise ValueError('Missing performance beats')
    if not any(s['move']=='enter' for s in shots): shots[4]['move']='enter'
    for i,s in enumerate(shots):
        s['room']=stage(n,i)
        if s['room'] not in ROOMS or s['prop'] not in PROPS or s['move'] not in MOVES or s['actor'] not in ('man','woman'):
            raise ValueError('Invalid blocking')
        s.update(stick=True,voice='ash' if s['actor']=='man' else 'coral',delivery=MOODS[s['mood']]+' '+['Quiet, measured cadence.','Bright, quick delivery.','Warm and gravelly.','Soft and deliberate.','Crisp and direct.','Relaxed, conversational.'][(n+3*(s['actor']=='woman'))%6],
                 fx={'read':'paper','enter':'wood','offer':'slide'}.get(s['move'],'none'))
    for i,s in enumerate(shots):
        if i: s['delivery']+=' You are replying to a person right beside you. No narrator voice. Let the stressed word carry the feeling.'
        if s['prop']=='key' and s['move'] in ('read','offer'):s['fx']='key'
    shots[5]['fx']='cut'
    shots[-1]['fx']='bright'
    return dict(story,theme='warm')

INK='#202238'
GOLD='#ffc364'
CREAM='#fff3d9'
@lru_cache(None)
def font(size):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size)

def actor(d,x,side,active,s,t,p,talking,n):
    man=side==1
    mood=s['mood'] if active else ('gentle' if s['mood']=='relief' else 'concerned' if s['mood'] in ('sad','tense','whisper') else 'curious')
    move=s['move'] if active else 'listen'
    style=(n-9+(0 if man else 3)+(n-9)//6)%6
    hair=['#422536','#332339','#633636','#453a48'][(n+man)%4]
    coat=['#e16e49','#419c9e','#db9c36','#a46dba'][(n+2*man)%4]
    skin=['#ffe4bf','#f4bf97','#ffe9cc'][(n+man)%3]
    if style==2: hair='#aaa8ac'
    if style==4: hair='#9e422a'
    if style in (1,5): skin='#c7825d'
    walk=min(1,t/1.44) if move=='enter' else 1
    x-=side*315*(1-walk)
    phase=walk*5
    bob=7*sin(pi*phase)**2
    seated=False
    hip=800 if seated else 751-bob
    breath=3*sin(t*3+side)
    lean=(12 if mood in ['sad','whisper'] else 3)+4*sin(t*2)
    neck=hip-[156,130,167,146,179,142][style]+breath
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
    if not man and style in (0,2,4):
        oval(cx,cy+21,94,111,hair,INK)
        if style==2:oval(cx+49,cy-75,44,41,hair,INK)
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
    if style in (1,3,5):
        line([(cx-31,neck+9),(cx,neck+32),(cx+31,neck+9)],CREAM,9)
        if style==3:line([(cx-24,neck+22),(x-35,hip-6)],GOLD,16)
        if style==1:line([(x-26,hip-23),(x+26,hip-23)],INK,8)
    elif man:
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
    if style==0:
        d.pieslice((cx-89,cy-99,cx+89,cy+40),180,360,hair)
        line([(cx-60,cy-64),(cx-88,cy+5)],hair,15)
    elif style==1:
        for j in range(9):
            oval(cx+79*cos(j*pi/8),cy-33-55*sin(j*pi/8),22,24+(j%3)*4,hair)
    elif style==2:
        for j in (-1,1):oval(cx+72*j,cy-40,12,29,hair)
        if not man:oval(cx,cy-72,69,30,hair)
    elif style==3:
        d.pieslice((cx-90,cy-113,cx+90,cy+14),180,360,coat,outline=INK,width=5)
        line([(cx-83,cy-49),(cx+83,cy-49)],INK,21)
        oval(cx,cy-117,19,19,GOLD,INK)
    elif style==4:
        oval(cx-side*79,cy-86,42,51,hair,INK)
        oval(cx,cy-68,77,36,hair)
        line([(cx-side*55,cy-68),(cx-side*83,cy+7)],hair,23)
    else:
        d.pieslice((cx-89,cy-107,cx+89,cy+2),180,360,'#287982',outline=INK,width=5)
        line([(cx-81*side,cy-53),(cx+113*side,cy-53)],INK,14)
    if style in (0,2):line([(cx+side*13-7,cy+2),(cx+side*13+7,cy+2)],INK,4)
    for j in (-1,1):
        a=cx+side*13+29*j
        b=cy+2
        if (t+side*.51)%3.4<.13:line([(a-8,b),(a+8,b)],INK,5)
        else:
            oval(a+side*3,b,7,11,INK)
            oval(a+side*5,b-4,2,3,'white')
        angle=j*({'sad':8,'tense':-7}.get(mood,2))
        line([(a-11,b-22-angle),(a+11,b-22+angle)],hair,6)
        if style in (0,2):oval(a,b,23,21,None,INK)
    if mood=='sad' and p>.35:oval(cx-side*24,cy+18+39*min(1,(p-.35)*2),4,8,'#64b3d1')
    mx=cx+side*16
    if man and style in (2,3):
        for j in (-1,1):oval(mx+12*j,cy+28,16,8,hair)
    if talking:oval(mx,cy+47,9,4+9*abs(sin(t*18)),INK)
    elif mood in ('sad','tense','whisper','concerned'):d.arc((mx-15,cy+43,mx+15,cy+61),190,350,INK,5)
    else:d.arc((mx-15,cy+32,mx+15,cy+51),5,175,INK,5)
    if active and walk==1 and not (n==10 and s['room']=='lighthouse'):
        if s['prop']=='key':
            oval(hx,hy-21,14,14,GOLD,INK)
            if n==10:
                d.rounded_rectangle((hx+7,hy-12,hx+36,hy+25),5,'#c84438',INK,2)
                d.text((hx+22,hy+6),'7',font=font(21),fill=CREAM,anchor='mm')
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

from daylight import shot as perform
def frame(s,i,n,t,p,talking,caption,progress=0,elapsed=0):
    return perform(actor,s,i,n,t,p,talking,caption,progress,elapsed)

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
                start,end,g=next((group for group in groups if t*100<group[1]),groups[-1])
                phrase=' '.join(g)
                progress=min(1,max(0,(100*t-start)/(end-start)))
                samples=a[f*(RATE//FPS):(f+1)*(RATE//FPS)]
                speaking=bool(len(samples) and np.mean(abs(samples))>.014)
                enc.stdin.write(frame(s,i,n,t,f/count,speaking,phrase,progress,t+times[i]).tobytes())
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
    story=draft(dict(state,next='daylight3-'+str(state['next'])),lambda _:write(state))
    render(story,state['next'])

