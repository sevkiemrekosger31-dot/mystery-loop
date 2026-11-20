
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
from openai import OpenAI

# ==========================================
# MYSTERY LOOP - CINEMATIC VIDEO ENGINE
# Original soundtrack + sound effects
# ==========================================

client = OpenAI()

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

IMAGE_MODEL = os.getenv(
    "IMAGE_MODEL", "gpt-image-1-mini"
)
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
