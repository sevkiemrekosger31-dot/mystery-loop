"""Run offline with python -m unittest test_clock."""
from datetime import datetime, timedelta
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import json
import os
import re
import tempfile

import release_clock as c


class ReleaseClock(TestCase):
    def test_all_probes_and_seasons(self):
        source = (Path(__file__).resolve().parent / '.github/workflows/daily_shorts.yml').read_text()
        self.assertEqual(re.findall("cron: '([^']+)'", source), list(c.PROBES))
        self.assertIn('PLANNED_RELEASE: ${{ needs.window.outputs.slot }}', source)
        for date in ('2026-07-04', '2026-12-24', '2027-03-14', '2027-11-07'):
            for hour in range(24):
                t = datetime.fromisoformat(date).replace(tzinfo=c.TZ, hour=hour, minute=20).astimezone(c.UTC)
                keys = c.upcoming(t)
                self.assertEqual(keys, sorted(set(keys)))
                self.assertEqual(keys[0], c.current(t))
                self.assertIn(len(keys), (2, 3))          # the open release and the next day's, sometimes one more
                self.assertTrue(all(t < c.target(k) <= t + c.LEAD for k in keys[1:]))
                for done, key in enumerate(keys):
                    for cron in c.PROBES:
                        self.assertEqual(c.choose(cron, t, t, keys[:done].__contains__), key)
                    with patch.dict(os.environ, PLANNED_RELEASE=key, GITHUB_EVENT_NAME='schedule'):
                        plan = c.delivery('public', t)
                        if done:
                            self.assertEqual(plan['privacyStatus'], 'private')
                            self.assertEqual(c.parse(plan['publishAt']), c.target(key))
                            self.assertFalse(c.verified(plan, {'privacyStatus': 'private'}, t))
                            self.assertFalse(c.verified(plan, {'privacyStatus': 'public'}, t))
                            self.assertFalse(c.verified(plan, dict(plan, publishAt='2026-01-01T00:00:00Z'), t))
                        else:
                            self.assertEqual(plan, {'privacyStatus': 'public'})
                        self.assertTrue(c.verified(plan, plan, t))
                        self.assertFalse(c.verified(plan, dict(plan, uploadStatus='rejected'), t))
                        self.assertEqual(c.delivery('private', t), {'privacyStatus': 'private'})
                self.assertIsNone(c.choose(c.PROBES[0], t, t, keys.__contains__))
                self.assertIsNone(c.choose(c.PROBES[0], t, t + timedelta(days=1)))

    def test_ledger_decides(self):
        """The real start times of 24 to 28 December 2026. Every release must be on the channel before its hour."""
        starts = ['2026-12-24T01:28', '2026-12-24T05:58', '2026-12-24T15:03', '2026-12-24T17:15', '2026-12-24T19:29',
                  '2026-12-24T22:59', '2026-12-25T01:20', '2026-12-25T05:55', '2026-12-25T15:05', '2026-12-25T17:13',
                  '2026-12-25T19:17', '2026-12-25T22:59', '2026-12-26T01:11', '2026-12-26T05:48', '2026-12-26T14:25',
                  '2026-12-26T16:21', '2026-12-26T18:01', '2026-12-26T21:56', '2026-12-27T00:49', '2026-12-27T05:39',
                  '2026-12-27T14:45', '2026-12-27T16:57', '2026-12-27T18:27', '2026-12-27T22:21', '2026-12-28T01:06',
                  '2026-12-28T06:18', '2026-12-28T18:06']
        sent = {}
        for start in starts:
            t = datetime.fromisoformat(start).replace(tzinfo=c.UTC)
            key = c.choose(c.PROBES[0], t, t, sent.__contains__)
            if key:
                sent[key] = t
        due = [k for k in sent if '2026-12-27-12' <= k <= '2026-12-28-12']
        self.assertEqual(len(due), 2)
        self.assertTrue(all(sent[k] < c.target(k) for k in due), sent)

    def test_reserved_release_is_never_made_twice(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(c, 'LEDGER', Path(tmp) / 'ledger.json'):
            with self.assertRaises(FileNotFoundError):
                c.taken('2026-12-28-12')
            c.LEDGER.write_text(json.dumps({'2026-12-28-12': {'status': 'pending'}}))
            self.assertTrue(c.taken('2026-12-28-12'))
            self.assertFalse(c.taken('2026-12-29-12'))
            now = c.target('2026-12-28-12') + timedelta(minutes=5)
            run = dict(created_at=now.isoformat())
            env = dict(GITHUB_EVENT_NAME='schedule', GITHUB_RUN_ID='1', SCHEDULE=c.PROBES[0])
            with patch.object(c, 'api', return_value=run):
                self.assertEqual(c.decide(env, now)[:2], (True, '2026-12-29-12'))
        flow = (Path(__file__).resolve().parent / '.github/workflows/daily_shorts.yml').read_text()
        window = flow.split('  window:')[1].split('release_clock.py\n\n')[0]
        self.assertIn('ref: main', window)
        self.assertIn('/' + str(c.LEDGER), window)
        self.assertIn(f'<= {int(c.LEAD.total_seconds() // 3600)} * 3600', flow)

    def test_manual_and_expired(self):
        key='2026-12-24-%02d' % c.HOURS[0]
        t=c.target(key)
        with patch.dict(os.environ,PLANNED_RELEASE=key,GITHUB_EVENT_NAME='workflow_dispatch'):
            with self.assertRaises(RuntimeError):
                c.delivery('public',t-timedelta(minutes=1))
            with self.assertRaises(RuntimeError):
                c.delivery('public',t+timedelta(days=1))
        self.assertIsNone(c.choose('unknown',t,t))

    def test_duplicate_or_unconfirmed_production(self):
        if not hasattr(c, 'previous'):
            return  # This channel has an existing transactional upload ledger.
        key='2026-12-24-%02d' % c.HOURS[0]
        run=dict(id=51,workflow_id=12)
        record=dict(run,id=49,head_branch='main',event='schedule',
                    created_at=(c.target(key)-timedelta(hours=4)).isoformat())
        for status in ('skipped', 'success','failure','cancelled',None):
            job=dict(name=c.JOB+' / '+key,conclusion=status)
            with patch.object(c,'api',side_effect=[dict(workflow_runs=[record]),dict(jobs=[job])]):
                self.assertEqual(c.previous(run,key),None if status=='skipped' else 49)
