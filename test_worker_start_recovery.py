import unittest
from unittest.mock import patch
from jarvis_desktop import Session

class WorkerRecovery(unittest.TestCase):
    def test_submit_start_failure_recovers(self):
        s = Session(lambda *a, **kw: 'ok')
        with patch('jarvis_desktop.threading.Thread.start', side_effect=RuntimeError('thread unavailable')):
            self.assertFalse(s.submit('hello'))
        self.assertFalse(s.lock.locked())
        self.assertEqual(s.events.get_nowait(), ('error', 'Could not start worker: thread unavailable'))
        self.assertEqual(s.events.get_nowait(), ('done', None))
        self.assertTrue(s.submit('retry'))
        self.assertEqual(s.events.get(timeout=2), ('answer', 'ok'))
        self.assertEqual(s.events.get(timeout=2), ('done', None))

    def test_voice_start_failure_recovers(self):
        class Recognizer:
            def transcribe(self): return 'नमस्ते'
        s = Session(None)
        with patch('jarvis_desktop.threading.Thread.start', side_effect=RuntimeError('thread unavailable')):
            self.assertFalse(s.listen(Recognizer()))
        self.assertFalse(s.lock.locked())
        self.assertEqual(s.events.get_nowait()[0], 'error')
        self.assertEqual(s.events.get_nowait(), ('done', None))
        self.assertTrue(s.listen(Recognizer()))
        self.assertEqual(s.events.get(timeout=2)[0], 'status')
        self.assertEqual(s.events.get(timeout=2), ('transcript', 'नमस्ते'))
        self.assertEqual(s.events.get(timeout=2), ('done', None))
