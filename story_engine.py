
"""Mystery Loop story planner.
Generates one story part per run.
Does not render or upload videos.
"""

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from anthropic import Anthropic

ROOT = Path(__file__).resolve().parent
STATE = ROOT / "story_state.json"
OUT = ROOT / "output"

# Use the model configured in GitHub Actions if available.
# Otherwise, use a dated Claude Sonnet model identifier.
MODEL = os.environ.get(
    "ANTHROPIC_MODEL",
    "claude-sonnet-4-5-20250929"
)


def ask_json(client, instructions, payload):
    response = client.messages.create(
        model=MODEL,
        max_tokens=6000,
        temperature=0.8,
        system=instructions,
        messages=[
            {
                "role": "user",
                "content": json.dumps(
                    payload,
                    ensure_ascii=False
                )
            }
        ],
    )

    raw = "".join(
        block.text
        for block in response.content
        if block.type == "text"
    ).strip()

    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1]
        raw = raw.rsplit("```", 1)[0].strip()

    return json.loads(raw)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_model(client):
    print(f"Requested Claude model: {MODEL}")

    try:
        model = client.models.retrieve(MODEL)
        print(f"Model verified: {model.id}")
    except Exception as exc:
        print(f"Model verification failed: {exc}")

        try:
            print("Available models:")
            models = client.models.list(limit=100)

            for model in models.data:
                print(f" - {model.id}")

        except Exception as list_error:
            print(
                "Could not retrieve model list:",
                list_error
            )

        raise RuntimeError(
            "The configured Claude model is not accessible. "
            "Choose a valid model ID from the available models."
        ) from exc


def main():
    state = json.loads(
        STATE.read_text(encoding="utf-8")
    )

    client = Anthropic(
        api_key=os.environ["ANTHROPIC_API_KEY"]
    )

    check_model(client)

    active = state["active_series"]

    # CREATE A NEW ORIGINAL STORY
    if active is None:
        number = state["next_series_number"]

        active = ask_json(
            client,
            """
You are an original English-language atmospheric
horror serial showrunner for Mystery Loop.

Return ONLY valid JSON.

Create a completely original horror mystery series.

STORY RULES:

1. Each new series must have a unique setting,
   mystery, characters and storyline.

2. Never reuse Eli Carter, Starlite Motel or
   previous characters unless explicitly requested.

3. Each series must contain 3 to 7 parts.
   Choose the number based on story complexity.

4. Plan a complete story arc with a beginning,
   rising suspense, major revelations and finale.

5. Characters must remain visually identical
   throughout every part of the same series.

6. All characters must be designed for minimalist
   2D stick-figure animation.

7. Define exact character appearances:
   head shape, hair, clothes, colors and accessories.

8. Define visually consistent locations.

9. Every part must reveal something new.

10. No gore, copyrighted characters or
    repetitive shock jumpscares.

11. The final part must resolve the central mystery.

12. After the series ends, a completely new
    original story will be created.

REQUIRED JSON KEYS:

{
  "title": "string",
  "premise": "string",
  "total_parts": 3,
  "characters": [
    {
      "id": "string",
      "name": "string",
      "appearance": "string",
      "clothes": "string",
      "colors": "string"
    }
  ],
  "locations": [
    {
      "id": "string",
      "description": "string"
    }
  ],
  "arc": [
    "Part 1 objective",
    "Part 2 objective",
    "Part 3 objective"
  ],
  "clues": [],
  "choices": [],
  "summary": ""
}

The arc must contain exactly total_parts objectives.
""",
            {
                "series_number": number,
                "recent_series": state["history"][-5:],
                "settings": state["settings"]
            }
        )

        require(
            3 <= active["total_parts"] <= 7,
            "Invalid number of parts"
        )

        require(
            len(active["arc"]) == active["total_parts"],
            "Story arc length mismatch"
        )

        active["number"] = number
        active["next_part"] = 1
        active["published_parts"] = []

    part = active["next_part"]
    total = active["total_parts"]

    # GENERATE THE NEXT PART
    video = ask_json(
        client,
        """
You write ONE next part of a serialized original
English-language atmospheric horror Shorts story.

Return ONLY valid JSON.

VIDEO REQUIREMENTS:

- Duration: minimum 45, maximum 90 seconds.
- Format: vertical 9:16.
- Scenes: 8 to 16.
- Every scene includes:
  vo, caption, prompt, sfx, seconds.
- Narration must be in English.
- Captions must be in English.
- Use a deep, calm, mysterious male narrator.
- Maintain continuity with all previous parts.
- Keep character appearances and clothes identical.
- Keep locations visually consistent.
- Do not redesign established characters.
- Never repeat scenes unnecessarily.
- Every part must introduce a meaningful development.
- End with a strong cliffhanger.

VISUAL STYLE:

Minimalist 2D stick-figure horror animation,
round heads, thin limbs, dark cinematic
illustrated backgrounds, navy and purple colors,
atmospheric shadows, subtle red highlights,
vertical 9:16, no text.

CHARACTER CONSISTENCY:

Use the supplied series character descriptions
as the visual identity for every scene.

Describe characters explicitly in scene prompts.

STORY CHOICES:

Every part must contain two meaningful choices:

A - One possible action.
B - Another possible action.

Choose the canonical next action yourself.

Select the option that creates stronger suspense
and story continuity.

Never claim audience voting determines the story.

Include:

"What would YOU do? Comment A or B."

YOUTUBE DESCRIPTION:

Create a unique English description for each part.

Include:
- A suspenseful teaser.
- The actual A and B choices.
- "What would YOU do? Would you choose A or B?"
- "Comment below!"
- "Subscribe and stay tuned for the next part!"
- {PART1_LINK}
- {PREV_LINK}
- {PLAYLIST_LINK}
- {MUSIC_SOURCE}

Include exactly these hashtags:

#horror #horrorstory #scarystories
#choosethestory #shorts

VIDEO TITLE:

Use the following structure:

SERIES {N} | PART {X}/{Y} | {HOOK} #shorts

FINAL PART:

Resolve the central mystery.
Do not leave the main story unfinished.

REQUIRED JSON KEYS:

hook_text
recap_line
scenes
choice_a
choice_b
chosen
why_chosen
title
description
pinned_comment
summary
new_clues

Return valid JSON only.
""",
        {
            "series": active,
            "part": part,
            "total_parts": total,
            "part_objective": active["arc"][part - 1],
            "settings": state["settings"]
        }
    )

    scenes = video["scenes"]

    require(
        8 <= len(scenes) <= 16,
        "Invalid scene count"
    )

    duration = sum(
        float(scene["seconds"])
        for scene in scenes
    )

    require(
        45 <= duration <= 90,
        f"Duration {duration} outside 45-90 seconds"
    )

    require(
        video["chosen"] in ("A", "B"),
        "Chosen option must be A or B"
    )

    video.update({
        "series_number": active["number"],
        "series_title": active["title"],
        "part": part,
        "total_parts": total,
        "duration_seconds": duration,
        "badge_color": (
            "red" if part == 1
            else "gold" if part == total
            else "blue"
        ),
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat()
    })

    OUT.mkdir(exist_ok=True)

    path = OUT / (
        f"series_{active['number']:03d}"
        f"_part_{part:02d}.json"
    )

    require(
        not path.exists(),
        "Part already exists; refusing to overwrite"
    )

    path.write_text(
        json.dumps(
            video,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    # Update story planning memory.
    active["summary"] = (
        active.get("summary", "")
        + " "
        + video["summary"]
    ).strip()[-6000:]

    active.setdefault(
        "clues", []
    ).extend(
        video.get("new_clues", [])
    )

    active.setdefault(
        "choices", []
    ).append({
        "part": part,
        "chosen": video["chosen"],
        "a": video["choice_a"],
        "b": video["choice_b"]
    })

    active["next_part"] = part + 1

    # Start a new story after the final part.
    if part == total:
        state["history"].append({
            "number": active["number"],
            "title": active["title"],
            "parts": total,
            "summary": active["summary"][-600:]
        })

        state["next_series_number"] = (
            active["number"] + 1
        )

        state["active_series"] = None

    else:
        state["active_series"] = active

    STATE.write_text(
        json.dumps(
            state,
            ensure_ascii=False,
            indent=2
        ) + "\n",
        encoding="utf-8"
    )

    print(
        f"Generated {path} "
        f"({duration:.1f}s)"
    )

    print(
        "Story generated successfully. "
        "Video NOT rendered or uploaded."
    )


if __name__ == "__main__":
    try:
        main()

    except Exception as exc:
        print(
            f"ERROR: {exc}",
            file=sys.stderr
        )
        raise
