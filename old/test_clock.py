"""Run offline with python -m unittest test_clock."""
from datetime import datetime, timedelta
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import os
import re

import release_clock as c


class ReleaseClock(TestCase):
    def test_all_probes_and_seasons(self):
        source = (Path(__file__).resolve().parent / '.github/workflows/auto-publish.yml').read_text()
        self.assertEqual(set(re.findall("cron: '([^']+)'", source)), set(c.PROBES))
        self.assertIn('PLANNED_RELEASE: ${{ needs.window.outputs.slot }}', source)
        for date in ('2026-07-04', '2026-12-24', '2027-03-14', '2027-11-07'):
            for cron,(hour,lead) in c.PROBES.items():
                minute,probe = map(int,cron.split()[:2])
                start = datetime.fromisoformat(date).replace(tzinfo=c.TZ,hour=probe,minute=minute).astimezone(c.UTC)
                due = start.astimezone(c.TZ).replace(hour=hour,minute=0)
                if probe > hour:
                    due += timedelta(days=1)
                key = due.strftime('%Y-%m-%d-%H')
                for lag in (0, 45, 180, 330, 360):
                    t = start + timedelta(minutes=lag)
                    got = c.choose(cron, t, t)
                    self.assertEqual(got,key,(t,cron))
                    with patch.dict(os.environ, PLANNED_RELEASE=key, GITHUB_EVENT_NAME='schedule'):
                        plan = c.delivery('public', t)
                        if c.target(key) > t:
                            self.assertTrue(lead)
                            self.assertEqual(plan['privacyStatus'],'private')
                            self.assertEqual(c.parse(plan['publishAt']), c.target(key))
                            self.assertFalse(c.verified(plan, {'privacyStatus':'private'},t))
                            self.assertFalse(c.verified(plan, {'privacyStatus':'public'},t))
                            self.assertFalse(c.verified(plan, dict(plan,publishAt='2026-01-01T00:00:00Z'),t))
                        else:
                            self.assertEqual(plan,{'privacyStatus':'public'})
                        self.assertTrue(c.verified(plan,plan,t))
                        self.assertFalse(c.verified(plan,dict(plan,uploadStatus='rejected'),t))
                        self.assertEqual(c.delivery('private',t),{'privacyStatus':'private'})
                self.assertIsNone(c.choose(cron,start,start+timedelta(days=1)))

    def test_manual_and_expired(self):
        key='2026-12-24-%02d' % c.HOURS[0]
        t=c.target(key)
        with patch.dict(os.environ,PLANNED_RELEASE=key,GITHUB_EVENT_NAME='workflow_dispatch'):
            with self.assertRaises(RuntimeError):
                c.delivery('public',t-timedelta(minutes=1))
            with self.assertRaises(RuntimeError):
                c.delivery('public',t+timedelta(days=1))
        self.assertIsNone(c.choose('unknown',t,t))

    def test_recovery_only_for_confirmed_open_slot(self):
        t=c.target('2026-12-23-12')
        key=c.current(t)
        env=dict(GITHUB_RUN_ID='12',GITHUB_EVENT_NAME='workflow_dispatch',RECOVER=key,CONFIRMED='true')
        with patch.object(c,'api',return_value=dict(created_at=t.isoformat())):
            self.assertEqual(c.decide(env,t)[:2],(True,key))
            self.assertFalse(c.decide(dict(env,CONFIRMED='false'),t)[0])
            self.assertFalse(c.decide(dict(env,RECOVER='2026-12-23-19'),t)[0])
            self.assertFalse(c.decide(env,t+timedelta(hours=7))[0])
            self.assertEqual(c.decide(dict(env,GITHUB_EVENT_NAME='push',RECOVER=''),t)[:2],(True,''))
