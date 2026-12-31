
import os
import sys
import io
import json
import math
import base64
import hashlib
import random
import subprocess
import tempfile
import wave
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from openai import OpenAI, BadRequestError

# ==========================================
# MYSTERY LOOP - CINEMATIC VIDEO ENGINE
# Original soundtrack + sound effects
# ==========================================

client = OpenAI(timeout=180, max_retries=2)

ROOT = Path(".")
OUT = ROOT / "video_output"
ASSETS = ROOT / "video_assets"

OUT.mkdir(parents=True, exist_ok=True)
ASSETS.mkdir(parents=True, exist_ok=True)

WIDTH = 1080
HEIGHT = 1920
FPS = 25
SAMPLE_RATE = 24000

MUSIC_LEVEL = 0.15
VOICE_LEVEL = 1.0

IMAGE_MODEL = "gpt-image-2.6-flare"
TTS_MODEL = os.getenv("TTS_MODEL", "tts-1")
TTS_VOICE = os.getenv("TTS_VOICE", "onyx")

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]

FONT = next(
    (p for p in FONT_CANDIDATES if Path(p).exists()),
    None
)

if not FONT:
    raise RuntimeError("No suitable font found")


def run(*args):
    print("RUN:", args[0], flush=True)
    subprocess.run(
        [str(x) for x in args],
        check=True
    )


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

    if path.suffix.lower() == ".json":
        return json.loads(
            path.read_text(encoding="utf-8")
        )

    if path.suffix.lower() != ".zip":
        raise ValueError("Expected JSON or ZIP")

    with zipfile.ZipFile(path) as archive:
        candidates = [
            name for name in archive.namelist()
            if name.endswith(".json")
            and not name.endswith("_metadata.json")
            and not name.startswith("__MACOSX")
        ]

        for name in sorted(candidates):
            data = json.loads(
                archive.read(name).decode("utf-8")
            )
            if (
                isinstance(data, dict)
                and "scenes" in data
                and "series_number" in data
            ):
                print("Selected story:", name)
                return data

    raise RuntimeError(
        "No valid story JSON inside ZIP"
    )


# ==========================================
# TEXT AND CAPTIONS
# ==========================================

def wrap(draw, text, font, max_width):
    lines = []

    for paragraph in str(text).split("\n"):
        words = paragraph.split()

        if not words:
            continue

        current = ""

        for word in words:
            candidate = (
                current + " " + word
            ).strip()

            if draw.textbbox(
                (0, 0), candidate, font=font
            )[2] <= max_width:
                current = candidate
            else:
                if current:
                    lines.append(current)

                current = word

        if current:
            lines.append(current)

    return lines


def overlay(text, badge, choice=None):
    im = Image.new(
        "RGBA", (WIDTH, HEIGHT),
        (0, 0, 0, 0)
    )

    draw = ImageDraw.Draw(im)

    font = ImageFont.truetype(FONT, 57)
    small = ImageFont.truetype(FONT, 38)
    badge_font = ImageFont.truetype(FONT, 35)

    colors = {
        "red": "#d6293e",
        "blue": "#2260d0",
        "gold": "#c49a32"
    }

    color = colors.get(
        badge[0], "#d6293e"
    )

    draw.rounded_rectangle(
        (105, 110, 975, 185),
        radius=24,
        fill=color
    )

    draw.text(
        (540, 147),
        badge[1],
        font=badge_font,
        anchor="mm",
        fill="white"
    )

    lines = wrap(
        draw, text, font, 900
    )

    while len(lines) > 4 and font.size > 32:
        font = ImageFont.truetype(
            FONT, font.size - 3
        )
        lines = wrap(
            draw, text, font, 900
        )

    if len(lines) > 6:
        lines = lines[:6]

    line_height = font.size + 16
    block_height = len(lines) * line_height

    y = 1390 - block_height // 2

    draw.rounded_rectangle(
        (
            45, y - 28,
            1035, y + block_height + 28
        ),
        radius=25,
        fill=(0, 0, 0, 195)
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

    if choice:
        draw.rounded_rectangle(
            (65, 1510, 1015, 1830),
            radius=30,
            fill=(5, 9, 22, 235)
        )

        y = 1530

        for message in choice:
            for line in wrap(
                draw, message, small, 860
            ):
                draw.text(
                    (540, y),
                    line,
                    font=small,
                    anchor="mt",
                    fill="white"
                )
                y += 49

            y += 10

    return im


# ==========================================
# AI IMAGE GENERATION
# ==========================================

def generate_image(prompt, filename):
    if filename.exists():
        return

    print(
        "Generating image:",
        filename.name,
        flush=True
    )

    full_prompt = (
        "Vertical 9:16 cinematic mystery scene. "
        "Minimalist 2D stick-figure animation style. "
        "Dark atmospheric lighting, high contrast. "
        "Consistent characters and clothing. "
        "No text, no captions, no watermarks. "
        + str(prompt)
    )

    try:
        result = client.images.generate(
            model=IMAGE_MODEL,
            prompt=full_prompt,
            size="1024x1536"
        )
    except BadRequestError as exc:
        if not any(term in str(exc).lower() for term in (
            "safety", "content_policy", "moderation", "violence"
        )):
            raise
        print("Scene rejected; using a nonviolent establishing shot.", flush=True)
        result = client.images.generate(
            model=IMAGE_MODEL,
            prompt=("Vertical minimalist 2D mystery animation background. "
                    "An empty quiet hallway with a closed door, soft shadows, "
                    "atmospheric lighting, no people, no text or logos."),
            size="1024x1536"
        )

    encoded = result.data[0].b64_json

    if not encoded:
        raise RuntimeError(
            "Image API returned no image"
        )

    image = Image.open(
        io.BytesIO(base64.b64decode(encoded))
    ).convert("RGB")

    image = ImageOps.fit(
        image,
        (WIDTH, HEIGHT),
        method=Image.Resampling.LANCZOS
    )

    image.save(filename, quality=91)


# ==========================================
# AI NARRATION
# ==========================================

def speak(text, filename):
    if filename.exists():
        return

    print(
        "Generating narration:",
        filename.name,
        flush=True
    )

    with client.audio.speech.with_streaming_response.create(
        model=TTS_MODEL,
        voice=TTS_VOICE,
        input=text,
        response_format="mp3"
    ) as response:
        response.stream_to_file(filename)


# ==========================================
# ORIGINAL CINEMATIC SOUND ENGINE
# ==========================================

def write_wav(filename, audio):
    audio = np.clip(audio, -0.95, 0.95)

    pcm = (
        audio * 32767
    ).astype(np.int16)

    with wave.open(str(filename), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(pcm.tobytes())


def tone(freq, seconds, volume=0.1):
    n = max(
        1, int(seconds * SAMPLE_RATE)
    )

    t = np.arange(n) / SAMPLE_RATE

    return (
        np.sin(2 * np.pi * freq * t)
        * volume
    ).astype(np.float32)


def smooth_noise(seconds, rng):
    n = max(
        1, int(seconds * SAMPLE_RATE)
    )

    coarse_size = max(2, n // 400)

    coarse = rng.normal(
        0, 1, coarse_size
    )

    xp = np.linspace(
        0, n - 1, coarse_size
    )

    noise = np.interp(
        np.arange(n), xp, coarse
    )

    return noise.astype(np.float32)


def scene_mood(scene):
    text = (
        str(scene.get("prompt", ""))
        + " "
        + str(scene.get("vo", ""))
        + " "
        + str(scene.get("caption", ""))
    ).lower()

    if any(word in text for word in [
        "radio", "static", "broadcast",
        "frequency", "signal"
    ]):
        return "radio"

    if any(word in text for word in [
        "storm", "wind", "fog",
        "sea", "cliff", "rain"
    ]):
        return "storm"

    if any(word in text for word in [
        "heartbeat", "fear", "panic",
        "danger", "terrified", "chase"
    ]):
        return "danger"

    if any(word in text for word in [
        "secret", "discover", "reveal",
        "truth", "realize", "clue"
    ]):
        return "reveal"

    return "mystery"


def add_at(target, sound, start_seconds, gain=1.0):
    start = int(
        start_seconds * SAMPLE_RATE
    )

    if start >= len(target):
        return

    if start < 0:
        sound = sound[-start:]
        start = 0

    end = min(
        len(target), start + len(sound)
    )

    target[start:end] += (
        sound[:end - start] * gain
    )


def heartbeat(seconds):
    n = int(seconds * SAMPLE_RATE)
    audio = np.zeros(n, dtype=np.float32)

    for beat_time in np.arange(
        0, seconds, 1.15
    ):
        for offset, strength in [
            (0, 0.10),
            (0.22, 0.065)
        ]:
            start = int(
                (beat_time + offset) * SAMPLE_RATE
            )

            length = int(
                0.24 * SAMPLE_RATE
            )

            if start >= n:
                continue

            t = np.arange(length) / SAMPLE_RATE

            pulse = (
                np.sin(
                    2 * np.pi * 58 * t
                )
                * np.exp(-24 * t)
                * strength
            )

            end = min(n, start + length)

            audio[start:end] += pulse[
                :end - start
            ]

    return audio


def radio_static(seconds, rng):
    n = int(seconds * SAMPLE_RATE)

    noise = rng.normal(
        0, 0.035, n
    ).astype(np.float32)

    t = np.arange(n) / SAMPLE_RATE

    gate = (
        np.sin(2 * np.pi * 7 * t) > 0.45
    ).astype(np.float32)

    return noise * gate


def tension_riser(seconds):
    n = int(seconds * SAMPLE_RATE)
    t = np.arange(n) / SAMPLE_RATE

    progress = t / max(seconds, 0.01)

    phase = 2 * np.pi * (
        90 * t
        + 65 * t * progress
    )

    riser = (
        np.sin(phase)
        * progress ** 2
        * 0.09
    )

    return riser.astype(np.float32)


def make_soundtrack(
    scenes, scene_times,
    total_seconds, filename, seed
):
    if filename.exists():
        return

    rng = np.random.default_rng(seed)

    n = int(
        total_seconds * SAMPLE_RATE
    )

    t = np.arange(n) / SAMPLE_RATE

    print(
        "Creating original mystery soundtrack...",
        flush=True
    )

    # Dark ambient drone with slow modulation.
    drone = (
        0.055 * np.sin(2 * np.pi * 55 * t)
        + 0.035 * np.sin(2 * np.pi * 82.41 * t)
        + 0.022 * np.sin(2 * np.pi * 110 * t)
    )

    modulation = (
        0.70
        + 0.30 * np.sin(
            2 * np.pi * 0.065 * t
        )
    )

    music = (
        drone * modulation
    ).astype(np.float32)

    # Slow evolving atmosphere.
    atmosphere = smooth_noise(
        total_seconds, rng
    )

    music += (
        atmosphere * 0.018
    )

    # Sparse, original three-note motif.
    notes = [164.81, 155.56, 130.81]

    for index, start in enumerate(
        np.arange(1.5, total_seconds - 5, 8.0)
    ):
        note = tone(
            notes[index % len(notes)],
            2.8,
            0.045
        )

        envelope = np.exp(
            -np.linspace(0, 5, len(note))
        )

        add_at(
            music,
            note * envelope,
            start
        )

    # Scene-specific effects.
    for scene, start, seconds in scene_times:
        mood = scene_mood(scene)

        if mood == "radio":
            effect = radio_static(
                min(seconds, 2.0), rng
            )

            add_at(
                music, effect, start + 0.5
            )

        elif mood == "storm":
            effect = smooth_noise(
                seconds, rng
            )

            # Low wind-like texture.
            effect *= 0.035

            add_at(
                music, effect, start
            )

        elif mood == "danger":
            effect = heartbeat(seconds)

            add_at(
                music, effect, start
            )

        elif mood == "reveal":
            effect = tension_riser(
                min(seconds, 3.5)
            )

            add_at(
                music,
                effect,
                start + max(0, seconds - 3.5)
            )

    # Build tension approaching the final choice.
    final_start = max(
        0, total_seconds - 6
    )

    riser = tension_riser(4.0)

    add_at(
        music, riser, final_start
    )

    # Last moments: suspenseful fade.
    fade_in = min(
        n, int(0.5 * SAMPLE_RATE)
    )

    music[:fade_in] *= np.linspace(
        0, 1, fade_in
    )

    fade_out = min(
        n, int(1.5 * SAMPLE_RATE)
    )

    music[-fade_out:] *= np.linspace(
        1, 0, fade_out
    )

    peak = np.max(np.abs(music))

    if peak > 0.8:
        music *= 0.8 / peak

    write_wav(filename, music)


# ==========================================
# VIDEO RENDERING
# ==========================================

def render_scene(
    image, overlay_file,
    audio, clip, seconds
):
    frames = math.ceil(
        seconds * FPS
    )

    zoom = (
        "zoompan="
        "z='min(zoom+0.00028,1.09)':"
        f"d={frames}:"
        "s=1080x1920:fps=25"
    )

    filter_complex = (
        f"[0:v]{zoom}[bg];"
        "[bg][1:v]"
        "overlay=0:0:format=auto,"
        "format=yuv420p[v]"
    )

    run(
        "ffmpeg", "-y",
        "-loglevel", "error",
        "-loop", "1",
        "-i", image,
        "-i", overlay_file,
        "-i", audio,
        "-filter_complex", filter_complex,
        "-map", "[v]",
        "-map", "2:a",
        "-t", str(seconds),
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-c:a", "aac",
        "-ar", "44100",
        "-ac", "2",
        "-movflags", "+faststart",
        clip
    )


def render_choice(image, clip, seconds=6):
    run(
        "ffmpeg", "-y",
        "-loglevel", "error",
        "-loop", "1",
        "-i", image,
        "-f", "lavfi",
        "-i", "anullsrc=r=44100:cl=stereo",
        "-t", str(seconds),
        "-vf", "fps=25,format=yuv420p",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-c:a", "aac",
        "-ar", "44100",
        "-ac", "2",
        "-shortest",
        clip
    )


def concatenate(clips, target):
    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".txt",
        delete=False,
        encoding="utf-8"
    ) as f:

        for clip in clips:
            path = str(
                clip.resolve()
            ).replace("'", "'\\''")

            f.write(
                f"file '{path}'\n"
            )

        manifest = f.name

    try:
        run(
            "ffmpeg", "-y",
            "-loglevel", "error",
            "-f", "concat",
            "-safe", "0",
            "-i", manifest,
            "-c", "copy",
            "-movflags", "+faststart",
            target
        )
    finally:
        Path(manifest).unlink(
            missing_ok=True
        )


def fit_video_duration(source, target, target_seconds=84.0):
    """Speed up long videos without dropping narration or the choice screen."""
    actual = duration(source)
    if actual <= target_seconds:
        return source, 1.0

    speed = actual / target_seconds
    print(f"Adjusting video duration {actual:.2f}s -> {target_seconds:.2f}s "
          f"(speed {speed:.3f}x)", flush=True)
    # FFmpeg atempo accepts values between 0.5 and 100 on current builds.
    run(
        "ffmpeg", "-y", "-loglevel", "error", "-i", source,
        "-filter_complex",
        f"[0:v]setpts=PTS/{speed:.10f}[v];"
        f"[0:a]atempo={speed:.10f}[a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-r", str(FPS), "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", target
    )
    return target, speed


def mix_cinematic_audio(
    source_video, soundtrack, target
):
    print(
        "Mixing narration and cinematic soundtrack...",
        flush=True
    )

    # Sidechain compression reduces background music
    # whenever narration is present.
    # Final music gain is approximately 15%.
    filters = (
        "[0:a]aresample=44100,"
        "volume=1.0,asplit=2[voice][voice_sidechain];"
        "[1:a]aresample=44100,"
        f"volume={MUSIC_LEVEL}[music];"
        "[music][voice_sidechain]"
        "sidechaincompress="
        "threshold=0.025:"
        "ratio=5:"
        "attack=25:"
        "release=450"
        "[ducked];"
        "[voice][ducked]"
        "amix=inputs=2:"
        "duration=first:"
        "normalize=0,"
        "alimiter=limit=0.95"
        "[finalaudio]"
    )

    run(
        "ffmpeg", "-y",
        "-loglevel", "error",
        "-i", source_video,
        "-i", soundtrack,
        "-filter_complex", filters,
        "-map", "0:v:0",
        "-map", "[finalaudio]",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", "44100",
        "-movflags", "+faststart",
        target
    )


# ==========================================
# MAIN
# ==========================================

def main():
    print("MYSTERY LOOP ENGINE STARTED", flush=True)
    print("Using image model:", IMAGE_MODEL, flush=True)
    print("Script:", Path(__file__).resolve(), flush=True)
    print("Working directory:", Path.cwd(), flush=True)
    if len(sys.argv) < 2:
        raise SystemExit(
            "Usage: python make_video.py STORY.json|ARTIFACT.zip"
        )

    story = load_story(
        sys.argv[1]
    )

    scenes = story["scenes"]
    if not isinstance(scenes, list) or not scenes:
        raise RuntimeError("Story has no scenes")
    print(f"Story loaded: {len(scenes)} scenes", flush=True)

    number = int(
        story["series_number"]
    )

    part = int(
        story["part"]
    )

    total = int(
        story["total_parts"]
    )

    stem = (
        f"series_{number:03d}"
        f"_part_{part:02d}"
    )

    target = OUT / (
        stem + ".mp4"
    )

    raw_video = ASSETS / (
        stem + "_raw.mp4"
    )

    soundtrack = ASSETS / (
        stem + "_soundtrack.wav"
    )

    badge = (
        story.get("badge_color", "red"),
        f"SERIES {number:03d}  |  PART {part}/{total}"
    )

    clips = []
    scene_times = []
    current_time = 0.0
    scene_durations = []

    for index, scene in enumerate(
        scenes, 1
    ):
        print(
            f"Processing scene {index}/{len(scenes)}",
            flush=True
        )

        digest = hashlib.sha256(
            (
                scene["prompt"] + stem
            ).encode()
        ).hexdigest()[:14]

        image = ASSETS / (
            f"{stem}_{index:02d}_{digest}.jpg"
        )

        audio = ASSETS / (
            f"{stem}_{index:02d}.mp3"
        )

        overlay_file = ASSETS / (
            f"{stem}_{index:02d}_overlay.png"
        )

        clip = ASSETS / (
            f"{stem}_{index:02d}_clip.mp4"
        )

        generate_image(
            scene["prompt"], image
        )

        speak(
            scene["vo"], audio
        )

        seconds = max(
            float(scene.get("seconds", 5)),
            duration(audio) + 0.45
        )

        caption = overlay(
            scene.get("caption") or scene["vo"],
            badge
        )

        caption.save(
            overlay_file
        )

        render_scene(
            image,
            overlay_file,
            audio,
            clip,
            seconds
        )

        clips.append(clip)

        scene_times.append(
            (scene, current_time, seconds)
        )

        scene_durations.append(seconds)

        current_time += seconds

    # Only decision episodes get an A/B ending.
    if story.get("choice_a") and story.get("choice_b"):
        # Final interactive choice screen.
        last_scene = scenes[-1]

        digest = hashlib.sha256(
            (
                last_scene["prompt"] + stem
            ).encode()
        ).hexdigest()[:14]

        last_image = ASSETS / (
            f"{stem}_{len(scenes):02d}_{digest}.jpg"
        )

        base = Image.open(
            last_image
        ).convert("RGBA")

        dark_mask = Image.new(
            "RGBA",
            base.size,
            (0, 0, 0, 110)
        )

        base = Image.alpha_composite(
            base, dark_mask
        )

        choices = [
            f'A - {story["choice_a"]}',
            f'B - {story["choice_b"]}',
            "What would YOU do? Comment A or B."
        ]

        final_overlay = overlay(
            "YOUR CHOICE?",
            badge,
            choices
        )

        base = Image.alpha_composite(
            base, final_overlay
        )

        final_image = ASSETS / (
            stem + "_choice.png"
        )

        base.convert("RGB").save(
            final_image
        )

        choice_clip = ASSETS / (
            stem + "_choice.mp4"
        )

        render_choice(
            final_image,
            choice_clip,
            seconds=6
        )

        clips.append(choice_clip)

    # Combine video scenes.
    concatenate(
        clips, raw_video
    )

    actual_raw_duration = duration(
        raw_video
    )

    # Fit long episodes before producing the soundtrack, preserving all dialogue.
    fitted_video = ASSETS / (stem + "_fitted.mp4")
    video_for_mix, speed = fit_video_duration(
        raw_video, fitted_video, target_seconds=84.0
    )
    adjusted_duration = duration(video_for_mix)
    if not 45 <= adjusted_duration <= 90:
        raise RuntimeError(
            f"Video duration outside 45-90 seconds: {adjusted_duration:.1f}s"
        )
    adjusted_scene_times = [
        (scene, start / speed, seconds / speed)
        for scene, start, seconds in scene_times
    ]

    # Generate original music and effects.
    seed = int(
        hashlib.sha256(
            stem.encode()
        ).hexdigest()[:8],
        16
    )

    if soundtrack.exists() and abs(duration(soundtrack) - adjusted_duration) > 0.15:
        soundtrack.unlink()

    make_soundtrack(
        scenes,
        adjusted_scene_times,
        adjusted_duration,
        soundtrack,
        seed
    )

    # Mix narrator + background music.
    mix_cinematic_audio(
        video_for_mix,
        soundtrack,
        target
    )

    if not target.is_file() or target.stat().st_size == 0:
        raise RuntimeError(f"Video was not created: {target}")
    actual = duration(target)

    if not 45 <= actual <= 90:
        raise RuntimeError(
            f"Final video duration invalid: {actual:.1f}s"
        )

    metadata = {
        "title": story["title"],
        "description": story["description"],
        "pinned_comment": story.get(
            "pinned_comment", ""
        ),
        "duration": actual,
        "soundtrack": "Original synthesized mystery score",
        "music_level": MUSIC_LEVEL,
        "audio_ducking": True,
        "video_file": str(target)
    }

    metadata_path = OUT / (
        stem + "_metadata.json"
    )

    metadata_path.write_text(
        json.dumps(
            metadata,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print("=" * 50)
    print("MYSTERY LOOP VIDEO COMPLETE")
    print("VIDEO:", target)
    print("DURATION:", round(actual, 2))
    print("ORIGINAL MUSIC: ENABLED")
    print("SOUND EFFECTS: ENABLED")
    print("VOICE DUCKING: ENABLED")
    print("MUSIC LEVEL: 15%")
    print("=" * 50)


if __name__ == "__main__":
    print("ENTRYPOINT CONFIRMED: make_video.py", flush=True)
    try:
        main()
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(1)
