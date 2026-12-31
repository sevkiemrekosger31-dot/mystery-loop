"""Sign in to YouTube and make sure it is the right channel."""
import os

SCOPES = ['https://www.googleapis.com/auth/youtube.upload', 'https://www.googleapis.com/auth/youtube.readonly']
NEEDED = ('YOUTUBE_CLIENT_ID', 'YOUTUBE_CLIENT_SECRET', 'YOUTUBE_REFRESH_TOKEN', 'YOUTUBE_CHANNEL_ID')


def authenticate():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    missing = [k for k in NEEDED if not os.getenv(k, '').strip()]
    if missing:
        raise RuntimeError('Missing environment variables: ' + ', '.join(missing))
    login = Credentials(token=None, refresh_token=os.environ['YOUTUBE_REFRESH_TOKEN'].strip(), token_uri='https://oauth2.googleapis.com/token',
                        client_id=os.environ['YOUTUBE_CLIENT_ID'].strip(), client_secret=os.environ['YOUTUBE_CLIENT_SECRET'].strip(), scopes=SCOPES)
    login.refresh(Request())
    return build('youtube', 'v3', credentials=login, cache_discovery=False)


def verify_channel(youtube):
    rows = youtube.channels().list(part='id,snippet', mine=True).execute().get('items', [])
    if len(rows) != 1 or rows[0]['id'] != os.environ['YOUTUBE_CHANNEL_ID'].strip():
        raise RuntimeError('This login belongs to another channel. Nothing is uploaded.')
    print('Channel:', rows[0]['snippet']['title'])
    return rows[0]['snippet']['title']


def clean_tags(tags):
    """YouTube allows 500 characters in all, and a tag with a space counts two more."""
    out, size = [], 0
    for tag in tags:
        tag = ' '.join(str(tag).replace(',', ' ').replace('<', '').replace('>', '').split())
        size += len(tag) + 1 + (2 if ' ' in tag else 0)
        if tag and tag not in out and size <= 480:
            out.append(tag)
    return out
