import json, re
from pathlib import Path

src=Path('output/episode.json')
episode=json.loads(src.read_text(encoding='utf-8'))
state=json.loads(Path('output/next_state.json').read_text(encoding='utf-8'))
plan=state['series_plan']
number=int(episode['series_id']); part=int(episode['part']); total=int(plan['total_parts'])
beats=episode['visual_beats']
if len(beats)!=8: raise ValueError('Expected exactly 8 visual beats')
spoken=' '.join(filter(None,[episode.get('recap',''),episode['narration']])).strip()
words=spoken.split()
if len(words)<80: raise ValueError('Narration unexpectedly short')
# Divide by words, retaining every word and sentence content.
scenes=[]
cast='; '.join(f"{c.get('name','')}: {c.get('appearance','')}, {c.get('clothing','')}" for c in plan['characters'])
for i,beat in enumerate(beats):
    a=round(i*len(words)/8); b=round((i+1)*len(words)/8)
    voice=' '.join(words[a:b])
    scenes.append({'prompt':f"Series: {plan['title']}. Characters: {cast}. Location/scene: {beat}. Consistent 2D characters and wardrobe.",
                   'vo':voice,'caption':voice,'seconds':5})
choices=episode.get('options') or None
story={
 'series_number':number,'part':part,'total_parts':total,
 'title':f"{plan['title']} | Part {part}/{total} #Shorts",
 'description':f"{episode['episode_title']}\n\n{episode['summary']}\n\nFollow Mystery Loop for the next episode. #Mystery #Thriller #Shorts",
 'badge_color':'red','scenes':scenes,
}
if choices:
    story['choice_a']=choices['A']; story['choice_b']=choices['B']
    story['description']+='\n\nWhat should happen next? Comment A or B.'
Path('output').mkdir(exist_ok=True)
target=Path('output')/f'series_{number:03d}_part_{part:02d}.json'
target.write_text(json.dumps(story,ensure_ascii=False,indent=2),encoding='utf-8')
print('Prepared',target,'choice=',bool(choices))
