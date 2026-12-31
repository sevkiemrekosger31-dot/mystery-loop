
"""Mystery Loop - Story Generator
Creates one story part per run.
Uses Claude Sonnet 5.5.
Does not render or upload videos.
"""

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from anthropic import Anthropic

ROOT = Path(__file__).resolve().parent
STATE = ROOT / "story_state.json"
OUT = ROOT / "output"

MODEL = os.environ.get(
    "ANTHROPIC_MODEL",
    "claude-sonnet-5-5"
)

MAX_ATTEMPTS = 3
MAX_TOKENS = 12000

STYLE = (
    "minimalist 2D stick-figure horror animation, "
    "round heads, thin limbs, dark cinematic "
    "illustrated backgrounds, atmospheric shadows, "
    "vertical 9:16, no text"
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def ask_json(client, instructions, payload):
    """Request JSON and retry malformed or incomplete output."""

    last_error = None

    for attempt in range(1, MAX_ATTEMPTS + 1):
        print(
            f"Claude JSON attempt {attempt}/{MAX_ATTEMPTS}",
            flush=True
        )

        try:
            response = client.messages.create(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                system=instructions,
                messages=[
                    {
                        "role": "user",
                        "content": json.dumps(
                            payload,
                            ensure_ascii=False
                        )
                    }
                ]
            )

            raw = "".join(
                block.text
                for block in response.content
                if block.type == "text"
            ).strip()

            if response.stop_reason == "max_tokens":
                raise ValueError(
                    "Claude output was truncated at max_tokens."
                )

            if not raw:
                raise ValueError("Claude returned empty text.")

            if raw.startswith("```"):
                raw = raw.split("\n", 1)[1]
                raw = raw.rsplit("```", 1)[0].strip()

            result = json.loads(raw)

            require(
                isinstance(result, dict),
                "Claude must return a JSON object."
            )

            print("Valid JSON received.", flush=True)
            return result

        except (
            json.JSONDecodeError,
            ValueError,
            IndexError
        ) as exc:
            last_error = exc

            print(
                f"Invalid JSON on attempt {attempt}: {exc}",
                flush=True
            )

            if attempt < MAX_ATTEMPTS:
                time.sleep(attempt * 3)

    raise RuntimeError(
        f"Claude failed to return valid JSON "
        f"after {MAX_ATTEMPTS} attempts: {last_error}"
    )


def check_model(client):
    print(f"Requested Claude model: {MODEL}")

    try:
        model = client.models.retrieve(MODEL)
        print(f"Model verified: {model.id}")

    except Exception as exc:
        print(f"Model verification failed: {exc}")

        try:
            models = client.models.list(limit=100)

            print("Available models:")
            for model in models.data:
                print(f" - {model.id}")

        except Exception as list_error:
            print(f"Could not list models: {list_error}")

        raise RuntimeError(
            "Configured Claude model is unavailable."
        ) from exc


SERIES_PROMPT = """
You are the showrunner of Mystery Loop, an original
English-language atmospheric horror Shorts channel.

Return ONLY one valid JSON object.

Create a fresh, original horror mystery series.

RULES:

- Every new series has a unique title and setting.
- Create new characters for each new series.
- Never reuse Eli Carter or Starlite Motel.
- Choose 3 to 7 parts based on story complexity.
- Plan a complete story with a satisfying resolution.
- Each part must reveal new information.
- Keep all characters visually consistent.
- Use minimalist 2D stick-figure animation.
- Give each character an exact visual identity.
- Specify hair, clothing, colors and accessories.
- Keep locations visually consistent.
- Avoid gore and copyrighted characters.
- Avoid repetitive scenes and plots.
- Final part must resolve the main mystery.

REQUIRED JSON STRUCTURE:

{
  "title": "Original story title",
  "premise": "Story premise",
  "total_parts": 3,
  "characters": [
    {
      "id": "character_1",
      "name": "Character name",
      "appearance": "Detailed fixed appearance",
      "clothes": "Fixed clothing",
      "colors": "Fixed colors"
    }
  ],
  "locations": [
    {
      "id": "location_1",
      "description": "Detailed fixed visual description"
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

The arc must contain exactly total_parts entries.
"""


PART_PROMPT = """
You write ONE next part of an original serialized
English-language horror Shorts story.

Return ONLY one valid JSON object.

IMPORTANT:
Keep your JSON concise and syntactically valid.
Do not include markdown or code fences.
Escape quotation marks inside strings.
Do not include literal unescaped newlines in strings.

VIDEO:

- Minimum 45 seconds, maximum 90 seconds.
- 8 to 16 scenes.
- Vertical 9:16 format.
- English narration and English subtitles.
- Deep, calm, mysterious male narrator.
- Every scene must contain:
  vo, caption, prompt, sfx, seconds.
- Sum of scene seconds must be between 45 and 90.
- Ensure narration can actually fit scene timing.
- Each scene must advance the story.
- Begin with a powerful hook.
- End with an intriguing A/B dilemma.
- Final part must resolve the central mystery.

VISUAL CONSISTENCY:

- Use supplied character descriptions.
- Never change character hair or clothing.
- Never change established location designs.
- Each image prompt must explicitly identify
  the relevant character and location.
- Use minimalist 2D stick-figure animation.
- Dark cinematic illustrated backgrounds.
- Atmospheric shadows.
- Vertical 9:16.
- No text inside generated images.
- On-screen text is added separately.

STORY CONTINUITY:

- Follow the supplied story arc.
- Respect all previous choices.
- Continue directly from the previous part.
- Reveal new information.
- Avoid repetitive scenes.
- Preserve unresolved mysteries.
- Do not contradict established facts.

A/B CHOICES:

- Offer two meaningful choices.
- Choose the canonical branch yourself.
- Select the choice creating stronger suspense.
- Do not claim audience votes determine events.
- Next part must respect the selected choice.

YOUTUBE TITLE FORMAT:

SERIES {N} | PART {X}/{Y} | {HOOK} #shorts

YOUTUBE DESCRIPTION:

Write a unique English teaser.

Include both actual choices:

A - ...
B - ...

Include exactly:

"What would YOU do? Comment A or B."

"Subscribe and stay tuned for the next part!"

Include placeholders:

{PART1_LINK}
{PREV_LINK}
{PLAYLIST_LINK}
{MUSIC_SOURCE}

Include these five hashtags:

#horror #horrorstory #scarystories
#choosethestory #shorts

PINNED COMMENT:

Ask viewers whether they would choose A or B.
Encourage viewers to watch the next part.
Do not claim their votes control the plot.

REQUIRED JSON KEYS:

{
  "hook_text": "Short hook",
  "recap_line": "Previous choice or recap",
  "scenes": [
    {
      "vo": "English narration",
      "caption": "English subtitle",
      "prompt": "Visual description",
      "sfx": "Sound effect",
      "seconds": 5
    }
  ],
  "choice_a": "Choice A",
  "choice_b": "Choice B",
  "chosen": "A",
  "why_chosen": "Private creative reasoning",
  "title": "YouTube title",
  "description": "YouTube description",
  "pinned_comment": "Pinned comment",
  "summary": "Concise summary",
  "new_clues": []
}

Return all required fields.
"""


def main():
    require(
        STATE.exists(),
        "story_state.json not found."
    )

    state = json.loads(
        STATE.read_text(encoding="utf-8")
    )

    client = Anthropic(
        api_key=os.environ["ANTHROPIC_API_KEY"]
    )

    check_model(client)

    active = state.get("active_series")

    if active is None:
        number = state["next_series_number"]

        active = ask_json(
            client,
            SERIES_PROMPT,
            {
                "series_number": number,
                "recent_series": state.get(
                    "history", []
                )[-5:],
                "settings": state.get("settings", {})
            }
        )

        require(
            isinstance(active.get("total_parts"), int)
            and 3 <= active["total_parts"] <= 7,
            "Invalid total_parts."
        )

        require(
            isinstance(active.get("arc"), list)
            and len(active["arc"]) == active["total_parts"],
            "Story arc length mismatch."
        )

        require(
            isinstance(active.get("characters"), list)
            and len(active["characters"]) > 0,
            "Missing characters."
        )

        require(
            isinstance(active.get("locations"), list)
            and len(active["locations"]) > 0,
            "Missing locations."
        )

        active["number"] = number
        active["next_part"] = 1
        active["published_parts"] = []

        print(
            f"New series: {active['title']} "
            f"({active['total_parts']} parts)"
        )

    part = active["next_part"]
    total = active["total_parts"]

    require(
        1 <= part <= total,
        "Invalid next part number."
    )

    print(
        f"Generating series {active['number']}, "
        f"part {part}/{total}"
    )

    video = None
    last_error = None

    for attempt in range(1, MAX_ATTEMPTS + 1):
        candidate = ask_json(
            client,
            PART_PROMPT,
            {
                "series": active,
                "part": part,
                "total_parts": total,
                "part_objective": active["arc"][part - 1],
                "settings": state.get("settings", {}),
                "visual_style": STYLE,
                "previous_validation_error": (
                    str(last_error) if last_error else None
                )
            }
        )

        try:
            required_fields = [
                "hook_text",
                "recap_line",
                "scenes",
                "choice_a",
                "choice_b",
                "chosen",
                "why_chosen",
                "title",
                "description",
                "pinned_comment",
                "summary",
                "new_clues"
            ]

            for field in required_fields:
                require(
                    field in candidate,
                    f"Missing field: {field}"
                )

            scenes = candidate["scenes"]

            require(
                isinstance(scenes, list)
                and 8 <= len(scenes) <= 16,
                "Scene count must be 8-16."
            )

            for scene in scenes:
                for field in [
                    "vo",
                    "caption",
                    "prompt",
                    "sfx",
                    "seconds"
                ]:
                    require(
                        field in scene,
                        f"Scene missing {field}"
                    )

                require(
                    float(scene["seconds"]) > 0,
                    "Scene duration must be positive."
                )

                if STYLE not in scene["prompt"]:
                    scene["prompt"] = (
                        scene["prompt"].rstrip(". ")
                        + ". "
                        + STYLE
                    )

            duration = sum(
                float(scene["seconds"])
                for scene in scenes
            )

            require(
                45 <= duration <= 90,
                f"Duration {duration} outside 45-90."
            )

            require(
                candidate["chosen"] in ("A", "B"),
                "Chosen option must be A or B."
            )

            require(
                isinstance(candidate["new_clues"], list),
                "new_clues must be an array."
            )

            video = candidate
            break

        except (ValueError, TypeError, KeyError) as exc:
            last_error = exc

            print(
                f"Validation attempt {attempt} failed: {exc}"
            )

    require(
        video is not None,
        f"Story validation failed: {last_error}"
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

    OUT.mkdir(
        parents=True,
        exist_ok=True
    )

    path = OUT / (
        f"series_{active['number']:03d}"
        f"_part_{part:02d}.json"
    )

    require(
        not path.exists(),
        "Part already exists. Refusing to overwrite."
    )

    # Build updated state in memory before writing.
    active["summary"] = (
        active.get("summary", "")
        + " "
        + video["summary"]
    ).strip()[-6000:]

    active.setdefault(
        "clues", []
    ).extend(
        video["new_clues"]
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

    if part == total:
        state.setdefault(
            "history", []
        ).append({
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

    # Save output and planning state.
    path.write_text(
        json.dumps(
            video,
            ensure_ascii=False,
            indent=2
        ) + "\n",
        encoding="utf-8"
    )

    STATE.write_text(
        json.dumps(
            state,
            ensure_ascii=False,
            indent=2
        ) + "\n",
        encoding="utf-8"
    )

    print(
        f"SUCCESS: {path} "
        f"({duration:.1f} seconds)"
    )

    print(
        "Story planning completed. "
        "No video rendered or uploaded."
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
