
"""Mystery Loop — OpenAI story engine. Generates one part per run."""
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from openai import OpenAI

ROOT = Path(__file__).resolve().parent
STATE = ROOT / "story_state.json"
OUT = ROOT / "output"
MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

STYLE = (
    "minimalist 2D stick figure horror animation, round heads, "
    "thin limbs, dark cinematic illustrated backgrounds, navy "
    "and purple palette, atmospheric shadows, vertical 9:16, no text"
)

def ask_json(system, payload):
    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                temperature=0.7,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": json.dumps(payload, ensure_ascii=False)}
                ],
            )
            return json.loads(response.choices[0].message.content)
        except Exception:
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))

def require(condition, message):
    if not condition:
        raise ValueError(message)

def main():
    state = json.loads(STATE.read_text(encoding="utf-8"))
    active = state["active_series"]

    if active is None:
        number = state["next_series_number"]

        active = ask_json(
            """You are the showrunner of Mystery Loop, an English-language
            atmospheric horror Shorts channel. Return valid JSON only.

            Create a completely original mystery horror story with a
            beginning, escalation, revelations and a satisfying ending.

            Requirements:
            - Choose 3 to 7 parts based on story complexity.
            - New characters and locations for every new series.
            - No recurring Eli Carter or Starlite Motel.
            - Characters are minimalist 2D stick figures.
            - Describe exact head shape, hair, clothes and colors.
            - Every location has a stable visual design.
            - No gore, copyrighted characters or repetitive plots.
            - The final part must resolve the main mystery.

            Return:
            title, premise, total_parts,
            characters (array of id,name,appearance,clothes,colors),
            locations (array of id,description),
            arc (array with one objective per part),
            clues (empty array), choices (empty array),
            summary (empty string).""",
            {
                "series_number": number,
                "recent_series": state.get("history", [])[-5:],
                "settings": state["settings"]
            }
        )

        require(3 <= active["total_parts"] <= 7, "Invalid part count")
        require(len(active["arc"]) == active["total_parts"], "Arc mismatch")

        active["number"] = number
        active["next_part"] = 1
        active["published_parts"] = []

    part = active["next_part"]
    total = active["total_parts"]

    video = ask_json(
        """You create ONE next part of an original serialized horror
        YouTube Shorts story. Return valid JSON only.

        Required keys:
        hook_text, recap_line, scenes, choice_a, choice_b,
        chosen, why_chosen, title, description,
        pinned_comment, summary, new_clues.

        Requirements:
        - 8 to 16 scenes.
        - Each scene has vo, caption, prompt, sfx, seconds.
        - Total planned duration must be 45 to 90 seconds.
        - English narration and subtitles.
        - Maintain exact established character appearances,
          clothing and locations from the supplied series.
        - Every image prompt must describe the characters and
          setting and end with the required visual style.
        - The first seconds contain a powerful hook.
        - Reveal meaningful new information in every part.
        - End with two interesting A/B choices.
        - AI chooses A or B for the canonical next part.
        - Never claim audience voting controls the story.
        - Final part resolves the main mystery.

        YouTube description:
        Include an original teaser, both A/B choices,
        'What would YOU do? Would you choose A or B? Comment below!'
        and 'Subscribe and stay tuned for the next part!'
        Include {PART1_LINK}, {PREV_LINK},
        {PLAYLIST_LINK}, {MUSIC_SOURCE}.
        Include exactly these five hashtags:
        #horror #horrorstory #scarystories
        #choosethestory #shorts.

        The scenes must sum to 45-90 seconds.
        Use this visual style:
        """ + STYLE,
        {
            "series": active,
            "part": part,
            "total_parts": total,
            "part_objective": active["arc"][part - 1],
            "settings": state["settings"]
        }
    )

    scenes = video["scenes"]
    require(8 <= len(scenes) <= 16, "Invalid scene count")

    for scene in scenes:
        scene["prompt"] = scene["prompt"].rstrip(". ") + ". " + STYLE

    duration = sum(float(s["seconds"]) for s in scenes)
    require(45 <= duration <= 90, f"Invalid duration: {duration}")
    require(video["chosen"] in ("A", "B"), "Invalid choice")

    video.update({
        "series_number": active["number"],
        "series_title": active["title"],
        "part": part,
        "total_parts": total,
        "duration_seconds": duration,
        "badge_color": (
            "red" if part == 1 else
            "gold" if part == total else "blue"
        ),
        "generated_at": datetime.now(timezone.utc).isoformat()
    })

    OUT.mkdir(exist_ok=True)
    path = OUT / f"series_{active['number']:03d}_part_{part:02d}.json"

    require(not path.exists(), "Part already exists")
    path.write_text(
        json.dumps(video, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    active["summary"] = (
        active.get("summary", "") + " " + video["summary"]
    ).strip()[-6000:]

    active.setdefault("clues", []).extend(video.get("new_clues", []))
    active.setdefault("choices", []).append({
        "part": part,
        "chosen": video["chosen"],
        "a": video["choice_a"],
        "b": video["choice_b"]
    })

    active["next_part"] = part + 1

    if part == total:
        state["history"].append({
            "number": active["number"],
            "title": active["title"],
            "parts": total,
            "summary": active["summary"][-600:]
        })
        state["next_series_number"] = active["number"] + 1
        state["active_series"] = None
    else:
        state["active_series"] = active

    STATE.write_text(
        json.dumps(state, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )

    print(f"SUCCESS: {path} — {duration:.1f} seconds")
    print("Story generated. Video NOT rendered or uploaded.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
