"""Public YouTube counters for our most recent uploads. No Analytics scope."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path

def snapshot(client, history):
    selected={x['video_id'] for x in history[-24:] if x.get('video_id')}
    if not selected:
        return
    try:
        batch=client.videos().list(part="snippet,statistics,status", id=",".join(sorted(selected)),
            fields="items(id,snippet(publishedAt),statistics(viewCount,likeCount,commentCount),status(privacyStatus))").execute()
        now=datetime.now(timezone.utc)
        rows=[]
        for v in batch.get('items',[]):
            if v['id'] not in selected or v.get('status',{}).get('privacyStatus')!='public':continue
            s=v['statistics']
            age=(now-datetime.fromisoformat(v['snippet']['publishedAt'].replace('Z','+00:00'))).total_seconds()/3600
            rows.append([v['id'],round(age,2),*[int(s[k]) if k in s else None for k in ('viewCount','likeCount','commentCount')]])
        print("PUBLIC_TOTALS",json.dumps(rows))
        with Path(os.environ['GITHUB_STEP_SUMMARY']).open('a') as f:
            print("\n### Recent public uploads\n\nVideo | Age (h) | Starts | Likes | Comments\n---|---:|---:|---:|---:",file=f)
            for row in sorted(rows,key=lambda r:r[1]):
                print(' | '.join(str(a) if a is not None else '–' for a in row),file=f)
    except Exception as exc:
        print("Public metrics unavailable",type(exc).__name__)
