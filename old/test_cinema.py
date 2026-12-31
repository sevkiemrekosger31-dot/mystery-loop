"""Check the published style on both hand-edited and future scripts, offline."""
from pathlib import Path
from unittest.mock import patch, Mock
import tempfile,unittest,subprocess,json,os,copy,re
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
    def test_ready_story_cannot_be_resold_with_a_new_title(self):
        prior = dict(metadata=dict(title="Unrelated headline"), logline=example()["logline"])
        state = dict(next=30, published=[], ready=[prior])
        new = example()
        new["logline"] = "A daughter finds two keys and gives the boat to her brother."
        def reply(d):
            result = Mock()
            result.json.return_value = {"choices":[{"message":{"content":json.dumps(d)}}]}
            return result
        with patch.object(story,"call",side_effect=[reply(example()),reply(new)]) as post:
            self.assertEqual(story.write(state)["logline"],new["logline"])
            self.assertEqual(post.call_count,2)
            messages = post.call_args.kwargs["json"]["messages"]
            self.assertIn(prior["logline"][-30:], messages[0]["content"])
            self.assertIn("Repeated story", messages[-1]["content"])
        old = "Max sold his bakery to pay off a loan and lost the shop to a business partner."
        self.assertTrue(story.repeated_plot(old.replace("Max","Joe"),[dict(logline=old)]))
        self.assertEqual(len({story.ending_direction(i) for i in range(7)}),7)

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
                post.reset_mock()
                s=story.write(dict(next=n,published=[],ready=[]))
                self.assertEqual(q.topic(n),s['topic'])
                self.assertEqual([v['show'] for v in s['shots'] if v['show'].startswith('proof')],['proof1','proof2','proof3'])
                self.assertEqual(2,len({v['room'] for v in s['shots']}))
                if story.authored(n):
                    post.assert_not_called()
                    continue
                post.assert_called_once()
                self.assertTrue(post.call_args.args[0].endswith('chat/completions'))
                request=post.call_args.kwargs['json']
                self.assertEqual(request['model'],'gpt-5.4-mini')
                self.assertEqual(request['max_completion_tokens'],1650)
                self.assertIn(story.premise(n),request['messages'][0]['content'])
        bad=example()
        bad['beats'].pop()
        with self.assertRaises(ValueError):story.prepare(bad,21,[])
        with self.assertRaises(ValueError):story.prepare(example(),21,[example()['title']])

    def test_authored_series_uses_normal_queue_without_api_or_reservation(self):
        state=dict(next=25,pending=None,published=[],ready=[])
        with patch.object(q,'load',return_value=state),patch.object(pipeline,'render') as render, \
             patch.object(pipeline,'reserve') as reserve,patch.object(story,'call') as api:
            for n in range(25,29):
                before=copy.deepcopy(state)
                pipeline.produce()
                self.assertEqual(state,before)
                cut=render.call_args.args[0]
                self.assertEqual((cut['n'],cut['topic'],cut['voice']),(n,q.topic(n),'kokoro-local'))
                self.assertEqual(len(cut['shots']),24)
                self.assertEqual(len(set(cut['rooms'])),2)
                self.assertIn('proof1',[s['show'] for s in cut['shots'][:2]])
                self.assertEqual([cut['shots'][i]['show'] for i in (10,12,20,23)],
                                 ['walk','proof2','proof3','finale'])
                lead=' '.join(s['line'] for s in cut['shots'][:2])
                self.assertLessEqual(len(lead.split()),11)
                self.assertTrue(any(name in lead for name in cut['cast']))
                self.assertTrue(all(4<=len(s['line'].split())<=6 for s in cut['shots']))
                state['ready'].append(dict(metadata=dict(title=cut['title']),logline=cut['logline']))
                state['next']+=1
            self.assertEqual(render.call_count,4)
            api.assert_not_called()
            reserve.assert_not_called()

    def test_generated_episode_after_first_takes_still_reserves_once(self):
        state=dict(next=29,pending=None,published=[],ready=[])
        response=Mock()
        response.json.return_value={'choices':[{'message':{'content':json.dumps(example())}}]}
        with patch.object(q,'load',return_value=state),patch.object(pipeline,'render') as render, \
             patch.object(pipeline,'reserve') as reserve,patch.object(story,'call',return_value=response) as api, \
             patch.object(pipeline,'draft',side_effect=lambda state,generate:generate(state)):
            pipeline.produce()
            reserve.assert_called_once_with(state)
            api.assert_called_once()
            self.assertEqual(render.call_args.args[0]['n'],29)

    def test_avoid_spoiling_verdict_in_title_without_retry(self):
        data=example()
        data['title']='Zoe Nearly Fired Max. His Train Ticket Cleared Him.'
        self.assertEqual(story.prepare(data,21,[])['title'],'Zoe Nearly Fired Max.')
        data=example()
        data['title']="The Card That Saved June's Shop"
        data['beats'][0].update(a='June faced eviction today.',b='Her last payment went missing.')
        self.assertEqual(story.prepare(data,23,[])['title'],
                         'June faced eviction today. Her last payment went missing.')
        for n in range(29,69):
            self.assertNotEqual(story.premise(n),story.premise(n+20))

    def test_long_clue_and_no_truncation(self):
        d=example()
        text="Clocked in at eight on Friday"
        d["opening"]["bottom"]=text
        self.assertEqual(story.prepare(d,17,[])["clues"][0][-1],text)
        for bad in ("x"*23, "one\ntwo", "<tag>", "", None):
            d["opening"]["bottom"]=bad
            with self.assertRaisesRegex(ValueError,"opening.bottom"):
                story.prepare(d,17,[])

    def test_clue_fragments_share_one_repair(self):
        bad=example()
        bad['opening']=dict(heading='Seat',top='Max held the cr,',bottom='umpled ticket, t')
        bad['discovery']=dict(heading='Pier Call',top='Joel held Nina’s',bottom='phone over the水?')
        bad['outcome']=dict(heading='BOX OFFICE',top='One crump',bottom='led ticket')
        bad['beats'][0]['a']='Max held the crumpled ticket.'
        good=example()
        good['opening']=dict(heading='Seat A',top='Zoë O’Neill',bottom='May 9, 8:30 PM')
        good['discovery']=dict(heading='J. García',top='Nina’s phone',bottom='12/31/2026')
        good['outcome']=dict(heading='REFUND',top='Row B',bottom='+$1,250.00')
        def reply(data):
            r=Mock()
            r.json.return_value={'choices':[{'message':{'content':json.dumps(data)}}]}
            return r
        with patch.dict(os.environ,OPENAI_API_KEY='offline'),patch(
                'requests.post',side_effect=[reply(bad),reply(good)]) as post:
            result=story.write(dict(next=17,published=[],ready=[]))
        self.assertEqual(post.call_count,2)
        repair=post.call_args.kwargs['json']['messages'][-1]['content']
        for field in ('opening.top','opening.bottom','discovery.bottom','outcome splits "crumpled"'):
            self.assertIn(field,repair)
        pattern=story.schema()['properties']['opening']['properties']['top']['pattern']
        for key,card in zip(('opening','discovery','outcome'),result['clues']):
            self.assertEqual(card,list(good[key].values()))
            for text in card:
                self.assertRegex(text,pattern)

    def test_schema_budgets_before_generation(self):
        fields=story.schema()['properties']
        beats=fields['beats']
        self.assertEqual((beats['minItems'],beats['maxItems']),(12,12))
        pair=beats['items']['properties']
        clue=fields['discovery']['properties']['bottom']['pattern']
        self.assertRegex('PAID 8:30',clue)
        for bad in ('', ' ', '<tag>', 'a'*17):
            self.assertNotRegex(bad,clue)
        for key,counts in [('a',[4,5]),('b',[5,6])]:
            rule=pair[key]['pattern']
            self.assertEqual([n for n in range(15) if re.fullmatch(rule,' '.join(['word']*n))],counts)
            for bad in ('He arrived at 8:30 today.', 'She [gasps] ran down Main.', 'The  key was still here.'):
                self.assertNotRegex(bad,rule)
        for a,b in [('She kept the key.', 'He had changed the locks.'),
                    ('He opened the envelope first.', 'Her letter was still inside it.')]:
            data=example()
            for beat in data['beats']:
                beat.update(a=a,b=b)
            self.assertEqual(len(story.prepare(data,17,[])['shots']),24)

    def test_spoken_pause_keeps_words_and_evidence(self):
        data=example()
        data['beats'][0].update(a='The note said:',b='Keep the receipt.')
        lines=story.prepare(data,17,[])['shots']
        self.assertEqual([s['line'] for s in lines[:2]],['The note said,','Keep the receipt.'])
        pair=dict(a='At the back of the shop, she found his ticket tucked inside the book.',b='It was dated Friday.')
        split=story.spoken_pair(pair)
        self.assertEqual(' '.join(split),pair['a']+' '+pair['b'])
        self.assertTrue(all(len(x)<=85 and len(x.split())<=13 for x in split))
        for bad in ('It was 8:30.', 'Max: Wait!', '[laughs]', 'bad | line', 'word '*27):
            with self.assertRaises(ValueError):
                story.spoken_pair(dict(a=bad,b='Keep the receipt.'))

    @patch.dict(os.environ,{'OPENAI_API_KEY':'offline'})
    @patch('requests.post')
    def test_single_repair_lists_all_invalid_fields(self,post):
        def response(data):
            r=Mock()
            r.json.return_value={'choices':[{'message':{'content':json.dumps(data)}}]}
            return r
        bad=example()
        bad['opening']['top']=''
        bad['discovery']['bottom']='x'*23
        bad['outcome']['heading']='<tag>'
        bad['beats'][6]['b']='The sign read 8:00.'
        bad['beats'][11]['a']='[smile]'
        post.side_effect=[response(bad),response(example())]
        state=dict(next=17,published=[],ready=[])
        result=story.write(state)
        self.assertEqual(len(result['shots']),24)
        self.assertEqual(post.call_count,2)
        repair=post.call_args.kwargs['json']['messages'][-1]['content']
        for key in ('opening.top','discovery.bottom','outcome.heading','Beat 7 ','Beat 12 '):
            self.assertIn(key,repair)
        post.reset_mock()
        post.side_effect=[response(bad),response(bad)]
        with self.assertRaisesRegex(ValueError,'outcome.heading'):
            story.write(state)
        self.assertEqual(post.call_count,2)

    @patch('loop_media.time.sleep')
    @patch('requests.post')
    def test_transient_http_and_script_repair_share_two_calls(self, post, sleep):
        busy = Mock(ok=False, status_code=503, headers={})
        busy.json.return_value = {}
        def response(data):
            r = Mock(ok=True)
            r.json.return_value = {'choices':[{'message':{'content':json.dumps(data)}}]}
            return r
        state = dict(next=17, published=[], ready=[])
        with patch.dict(os.environ, OPENAI_API_KEY=''):
            post.side_effect = [busy, response(example())]
            self.assertEqual(story.write(state)['n'], 17)
            self.assertEqual(post.call_count, 2)
            sleep.assert_called_once()
            post.reset_mock()
            post.side_effect = [busy, response({})]
            with self.assertRaisesRegex(RuntimeError, 'budget'):
                story.write(state)
            self.assertEqual(post.call_count, 2)

    def test_wrapped_card_matches_renderer(self):
        # One non-BMP character counts as two JS code units but one Python character.
        script=Path('cinema/props.js').read_text()
        fn=script[script.index('function cardLine('):script.index('function notice(')]
        js='const abs=Math.abs, label=s=>console.log(s);\n'+fn+'\ncardLine(process.argv[1],0,20,"black");'
        for text in ('Zoe paid $120 on Friday morning','📖 Bookstore order #1739 on Friday',
                     'a'*22+' '+'b'*22, 'Order 12'):
            value=story.card_text(text,'opening.top')
            lines=subprocess.check_output(['node','-e',js,value],text=True).splitlines()
            self.assertEqual(' '.join(lines),text)
            self.assertTrue(len(lines)<=2 and all(0<len(line)<=22 for line in lines))

    def test_camera(self):
        movie='\n'.join(Path('cinema/'+s+'.js').read_text() for s in ['art','lens','props','scene'])
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)
            (path/'movie.js').write_text(movie)
            (path/'levels.json').write_text('[]')
            cuts=[story.scripted(n) for n in [14,15,16]]
            cuts.extend(story.write(dict(next=n,published=[],ready=[])) for n in story.FIRST_TAKES)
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
    def test_continuous_phrasing_and_ducking(self):
        data=example()
        for beat in data['beats']:
            beat.update(a='Zoe folded the ticket',b='and gave it back to Max.')
        cut=story.prepare(data,23,[])
        for shot in cut['shots'][::2]:shot['pause']=.06
        r=audio.R
        def fake_say(line,speed):
            t=np.arange(round(3.6*r))/r
            return .2*np.sin(2*np.pi*195*t)*((t<1.5)|(t>1.62))
        say=Mock(side_effect=fake_say)
        takes=audio.perform(cut,say)
        self.assertEqual(say.call_count,12)
        self.assertEqual(say.call_args.args[0],'Zoe folded the ticket and gave it back to Max.')
        self.assertEqual(sum(a is None for a in takes),12)
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'mix.wav'
            levels=audio.mix(cut,takes,path)
            self.assertEqual(len(levels),cut['frames'])
            self.assertTrue(path.stat().st_size>r*2*38)
        for first,second in zip(cut['shots'][::2],cut['shots'][1::2]):
            self.assertAlmostEqual(first['start']+first['length'],second['start'],places=6)
            self.assertTrue(1.49<=first['length']<=1.64)
            for shot in (first,second):
                self.assertEqual(' '.join(c[1] for c in shot['caps']),shot['line'])
        cut['shots'][0]['line']='Zoe tore the ticket.'
        self.assertIsNotNone(audio.perform(cut,say)[1])
        voice=np.r_[np.zeros(r),np.full(r,.1),np.zeros(r)]
        gain=audio.music_level(voice)
        self.assertGreater(gain[0],.98)
        self.assertLess(gain[r+r//2],.65)
        self.assertGreater(gain[-1],.98)
        self.assertLess(max(abs(np.diff(gain))),.001)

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
