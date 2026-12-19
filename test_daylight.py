from stick_studio import write,frame,ROOMS
from daylight import setpiece
import numpy as np
story=write({'next':10})
print(sum(len(s['line'].split()) for s in story['shots']))
for room in ROOMS:
    im=setpiece(room,0)
    assert np.mean(im)>85 and np.std(im)>24
for i,s in enumerate(story['shots']):
    for k in range(4):
        p=[.10,.4,.65,.9][k]
        im=frame(s,i,10,p*3.4,p,True,' '.join(s['line'].split()[:3]),p,i*3.4+p)
        assert im.size==(720,1280) and np.mean(im)>80

print('12 sets and 48 frames OK')

from stick_studio import choose_edit
from copy import deepcopy
bad=deepcopy(story)
bad['shots'][0]['line']='long '*25
assert choose_edit(bad,deepcopy(story),10,[])['title']==story['title']
try:
    choose_edit(bad,bad,10,[])
except ValueError:pass
else:raise AssertionError('Both invalid versions must be rejected')
