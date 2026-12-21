"""Check the published style on both hand-edited and future scripts, offline."""
from pathlib import Path
from unittest.mock import patch, Mock
import tempfile,unittest,subprocess,json,os,copy
from xml.etree import ElementTree
import numpy as np
from cinema import pipeline,story,audio,check
import loop_queue as q
from cases import CASES

def example():
    p=story.scripted(14)
    data={k:p[k] for k in ('title','lead','logline','teaser','question','prop')}
    for key,c in zip(('opening','discovery','outcome'),p['clues']):
        data[key]=dict(zip(('heading','top','bottom'),c))
    data['beats']=[dict(a=s['line'],b=p['shots'][i*2+1]['line'],focus='man' if i%3==2 else 'woman',
        mood=story.MOODS[i%8],action=story.ACTIONS[i%9]) for i,s in enumerate(p['shots'][::2])]
    return data

class Cinema(unittest.TestCase):
    def test_local_voice(self):
        self.assertEqual(audio.MIX,{'am_michael':.44,'am_fenrir':.39,'am_puck':.17})
        with patch('requests.post',side_effect=AssertionError('No network on written stories')):
            for n in (14,15,16):
                cut=story.write(dict(next=n))
                self.assertEqual(cut['title'],CASES[n]['title'])
                self.assertEqual(cut['topic'],q.topic(n))
                self.assertEqual(cut['voice'],'kokoro-local')
                self.assertEqual(len(cut['shots']),24)
        with self.assertRaises(ValueError):audio.clean(np.zeros(24000))
        with patch('cinema.pipeline.reserve'),patch('cinema.pipeline.render') as enc,patch('cinema.pipeline.q.load',return_value={'next':15,'pending':None,'ready':[]}):
            pipeline.produce()
            self.assertEqual(enc.call_args.args[0]['n'],15)

    def test_topic_cycle_and_screenplay(self):
        response=Mock()
        response.json.return_value={'choices':[{'message':{'content':json.dumps(example())}}]}
        with patch.dict(os.environ,{'OPENAI_API_KEY':'offline'}),patch('requests.post',return_value=response) as post:
            for n in range(17,37):
                s=story.write(dict(next=n,published=[],ready=[]))
                self.assertEqual(q.topic(n),s['topic'])
                self.assertEqual([v['show'] for v in s['shots'] if v['show'].startswith('proof')],['proof1','proof2','proof3'])
                self.assertEqual(2,len({v['room'] for v in s['shots']}))
                self.assertTrue(post.call_args.args[0].endswith('chat/completions'))
        bad=example()
        bad['beats'].pop()
        with self.assertRaises(ValueError):story.prepare(bad,21,[])
        with self.assertRaises(ValueError):story.prepare(example(),21,[example()['title']])

    def test_long_clue_and_no_truncation(self):
        d=example()
        text="Clocked in at eight on Friday"
        d["opening"]["bottom"]=text
        self.assertEqual(story.prepare(d,17,[])["clues"][0][-1],text)
        for bad in ("x"*23, "one\ntwo", "<tag>", "", None):
            d["opening"]["bottom"]=bad
            with self.assertRaisesRegex(ValueError,"opening.bottom"):
                story.prepare(d,17,[])

    def test_camera(self):
        movie='\n'.join(Path('cinema/'+s+'.js').read_text() for s in ['art','lens','props','scene'])
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)
            (path/'movie.js').write_text(movie)
            (path/'levels.json').write_text('[]')
            cuts=[story.scripted(n) for n in [14,15,16]]
            for j,prop in enumerate(story.ITEMS):
                data=example()
                data['prop']=prop
                cuts.append(story.prepare(data,17+j,[]))
            for cut in cuts:
                cut['frames']=1440
                for i,v in enumerate(cut['shots']):
                    v.update(start=2*i,length=1.8,caps=[[0,'Bread & butter',41]])
                (path/'story.json').write_text(json.dumps(cut))
                frames=subprocess.check_output(['node','movie.js','stills'],cwd=path,text=True).splitlines()
                self.assertEqual(len(frames),24)
                for line in frames:
                    self.assertNotIn('NaN',line)
                    self.assertNotIn('undefined',line)
                    key,base,z,x,y,soft,blur,svg=line.split(' ',7)
                    self.assertEqual(int(soft),int(base)+2)
                    self.assertGreaterEqual(float(z)*270-abs(float(x)),270)
                    self.assertGreaterEqual(float(z)*480-abs(float(y)),480)
                    self.assertTrue(0<=float(blur)<=1)
                    ElementTree.fromstring(svg)
    def test_guard(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)
            (path/'short.mp4').write_bytes(b'test')
            s=story.scripted(14)
            s.update(frames=1200)
            for v in s['shots']:v.update(caps=[[0,v['line'],43]])
            item=dict(n=14,format=s['format'],voice=s['voice'],sha256=q.checksum(path/'short.mp4'),
                      metadata={'title':s['title']},topic=s['topic'],logline=s['logline'])
            (path/'item.json').write_text(json.dumps(item))
            (path/'story.json').write_text(json.dumps(s))
            check.check(item,path)
            with self.assertRaises(RuntimeError):check.check(dict(item,voice='other'),path)
            (path/'short.mp4').write_bytes(b'changed')
            with self.assertRaises(RuntimeError):check.check(item,path)
if __name__=='__main__':unittest.main()
