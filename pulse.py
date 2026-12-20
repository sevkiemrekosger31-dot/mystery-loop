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
        info={x['video_id']:x for x in history if x.get('video_id')}
        with Path(os.environ['GITHUB_STEP_SUMMARY']).open('a') as f:
            print("\n### Recent public uploads\n\nEpisode | Topic | Video | Age (h) | Views | Likes | Comments | Likes / views \n---|---|---|---:|---:|---:|---:|---:",file=f)
            for row in sorted(rows,key=lambda r:r[1]):
                x=info[row[0]]
                rate=f"{row[3]/row[2]:.2%}" if row[2] and row[3] is not None else '–'
                values=[x.get("n"),x.get("topic"),*row,rate]
                print(' | '.join(str(a) if a is not None else '–' for a in values),file=f)
    except Exception as exc:
        print("Public metrics unavailable",type(exc).__name__)
