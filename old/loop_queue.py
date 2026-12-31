"""Mystery Loop • durable FIFO. Only the MP4 lives in Actions artifacts."""
import json
import hashlib
import re
import os
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import release_clock as clock

STATE = Path("loop_queue.json")
NY = ZoneInfo("America/New_York")
TARGET = 5
MONTHLY_ATTEMPTS = 80
ORDER = "JBFSEPBFJSFPEJSJBFPB"
TOPICS = dict(P="Everyday psychology", J="Revenge and justice", B="Betrayal and infidelity",
              F="Family secrets", S="Secret lives", E="Emotional reversal")
assert Counter(ORDER) == dict(J=4, B=4, F=4, S=3, E=2, P=3)

def topic(n):
    return TOPICS[ORDER[(n - 1) % len(ORDER)]]

def utc():
    return datetime.now(timezone.utc)

def slot(when):
    return clock.current(when)


# For already rendered masters, edit only the outbound title after the full
# manifest, story and movie check. A recut with another digest won't match.
DELIVERY_TITLES = {
    (20, "e727ff00856824e56953744a4889bfe323f97b7bdf1e5d6b4a39a8cf040ef75d"):
        "Mae Suspected an Affair. Then She Saw the Laundromat Receipt.",
    (21, "926d51a7f9107cfce142d64d9e7b7f2f65135be3f080c7622f92490a23fc0446"):
        "Zoe Suspected Max. His Train Ticket Pointed to a Thief.",
    (22, "6433212bee545c2e708a794a093fa2b60efbb256452223706479e0d8a1cd6aaa"):
        "Why Did Nina Keep Handing Over the Same Cracked Phone?",
    (22, "b853a1bdb0f54e259fc74a7c06a3c5d86771c6d6bf8c78b55d606f5ffb0e287f"):
        "My Cousin Asked Me to Be His Alibi. We Really Went Fishing.",
    (23, "7260dfc5fadf37167392d56842e519e8a8aed1c6cc2c8888994b8a14c0229ff2"):
        "He Snatched the Card I Needed to Keep My Bookshop",
    (24, "e3504af1fa564c085c7e0d05f3e8a49e201b8a6baf25943e923f4c5215bea91b"):
        "Was My Brother About to Cost Us the Sale?",
}


def delivery_title(item):
    return DELIVERY_TITLES.get((item["n"], item["sha256"]), item["metadata"]["title"])


def story_description(story, n):
    """Build a spoiler-free intro from the same shots used for speech and captions."""
    def clean(value):
        return ' '.join(re.sub(r'[<>#]', '', value).split()) if isinstance(value, str) else ''
    def terms(value):
        return set(re.findall(r"[a-z0-9]{4,}", value.casefold())) - {
            'when', 'would', 'about', 'that', 'there', 'this', 'what', 'their', 'with',
            'your', 'they', 'just', 'then', 'have', 'story', 'from', 'watch', 'could'}
    lines = [clean(shot['line']) for shot in story['shots']]
    spoken = terms(' '.join(lines))
    if not spoken or story.get('n', n) != n:
        raise ValueError('Wrong or empty episode narration')
    teaser = clean(story.get('teaser'))
    if (not 8 <= len(teaser.split()) or len(teaser) > 220 or '://' in teaser
            or len(terms(teaser) & spoken) < 2):
        opening = []
        for line in lines[:6]:
            opening.append(line)
            if len(' '.join(opening).split()) >= 12 and line.rstrip('”"’').endswith(('.', '?', '!')):
                break
        teaser = ' '.join(opening).strip()
    if not teaser:
        raise ValueError('No story opening')
    parts = [teaser]
    question = clean(story.get('question'))
    if ('?' not in teaser and question.endswith('?') and len(question) <= 140
            and '://' not in question and terms(question) & spoken):
        parts.append(question)
    tag = dict(J='Justice', B='Betrayal', F='FamilySecrets', S='SecretLives',
               E='EmotionalStories', P='Psychology')[ORDER[(n-1)%len(ORDER)]]
    parts.append('Original animated fiction. Narrated with Kokoro AI.'
                 if story.get('voice') == 'kokoro-local' else 'Fictional story with AI-generated voices.')
    parts.append(f'#Shorts #StickFigureAnimation #{tag} #MysteryLoop')
    return '\n\n'.join(parts)


def delivery_metadata(item, directory, key):
    """Keep the checked master and FIFO manifest immutable, including queued episodes."""
    meta = dict(item['metadata'], title=delivery_title(item), delivery_slot=key)
    if item['n'] >= 14:
        story = json.loads((Path(directory) / 'story.json').read_text(encoding='utf-8'))
        if story['title'] != item['metadata']['title'] or story.get('n') != item['n']:
            raise ValueError('Unexpected episode for upload description')
        meta['description'] = story_description(story, item['n'])
    desc = meta.get('description')
    if not isinstance(desc, str) or not desc.strip() or len(desc.encode()) > 5000:
        raise ValueError('Missing or invalid story description')
    return meta


def checked_status(receipt, pending, env):
    if (receipt.get("verified") is not True or not receipt.get("video_id")
            or not receipt.get("video_url") or receipt.get("channel_id") != env["YOUTUBE_CHANNEL_ID"]
            or receipt.get("run") != env["GITHUB_RUN_ID"] or receipt.get("slot") != pending["slot"]
            or receipt.get("requested_privacy") != "public"):
        raise RuntimeError("Receipt does not match this public release")
    if receipt.get("privacy") == "public":
        return {"status": "public"}
    if receipt.get("privacy") == "private":
        try:
            if clock.parse(receipt["publish_at"]) == clock.target(pending["slot"]):
                return {"status": "scheduled", "publish_at":receipt["publish_at"]}
        except (TypeError, KeyError, AttributeError, ValueError):
            pass
    raise RuntimeError("Neither public nor scheduled for the exact release time")


def load():
    state = json.loads(STATE.read_text()) if STATE.exists() else {
        "next": 1, "ready": [], "published": [], "pending": None}
    ids = [x["n"] for x in state["published"] + state["ready"]]
    archived = [item["n"] for item in state.get("archived", [])]
    # A one-off premiere can precede the older buffered episode.
    order = [n for n in ids if n != 9] if any(
        x["n"] == 9 and x["slot"] == "premiere-9" for x in state["published"]) else ids
    if order != sorted(order) or sorted(ids + archived) != list(range(1,state["next"])) or len(state["ready"]) > TARGET:
        raise RuntimeError("Unexpected queue order. Inspect loop_queue.json")
    return state

def save(state):
    STATE.write_text(json.dumps(state, indent=2, ensure_ascii=False)+"\n")

def write(**pairs):
    with open(os.environ["GITHUB_OUTPUT"], "a") as file:
        for key,value in pairs.items():
            print(f"{key}={value}", file=file)

def note(msg):
    print(msg, flush=True)
    with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as file:
        print(msg+"\n",file=file)

def checksum(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def due(now, created, event, confirmed, cron, done):
    if event == "workflow_dispatch" and confirmed == "true":
        key = "manual-" + os.environ["GITHUB_RUN_ID"]
        return "" if key in done else key
    if event!="schedule":
        return ""
    if cron in clock.PROBES:
        key = clock.choose(cron,created,now)
        return key if key and key not in done else ""
    # Compatibility for queued runs of the earlier workflow.
    key = slot(created)
    if key != slot(now) or key in done:
        return ""
    # Different cron entries let a delayed noon check expire at 7 pm.
    if key[-2:] != {"0 12 * * *":"12","23 15 * * *":"12",
                    "0 19 * * *":"19","23 22 * * *":"19"}.get(cron):
        return ""
    return key

def main(action):
    state = load()
    queue = state["ready"]
    env = os.environ
    if action == "plan":
        if state["pending"]:
            raise RuntimeError("Previous upload is unconfirmed. Check YouTube Studio and the receipt in the run linked in loop_queue.json before resuming.")
        event = env["GITHUB_EVENT_NAME"]
        created = utc()
        if event == "schedule":
            raw = subprocess.check_output(["gh","api",f"repos/{env['GITHUB_REPOSITORY']}/actions/runs/{env['GITHUB_RUN_ID']}","--jq",".created_at"], text=True)
            created = datetime.fromisoformat(raw.strip().replace("Z","+00:00"))
        key = due(utc(),created,event,env.get("CONFIRM","false"),env.get("CRON",""),
                  {x["slot"] for x in state["published"]})
        if not queue:
            key = ""
        note(f"Ready before run: {len(queue)}. " + (f"Publish {key}." if key else "Queue maintenance only."))
        if key or (event=="push" and queue):
            item = queue[0]
            write(slot=key, artifact=int(item["artifact"]), run=int(item["run"]),
                  refresh=str(item.get('format')=='illustrated-1').lower())
    elif action == "reserve":
        key = env["SLOT"]
        if not key or state["pending"] or any(x["slot"]==key for x in state["published"]):
            raise RuntimeError("Duplicate reservation")
        item = queue[0]
        if item["n"]>=14:
            from cinema.check import check
            check(item,"delivery")
        if checksum("delivery/short.mp4") != item["sha256"]:
            raise RuntimeError("Downloaded MP4 checksum mismatch")
        if env.get("PLANNED_RELEASE"):
            if env["PLANNED_RELEASE"] != key:
                raise RuntimeError("Unexpected release key")
            clock.delivery("public")
        meta = delivery_metadata(item, "delivery", key)
        title = meta['title']
        Path("upload.json").write_text(json.dumps(meta))
        state["pending"] = dict(n=item["n"],slot=key,run=env["GITHUB_RUN_ID"],title=title)
        save(state)
    elif action == "confirm":
        receipt = json.loads(Path("youtube_upload_result.json").read_text())
        pending = state["pending"]
        if (not pending or pending["run"] != env["GITHUB_RUN_ID"] or not queue
                or pending["n"] != queue[0]["n"] or any(
                    x["slot"] == pending["slot"] or x.get("video_id") == receipt.get("video_id")
                    for x in state["published"])):
            raise RuntimeError("Missing or duplicate upload reservation")
        status = checked_status(receipt,pending,env)
        item = queue.pop(0)
        state["published"].append(dict(n=item["n"],slot=pending["slot"],topic=item["topic"],
            title=pending["title"],logline=item["logline"],video_id=receipt["video_id"], **status))
        state["pending"] = None
        save(state)
        label = "Scheduled for " + status["publish_at"] if status["status"]=="scheduled" else "Public"
        note(label+" "+receipt["video_url"]+f". Ready now: {len(queue)}.")
    elif action=="refill":
        # Resume an interrupted refill even if the first new MP4 already landed.
        need = deficit(state)
        if env.get("GITHUB_EVENT_NAME")=="push":
            need=0
        if need:
            state["restocking"] = True
            save(state)
        write(count=need)
        note(f"Refill: {need}. Ready videos: {len(queue)}.")
    elif action=="enqueue":
        item = json.loads(Path("render/item.json").read_text())
        if state["pending"] or item["n"]!=state["next"] or len(queue)>=TARGET:
            raise RuntimeError("Unexpected enqueue request")
        if item["topic"]!=topic(item["n"]) or item["sha256"]!=checksum("render/short.mp4"):
            raise RuntimeError("Wrong episode or changed MP4")
        if item["n"]>=14:
            from cinema.check import check
            check(item,"render")
        item.update(artifact=int(env["ARTIFACT"]), run=int(env["GITHUB_RUN_ID"]), created=utc().isoformat())
        queue.append(item)
        state["next"] += 1
        state["restocking"] = len(queue)<TARGET
        save(state)
        note(f"Ready #{item['n']} · {item['topic']} · {len(queue)}/{TARGET}")
    else:
        raise ValueError(action)

def deficit(state):
    if state.get("pending"):
        return 0
    used = state.get("stick_attempts", {}).get(utc().strftime("%Y-%m"), 0)
    return max(0, min(2, TARGET - len(state["ready"]), MONTHLY_ATTEMPTS - used))

if __name__ == "__main__":
    main(sys.argv[1])
