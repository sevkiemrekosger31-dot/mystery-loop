
"""Mystery Loop - complete video preview renderer."""
import base64
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps
from openai import OpenAI

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "video_assets"
OUT = ROOT / "video_output"
ASSETS.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

STYLE = (
    "Minimalist cinematic 2D stick-figure horror animation, "
    "illustrated dark atmospheric background, consistent character "
    "clothing and proportions, dramatic shadows, muted colors, "
    "vertical 9:16 composition, no letters, no captions, no text."
)


def run(*args):
    subprocess.run(list(map(str, args)), check=True)


def duration(path):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path)
        ],
        capture_output=True,
        text=True,
        check=True
    )
    return float(result.stdout.strip())


def load_story(path):
    path = Path(path)

    if path.suffix.lower() != ".zip":
        return json.loads(path.read_text(encoding="utf-8"))

    candidates = []

    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if not name.lower().endswith(".json"):
                continue

            try:
                data = json.loads(archive.read(name))
            except (ValueError, UnicodeDecodeError):
                continue

            if isinstance(data, dict) and isinstance(
                data.get("scenes"), list
            ):
                candidates.append((name, data))

    if not candidates:
        raise RuntimeError(
            "No story JSON with scenes found inside ZIP."
        )

    candidates.sort(key=lambda item: item[0])
    print("Selected story:", candidates[0][0], flush=True)
    return candidates[0][1]


def wrap(draw, text, font, width):
    lines = []
    current = ""

    for word in str(text).split():
        candidate = (current + " " + word).strip()
        bbox = draw.textbbox((0, 0), candidate, font=font)

        if bbox[2] > width and current:
            lines.append(current)
            current = word
        else:
            current = candidate

    if current:
        lines.append(current)

    return lines


def overlay(text, badge_color, badge_text, choices=None):
    image = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    colors = {
        "red": "#D6293E",
        "blue": "#2260D0",
        "gold": "#C49A32"
    }

    color = colors.get(badge_color, colors["red"])

    badge_font = ImageFont.truetype(FONT, 36)
    font = ImageFont.truetype(FONT, 55)
    small_font = ImageFont.truetype(FONT, 37)

    draw.rounded_rectangle(
        (85, 95, 995, 175),
        radius=22,
        fill=color
    )

    draw.text(
        (540, 135),
        badge_text,
        font=badge_font,
        anchor="mm",
        fill="white"
    )

    lines = wrap(draw, text, font, 925)

    while len(lines) > 4 and font.size > 32:
        font = ImageFont.truetype(FONT, font.size - 3)
        lines = wrap(draw, text, font, 925)

    line_height = font.size + 20
    y = 1320 - len(lines) * line_height // 2

    draw.rounded_rectangle(
        (
            35,
            y - 30,
            1045,
            y + len(lines) * line_height + 30
        ),
        radius=25,
        fill=(0, 0, 0, 190)
    )

    for line in lines:
        draw.text(
            (540, y),
            line,
            font=font,
            anchor="mt",
            fill="white",
            stroke_width=2,
            stroke_fill="black"
        )
        y += line_height

    if choices:
        draw.rounded_rectangle(
            (45, 1510, 1035, 1850),
            radius=28,
            fill=(5, 9, 22, 225)
        )

        y = 1530

        for choice in choices:
            for line in wrap(draw, choice, small_font, 900):
                draw.text(
                    (540, y),
                    line,
                    font=small_font,
                    anchor="mt",
                    fill="white"
                )
                y += 48
            y += 12

    return image


def generate_image(prompt, filename):
    if filename.exists():
        return

    print("Generating image:", filename.name, flush=True)

    result = client.images.generate(
        model=os.getenv("IMAGE_MODEL", "gpt-image-1-mini"),
        prompt=STYLE + "\n\nScene: " + prompt,
        size="1024x1536"
    )

    encoded = result.data[0].b64_json

    if not encoded:
        raise RuntimeError("Image API returned no image.")

    image = Image.open(
        io.BytesIO(base64.b64decode(encoded))
    ).convert("RGB")

    image = ImageOps.fit(
        image,
        (1080, 1920),
        method=Image.Resampling.LANCZOS
    )

    image.save(filename, quality=90)


def generate_voice(text, filename):
    if filename.exists():
        return

    print("Generating narration:", filename.name, flush=True)

    with client.audio.speech.with_streaming_response.create(
        model=os.getenv("TTS_MODEL", "tts-1"),
        voice=os.getenv("TTS_VOICE", "onyx"),
        input=text,
        response_format="mp3"
    ) as response:
        response.stream_to_file(filename)


def render_scene(image, audio, caption, output, seconds):
    frames = max(1, int(seconds * 25))

    zoom = (
        "zoompan="
        "z='min(zoom+0.00025,1.09)':"
        f"d={frames}:"
        "s=1080x1920:fps=25"
    )

    filter_graph = (
        f"[0:v]{zoom}[bg];"
        "[bg][1:v]overlay=0:0:format=auto,"
        "format=yuv420p[v]"
    )

    run(
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-i", image,
        "-loop", "1", "-i", caption,
        "-i", audio,
        "-filter_complex", filter_graph,
        "-map", "[v]",
        "-map", "2:a",
        "-t", seconds,
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-c:a", "aac",
        "-ar", "44100",
        "-movflags", "+faststart",
        output
    )


def render_choice(image, output, seconds=6):
    run(
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1", "-i", image,
        "-f", "lavfi",
        "-i", "anullsrc=r=44100:cl=stereo",
        "-t", seconds,
        "-vf", "fps=25,format=yuv420p",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-c:a", "aac",
        "-ar", "44100",
        "-shortest",
        output
    )


def main():
    if len(sys.argv) < 2:
        raise SystemExit(
            "Usage: python make_video.py STORY.json|ARTIFACT.zip"
        )

    story = load_story(sys.argv[1])
    scenes = story["scenes"]

    if not scenes:
        raise RuntimeError("Story contains no scenes.")

    number = int(story.get("series_number", 1))
    part = int(story.get("part", 1))
    total = int(story.get("total_parts", 3))

    stem = f"series_{number:03d}_part_{part:02d}"

    target = OUT / f"{stem}.mp4"

    badge_color = story.get(
        "badge_color",
        "red" if part == 1 else (
            "gold" if part == total else "blue"
        )
    )

    badge_text = (
        f"SERIES {number:03d}  |  PART {part}/{total}"
    )

    if part == total:
        badge_text += "  FINAL"

    clips = []
    last_image = None
    planned = []

    for index, scene in enumerate(scenes, start=1):
        print(
            f"Processing scene {index}/{len(scenes)}",
            flush=True
        )

        prompt = str(scene.get("prompt", "Dark mystery scene"))
        voice = str(scene.get("vo", "")).strip()
        caption = str(scene.get("caption") or voice)

        if not voice:
            raise ValueError(
                f"Scene {index} has no narration."
            )

        digest = hashlib.sha256(
            (prompt + stem).encode("utf-8")
        ).hexdigest()[:14]

        image_path = ASSETS / (
            f"{stem}_{index:02d}_{digest}.jpg"
        )

        audio_path = ASSETS / (
            f"{stem}_{index:02d}.mp3"
        )

        overlay_path = ASSETS / (
            f"{stem}_{index:02d}_overlay.png"
        )

        clip_path = ASSETS / (
            f"{stem}_{index:02d}_clip.mp4"
        )

        generate_image(prompt, image_path)
        generate_voice(voice, audio_path)

        scene_seconds = max(
            float(scene.get("seconds", 5)),
            duration(audio_path) + 0.45
        )

        planned.append(scene_seconds)

        caption_image = overlay(
            caption,
            badge_color,
            badge_text
        )

        caption_image.save(overlay_path)

        render_scene(
            image_path,
            audio_path,
            overlay_path,
            clip_path,
            scene_seconds
        )

        clips.append(clip_path)
        last_image = image_path

    choice_seconds = 6

    estimated_total = sum(planned) + choice_seconds

    if estimated_total > 90:
        raise RuntimeError(
            f"Estimated duration {estimated_total:.1f}s "
            "exceeds 90 seconds. Shorten narration."
        )

    if estimated_total < 45:
        raise RuntimeError(
            f"Estimated duration {estimated_total:.1f}s "
            "is below 45 seconds."
        )

    final_image = ASSETS / f"{stem}_choice.jpg"

    base = Image.open(last_image).convert("RGBA")

    shade = Image.new(
        "RGBA",
        base.size,
        (0, 0, 0, 110)
    )

    base = Image.alpha_composite(base, shade)

    choices = [
        f'A - {story.get("choice_a", "")}',
        f'B - {story.get("choice_b", "")}',
        "What would YOU do? Comment A or B."
    ]

    choice_overlay = overlay(
        "YOUR CHOICE?",
        badge_color,
        badge_text,
        choices
    )

    base = Image.alpha_composite(base, choice_overlay)
    base.convert("RGB").save(final_image, quality=92)

    choice_clip = ASSETS / f"{stem}_choice.mp4"

    render_choice(
        final_image,
        choice_clip,
        choice_seconds
    )

    clips.append(choice_clip)

    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".txt",
        delete=False,
        encoding="utf-8"
    ) as file:
        for clip in clips:
            safe_path = str(clip.resolve()).replace(
                "'", "'\\''"
            )
            file.write(f"file '{safe_path}'\n")

        manifest = file.name

    try:
        run(
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "concat",
            "-safe", "0",
            "-i", manifest,
            "-c", "copy",
            "-movflags", "+faststart",
            target
        )
    finally:
        Path(manifest).unlink(missing_ok=True)

    actual = duration(target)

    print(
        f"VIDEO CREATED: {target}",
        flush=True
    )

    print(
        f"DURATION: {actual:.1f} seconds",
        flush=True
    )

    if not 45 <= actual <= 90:
        raise RuntimeError(
            f"Video duration {actual:.1f}s "
            "is outside 45-90 seconds."
        )

    metadata = {
        "series_number": number,
        "part": part,
        "total_parts": total,
        "title": story.get("title", ""),
        "description": story.get("description", ""),
        "pinned_comment": story.get("pinned_comment", ""),
        "duration_seconds": actual,
        "video_file": target.name
    }

    metadata_path = OUT / f"{stem}_metadata.json"

    metadata_path.write_text(
        json.dumps(
            metadata,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print("PREVIEW COMPLETED SUCCESSFULLY", flush=True)


if __name__ == "__main__":
    main()
