"""Offline contract tests. The production API is never called."""
from types import SimpleNamespace
import json
from pathlib import Path
from unittest import TestCase,main
from unittest.mock import Mock,patch
import tempfile
import loop_resume
import loop_media
import os
from loop_director import validate, synth, words
from loop_film import screenplay,validate_edit

class DirectorTests(TestCase):
    def setUp(self):
        self.films=json.loads(Path("first_five.json").read_text())
        for film in self.films:
            for shot in film['shots']:
                shot.setdefault("on_camera", "fixture actor")

    def test_original_cuts(self):
        for story in self.films:
            validate(story)
            speech=synth(story,True)
            for s,(a,frames) in zip(story['shots'],speech):
                groups=words(s['line'],a)
                self.assertEqual(s['line'].split(),[w for _,_,g in groups for w in g])
                self.assertTrue(all(start<end for start,end,_ in groups))
                self.assertLessEqual(groups[-1][1],frames*4+1)
    def test_rewrite(self):
        pitch={'title':'A rehearsal','logline':'Two chairs','clue':'a chair',
               'decision':'invite the guest','outcome':'a shared meal','callback':'seat'}
        def reply(d):
            return SimpleNamespace(content=[SimpleNamespace(type="text",text=json.dumps(d))])
        client=Mock()
        client.messages.create.side_effect=[reply(pitch),reply({'shots':[]}),reply(self.films[2]),
            reply({'pass':False,'fixes':['Show the clue']}),reply(self.films[2]),reply({'pass':True,'fixes':[]})]
        state={'next':23,'ready':[],'published':[]}
        self.assertEqual(screenplay(state,client),self.films[2])
        self.assertEqual(client.messages.create.call_count,6)
    def test_billing_error_not_retried(self):
        response=Mock(ok=False,status_code=429)
        response.json.return_value={'error':{'code':'credit_balance_exhausted'}}
        with patch.dict(os.environ,{'OPENAI_API_KEY':'offline'}),patch.object(loop_media.requests,'post',return_value=response) as post:
            with patch('builtins.print'), self.assertRaises(RuntimeError):loop_media.call('test')
            post.assert_called_once()

    def test_partial_assets(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(loop_resume,'PARTIAL',Path(temp)):
            shot=Mock(return_value=b'fakepng')
            script=Mock(return_value=self.films[2])
            state={'next':3,'published':[],'ready':[]}
            for _ in range(2):
                self.assertEqual(loop_resume.draft(state,script),self.films[2])
                self.assertEqual(loop_resume.asset(3,['visual'],'png',shot),b'fakepng')
            script.assert_called_once()
            shot.assert_called_once()
            loop_resume.asset(3,['different'],'png',shot)
            self.assertEqual(shot.call_count,2)

    def test_stale_plot(self):
        with self.assertRaises(ValueError):validate_edit(self.films[2],[self.films[2]])
    def test_dropped_shot(self):
        s=self.films[4]
        s['shots']=s['shots'][:7]
        with self.assertRaises(ValueError):validate_edit(s,[])
    def test_missing_visual(self):
        s=self.films[4]
        s['shots'][3]['visual']=s['shots'][2]['visual']
        with self.assertRaises(ValueError):validate_edit(s,[])

    def test_missing_cast_instructions(self):
        s=self.films[2]
        del s['shots'][2]['on_camera']
        with self.assertRaisesRegex(ValueError,"Shot 3: supply on_camera"):
            validate_edit(s,[])

if __name__=='__main__':main()
