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
    prompt=f"""Write one original standalone US animated short in exactly 12 spoken shots, 100-116 words total, 5-13 words each. Two adult actors only: {male} (man) and {female} (woman), {bond} unless premise or genre needs another relationship. Alternate natural direct dialogue with first person recollection; no labels or stage directions. Hook immediately with a strange concrete detail. {story_brief(state['next'])} Show a small kind choice in shot 11. Last line is a memorable personal, uplifting human insight tied to that specific prop and event. No generic lesson or call to action. Use both voices and at least three moods including a real whispered secret and a sad beat, ending gentle or relieved. Block gestures to match the lines. Shots 1-5 at the {first}, 6-12 at the {second}. Motivate the move in line 5. The {prop} links both places. Use a specific sound or feature of each setting as a clue. Include a walking entrance (enter) in shot 1 and at least three distinct moves. The active actor holds the prop. Title under 75 characters. """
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
    return finish_story(story,n,recent)

def finish_story(story,n,recent):
    shots=story['shots']
    if len(shots)!=12 or not 1<=len(story['title'])<=95 or story['title'] in recent or not story['logline']:
        raise ValueError('Invalid script')
    if not 90<=sum(len(s['line'].split()) for s in shots)<=128 or any(not 1<=len(s['line'].split())<=18 for s in shots):
        raise ValueError('Check pace')
    if not {'sad','whisper'}<={s['mood'] for s in shots} or shots[-1]['mood'] not in ('gentle','relief') or len({s['actor'] for s in shots})!=2 or len({s['move'] for s in shots})<3:
        raise ValueError('Missing performance beats')
    if not any(s['move']=='enter' for s in shots): shots[0]['move']='enter'
    for i,s in enumerate(shots):
        s['room']=stage(n,i)
        if s['room'] not in ROOMS or s['prop'] not in PROPS or s['move'] not in MOVES or s['actor'] not in ('man','woman'):
            raise ValueError('Invalid blocking')
        s.update(stick=True,voice='ash' if s['actor']=='man' else 'coral',delivery=MOODS[s['mood']]+' '+['Quiet, measured cadence.','Bright, quick delivery.','Warm and gravelly.','Soft and deliberate.','Crisp and direct.','Relaxed, conversational.'][(n+3*(s['actor']=='woman'))%6],
                 fx={'read':'paper','enter':'wood','offer':'slide'}.get(s['move'],'none'))
    shots[5]['fx']='cut'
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
    im=Image.new('RGB',(720,1280),INK)
    d=ImageDraw.Draw(im)
    def box(x,y,w,h,c,r=0):d.rounded_rectangle((x,y,x+w,y+h),r,c)
    def disc(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),c)
    def stroke(a,b,c,w=5):d.line((a,b),c,w)
    def sky(a,b):
        for y in range(930):
            u=min(1,y/730)
            d.line((0,y,720,y),tuple(round(x+(z-x)*u) for x,z in zip(a,b)))
    def lettering(x,y,label,size):
        d.text((x,y),label,font=font(size),fill=CREAM,anchor='mm')
    teal='#32656c'; red='#ae4743'; wood='#975641'; mint='#8dcaba'
    sky((45,64,103),(253,161,110))
    disc(536,350,78,'#ffdd98')
    for j in range(16):
        x=j*48;y=518-(j*37+n*13)%142
        box(x,y,47,710-y,'#464361')
        for k in range(4):box(x+9,y+14+26*k,10,12,GOLD if (k+j)%3 else teal)
    box(0,870,720,410,'#574353')
    for x in range(-700,1500,130):stroke((360+(x-360)*.28,871),(x,1280),INK,3)
    if kind in ('train','platform'):
        train=kind=='train'
        box(0,110 if train else 388,720,737 if train else 450,teal)
        for x in range(-103,720,240):
            y=202 if train else 433
            box(x,y,212,385 if train else 202,INK,23)
            box(x+9,y+10,194,362 if train else 180,'#809bb0' if train else '#ffd699',17)
            for j in range(3):stroke((x+25+j*30,y+135),(x+95+j*30,y+32),CREAM,5)
        box(0,659,720,32,GOLD)
        if train:
            for x in (48,406):
                box(x,650,274,201,red,38)
                for j in range(4):box(x+22+j*60,669,49,141,'#c26452',15)
            for x in range(63,720,149):
                stroke((x,0),(x,225),INK,9)
                d.ellipse((x-27,208,x+27,264),outline=GOLD,width=10)
        else:
            box(0,0,720,147,INK)
            for x in (55,665):
                box(x-12,120,24,753,INK)
                stroke((x,302),(x+(150 if x<360 else -150),132),INK,17)
            box(246,188,228,87,INK,15);lettering(360,232,'TRACK  4',33)
            box(0,861,720,13,GOLD)
    elif kind in ('pier','lighthouse'):
        box(0,518,720,351,teal)
        for j in range(70):box((j*131)%720,530+j*4,18+j%39,3,mint)
        if kind=='pier':
            d.polygon([(322,552),(343,301),(382,301),(405,552)],CREAM)
            box(321,393,78,49,red);box(326,254,71,59,INK);box(335,261,52,43,GOLD)
            d.polygon([(306,254),(360,212),(417,254)],red)
            for x in range(15,720,170):
                box(x,684,27,186,wood)
                d.arc((x,605,x+170,795),0,180,fill=CREAM,width=7)
        else:
            box(0,0,720,866,'#90483e')
            for y in range(0,860,50):box(0,y,720,4,wood)
            for r,color in [(231,INK),(218,GOLD),(197,INK),(185,'#86bbcf')]:disc(360,385,r,color)
            for j in range(12):disc(360+208*cos(j*pi/6),385+208*sin(j*pi/6),6,INK)
            box(181,378,358,15,INK);box(352,206,16,356,INK)
            for x in (69,650):box(x,0,14,870,CREAM)
    elif kind=='bookshop':
        box(0,0,720,870,'#452d39')
        for y in range(124,865,122):
            box(0,y,720,14,wood)
            for j in range(24):
                h=50+(n+47*j+y)%56
                x=j*30;box(x,y-h,27,h,[teal,red,'#cb8855',mint,wood][(j+y)%5],3)
                box(x+4,y-h+11,19,4,CREAM)
        box(221,171,278,81,INK,14);lettering(360,212,'USED BOOKS',30)
    elif kind in ('greenhouse','garden'):
        sky((55,135,152),(255,229,149))
        if kind=='greenhouse':
            for x in range(0,721,120):
                stroke((x,874),(x,287),INK,8);stroke((x,287),(360,22),INK,9)
            box(0,284,720,9,INK)
        else:
            for x in (29,675):
                box(x,0,38,870,wood)
                for j in range(20):disc(x+164*cos(j*7),113+114*sin(j*4),87,teal)
            for x in range(0,721,43):box(x,614,38,256,'#ffdea4',19)
        for j in range(42):
            x=j*18;y=648+(j*71)%189
            stroke((x,870),(x,y),teal,8)
            for k in range(5):disc(x+14*cos(k*1.257),y+14*sin(k*1.257),11,[red,CREAM,GOLD][j%3])
            disc(x,y,7,wood)
    elif kind in ('cinema','projection booth'):
        box(0,0,720,870,'#372038')
        if kind=='cinema':
            box(70,171,580,436,CREAM,17)
            for j in range(5):
                for x in (j*26,697-j*26):box(x,0,28,710,red if j%2 else '#712537',14)
            for y in (623,747):
                for x in range(0,720,120):box(x,y,116,117,red,31)
            for x in range(138,612,38):disc(x,152,8,GOLD)
        else:
            d.polygon([(493,493),(720,345),(720,700)],'#d99a6b')
            for x in (223,477):
                disc(x,301,122,'#87949f');disc(x,301,21,GOLD)
                for j in range(6):disc(x+74*cos(j*pi/3),301+74*sin(j*pi/3),29,INK)
            box(203,427,310,208,teal,23);box(85,650,550,220,wood)
    elif kind=='laundromat':
        box(0,0,720,870,mint)
        box(0,168,720,105,teal);lettering(360,219,'WASH   •   DRY',38)
        for y in (317,593):
            for x in (120,360,600):
                box(x-116,y,232,270,CREAM,19);box(x-92,y+16,105,24,teal,4)
                disc(x+77,y+27,13,red)
                for r,color in [(96,INK),(83,'#8bbbbe'),(69,'#435675')]:disc(x,y+152,r,color)
                d.arc((x-54,y+98,x+54,y+206),190,277,fill=CREAM,width=9)
    elif kind=='bus stop':
        box(0,768,720,100,INK)
        for x in range(0,720,160):box(x,811,87,8,GOLD)
        for x in (66,630):box(x,182,20,688,teal)
        box(31,157,658,51,teal,17);box(237,208,246,72,INK,10);lettering(360,244,'BUS  •  17',33)
        box(109,732,492,35,wood)
        for x in (141,550):box(x,760,16,110,INK)
    elif kind=='alley':
        for x in (0,505):
            box(x,0,215,870,wood)
            for y in range(0,870,32):box(x,y,215,3,'#723e39')
            for y in (114,404):box(x+42,y,132,185,INK);box(x+54,y+12,108,161,GOLD)
        for x in range(0,720,6):
            y=166+118*sin(pi*x/720)
            disc(x,y,4,INK)
            if x%60==0:disc(x,y+15,11,CREAM)
    else:raise ValueError(kind)
    return im

def actor(d,x,side,active,s,t,p,talking,n):
    man=side==1
    mood=s['mood'] if active else ('gentle' if s['mood']=='relief' else 'curious')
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
    if mood=='sad':oval(cx-side*24,cy+18+39*((t*.55)%1),4,8,'#64b3d1')
    mx=cx+side*16
    if man and style in (2,3):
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
    if s['move']=='enter' or i in (0,5,11):zoom=1+.06*p
    elif i in (3,8,9) or s['move']=='read':zoom=1.88+.16*p
    elif s['mood'] in ('sad','whisper'):zoom=1.68+.16*p
    else:zoom=1.32+.1*(1-p)
    w,h=720/zoom,1280/zoom
    left=(720-w)*(.5-side*(.24 if zoom>=1.88 else .44))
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
    story=draft(dict(state,next='cast2-'+str(state['next'])),lambda _:write(state))
    render(story,state['next'])

