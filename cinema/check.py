"""Offline queue contract. No account, uploads or paid services."""
import json
from pathlib import Path
import loop_queue as q

VERSION = 'illustrated-2'


def check(item,directory,*,legacy=False):
    root=Path(directory)
    manifest=json.loads((root/'item.json').read_text())
    story=json.loads((root/'story.json').read_text())
    for k in ('n','format','voice','sha256','metadata','topic','logline'):
        if k not in item or manifest.get(k)!=item[k]:
            raise RuntimeError('Wrong master: '+k)
    if (item['format']!=('illustrated-1' if legacy else VERSION) or item['voice']!='kokoro-local' or
        story.get('n')!=item['n'] or item['topic']!=q.topic(item['n']) or
        story.get('format')!=item['format'] or story.get('voice')!=item['voice'] or
        story['title']!=item['metadata']['title'] or len(story['shots'])!=24 or
        len({s['room'] for s in story['shots']})<2 or not 38*30<=story['frames']<=59*30 or
        q.checksum(root/'short.mp4')!=item['sha256']):
        raise RuntimeError('The narrator, edit or checksum does not match this episode.')
    for shot in story['shots']:
        spoken=' '.join(shot['line'].split())
        if ' '.join(g[1] for g in shot['caps'])!=spoken:
            raise RuntimeError('Outdated subtitles')
    print(f"Verified episode {item['n']} / {item['format']} / Kokoro / {story['frames']} frames")

if __name__=='__main__':
    check(q.load()['ready'][0],"delivery")

