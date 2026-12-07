import unittest
from unittest.mock import Mock
from jarvis_desktop import Session
class VoiceTests(unittest.TestCase):
    def test_review_only(self):
        engine=Mock(); voice=Mock(); voice.transcribe.return_value='తెలుగు'
        s=Session(engine); self.assertTrue(s.listen(voice))
        self.assertEqual(s.events.get(timeout=2)[0],'status')
        self.assertEqual(s.events.get(timeout=2),('transcript','తెలుగు'))
        self.assertEqual(s.events.get(timeout=2),('done',None)); engine.assert_not_called()
    def test_empty(self):
        voice=Mock(); voice.transcribe.return_value=' '; s=Session(Mock()); s.listen(voice)
        s.events.get(timeout=2); self.assertEqual(s.events.get(timeout=2)[0],'error'); s.events.get(timeout=2)
    def test_failure(self):
        voice=Mock(); voice.transcribe.side_effect=RuntimeError('mic'); s=Session(Mock()); s.listen(voice)
        s.events.get(timeout=2); self.assertEqual(s.events.get(timeout=2),('error','mic')); s.events.get(timeout=2)
    def test_busy(self):
        s=Session(Mock()); s.lock.acquire(); self.assertFalse(s.listen(Mock())); s.lock.release()
