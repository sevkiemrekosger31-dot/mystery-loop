"""Use the existing genre wheel, characters and rotating pairs of locations."""
import difflib
import json
import re
import unicodedata
from pathlib import Path
from loop_media import call
import loop_queue as queue
from cases import CASES
from stick_studio import casting, locations, story_brief

from .check import VERSION
SCRIPTS = json.loads(Path(__file__).with_name('scripts.json').read_text())
FIRST_TAKES = {int(n): data for n, data in
               json.loads(Path(__file__).with_name('first_takes.json').read_text(encoding='utf-8')).items()}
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

def authored(n):
    return n in BOARDS or n in FIRST_TAKES


def premise(n):
    """Rotate human conflicts within the existing genre slots."""
    genre = queue.ORDER[(n-1) % len(queue.ORDER)]
    if genre == 'P':
        return story_brief(n).replace('shot 10','beat 10')
    angles = {
        'J': ('Someone takes credit for work they never did.', 'A worker loses money to an unfair rule.',
              'A broken promise costs a livelihood.', 'Someone is blamed for a costly mistake.'),
        'B': ('A partner keeps a costly promise to someone else.', 'A trusted friend sells a shared dream.',
              'A relative profits from a confidence.', 'Someone risks a relationship for a secret favor.'),
        'F': ('A sibling inherits a burden no one mentioned.', 'A parent quietly backed only one sibling.',
              'Unpaid care divided a family.', 'A family sacrifice was credited to the wrong person.'),
        'S': ('A second job threatens a close relationship.', 'A second identity puts a family promise at risk.',
              'Someone is quietly paying for another adult’s mistake.'),
        'E': ('An apparent rejection hides a sacrifice.', 'A long-awaited win hurts the person who made it possible.'),
    }
    cycle, pos = divmod(n-1, len(queue.ORDER))
    choices = angles[genre]
    idea = choices[(queue.ORDER[:pos].count(genre) + cycle) % len(choices)]
    ending = ('Earn a proportionate, nonviolent reversal using the offender’s own action.'
              if genre == 'J' else 'Make the choice cost something real.')
    return f'Conflict to adapt: {idea} {ending}'


# Keep the tension if a generated headline gives the verdict away. Reuse only
# complete words from this same story. No extra model call or upload failure.
VERDICT = re.compile(r"\b(cleared (?:him|her|them|my|his|the)|proved|solved|"
                     r"exposed|revealed|confessed|saved|was actually|real culprit)\b", re.I)


def suspense_title(title, parts, titles):
    if not VERDICT.search(title):
        return title
    first = re.split(r'(?<=[.!?])\s+', title, maxsplit=1)[0]
    spoken = ' '.join(p['line'] for p in parts[:2])
    for line in (first, spoken):
        if (4 <= len(line.split()) <= 12 and len(line) <= 80 and not VERDICT.search(line)
                and line.rstrip('”"').endswith(('.', '?', '!'))
                and all(difflib.SequenceMatcher(None,line.lower(),old.lower()).ratio() <= .86 for old in titles)):
            return line
    return title


def line_text(s,limit):
    if not isinstance(s,str) or not s.strip() or len(s)>limit or re.search(r'[\x00-\x1f<>]',s):
        raise ValueError("Invalid text")
    return s.strip()

def card_text(value,which):
    # Allow an extra line without truncating dates, amounts or proper names.
    try:
        text=line_text(value,240)
        text=unicodedata.normalize('NFC'," ".join(text.split()))
        # Retain accented names, curly quotes, prices, codes and punctuation.
        # Fail visibly on stray letters from another script or a dangling cut.
        if not any(ch.isalnum() for ch in text) or any(
            unicodedata.category(ch).startswith('C') or
            (ch.isalpha() and not unicodedata.name(ch,'').startswith('LATIN '))
            for ch in text
        ):
            raise ValueError()
        if re.search(r'(?:[,;…-]|\.{2,}|\s(?:the|an|a|and|with|of)|,\s*[a-z])$',text.rstrip('"”')):
            raise ValueError()
        if len(text)<=22:return text
        breaks=[i for i,ch in enumerate(text) if ch==" " and max(i,len(text)-i-1)<=22]
        if not breaks:raise ValueError()
        return text
    except ValueError as error:
        raise ValueError(f"{which} needs a complete English label or value. Rewrite this card using whole words, up to 16 characters per field.") from error


def split_clue(card,spoken_words):
    # Catch a word cut exactly at the schema boundary even without a hyphen.
    # Use the story itself as evidence, never a dictionary of approved names.
    for left,right in zip(card,card[1:]):
        a=re.search(r'[^\W\d_]+$',left)
        b=re.match(r'[^\W\d_]+',right)
        if a and b and b[0].islower():
            prefix,suffix=a[0].casefold(),b[0].casefold()
            if prefix+suffix in spoken_words and not {prefix,suffix} & spoken_words:
                return prefix+suffix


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
    spoken_words=set(re.findall(r'[^\W\d_]+',' '.join(p['line'] for p in parts).casefold()))
    for key,card in zip(('opening','discovery','outcome'),clues):
        if len(card)==3 and (word:=split_clue(card,spoken_words)):
            problems.append(f'{key} splits "{word}" across fields. Give each field a short, complete label or value.')
    if len(parts)==24 and not 101<=count<=132:
        problems.append(f'Currently {count} words. Write 110 spoken words total')
    if len({p['mood'] for p in parts})<3 or len({p['action'] for p in parts})<3 or len({p['focus'] for p in parts})<2:
        problems.append('Vary the action, emotions and focus')
    if problems:
        raise ValueError('\n'.join(problems))
    for i,mode in [(1,'proof1'),(12,'proof2'),(20,'proof3'),(10,'walk'),(23,'finale')]:
        parts[i]['show']=mode
    # If the lead is reading a message, cut from its text to the reader.
    # Other openings stay face first. Neither path adds a shot.
    if parts[0]['action'] == 'read' and d['prop'] in ('phone','letter','ticket'):
        parts[0]['show'], parts[1]['show'] = 'proof1', 'action'
        parts[1]['action'] = 'react'
    # A short beat between two complete opening sentences, never mid-phrase.
    # Let the audience register the opening loss and the later piece of proof.
    if parts[0]['line'].rstrip('”"').endswith(('.', '?', '!')):
        parts[0]['pause'] = .16
    parts[1].update(speed=.99, pause=.27)
    parts[12]['speed'] = .97
    parts[13]['speed'] = .97
    d['title'] = suspense_title(d['title'], parts, titles)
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
    short=dict(type='string', pattern=r'^[^\s<>]([^<>\n\r\t]{0,14}[^\s<>,;…-])?$',
               description="A standalone English label or value in whole words, 1-16 characters including spaces.")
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

def repeated_plot(logline, seen):
    # Check the actual conflict and resolution, including unpublished masters.
    # A changed headline, punctuation or two new names can hide a rerun.
    def words(text):
        return re.findall(r"[a-z0-9]+", unicodedata.normalize("NFKC", text).casefold())
    current = words(logline)
    for item in seen:
        old = words(item.get("logline", ""))
        if old and current == old:
            return True
        if min(len(current), len(old)) >= 12:
            common = set(current) & set(old)
            if len(common) >= 10 and difflib.SequenceMatcher(
                    None, current, old, autojunk=False).ratio() >= .81:
                return True
    return False


def ending_direction(n):
    return (
        "A refusal protects someone but closes a door.",
        "Resolve it by returning something the lead could have kept.",
        "The harmed person sets the terms of a new agreement.",
        "The person who benefited must undo the damage in public.",
        "A shared repair changes who controls the next decision.",
        "The lead keeps one promise at the cost of another.",
        "Someone gives up a real advantage to correct a mistake.",
    )[(n-1) % 7]


def write(state):
    n=state['next']
    if n in BOARDS:return scripted(n)
    seen=(state['published']+state['ready'])[-45:]
    titles=[x.get('title') or (queue.delivery_title(x) if 'sha256' in x else x['metadata']['title'])
            for x in seen]
    if n in FIRST_TAKES:
        return prepare(dict(FIRST_TAKES[n]),n,titles)
    man,woman,bond=casting(n)
    room,other=locations(n)
    # Show the writer how previous stories ended. Opening fragments alone
    # were encouraging new settings for the same last-minute refunds.
    recent = json.dumps([r['logline'] if len(r['logline']) <= 168 else
                         r['logline'][:74]+'…'+r['logline'][-88:]
                         for r in reversed(seen[-5:])], ensure_ascii=False)[:880]
    prompt=f"""Original Mystery Loop short, {queue.topic(n)}. Two adults in America today. {premise(n)}
Warm male storyteller, close third person, past tense, natural US English. Name {woman} (woman) and {man} (man) early. They are {bond} or another plausible pair. Only these two appear. No other voices, real people, brands, children, violence, advice or fantasy.
Exactly 12 beats. Each has linked spoken phrases a (4-5 words) and b (5-6 words). Aim for 108-118 words. Vary rhythm. Spell numbers aloud. No stage directions, labels, colons or markdown.
At the {room}, name the person and costly loss in phrase one, a contradiction in phrase two. Beats 2-5 show the bond, a plausible misunderstanding and contrary clue. Walk to the {other} by choice in beat 6. Beat 7 reveals evidence. By 10 explain who did what and why. Show the cost in 11. Ending idea: {ending_direction(n)} Beat 12 reinterprets the opening. Clear by ear. No filler, moral, shock bait, cliffhanger or CTA.
Show action then reaction. Focus on the acting person. Open close on the affected face. Vary focus, at least four moods and actions. Track one object. Only hand it over with focus on the giver. Walk in beat 6, open or reveal in beat 7.
Closeups in beats 1, 7, 11 show printed stakes, evidence and consequence in order. Each needs a heading, label and concrete detail. Whole English words or values, 1-3 words per field, max 16 characters including spaces. Never split a word. Speak the key clue when shown.
Title 5-12 words under 80 characters. First person, lead with who hurt whom or what was lost. No solution, culprit reveal or verdict in title or teaser. Ask a specific viewer question ending with ?. Logline gives cause and ending. Avoid these conflicts AND outcomes: {recent}"""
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
        try:
            cut = prepare(json.loads(answer['message']['content']),n,titles)
            if repeated_plot(cut['logline'], seen):
                raise ValueError("Repeated story. Change the conflict, evidence, decision and outcome across all beats.")
            return cut
        except (TypeError,ValueError,KeyError) as e:
            if attempt:raise
            # Return the rejected draft for targeted repair, within the existing two calls.
            if isinstance(answer['message'].get('content'),str):
                payload['messages'].append(dict(role='assistant',content=answer['message']['content']))
            payload['messages'].append(dict(role='user',content=(
                'Return the complete script, preserving valid fields and correcting all of these issues. '
                'Use 12 pairs with about 9 words per pair, 110 words overall.\n'+str(e)[:2000])))

