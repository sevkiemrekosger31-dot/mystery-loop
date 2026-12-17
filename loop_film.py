"""Standalone US microdramas, narrated in English. All content is fictional."""
import base64
import difflib
import io
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import time
import wave
from datetime import datetime, timezone

import numpy as np
from PIL import Image, ImageOps
import requests
from loop_queue import load, topic, checksum

OUT = Path("render")
RATE = 24000
FPS = 25
# Editorial seeds are deliberately varied, including the kind of evidence and resolution.
SEEDS = [
    "A banquet manager pockets a tip for the catering crew. A bride's uncut wedding video catches the handoff. Let the crew act.",
    "A wedding photographer spots her supposedly single boyfriend at a rehearsal dinner. A toast changes what she thought she knew.",
    "At a memorial two adult daughters have each been told they were an only child. A spare folding chair is the clue.",
    "An accountant who leaves early every Wednesday has a second job no one expects at a roller rink.",
    "A gruff neighbor keeps buying a home baker's ugly first pancake. His quiet reason comes out at closing.",
    "A landscape designer is erased from a hotel pitch. The client asks about one tree only the designer knows why to save.",
    "Two people discover the same partner is using the same diner for dates. The server recognizes an anniversary ritual.",
    "Old library checkout cards connect estranged sisters to the woman who paid their community college tuition.",
    "A landlord blames a renter for a cracked tile. A listing photo proves when it happened. Specific, proportionate repair.",
    "An airport janitor has been quietly translating reunions for strangers and hiding it from his family.",
    "A recipe box at an estate sale reveals why two branches of a family never ate together.",
    "A spouse discovers the emergency contact on a dance competition entry form and asks one precise question.",
    "A repair shop returns an old cassette deck with a recording that changes the customer's memory of her father.",
    "A festival organizer takes credit for a volunteer's accessible design. One overlooked test restores credit.",
    "A bus driver's weekend identity as a stage magician is exposed when the wrong suitcase opens.",
    "A coworker steals a pastry chef's signature dish. A guest with an old menu brings the truth to light.",
    "A fiancé sold the same sentimental promise to two people. They meet at the watch repair counter.",
    "A faded bowling league photo reveals who kept the family business alive during a long strike.",
    "A moving company holds a missing box against an employee. A packing contest photo vindicates her.",
    "A husband forgets to mute a shared car calendar. The other woman has already pieced it together."
]
SYSTEM = """Write a complete, original 40-55 second vertical drama for adults in everyday American English.
Output one JSON object only, no markdown. It is fictional entertainment. Use invented adult characters,
unbranded American places. No minors, real people, public figures, allegations, politics, hate,
sexual imagery, abuse, gore, self-harm, threats, dangerous actions, or legal, financial or medical advice.
Genre must match the assignment. Fair consequences, believable clues and clear emotional cause/effect.
Use seven cinematic shots. One spoken line per shot. Open on the most surprising concrete conflict.
The first 5-8 spoken words must work as a hook. First-person narration by a protagonist plus short
direct dialogue. Give each recurring speaker a consistent voice. Use at least two distinct voices.
Exactly 95-112 spoken words total. End with a decisive action or line that changes how we read the opening.
No intro, call to action, cliffhanger, recap, generic moral, numbered parts, hashtags or spoiler title.
Never repeat supplied recent titles, premises, signature props or resolutions. Do not reuse stock twists.
Return {"title":"specific US English hook under 80 characters","logline":"one sentence including resolution",
"cast":"identifiers, ages 25+, facial features, outfits and hair of up to three adults",
"shots":[{"line":"words spoken only","voice":"coral","delivery":"brief direction for actor",
"visual":"concrete visible moment, named character(s), expression, gesture, setting, angle and lighting"}]}.
Only voice codes coral (female), onyx (male), nova (female), echo (male). Use a different code per person.
Shot one must be a clear cinematic view of the lead, preferably with the second character for visual reference.
Vary the shot size, detail, environment and blocking. Do not rely on written text to explain the story."""

def validate(story, previous):
    def check(t,limit):
        return isinstance(t,str) and 0<len(t.strip())<=limit and not re.search(r"[<>\x00-\x1f{}\\]",t)
    if not isinstance(story,dict) or not check(story.get("title"),90) or not check(story.get("cast"),1400) or not check(story.get("logline"),450):
        raise ValueError("Missing or unsafe title, cast or logline")
    for old in previous:
        if any(difflib.SequenceMatcher(None,story[k].lower(),old[k].lower()).ratio()>.86 for k in ("title","logline")):
            raise ValueError("Similar previous story")
    shots=story.get("shots")
    if not isinstance(shots,list) or len(shots)!=7:
        raise ValueError("Need seven shots")
    for s in shots:
        if not isinstance(s,dict) or s.get("voice") not in ("coral","onyx","echo","nova") or not all(check(s.get(k),v) for k,v in (("visual",950),("line",170),("delivery",180))):
            raise ValueError("Invalid shot")
    words=sum(len(s["line"].split()) for s in shots)
    if not 85<=words<=124 or len({s["voice"] for s in shots})<2 or len({s["line"] for s in shots})<7:
        raise ValueError(f"Revise length ({words} words), voice variety or repeated lines")

def screenplay(state):
    from anthropic import Anthropic
    client=Anthropic(timeout=110,max_retries=1)
    n=state["next"]
    previous=[dict(title=x["title"] if "title" in x else x["metadata"]["title"],logline=x["logline"])
              for x in state["published"][-45:]+state["ready"]]
    task=dict(category=topic(n),avoid=previous,seed=SEEDS[n-1] if n<=20 else
        "Invent a fresh original premise. Inspiration: "+random.choice(["a midnight shift","an auction","a small town celebration","a move","a weekend trip","a quiet business","a return home","an awkward public mistake","a lost keepsake","a broken promise"]))
    for attempt in range(3):
        result=client.messages.create(model=os.getenv("ANTHROPIC_MODEL","claude-sonnet-5-5"),max_tokens=5000,
            system=SYSTEM,messages=[dict(role="user",content=json.dumps(task))])
        raw="".join(b.text for b in result.content if b.type=="text")
        try:
            story=json.loads(raw[raw.index("{"):raw.rindex("}")+1])
            validate(story,previous)
            return story
        except ValueError as err:
            task["correction"]="Previous draft failed validation. Rewrite: "+str(err)[:100]
    raise ValueError("No valid script after three drafts")

def call(route,**kwargs):
    for attempt in range(2):
        res=requests.post("https://api.openai.com/v1/"+route,
            headers={"Authorization":"Bearer "+os.environ["OPENAI_API_KEY"]},timeout=(15,240),**kwargs)
        if res.ok or res.status_code not in (429,500,502,503,504) or attempt:
            return res
        time.sleep(10)

def photo(story,shot,ref):
    prompt=("Photoreal vertical 9:16 American independent film still, natural skin, motivated light, subtle grain. "
        "Keep key faces in center 70 percent, away from lower captions. No writing, logos or subtitles. "
        "Fictional adults only. Character continuity guide, only include people specified in shot: "+story["cast"]+
        ". "+("Use reference only for identities and wardrobe. Create a different shot from scratch. " if ref else "")+
        "Shot: "+shot["visual"])
    args=dict(model=os.getenv("IMAGE_MODEL","gpt-image-2.6-flare"),prompt=prompt,size="1024x1536",n=1)
    if ref:
        r=call("images/edits",data=args,files={"image":("cast.png",ref,"image/png")})
        if r.status_code in (400,404,422) and r.json().get("error",{}).get("code") not in ("moderation_blocked","content_policy_violation"):
            print("Reference edit unavailable. Using the written cast description.")
            args["prompt"]=prompt.replace("Use reference only for identities and wardrobe.","")
            r=call("images/generations",json=args)
    else:
        r=call("images/generations",json=args)
    r.raise_for_status()
    img=Image.open(io.BytesIO(base64.b64decode(r.json()["data"][0]["b64_json"]))).convert("RGB")
    if min(img.size)<600:
        raise ValueError("Low resolution image")
    return img

def realtime(shot,direction):
    from websockets.sync.client import connect
    model=os.environ.get("REALTIME_MODEL","gpt-realtime-2.1-mini")
    headers={"Authorization":"Bearer "+os.environ["OPENAI_API_KEY"]}
    buf=bytearray()
    with connect("wss://api.openai.com/v1/realtime?model="+model,additional_headers=headers,open_timeout=25) as ws:
        if json.loads(ws.recv(timeout=20))["type"]!="session.created":
            raise RuntimeError("No realtime session")
        opts={"conversation":"none","output_modalities":["audio"],
              "audio":{"output":{"voice":shot["voice"],"format":{"type":"audio/pcm","rate":RATE}}},
              "instructions":"Voice actor. Perform EXACTLY the user text once, no extra words. "+direction,
              "input":[{"type":"message","role":"user","content":[{"type":"input_text","text":shot["line"]}]}]}
        ws.send(json.dumps({"type":"response.create","response":opts}))
        transcript=""
        while True:
            item=json.loads(ws.recv(timeout=50))
            if item["type"]=="error":
                raise RuntimeError("Realtime speech: "+str(item["error"].get("code")))
            if item["type"]=="response.output_audio.delta":
                buf.extend(base64.b64decode(item["delta"]))
            if item["type"]=="response.output_audio_transcript.done":
                transcript=item["transcript"]
            if item["type"]=="response.done":
                if item["response"]["status"]!="completed":
                    raise RuntimeError("Incomplete narration")
                break
        norm=lambda s: re.sub("[^a-z0-9]","",s.lower())
        if not buf or difflib.SequenceMatcher(None,norm(shot["line"]),norm(transcript)).ratio()<.86:
            raise RuntimeError("Voice transcript diverged from script")
    return bytes(buf)

def speak(shot):
    direction="Natural American English, intimate film dialogue, clear and conversational, about 145 words per minute. "+shot["delivery"]
    if datetime.now(timezone.utc).date().isoformat()<"2027-01-06":
        r=call("audio/speech",json=dict(model="gpt-4o-mini-tts",voice=shot["voice"],
            input=shot["line"],instructions=direction,response_format="pcm"))
        if r.ok:
            return r.content
        if r.status_code not in (400,404):
            r.raise_for_status()
    return realtime(shot,direction)

def run(*args,stdin=None):
    return subprocess.run([str(a) for a in args],input=stdin,check=True,stdout=subprocess.PIPE).stdout

def ff(*args,stdin=None):
    return run("ffmpeg","-v","error","-nostdin","-y",*args,stdin=stdin)

def captions(line,seconds):
    words=line.split()
    groups=[]
    for w in words:
        if not groups or len(groups[-1])>=4 or len(" ".join(groups[-1]+[w]))>21:
            groups.append([])
        groups[-1].append(w)
    if len(groups)>1 and len(groups[-1])==1 and len(groups[-2])>2:
        groups[-1].insert(0,groups[-2].pop())
    weights=[sum(len(w)+3 for w in group) for group in groups]
    def stamp(t):
        c=round(t*100)
        return f"0:{c//6000:02}:{(c//100)%60:02}.{c%100:02}"
    lines=["[Script Info]","ScriptType: v4.00+","PlayResX: 1080","PlayResY: 1920","WrapStyle: 0",
        "[V4+ Styles]","Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
        "Style: Talk,DejaVu Sans,70,&H00FFFFFF,&H00FFFFFF,&H00101018,&H60000000,-1,0,0,0,100,100,0,0,1,5,3,2,90,156,470,1",
        "[Events]","Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for j,group in enumerate(groups):
        start=seconds*sum(weights[:j])/sum(weights)
        end=seconds*sum(weights[:j+1])/sum(weights)
        text=" ".join(group[:-1])+(" " if len(group)>1 else "")+r"{\c&H6ADFFF&}"+group[-1]
        lines.append(f"Dialogue: 0,{stamp(start)},{stamp(end)},Talk,,0,0,0,,"+r"{\fad(45,40)}"+text)
    return "\n".join(lines)+"\n"

def soundtrack(durations,n,voice):
    # Original, seeded score. Drop the bed for a beat just before the reveal.
    rng=np.random.default_rng(n)
    notes=[130.81,146.83,164.81,196,220,261.63,329.63]
    root=2**((n%7-3)/12)
    score=np.zeros(len(voice),dtype=float)
    def note(start,f,amp,span):
        off=int(start*RATE)
        length=min(int(span*RATE),len(voice)-off)
        if length<=0:return
        t=np.arange(length)/RATE
        tone=np.sin(2*np.pi*f*t)+.23*np.sin(2*np.pi*f*2.005*t)
        score[off:off+length]+=amp*tone*np.minimum(t*80,1)*np.exp(-4*t/span)
    reveal=sum(durations[:-1])
    for i,t in enumerate(np.arange(0,len(voice)/RATE,1.55)):
        note(t,root*notes[rng.choice([0,2,3,4,5,6])],.027,3.1)
        note(t,root*notes[(i//2)%4]/2,.033,2.7)
    for t in np.cumsum([0]+durations[:-1]):
        note(t,65,.065,.48)
    score[max(0,int((reveal-.6)*RATE)):int(reveal*RATE)]=0
    for i,k in enumerate([0,2,4,5]):note(reveal+i*.14,root*notes[k],.043,3.5)
    score[-RATE:]*=np.linspace(1,0,RATE)
    return np.clip(voice+score,-.98,.98)

def render(story,n,fixture=False):
    if OUT.exists():shutil.rmtree(OUT)
    OUT.mkdir()
    shots=story["shots"]
    wavs=[]
    for s in shots:
        if fixture:
            t=np.arange(int(RATE*5.85))/RATE
            raw=(6500*np.sin(2*np.pi*330*t)).astype("<i2").tobytes()
        else:
            raw=speak(s)
        a=np.frombuffer(raw,dtype="<i2").astype(float)/32768
        if not .4<=len(a)/RATE<=16 or np.max(abs(a))<.005:
            raise ValueError("Unexpected speech audio")
        wavs.append(a)
    seconds=sum(map(len,wavs))/RATE
    speed=seconds/min(51,max(40,seconds))
    if not .72<=speed<=1.35:
        raise ValueError(f"Abnormal speech duration {seconds:.1f}")
    voices=[]
    durations=[]
    for i,a in enumerate(wavs):
        raw=ff("-f","f32le","-ar",RATE,"-ac",1,"-i","pipe:0","-af",f"atempo={speed},loudnorm=I=-16:TP=-2:LRA=8",
            "-ar",RATE,"-ac",1,"-f","f32le","pipe:1",stdin=a.astype("<f4").tobytes())
        a=np.frombuffer(raw,dtype="<f4")
        frames=math.ceil((len(a)/RATE+(.43 if i>=5 else .15))*FPS)
        durations.append(frames/FPS)
        voices.append(np.pad(a,(0,frames*(RATE//FPS)-len(a))))
    if not 39<=sum(durations)<=55:
        raise RuntimeError(f"Unexpected running time {sum(durations)}")
    voice=np.concatenate(voices)
    sound=soundtrack(durations,n,voice)
    with wave.open(str(OUT/"mix.wav"),"wb") as w:
        w.setparams((1,2,RATE,0,"NONE","not compressed"))
        w.writeframes((sound*32767).astype("<i2").tobytes())
    ref=None
    clips=[]
    for i,(s,dt) in enumerate(zip(shots,durations)):
        print(f"Episode {n}, shot {i+1}/7, {dt:.2f}s",flush=True)
        img=Image.new("RGB",(1080,1920),(40+25*i,44,75)) if fixture else photo(story,s,ref)
        if not i:
            buf=io.BytesIO()
            img.save(buf,"PNG")
            ref=buf.getvalue()
        ImageOps.fit(img,(1080,1920),method=Image.Resampling.LANCZOS).save(OUT/"frame.png")
        (OUT/"captions.ass").write_text(captions(s["line"],dt))
        frames=round(dt*FPS)
        frac=f"on/{frames}"
        z=[f"1.01+0.11*{frac}",f"1.15-0.12*{frac}","1.12",f"1.02+0.12*{frac}"][i%4]
        x=["0.5","0.5",frac,"0.38"][i%4]
        filt=(f"scale=2160:3840,zoompan=z='{z}':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*0.38':"
              f"d={frames}:s=1080x1920:fps={FPS},setsar=1,ass=render/captions.ass,format=yuv420p")
        ff("-i",OUT/"frame.png","-vf",filt,"-frames:v",frames,"-an","-c:v","libx264","-preset","veryfast","-crf",19,"-threads",3,OUT/f"{i}.mp4")
        clips.append(f"file '{i}.mp4'")
    (OUT/"concat.txt").write_text("\n".join(clips)+"\n")
    final=OUT/"short.mp4"
    ff("-f","concat","-safe",0,"-i",OUT/"concat.txt","-i",OUT/"mix.wav","-map","0:v:0","-map","1:a:0",
       "-c:v","copy","-c:a","aac","-b:a","160k","-ar","48000","-movflags","+faststart",final)
    info=json.loads(run("ffprobe","-v","error","-show_streams","-of","json",final))
    v,a=info["streams"]
    if (v["width"],v["height"],v["codec_name"],a["codec_name"])!=(1080,1920,"h264","aac") or abs(float(v["duration"])-float(a["duration"]))>.12 or not 39<=float(v["duration"])<=55.1:
        raise RuntimeError("Video quality gate failed")
    metadata={"title":story["title"],"description":"An original fictional short drama from Mystery Loop. All characters and events are fictional. AI-generated visuals and voices.\n\n#Shorts #Drama #MysteryLoop","synthetic":True}
    item=dict(n=n,topic=topic(n),metadata=metadata,logline=story["logline"],sha256=checksum(final))
    (OUT/"item.json").write_text(json.dumps(item,indent=2))
    (OUT/"story.json").write_text(json.dumps(story,indent=2))

if __name__=="__main__":
    state=load()
    if state["pending"] or len(state["ready"])>=5:
        raise RuntimeError("Unconfirmed upload or full queue")
    render(screenplay(state),state["next"])
