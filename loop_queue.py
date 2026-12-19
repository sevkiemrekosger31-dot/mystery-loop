"""Mystery Loop • durable FIFO. Only the MP4 lives in Actions artifacts."""
import json
import hashlib
import os
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

STATE = Path("loop_queue.json")
NY = ZoneInfo("America/New_York")
LOW, TARGET = 3, 5
ORDER = "JBFSEPBFJSFPEJSJBFPB"
TOPICS = dict(P="Everyday psychology", J="Revenge and justice", B="Betrayal and infidelity",
              F="Family secrets", S="Secret lives", E="Emotional reversal")
assert Counter(ORDER) == dict(J=4, B=4, F=4, S=3, E=2, P=3)

def topic(n):
    return TOPICS[ORDER[(n - 1) % len(ORDER)]]

def utc():
    return datetime.now(timezone.utc)

def slot(when):
    t = when.astimezone(NY)
    if t.hour < 12:
        t -= timedelta(days=1)
        h = 19
    else:
        h = 12 if t.hour < 19 else 19
    return t.strftime("%Y-%m-%d") + f"-{h:02}"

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
        # One authorized premiere. Only the named push may publish episode 6.
        if (event == "push" and queue and queue[0]["n"] == 6 and env.get("GITHUB_EVENT_PATH")
                and queue[0]["sha256"] == "c2ce8df0947e03d05d91af4a40c549885026a5527fe6d7e9977c6d48aa84e4bf"):
            push=json.loads(Path(env["GITHUB_EVENT_PATH"]).read_text())
            if (push.get("head_commit",{}).get("message","").strip()=="Publish animated Mystery Loop premiere 6 now"
                    and push.get("after")==env.get("GITHUB_SHA") and env.get("GITHUB_RUN_ATTEMPT")=="1"):
                key="premiere-6"
        if not queue:
            key = ""
        note(f"Ready before run: {len(queue)}. " + (f"Publish {key}." if key else "Queue maintenance only."))
        if key:
            item = queue[0]
            write(slot=key, artifact=int(item["artifact"]), run=int(item["run"]))
    elif action == "reserve":
        key = env["SLOT"]
        if not key or state["pending"] or any(x["slot"]==key for x in state["published"]):
            raise RuntimeError("Duplicate reservation")
        item = queue[0]
        if checksum("delivery/short.mp4") != item["sha256"]:
            raise RuntimeError("Downloaded MP4 checksum mismatch")
        Path("upload.json").write_text(json.dumps(item["metadata"]))
        state["pending"] = dict(n=item["n"],slot=key,run=env["GITHUB_RUN_ID"])
        save(state)
    elif action == "confirm":
        receipt = json.loads(Path("youtube_upload_result.json").read_text())
        pending = state["pending"]
        if (not pending or pending["run"] != env["GITHUB_RUN_ID"] or pending["n"]!=queue[0]["n"]
            or receipt.get("privacy")!="public" or not receipt.get("video_id")
            or receipt.get("channel_id")!=env["YOUTUBE_CHANNEL_ID"]):
            raise RuntimeError("Upload verification failed")
        item = queue.pop(0)
        state["published"].append(dict(n=item["n"],slot=pending["slot"],topic=item["topic"],
            title=item["metadata"]["title"],logline=item["logline"],video_id=receipt["video_id"]))
        state["pending"] = None
        save(state)
        note("Published "+receipt["video_url"]+f". Ready now: {len(queue)}.")
    elif action=="refill":
        # Resume an interrupted refill even if the first new MP4 already landed.
        need = deficit(state)
        if env.get("GITHUB_EVENT_NAME")=="push" and any(
                x["slot"]=="premiere-6" for x in state["published"]):
            need=0
            if env.get("GITHUB_EVENT_PATH") and state["next"]==9 and not state["pending"]:
                push=json.loads(Path(env["GITHUB_EVENT_PATH"]).read_text())
                if (push.get("head_commit",{}).get("message","").strip()=="Prepare Mystery Loop episode 9 for manual premiere"
                        and push.get("after")==env.get("GITHUB_SHA") and env.get("GITHUB_RUN_ATTEMPT")=="1"):
                    need=1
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
        item.update(artifact=int(env["ARTIFACT"]), run=int(env["GITHUB_RUN_ID"]), created=utc().isoformat())
        queue.append(item)
        state["next"] += 1
        state["restocking"] = len(queue)<TARGET
        save(state)
        note(f"Ready #{item['n']} · {item['topic']} · {len(queue)}/{TARGET}")
    else:
        raise ValueError(action)

def deficit(state):
    n=len(state["ready"])
    return int(n < TARGET and (n<=LOW or state.get("restocking",False)))

if __name__ == "__main__":
    main(sys.argv[1])
