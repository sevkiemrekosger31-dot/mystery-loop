"""Production media adapters shared by the editor and the initial recuts."""
import base64
from datetime import datetime, timezone
import difflib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import time

from PIL import Image
import requests

OUT = Path("render")
RATE = 24000
FPS = 25

def call(route, *, delays=(20,45,80,125,0), timeout=(15,240), **kwargs):
    # Throttle sequentially on rate limits. Stop immediately on a billing error.
    for attempt, delay in enumerate(delays):
        res=requests.post("https://api.openai.com/v1/"+route,
            headers={"Authorization":"Bearer "+os.environ["OPENAI_API_KEY"]},timeout=timeout,**kwargs)
        if res.ok or res.status_code not in (429,500,502,503,504):
            return res
        try:
            err=res.json().get("error",{})
            kind=err.get("code") or err.get("type") or "unclassified"
        except (ValueError,AttributeError):
            kind="unclassified"
        safe_code=re.sub("[^a-z0-9_.-]","",str(kind).lower())[:55]
        print(f"{route}: HTTP {res.status_code} ({safe_code})",flush=True)
        if safe_code in {"credit_balance_exhausted","insufficient_quota","billing_hard_limit_reached","billing_not_active","usage_limit_reached"}:
            raise RuntimeError("Billing limit: verify OpenAI credits before producing additional episodes.")
        if not delay:
            return res
        retry=res.headers.get("Retry-After","0")
        seconds=max(delay,min(300,int(retry))) if retry.isdigit() else delay
        print(f"Cooling down for {seconds}s before retry {attempt+1}",flush=True)
        time.sleep(seconds)
    raise RuntimeError("Request budget exhausted")

def photo(story,shot,ref):
    prompt=("Photoreal vertical 9:16 American independent film still, natural skin, motivated light, subtle grain. "
        "Keep key faces in center 70 percent, away from lower captions. No writing, logos or subtitles. "
        "Fictional adults only. Character continuity guide, only include people specified in shot: "+story["cast"]+
        ". "+("Use reference only for identities and wardrobe. Create a different shot from scratch. " if ref else "")+
        "Shot: "+shot["visual"])
    if shot.get('on_camera'):
        prompt+=". Strict framing. Show only: "+str(shot['on_camera'])[:160]+". Exclude every other cast member even in the background. Do not copy people from the reference who are not listed here."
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

# Share a single output allowance across the 12 lines, including incomplete responses.
_remaining_output = 3840

def realtime(shot,direction):
    global _remaining_output
    from websockets.sync.client import connect
    model=os.environ.get("REALTIME_MODEL","gpt-realtime-2.1-mini")
    if shot.get("stick"): model="gpt-realtime-2.1-mini"
    headers={"Authorization":"Bearer "+os.environ["OPENAI_API_KEY"]}
    buf=bytearray()
    with connect("wss://api.openai.com/v1/realtime?model="+model,additional_headers=headers,open_timeout=25) as ws:
        if json.loads(ws.recv(timeout=20))["type"]!="session.created":
            raise RuntimeError("No realtime session")
        opts={"conversation":"none","output_modalities":["audio"],
              "audio":{"output":{"voice":shot["voice"],"format":{"type":"audio/pcm","rate":RATE}}},
              "instructions":"Voice actor. Perform EXACTLY the user text once, no extra words. "+direction,
              "input":[{"type":"message","role":"user","content":[{"type":"input_text","text":shot["line"]}]}]}
        if shot.get("stick"):
            if _remaining_output < 96:
                raise RuntimeError("Voice output allowance exhausted")
            opts["max_output_tokens"]=min(768,_remaining_output)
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
                if shot.get("stick"):
                    usage=item["response"].get("usage") or {}
                    _remaining_output-=int(usage.get("output_tokens",opts["max_output_tokens"]))
                if item["response"]["status"]!="completed":
                    details=item["response"].get("status_details") or {}
                    raise RuntimeError("Incomplete narration: "+str(details.get("reason","unknown")))
                break
        norm=lambda s: re.sub("[^a-z0-9]","",s.lower())
        if not buf or difflib.SequenceMatcher(None,norm(shot["line"]),norm(transcript)).ratio()<.86:
            raise RuntimeError("Voice transcript diverged from script")
    return bytes(buf)

def speak(shot):
    direction="Natural American English, intimate film dialogue, clear and conversational, about 145 words per minute. "+shot["delivery"]
    if shot.get("stick"):
        try:
            return realtime(shot,direction)
        except RuntimeError as exc:
            if not str(exc).startswith(("Incomplete narration: max_output_tokens","Voice transcript diverged")):
                raise
            return realtime(shot,direction+" Read just this one line verbatim and stop immediately.")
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


