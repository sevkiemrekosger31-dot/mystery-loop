
import os
import sys
import json
from pathlib import Path

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]


def main():
    if len(sys.argv) < 3:
        raise SystemExit(
            "Usage: python upload_youtube.py VIDEO.mp4 METADATA.json"
        )

    video_path = Path(sys.argv[1])
    metadata_path = Path(sys.argv[2])

    if not video_path.is_file():
        raise FileNotFoundError(f"Video not found: {video_path}")

    if not metadata_path.is_file():
        raise FileNotFoundError(f"Metadata not found: {metadata_path}")

    required = [
        "YOUTUBE_CLIENT_ID",
        "YOUTUBE_CLIENT_SECRET",
        "YOUTUBE_REFRESH_TOKEN",
        "YOUTUBE_CHANNEL_ID",
    ]

    missing = [key for key in required if not os.getenv(key)]

    if missing:
        raise RuntimeError(
            "Missing environment variables: " + ", ".join(missing)
        )

    credentials = Credentials(
        token=None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YOUTUBE_CLIENT_ID"],
        client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],
        scopes=SCOPES,
    )

    print("Refreshing Google OAuth credentials...", flush=True)
    credentials.refresh(Request())
    print("OAuth refresh successful.", flush=True)

    youtube = build(
        "youtube",
        "v3",
        credentials=credentials,
        cache_discovery=False,
    )

    expected_channel = os.environ["YOUTUBE_CHANNEL_ID"].strip()

    print("Checking authenticated YouTube channel...", flush=True)

    try:
        channel_response = youtube.channels().list(
            part="snippet",
            mine=True,
        ).execute()
    except HttpError as exc:
        if exc.resp.status == 403:
            raise RuntimeError(
                "YouTube channel verification failed (403). "
                "The refresh token may lack youtube.readonly permission. "
                "Reauthorize both youtube.upload and youtube.readonly "
                "using the same OAuth Client ID and Client Secret."
            ) from exc
        raise

    channels = channel_response.get("items", [])

    if not channels:
        raise RuntimeError(
            "No YouTube channel found for these credentials."
        )

    matching_channel = next(
        (
            channel for channel in channels
            if channel.get("id") == expected_channel
        ),
        None,
    )

    if matching_channel is None:
        actual_ids = [channel.get("id") for channel in channels]
        raise RuntimeError(
            "WRONG CHANNEL! Upload cancelled. "
            f"Expected {expected_channel}, found {actual_ids}"
        )

    actual_channel = matching_channel["id"]
    channel_name = matching_channel["snippet"]["title"]

    print("Authenticated channel:", channel_name, flush=True)
    print("Channel ID:", actual_channel, flush=True)

    metadata = json.loads(
        metadata_path.read_text(encoding="utf-8")
    )

    title = metadata.get("title", "Mystery Loop")
    description = metadata.get("description", "")

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Video title is missing or invalid.")

    if len(title) > 100:
        raise ValueError("YouTube title exceeds 100 characters.")

    if not isinstance(description, str):
        raise ValueError("Video description must be a string.")

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "categoryId": "24",
        },
        "status": {
            "privacyStatus": "private",
            "selfDeclaredMadeForKids": False,
        },
    }

    print("Uploading PRIVATE video:", video_path, flush=True)

    media = MediaFileUpload(
        str(video_path),
        mimetype="video/mp4",
        resumable=True,
        chunksize=8 * 1024 * 1024,
    )

    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
    )

    response = None

    while response is None:
        status, response = request.next_chunk()

        if status:
            print(
                f"Upload progress: {int(status.progress() * 100)}%",
                flush=True,
            )

    video_id = response["id"]

    print("SUCCESS!", flush=True)
    print("Video ID:", video_id, flush=True)
    print("YouTube URL:", f"https://youtu.be/{video_id}", flush=True)
    print("Privacy: PRIVATE", flush=True)

    output = {
        "video_id": video_id,
        "video_url": f"https://youtu.be/{video_id}",
        "channel_id": actual_channel,
        "privacy": "private",
    }

    Path("youtube_upload_result.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
