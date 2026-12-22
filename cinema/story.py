"""Use the existing genre wheel, characters and rotating pairs of locations."""
import difflib
import json
import re
from pathlib import Path
from loop_media import call
import loop_queue as queue
from cases import CASES
from stick_studio import casting, locations, story_brief

from .check import VERSION
SCRIPTS = json.loads(Path(__file__).with_name('scripts.json').read_text())
MOODS = 'shock worry doubt mad still fear smile grin'.split()
ITEMS = 'phone letter key ring photo cup book ticket flower clock suitcase cassette shirt box'.split()
ACTIONS = 'inspect hand point walk hide reveal open read react'.split()
# Storyboard for the three already-written stories. Each frame has its own camera cue.
BOARDS = {
 14: ('phone','worry shock doubt mad still mad curious doubt smug doubt still worry shock still still worry mad doubt worry smile shock still doubt grin',
      'hero poster stub loss work stain mate both wall scanmark code scan film shift shift shift type send typing credit beg both mate finale',8),
 15: ('suitcase','worry shock doubt still sad sad doubt still smile smile worry doubt still smile still worry smile grin sad smile still smile smile grin',
      'hero poster rack wall case case hero portrait mate both walk mate tape proof2 case play portrait laugh hero play both pen hero finale',10),
 16: ('photo','smile shock still worry mad doubt still worry doubt shock worry still still shock doubt still shock doubt still smile smile grin still grin',
      'hero proof1 portrait boat crop crop edge edge hero wave walk both zoom boat boat wave wave hero mate proof3 both mate crop finale',10)
}

def line_text(s,limit):
    if not isinstance(s,str) or not s.strip() or len(s)>limit or re.search(r'[\x00-\x1f<>]',s):
        raise ValueError("Invalid text")
    return s.strip()

def card_text(value,which):
    # Allow an extra line without truncating dates, amounts or proper names.
    try:
        text=line_text(value,240)
        text=" ".join(text.split())
        if len(text)<=22:return text
        breaks=[i for i,ch in enumerate(text) if ch==" " and max(i,len(text)-i-1)<=22]
        if not breaks:raise ValueError()
        return text
    except ValueError as error:
        raise ValueError(f"{which} needs a nonempty clue of at most 16 characters.") from error


def spoken_pair(beat):
    """Keep every spoken word in this beat, even if the pause needs moving."""
    phrases = []
    for field in ('a', 'b'):
        text = ' '.join(line_text(beat[field], 240).split())
        # A prose colon introduces a pause. Never change times or actor labels into speech.
        if re.match(r'^(man|woman|narrator|speaker\s*\d*|voice|[A-Z][a-z]+)\s*:', text, re.I):
            raise ValueError('remove speaker labels and write plain narration')
        text = re.sub(r'(?<=[A-Za-z"\u201d])\s*:(?=\s|$)', ',', text)
        if re.search(r'[\[\]*:|]', text):
            raise ValueError('use plain speech without brackets, stars, colons or bars. Spell out times')
        phrases.append(text)

    def fits(line):
        return len(line) <= 85 and len(line.split()) <= 13

    if all(map(fits, phrases)):
        return phrases
    words = ' '.join(phrases).split()
    choices = []
    for cut in range(2, len(words)-1):
        left, right = ' '.join(words[:cut]), ' '.join(words[cut:])
        if fits(left) and fits(right):
            punctuation = left.rstrip('"”’').endswith(('.', ',', '!', '?', '—'))
            choices.append((not punctuation, abs(2*cut-len(words)), left, right))
    if not choices:
        raise ValueError('shorten both phrases to 4-6 words each')
    return min(choices)[2:]


def prepare(d,n,titles):
    # Report all text errors together. There is only one correction request.
    problems=[]
    for field,limit in [('title',80),('teaser',220),('question',140),('logline',420)]:
        try:
            d[field]=line_text(d.get(field),limit)
        except ValueError:
            problems.append(f'{field} needs plain text up to {limit} characters')
    if not problems and (not d['question'].endswith('?') or len(d['title'].split())<4 or any(
        difflib.SequenceMatcher(None,d['title'].lower(),old.lower()).ratio()>.86 for old in titles)):
        problems.append('Need a new title and a viewer question')
    clues=[]
    for key in ('opening','discovery','outcome'):
        card=[]
        values=d.get(key)
        for part in ('heading','top','bottom'):
            try:
                value=values.get(part) if isinstance(values,dict) else None
                card.append(card_text(value,key+'.'+part))
            except ValueError as error:
                problems.append(str(error))
        clues.append(card)
    if all(len(c)==3 for c in clues) and len(set(map(tuple,clues)))!=3:
        problems.append('Use three different clues')
    if d['prop'] not in ITEMS or d['lead'] not in ('man','woman') or len(d['beats'])!=12:
        raise ValueError('Need 12 pairs of phrases and one shared object')
    parts=[]
    for i,b in enumerate(d['beats']):
        if b['mood'] not in MOODS or b['action'] not in ACTIONS or b['focus'] not in ('man','woman'):
            raise ValueError('Unknown performance direction')
        try:
            pair=spoken_pair(b)
        except (ValueError,KeyError) as error:
            problems.append(f'Beat {i+1} (a and b): {error}')
            continue
        for j,phrase in enumerate(pair):
            parts.append(dict(line=phrase,mood=b['mood'],focus=b['focus'],action=b['action'],
                              show='action' if j==0 else 'reaction'))
    count=sum(len(p['line'].split()) for p in parts)
    if len(parts)==24 and not 101<=count<=132:
        problems.append(f'Currently {count} words. Write 110 spoken words total')
    if len({p['mood'] for p in parts})<3 or len({p['action'] for p in parts})<3 or len({p['focus'] for p in parts})<2:
        problems.append('Vary the action, emotions and focus')
    if problems:
        raise ValueError('\n'.join(problems))
    for i,mode in [(1,'proof1'),(12,'proof2'),(20,'proof3'),(10,'walk'),(23,'finale')]:
        parts[i]['show']=mode
    return assemble(n,d,clues,parts,10)

def assemble(n,d,clues,parts,change):
    rooms=locations(n)
    for k,s in enumerate(parts):
        s['room']=rooms[int(k>=change)]
        s['prop']=d['prop']
        s.setdefault('speed',{'fear':.96,'doubt':.983,'worry':1,'shock':.975,'grin':1.025}.get(s['mood'],1.04))
        s.setdefault('pause',.49 if k==23 else .24 if k in (1,9,11,17,19,22) else .06 if k%2==0 else .14)
    story={k:d[k] for k in ('title','teaser','question','logline','prop','lead')}
    story.update(n=n,format=VERSION,topic=queue.topic(n),shots=parts,clues=clues,rooms=rooms,
                 cast=casting(n)[:2],voice='kokoro-local',theme='tension' if queue.ORDER[(n-1)%20] in 'BJS' else 'warm')
    return story

def scripted(n):
    d=dict(CASES[n],lead='woman')
    prop,moods,modes,change=BOARDS[n]
    d['prop']=prop
    shots=[]
    for k,(text,mood,mode) in enumerate(zip(SCRIPTS[str(n)],moods.split(),modes.split(),strict=True)):
        s=dict(mood=mood,show=mode,focus='man' if mode=='mate' else 'woman',action='inspect')
        if isinstance(text,list):
            s['line'],s['speed'],s['pause']=text
        else:s['line']=text
        shots.append(s)
    return assemble(n,d,d['clues'],shots,change)

def schema():
    def obj(**fields):
        return dict(type="object",properties=fields,required=list(fields),additionalProperties=False)
    def pick(items):return dict(type="string",enum=items)
    text=dict(type='string')
    people=pick(['man','woman'])
    short=dict(type='string', pattern=r'^[^\s<>][^<>\n\r\t]{0,15}$',
               description="A nonempty one-line clue, 16 characters or fewer including spaces.")
    card=obj(heading=short,top=short,bottom=short)
    def speech(low, high):
        # Enforce the running time budget before spending the one repair attempt.
        # 12 beats x (4-5 + 5-6 words) gives 108-132 words with 24 camera cues.
        word=r'[^\s<>*:\[\]|]+'
        return dict(type='string', pattern=rf'^{word}( {word}){{{low-1},{high-1}}}$',
                    description=f'{low}-{high} spoken words. Use plain narration and spell out times.')
    pair=obj(a=speech(4,5),b=speech(5,6),mood=pick(MOODS),action=pick(ACTIONS),focus=people)
    return obj(title=text,logline=text,teaser=text,question=text,lead=people,prop=pick(ITEMS),
               opening=card,discovery=card,outcome=card,
               beats=dict(type="array",minItems=12,maxItems=12,items=pair))

def write(state):
    n=state['next']
    if n in BOARDS:return scripted(n)
    seen=(state['published']+state['ready'])[-12:]
    titles=[x.get('title') or x['metadata']['title'] for x in seen]
    man,woman,bond=casting(n)
    room,other=locations(n)
    brief=story_brief(n).replace('shot 10','beat 10')
    prompt=f"""Create one original Mystery Loop {queue.topic(n)} short, a believable present-day American story for adults.
{brief}
One warm male storyteller in conversational US English, past tense, close third person. Tell this as a little mystery, never a lecture. The two adults on screen are {woman} (woman) and {man} (man), {bond} or another adult relationship that fits the genre. Focus means the person the camera follows. No other visible people or voices. Use names early. No real people, brands, children, violence, professional advice or fantasy.
Write EXACTLY 12 beats, EACH in two consecutive spoken phrases a (4-5 words) and b (5-6 words). Aim for 108 to 118 words overall. Vary the rhythm. Let sentences flow from a to b with the break at a natural pause. Spell numbers aloud. No colons, stage directions, speaker labels or markdown. Hook in five words, personal stakes and contradiction by beat 2. In beats 1-5 at the {room}, show one recurring handheld prop. Make a fair misleading assumption. Move for a reason in beat 6 to the {other}. Show an overlooked detail in beat 7. Let viewers solve it a moment early. Show a decision, the tangible result in beat 11, and one short final line that calls back to the first image. No cliffhanger or CTA.
Make the first image a specific action with the prop. Each pair is a visual setup and reaction. On a handoff keep the giver as focus until the other person takes it. Use walk only for actual travel. Reserve reveal or open for an important discovery. In beat 12 focus on the lead and show the changed meaning of the same prop.
Show the prop differently each time with one of the allowed actions. Vary focus across both people, at least 4 different emotions and 4 actions with the prop. Pick a visually suitable prop. Three legible inserts zoom into phone screens, photographed notes or documents in beats 1, 7, 11. Each needs three real short strings (16 characters or less), using names, digits, dates or quotes. Don't reveal future evidence early. Keep all three consistent with the spoken story. End in an earned emotional reaction.
Title 5-12 words, under 80 characters. Teaser only sets up the dilemma. One specific viewer question ending with ?. Logline includes resolution. Avoid these: {json.dumps([a+' '+b['logline'][:85] for a,b in zip(titles,seen)])[:1520]}"""
    payload=dict(model="gpt-5.4-mini",reasoning_effort="none",max_completion_tokens=1650,
                 response_format=dict(type="json_schema",json_schema=dict(name="narrated",strict=True,schema=schema())),
                 messages=[dict(role='user',content=prompt)])
    # Same single text request and cap as the prior writer. Only repair invalid scripts.
    # A transport retry and a script repair share the original two-call budget.
    remaining = iter((20, 0))
    for attempt in range(2):
        r=call("chat/completions", json=payload, delays=remaining, timeout=(15,100))
        r.raise_for_status()
        answer=r.json()['choices'][0]
        if answer['message'].get('refusal'):raise ValueError("Script request declined")
        try:return prepare(json.loads(answer['message']['content']),n,titles)
        except (TypeError,ValueError,KeyError) as e:
            if attempt:raise
            # Return the rejected draft for targeted repair, within the existing two calls.
            if isinstance(answer['message'].get('content'),str):
                payload['messages'].append(dict(role='assistant',content=answer['message']['content']))
            payload['messages'].append(dict(role='user',content=(
                'Return the complete script, preserving valid fields and correcting all of these issues. '
                'Use 12 pairs with about 9 words per pair, 110 words overall.\n'+str(e)[:2000])))

