"""Exercise the real scheduling and editing contracts without live API calls."""
import copy
import json
import os
import unittest
from unittest.mock import patch, Mock

import numpy as np
import requests
import loop_queue as q
import stick_studio as studio
import storyteller
from cases import CASES
from loop_director import sound, RATE

def response_data():
    case = copy.deepcopy(CASES[14])
    turns = case.pop("turns")
    opening,discovery,outcome=case.pop("clues")
    case["holder"]=case.pop("owner")
    for k,values in zip(("opening","discovery","outcome"),(opening,discovery,outcome)):
        case[k]=dict(zip(("heading","top","bottom"),values))
    case["shots"]=[dict(line=t[0],mood=t[1],move=t[2],actor=["woman","man"][i%2])
                   for i,t in enumerate(turns)]
    return case

class StudioTests(unittest.TestCase):
    def test_scripts(self):
        with patch.object(requests,"post",side_effect=AssertionError("Unexpected network")):
            for n in CASES:
                story=studio.write(dict(next=n))
                self.assertEqual(12,len(story['shots']))
                self.assertIn("#Shorts",studio.description(story,n))
                self.assertEqual([s['card'] for s in story['shots'] if 'card' in s],story['clues'])
                for i,s in enumerate(story['shots']):
                    self.assertEqual(s['voice'],dict(woman="coral",man="ash")[s['actor']])
                    for p in (.31,.91):
                        im=studio.frame(s,i,n,3.5*p,p,True,"Test caption",p,i*3.5+p)
                        self.assertEqual(im.size,(720,1280))
                        self.assertGreater(np.std(im),22)
        times=np.arange(13)*3.5
        v=sound(studio.write(dict(next=13)),times,13,np.zeros(42*RATE))
        self.assertTrue(np.isfinite(v).all() and .02<abs(v).max()<1)

    @patch.dict(os.environ,{"OPENAI_API_KEY":"test"})
    @patch("storyteller.requests.post")
    def test_automated_story(self,post):
        def response(d):
            r=Mock()
            r.json.return_value={"choices":[{"message":{"content":json.dumps(d)}}]}
            return r
        data=response_data()
        bad=copy.deepcopy(data)
        bad["shots"][2]["line"]="She walked to the bus stop."
        post.side_effect=[response(bad),response(data)]
        state=dict(next=21,ready=[],published=[])
        story=studio.write(state)
        self.assertEqual(post.call_count,2)
        self.assertEqual(story['shots'][6]['card'],CASES[14]['clues'][1])
        self.assertEqual(story["shots"][5]["room"],studio.locations(21)[1])
        self.assertEqual(story["theme"],"tension")
        bad=copy.deepcopy(data)
        bad["title"]="The Cup"
        with self.assertRaises(ValueError):storyteller.prepare(bad,21,[],studio.finish_story)
        bad["title"]=data["title"]
        bad["opening"]["top"]="A"*30
        with self.assertRaises(ValueError):storyteller.prepare(bad,21,[],studio.finish_story)
        with self.assertRaises(ValueError):storyteller.prepare(data,21,[data['title']],studio.finish_story)

    @patch.dict(os.environ,{"OPENAI_API_KEY":"test"})
    @patch("storyteller.requests.post")
    def test_auth_does_not_retry(self,post):
        post.return_value.raise_for_status.side_effect=requests.HTTPError()
        with self.assertRaises(requests.HTTPError):
            studio.write(dict(next=17,published=[],ready=[]))
        post.assert_called_once()

    @patch.dict(os.environ,{"GITHUB_EVENT_NAME":"push"})
    def test_push_never_produces_or_uploads(self):
        state=dict(next=13,ready=[],pending=None)
        with patch.object(q,'load',return_value=state),patch.object(q,'write') as output, \
             patch.object(q,'save') as save,patch.object(q,'note'):
            q.main('refill')
            output.assert_called_once_with(count=0)
            save.assert_not_called()
            self.assertFalse(q.due(q.utc(),q.utc(),"push","true","",set()))

if __name__=='__main__':
    unittest.main()
