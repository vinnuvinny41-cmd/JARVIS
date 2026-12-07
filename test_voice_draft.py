import unittest
from jarvis_desktop import recording_blocked

class DraftTests(unittest.TestCase):
    def test_multilingual_draft(self):
        for text in ('hello', 'नमस्ते', 'నమస్తే', 'kaise ho'):
            self.assertEqual(recording_blocked(False, 'normal', text), 'draft')
    def test_busy(self):
        self.assertEqual(recording_blocked(True, 'normal', ''), 'busy')
        self.assertEqual(recording_blocked(False, 'disabled', ''), 'busy')
    def test_empty(self):
        self.assertIsNone(recording_blocked(False, 'normal', '  '))
