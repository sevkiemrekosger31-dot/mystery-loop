"""Small, single-call story writer for the animated studio."""
import json
import os
import re
import difflib
import requests
import loop_queue as q

def schema(moods, moves):
    text = dict(type="string")
    def obj(**props):
        return dict(type="object",properties=props,additionalProperties=False,required=list(props))
    def choices(values):
        return dict(type="string",enum=list(values))
    turn = obj(line=text, actor=choices(["man","woman"]), mood=choices(moods), move=choices(moves))
    card = obj(heading=text, top=text, bottom=text)
    return obj(title=text,logline=text,teaser=text,question=text,
               holder=choices(["man","woman"]), prop=choices(["phone","letter"]),
               opening=card, discovery=card, outcome=card, shots=dict(type="array",items=turn))

def prompt(n,cast,locations,brief,recent):
    man,woman,bond=cast
    return f"""Write a fresh standalone Mystery Loop short for US adults, an original fictional {q.topic(n)}.
{man} (man) and {woman} (woman) are {bond}, unless a different adult relationship makes the premise stronger.
{brief}
Only direct conversation between these two people, in the moment. Nobody narrates, describes gestures or tells us what they said. No voiceover, stage directions or speaker labels. One consistent identity per voice. Avoid real people, brands, existing characters, minors, violence, diagnoses and advice.
12 turns exactly. Aim for 96-104 spoken words total, contractions, uneven 4-12 word turns. First line at most 9 words with the personal consequence and a specific contradiction. Establish who might lose what by turn 2. Let us suspect the wrong explanation, then earn the reversal. Show a tangible decision by turn 11. The final line pays off the opening. No life lesson or requests to follow.
Turns 1-5 in the {locations[0]}, then turns 6-12 in the {locations[1]}. Give them a reason to move. Vary gestures, at least three distinct moves. Use at least three moods. Finish gentle or relieved.
Use a single piece of written evidence: a phone with messages, records or transactions, or a physical document. Pick who holds it. We see exactly three close-ups. Opening on line 1, discovery on line 7 (let viewers see proof before characters react), new outcome on line 11. Each must contain the actual words, dates, names or numbers that prove the dialogue. Each card is a heading and two short rows, at most 18 characters per field. No placeholders. Keep speakers, clues and outcomes consistent. Don't rely on other objects appearing on screen.
Title 5-13 words under 80 characters, make a personal puzzle, no spoilers. Logline includes resolution. Teaser describes just the dilemma. Question is a specific choice a viewer could debate without knowing the answer. Avoid previous stories: {json.dumps(recent,ensure_ascii=False)[:1550]}"""

def prepare(data,n,recent,finish):
    def clean(value,limit):
        if not isinstance(value,str) or not value.strip() or len(value)>limit or re.search(r'[<>\x00-\x1f]',value):
            raise ValueError("Bad story text")
        return value.strip()
    data=dict(data)
    title=clean(data['title'],90)
    if len(title.split())<4 or any(difflib.SequenceMatcher(None,title.lower(),x.lower()).ratio()>.84 for x in recent):
        raise ValueError("Vague or repeated title")
    for key,limit in [('teaser',220),('question',140),('logline',500)]:
        clean(data[key],limit)
    if not data['question'].endswith('?'):
        raise ValueError("Incomplete question")
    data['clues']=[[clean(data[k][f],22) for f in ('heading','top','bottom')]
                   for k in ('opening','discovery','outcome')]
    if len({tuple(c) for c in data['clues']})!=3:
        raise ValueError("Repeated evidence")
    if not isinstance(data['shots'],list) or len(data['shots'])!=12:
        raise ValueError("Need 12 turns")
    for s in data['shots']:
        line=clean(s['line'],125)
        if re.search(r'[:\[\]*]|^(he|she) (said|told|nodded|smiled|asked|walked|picked|pointed|looked|set)\b',line,re.I):
            raise ValueError("Speak to each other directly")
        s.update(prop=data['prop'],holder=data['holder'])
    if len(data['shots'][0]['line'].split())>11:
        raise ValueError("Opening takes too long")
    return finish(data,n,recent)

def generate(state,cast,locations,brief,moods,moves,finish):
    n=state['next']
    history=(state['published']+state['ready'])[-12:]
    titles=[s.get('title') or s['metadata']['title'] for s in history]
    recent=[t+' / '+s['logline'][:100] for t,s in zip(titles,history)]
    messages=[dict(role="user",content=prompt(n,cast,locations,brief,recent))]
    payload=dict(model="gpt-5.4-mini",reasoning_effort="none",max_completion_tokens=1650,
                 response_format=dict(type="json_schema",json_schema=dict(name="drama",strict=True,schema=schema(moods,moves))),
                 messages=messages)
    # No network retries on billing or authentication errors. At most one
    # rewrite on a malformed response, before any speech is requested.
    for attempt in range(2):
        r=requests.post("https://api.openai.com/v1/chat/completions",json=payload,
                        headers={"Authorization":"Bearer "+os.environ["OPENAI_API_KEY"]},timeout=(15,100))
        r.raise_for_status()
        answer=r.json()['choices'][0]
        if answer["message"].get("refusal"):
            raise ValueError("Script request declined")
        try:
            return prepare(json.loads(answer["message"]["content"]),n,titles,finish)
        except (ValueError,TypeError,KeyError) as err:
            if attempt:raise
            messages.append(dict(role="user",content="Write a fresh version. Fix this validation issue: "+str(err)[:120]))
