
import os
import sys
import json
from pathlib import Path

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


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

    credentials.refresh(Request())

    youtube = build(
        "youtube",
        "v3",
        credentials=credentials,
        cache_discovery=False,
    )

    expected_channel = os.environ["YOUTUBE_CHANNEL_ID"].strip()

    channel_response = youtube.channels().list(
        part="snippet",
        mine=True,
    ).execute()

    channels = channel_response.get("items", [])

    if not channels:
        raise RuntimeError(
            "No YouTube channel found for these credentials."
        )

    channel = channels[0]
    actual_channel = channel["id"]
    channel_name = channel["snippet"]["title"]

    print("Authenticated channel:", channel_name)
    print("Channel ID:", actual_channel)

    if actual_channel != expected_channel:
        raise RuntimeError(
            "WRONG CHANNEL! Upload cancelled. "
            f"Expected {expected_channel}, got {actual_channel}"
        )

    metadata = json.loads(
        metadata_path.read_text(encoding="utf-8")
    )

    title = metadata.get("title", "Mystery Loop")
    description = metadata.get("description", "")

    if len(title) > 100:
        raise ValueError("YouTube title exceeds 100 characters.")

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

    print("Uploading PRIVATE video:", video_path)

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
                f"Upload progress: {int(status.progress() * 100)}%"
            )

    video_id = response["id"]

    print("SUCCESS!")
    print("Video ID:", video_id)
    print("YouTube URL:", f"https://youtu.be/{video_id}")
    print("Privacy: PRIVATE")

    output = {
        "video_id": video_id,
        "video_url": f"https://youtu.be/{video_id}",
        "channel_id": actual_channel,
        "privacy": "private",
    }

    Path("youtube_upload_result.json").write_text(
        json.dumps(output, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
