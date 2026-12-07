import unittest
from unittest.mock import Mock
from types import SimpleNamespace
import numpy as np
from jarvis_voice import VoiceInput

class OverflowTests(unittest.TestCase):
    def test_overflow_rejected(self):
        sd = Mock()
        sd.wait.return_value = SimpleNamespace(input_overflow=True)
        with self.assertRaisesRegex(RuntimeError, 'lost audio'):
            VoiceInput()._record(sd)
    def test_clean_recording_preserved(self):
        sd = Mock()
        sd.wait.return_value = None
        sd.rec.return_value = np.ones((16000, 1), dtype=np.float32)
        self.assertEqual(VoiceInput(seconds=1)._record(sd).shape, (16000,))
    def test_other_status_not_misclassified(self):
        sd = Mock()
        sd.wait.return_value = SimpleNamespace(input_overflow=False)
        sd.rec.return_value = np.ones((16000, 1), dtype=np.float32)
        self.assertEqual(VoiceInput(seconds=1)._record(sd).shape, (16000,))
