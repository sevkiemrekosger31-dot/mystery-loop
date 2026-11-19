"""Mystery Loop story planner. Generates one next part; never uploads a video."""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from anthropic import Anthropic

ROOT = Path(__file__).resolve().parent
STATE = ROOT / "story_state.json"
OUT = ROOT / "output"
MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5")


def ask_json(client, instructions, payload):
    response = client.messages.create(
        model=MODEL,
        max_tokens=6000,
        temperature=0.8,
        system=instructions,
        messages=[{"role": "user", "content": json.dumps(payload, ensure_ascii=False)}],
    )
    raw = "".join(block.text for block in response.content if block.type == "text").strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    return json.loads(raw)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    state = json.loads(STATE.read_text(encoding="utf-8"))
    client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    active = state["active_series"]
    if active is None:
        number = state["next_series_number"]
        active = ask_json(client, """You are an original English-language atmospheric horror serial showrunner. Return ONLY valid JSON. Create a fresh, distinct series (not Eli Carter, motel or Starlite), with a coherent arc of 3 to 7 parts. Never use existing copyrighted characters, gore, or shock jumpscares. Each story must have a new setting, recurring characters, and a distinct mystery. Provide JSON keys: title (string), premise (string), total_parts (integer 3-7), characters (array of objects with id,name,appearance,clothes,colors), locations (array of objects with id,description), arc (array of exactly total_parts short part objectives), clues (empty array), choices (empty array), summary (empty string). Keep all character and location descriptions visually concrete for 2D stick-figure animation. No other keys required.""", {"series_number": number, "recent_series": state["history"][-5:], "settings": state["settings"]})
        require(3 <= active["total_parts"] <= 7, "Invalid number of parts")
        require(len(active["arc"]) == active["total_parts"], "Story arc length mismatch")
        active["number"] = number
        active["next_part"] = 1
        active["published_parts"] = []
    part = active["next_part"]
    total = active["total_parts"]
    video = ask_json(client, """You write ONE next episode-part of a serialized original English-language atmospheric horror Shorts story. Return ONLY valid JSON with keys: hook_text, recap_line, scenes, choice_a, choice_b, chosen, why_chosen, title, description, pinned_comment, summary, new_clues. scenes must be an array of 8 to 16 objects each with vo, caption, prompt, sfx, seconds (number). All scene prompts must feature minimalist 2D stick-figure animation, dark cinematic illustrated backgrounds, vertical 9:16, no text. Keep character appearance/clothing/locations IDENTICAL to the supplied story bible; never invent a redesign. Dialogue and narration must form a compelling self-contained part with continuity, a meaningful reveal, and a final A/B question. The AI chooses the canonical branch; never claim viewers decide the story. Include the two choices and the exact question 'What would YOU do? Comment A or B.' in the description, plus 'Subscribe and stay tuned for the next part!', and placeholders {PART1_LINK}, {PREV_LINK}, {PLAYLIST_LINK}, {MUSIC_SOURCE} and hashtags #horror #horrorstory #scarystories #choosethestory #shorts. Aim for 45-90 seconds spoken+on-screen; sum seconds 45-90. The final part resolves the main mystery but may leave a light teaser for a new unrelated series. Avoid repetitive scenes. Return concise 1-2 sentence summary of events and array new_clues.""", {"series": active, "part": part, "total_parts": total, "part_objective": active["arc"][part-1], "settings": state["settings"]})
    scenes = video["scenes"]
    require(8 <= len(scenes) <= 16, "Invalid scene count")
    duration = sum(float(scene["seconds"]) for scene in scenes)
    require(45 <= duration <= 90, f"Duration {duration} outside 45-90 seconds")
    require(video["chosen"] in ("A", "B"), "Chosen option must be A or B")
    video.update({"series_number": active["number"], "series_title": active["title"], "part": part, "total_parts": total, "duration_seconds": duration, "badge_color": "red" if part == 1 else ("gold" if part == total else "blue"), "generated_at": datetime.now(timezone.utc).isoformat()})
    OUT.mkdir(exist_ok=True)
    path = OUT / f"series_{active['number']:03d}_part_{part:02d}.json"
    require(not path.exists(), "Part already exists; refusing to overwrite")
    path.write_text(json.dumps(video, ensure_ascii=False, indent=2), encoding="utf-8")
    # Planning state advances ONLY after a successful JSON generation. This is NOT publication state.
    active["summary"] = (active.get("summary", "") + " " + video["summary"]).strip()[-6000:]
    active.setdefault("clues", []).extend(video.get("new_clues", []))
    active.setdefault("choices", []).append({"part": part, "chosen": video["chosen"], "a": video["choice_a"], "b": video["choice_b"]})
    active["next_part"] = part + 1
    if part == total:
        state["history"].append({"number": active["number"], "title": active["title"], "parts": total, "summary": active["summary"][-600:]})
        state["next_series_number"] = active["number"] + 1
        state["active_series"] = None
    else:
        state["active_series"] = active
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {path} ({duration:.1f}s); NOT rendered or uploaded")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
