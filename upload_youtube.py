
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
    preflight = sys.argv[1:] == ["--check-channel"]
    if not preflight and len(sys.argv) < 3:
        raise SystemExit(
            "Usage: python upload_youtube.py VIDEO.mp4 METADATA.json"
        )

    video_path = Path(sys.argv[1]) if not preflight else None
    metadata_path = Path(sys.argv[2]) if not preflight else None

    if not preflight and not video_path.is_file():
        raise FileNotFoundError(f"Video not found: {video_path}")

    if not preflight and not metadata_path.is_file():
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

    print("Checking YouTube channel...", flush=True)

    try:
        channel_response = youtube.channels().list(
            part="snippet",
            mine=True,
        ).execute()
    except HttpError as exc:
        if exc.resp.status == 403:
            raise RuntimeError(
                "YouTube channel verification failed (403). "
                "Check OAuth permissions for youtube.readonly."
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

    if matching_channel is None or len(channels) != 1:
        actual_ids = [
            channel.get("id") for channel in channels
        ]
        raise RuntimeError(
            "WRONG CHANNEL! Upload cancelled. "
            f"Expected {expected_channel}, found {actual_ids}"
        )

    actual_channel = matching_channel["id"]
    channel_name = matching_channel["snippet"]["title"]

    print("Authenticated channel:", channel_name, flush=True)
    print("Channel ID:", actual_channel, flush=True)

    if preflight:
        from pulse import snapshot
        snapshot(youtube,json.loads(Path('loop_queue.json').read_text())['published'])
        if os.environ.get('GITHUB_EVENT_NAME')=='push':
            print('Public documentary comparison')
            snapshot(youtube,[{'video_id':i} for i in ['yQIqXwquKo4', 'R6OJcQMvGqA', '8x9tgCPzGxU', 'sfXEQUcXSes', 'MsM304G5HJY', '_C1vTh9kUQQ', 'VWzNZyC3_bw']])
        print("Channel preflight passed. No upload requested.")
        return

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
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False,
        },
    }

    if metadata.get("synthetic") is True:
        body["status"]["containsSyntheticMedia"] = True
        body["snippet"]["defaultLanguage"] = "en"
        body["snippet"]["defaultAudioLanguage"] = "en"

    print("Uploading PUBLIC video:", video_path, flush=True)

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

    print("UPLOAD SUCCESS!", flush=True)
    print("Video ID:", video_id, flush=True)
    print("YouTube URL:", f"https://youtu.be/{video_id}", flush=True)

    # Check the actual privacy status returned by YouTube.
    actual_privacy = "unknown"

    try:
        check = youtube.videos().list(
            part="status",
            id=video_id,
        ).execute()

        items = check.get("items", [])

        if items:
            actual_privacy = items[0].get(
                "status", {}
            ).get("privacyStatus", "unknown")

    except HttpError as exc:
        print(
            "Privacy verification unavailable:",
            str(exc),
            flush=True,
        )

    print("Requested privacy: PUBLIC", flush=True)
    print("Actual privacy:", actual_privacy, flush=True)

    output = {
        "video_id": video_id,
        "video_url": f"https://youtu.be/{video_id}",
        "channel_id": actual_channel,
        "requested_privacy": "public",
        "privacy": actual_privacy,
    }

    Path("youtube_upload_result.json").write_text(
        json.dumps(
            output,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    if actual_privacy != "public":
        raise RuntimeError(
            "Video uploaded but PUBLIC status was not confirmed. "
            f"Actual privacy: {actual_privacy}. "
            "Check YouTube Studio and API project restrictions."
        )

    print("SUCCESS: VIDEO IS PUBLIC!", flush=True)


if __name__ == "__main__":
    main()
