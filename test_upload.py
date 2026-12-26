import json
import os
import tempfile
import unittest
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch, Mock

import upload_youtube as upload


class UploadTests(unittest.TestCase):
    def test_workflow_privacy(self):
        with patch.dict(os.environ, clear=True):
            self.assertEqual(upload.upload_privacy(), "private")
            os.environ['YOUTUBE_PRIVACY'] = 'public'
            self.assertEqual(upload.upload_privacy(), "public")
            os.environ['YOUTUBE_PRIVACY'] = 'bad'
            with self.assertRaises(ValueError):
                upload.upload_privacy()
        root = Path(__file__).parent / '.github/workflows'
        self.assertIn('YOUTUBE_PRIVACY: private', (root / 'youtube-test.yml').read_text())
        self.assertIn('YOUTUBE_PRIVACY: public', (root / 'auto-publish.yml').read_text())
        src = Path(upload.__file__).read_text()
        self.assertIn('next_chunk(num_retries=3)', src)
        self.assertEqual(src.count('videos().insert('), 1)

    @patch('upload_youtube.time.sleep')
    def test_eventual_visibility(self, sleep):
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            path = Path("youtube_upload_result.json")
            results = iter([None, "private", "public"])
            def lookup(identifier):
                self.assertEqual(json.loads(path.read_text())["video_id"], identifier)
                return next(results)
            upload.verify_receipt("id", "channel", "public", lookup, description_confirmed=False)
            self.assertFalse(json.loads(path.read_text())["description_confirmed"])
            self.assertEqual(json.loads(path.read_text())["privacy"], "public")
            self.assertEqual(sleep.call_count, 2)

    @patch('upload_youtube.time.sleep')
    def test_unconfirmed_keeps_receipt(self, sleep):
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            poll = Mock(return_value=None)
            with self.assertRaisesRegex(RuntimeError, "Do not upload"):
                upload.verify_receipt("id", "channel", "public", poll)
            self.assertEqual(poll.call_count, 4)
            info = json.loads(Path("youtube_upload_result.json").read_text())
            self.assertEqual((info["video_id"], info["privacy"]), ("id", "unknown"))

    @patch('upload_youtube.time.sleep')
    def test_scheduled_verification_reads_the_exact_youtube_timestamp(self, sleep):
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp), patch.dict(os.environ,
            PLANNED_RELEASE='2026-12-23-19',GITHUB_RUN_ID='123'):
            plan=dict(privacyStatus='private', publishAt='2026-12-24T00:00:00Z')
            for bad in [dict(privacyStatus='private'),dict(plan,publishAt='2026-12-24T01:00:00Z'),
                        dict(plan,uploadStatus='rejected')]:
                with self.assertRaises(RuntimeError):
                    upload.verify_receipt("id", "channel", "public", Mock(return_value=bad),plan)
                self.assertFalse(json.loads(Path('youtube_upload_result.json').read_text())['verified'])
            upload.verify_receipt("id", "channel", "public", Mock(return_value=plan),plan)
            receipt=json.loads(Path('youtube_upload_result.json').read_text())
            self.assertTrue(receipt['verified'])
            self.assertEqual(receipt['publish_at'],plan['publishAt'])
            self.assertEqual(receipt['slot'],'2026-12-23-19')
            self.assertEqual(receipt['run'],'123')
