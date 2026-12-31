
import os
from release_clock import delivery, verified
import sys
import json
from pathlib import Path

import time

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]


def upload_privacy():
    requested = os.getenv("YOUTUBE_PRIVACY", "private").strip().lower()
    if requested not in ("public", "private"):
        raise ValueError("Unsupported visibility")
    return requested


def verify_receipt(video_id, channel, requested, read_status, plan=None, slot=None, description_confirmed=None):
    """Persist the ID immediately. Poll only the read endpoint, never insert again."""
    receipt = dict(video_id=video_id, video_url=f"https://youtu.be/{video_id}",
                   channel_id=channel, requested_privacy=requested, privacy="unknown",
                   run=os.getenv("GITHUB_RUN_ID"),slot=slot or os.getenv("PLANNED_RELEASE"),
                   verified=False, description_confirmed=description_confirmed)
    plan = plan or {"privacyStatus": requested}
    path = Path("youtube_upload_result.json")

    def save():
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        tmp.replace(path)

    save()
    for delay in (0, 2, 5, 10):
        if delay:
            time.sleep(delay)
        status = read_status(video_id)
        if status:
            actual = status if isinstance(status, dict) else {"privacyStatus": status}
            receipt["privacy"] = actual.get("privacyStatus", "unknown")
            receipt["verified"] = verified(plan, actual)
            if plan.get("publishAt"):
                receipt["publish_at"] = actual.get("publishAt")
            save()
            if receipt["verified"]:
                return
    raise RuntimeError("Video exists but its visibility was not confirmed. "
                       "Review the receipt in YouTube Studio. Do not upload again.")


def main():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    from googleapiclient.errors import HttpError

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

    if not isinstance(description, str) or not description.strip() or len(description.encode()) > 5000:
        raise ValueError("Missing or invalid video description.")
    if metadata.get('delivery_slot'):
        import loop_queue as queue
        state = queue.load()
        pending = state.get('pending') or {}
        if (not state['ready'] or pending.get('n') != state['ready'][0]['n']
                or pending.get('slot') != metadata['delivery_slot']
                or metadata != queue.delivery_metadata(state['ready'][0], video_path.parent,
                                                       metadata['delivery_slot'])):
            raise RuntimeError('Upload details differ from the reserved episode')

    privacy = upload_privacy()
    slot = metadata.get("delivery_slot")
    if os.getenv("PLANNED_RELEASE") and os.environ["PLANNED_RELEASE"] != slot:
        raise RuntimeError("Reserved episode and upload window differ")
    plan = delivery(privacy)
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "categoryId": "24",
        },
        "status": {
            **plan,
            "selfDeclaredMadeForKids": False,
        },
    }

    if metadata.get("synthetic") is True:
        body["status"]["containsSyntheticMedia"] = True
        body["snippet"]["defaultLanguage"] = "en"
        body["snippet"]["defaultAudioLanguage"] = "en"

    print("Uploading video:", video_path, privacy, flush=True)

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
        status, response = request.next_chunk(num_retries=3)

        if status:
            print(
                f"Upload progress: {int(status.progress() * 100)}%",
                flush=True,
            )

    video_id = response["id"]

    def read_status(identifier):
        try:
            result = youtube.videos().list(part="status", id=identifier).execute()
            items = result.get("items", [])
            return items[0].get("status") if items else None
        except HttpError as exc:
            if exc.resp.status not in (404, 429, 500, 502, 503, 504):
                raise RuntimeError(f"Visibility check failed (HTTP {exc.resp.status})") from None
        except OSError:
            return None

    description_ok = ' '.join(str((response.get('snippet') or {}).get('description') or '').split()) == ' '.join(description.split())
    verify_receipt(video_id, actual_channel, privacy, read_status, plan, slot, description_ok)
    if not description_ok:
        print('::warning::YouTube did not confirm this description. Check the existing upload in Studio. Do not upload again.')
    print("Verified YouTube delivery:", plan, flush=True)
    if privacy == "public":
        from short_cover import attach
        attach(youtube, 'm', video_id, video_path, title)


if __name__ == "__main__":
    main()
