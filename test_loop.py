"""No live credentials, network calls or charges."""
import json
import os
import tempfile
import unittest
from collections import Counter
from datetime import datetime
from pathlib import Path
from unittest.mock import patch
import loop_queue as q

class LoopTest(unittest.TestCase):
    def test_queued_description_uses_this_story_without_repeating_the_question(self):
        story = dict(n=29, title='The shift', voice='kokoro-local',
                     teaser='Ivy lost a shift at the bookshop. What did the receipt prove?',
                     question='What did that bookshop receipt prove?',
                     shots=[dict(line='Ivy lost a shift at the bookshop.'),
                            dict(line='Leon had a receipt in his pocket.')])
        item = dict(n=29, sha256='movie', metadata=dict(title=story['title'],description='old'))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'story.json'
            path.write_text(json.dumps(story))
            desc = q.delivery_metadata(item, directory, 'slot')['description']
            self.assertTrue(desc.startswith(story['teaser']))
            self.assertEqual(desc.count('?'), 1)
            self.assertIn('Kokoro AI', desc)
            self.assertEqual(item['metadata']['description'], 'old')
            for bad in ('', 'An airplane left Paris and landed at the London airport.'):
                story['teaser'] = bad
                path.write_text(json.dumps(story))
                desc = q.delivery_metadata(item, directory, 'slot')['description']
                self.assertTrue(desc.startswith(story['shots'][0]['line']))
                self.assertNotIn('airplane', desc)
            story['n'] = 30
            path.write_text(json.dumps(story))
            self.assertRaises(ValueError, q.delivery_metadata, item, directory, 'slot')

    def test_categories(self):
        for start in range(1,121,20):
            self.assertEqual(Counter(q.topic(n) for n in range(start,start+20)),
                {q.TOPICS[k]:v for k,v in dict(J=4,B=4,F=4,S=3,E=2,P=3).items()})

    def test_psychology_spacing(self):
        self.assertEqual([n for n in range(1,41) if q.topic(n)==q.TOPICS['P']],
                         [6,12,19,26,32,39])
        for start in range(6,106):
            self.assertEqual(sum(q.topic(n)==q.TOPICS['P'] for n in range(start,start+20)),3)

    def test_times(self):
        for stamp,cron,expected in [
            ("2026-12-17T20:18:14+00:00","0 12 * * *","2026-12-17-12"),
            ("2026-12-17T22:31:14+00:00","23 15 * * *","2026-12-17-12"),
            ("2026-12-18T02:00:00+00:00","0 19 * * *","2026-12-17-19"),
            ("2026-12-18T06:30:00+00:00","23 22 * * *","2026-12-17-19"),
            ("2026-12-18T01:00:00+00:00","0 12 * * *",""),
            ("2026-07-04T16:00:00+00:00","0 12 * * *","2026-07-04-12"),
            ("2026-07-04T23:00:00+00:00","0 19 * * *","2026-07-04-19")]:
            t=datetime.fromisoformat(stamp)
            self.assertEqual(q.due(t,t,"schedule","",cron,set()),expected)
            self.assertFalse(q.due(t,t,"schedule","",cron,{expected}))
            self.assertFalse(q.due(t,t,"push","",cron,set()))
            self.assertFalse(q.due(t,t,"workflow_dispatch","false",cron,set()))
            self.assertFalse(q.due(t+q.timedelta(days=1),t,"schedule","",cron,set()))

    def test_title_only_applies_to_matching_master(self):
        for (number, digest),title in q.DELIVERY_TITLES.items():
            original=dict(n=number,sha256=digest,metadata=dict(title="Original"))
            self.assertEqual(q.delivery_title(original),title)
            self.assertLessEqual(len(title),80)
            self.assertEqual(q.delivery_title(dict(original,sha256="recut")),"Original")
            self.assertEqual(original["metadata"]["title"],"Original")

    def test_restock(self):
        self.assertEqual([q.deficit({"ready":[None]*n}) for n in range(6)],[2,2,2,2,1,0])
        self.assertEqual(q.deficit({"ready":[None]*4,"restocking":True}),1)

    def test_limits_during_refill(self):
        month = q.utc().strftime("%Y-%m")
        self.assertEqual(q.MONTHLY_ATTEMPTS, 80)
        for used in (0, 78, 79, 80, 81):
            for n in range(6):
                state = dict(ready=[None] * n, stick_attempts={month: used})
                self.assertEqual(q.deficit(state), max(0, min(2, 5-n, 80-used)))
                self.assertEqual(q.deficit(dict(state, pending={"n": 1})), 0)

    def test_buffer_reaches_five_without_extra_publications(self):
        n = 1
        for expected in (2, 3, 4, 5, 5):
            n -= 1
            n += q.deficit(dict(ready=[None]*n))
            self.assertEqual(n, expected)

    def test_fifo_and_crash(self):
        cwd=os.getcwd()
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ,dict(
            GITHUB_OUTPUT="out",GITHUB_STEP_SUMMARY="summary",GITHUB_RUN_ID="42",
            YOUTUBE_CHANNEL_ID="test-only",ARTIFACT="100",SLOT="2026-12-17-12")):
            try:
                os.chdir(temp)
                for name in ("delivery","render"):
                    Path(name).mkdir()
                    Path(name+"/short.mp4").write_bytes(b"test only")
                q.main("refill")
                for i in range(1,6):
                    Path("render/item.json").write_text(json.dumps(dict(n=i,topic=q.topic(i),metadata=dict(title=str(i),description=f"Story {i} at the station."),
                        sha256=q.checksum("render/short.mp4"),logline="test")))
                    q.main("enqueue")
                self.assertEqual(q.deficit(q.load()),0)
                for k in ("12","19"):
                    os.environ["SLOT"]="2026-12-17-"+k
                    q.main("reserve")
                    with self.assertRaises(RuntimeError):q.main("plan")
                    with self.assertRaises(RuntimeError):q.main("reserve")
                    receipt=dict(privacy="private",video_id="test-"+k,channel_id="test-only",video_url="mock",
                                 requested_privacy="public",verified=True,slot=os.environ["SLOT"],run="42")
                    Path("youtube_upload_result.json").write_text(json.dumps(receipt))
                    with self.assertRaises(RuntimeError):q.main("confirm")
                    receipt["publish_at"]=q.clock.target(receipt["slot"]).isoformat()
                    for change in [dict(verified=False),dict(slot="2026-12-16-12"),dict(run="3"),
                                   dict(video_id=""),dict(channel_id="other"),dict(privacy="unlisted"),
                                   dict(publish_at="2026-12-18T00:01:00Z"),dict(publish_at=None),
                                   dict(requested_privacy="private"),dict(privacy="public", verified=False)]:
                        Path("youtube_upload_result.json").write_text(json.dumps(dict(receipt,**change)))
                        with self.assertRaises(RuntimeError):q.main("confirm")
                        self.assertTrue(q.load()["pending"])
                    if k=="19":
                        receipt["privacy"]="public"
                        receipt.pop("publish_at")
                        Path("youtube_upload_result.json").write_text(json.dumps(dict(receipt,video_id="test-12")))
                        with self.assertRaises(RuntimeError):q.main("confirm")
                    Path("youtube_upload_result.json").write_text(json.dumps(receipt))
                    q.main("confirm")
                    record=q.load()["published"][-1]
                    self.assertEqual(record["status"],"scheduled" if k=="12" else "public")
                    self.assertEqual(record.get("publish_at"),receipt.get("publish_at"))
                    with self.assertRaises(RuntimeError):q.main("reserve")
                self.assertEqual(q.deficit(q.load()),2)
                self.assertEqual([x["n"] for x in q.load()["ready"]],[3,4,5])
                Path("delivery/short.mp4").write_bytes(b"corrupt")
                os.environ["SLOT"]="another"
                with self.assertRaises(RuntimeError):q.main("reserve")
            finally:
                os.chdir(cwd)

if __name__=="__main__":
    unittest.main()
