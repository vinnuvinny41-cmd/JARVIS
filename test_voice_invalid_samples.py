import unittest
from unittest.mock import Mock
import numpy as np
from jarvis_voice import VoiceInput

class InvalidSamplesTests(unittest.TestCase):
    def check_invalid(self, samples):
        sd = Mock()
        sd.wait.return_value = None
        sd.rec.return_value = samples
        with self.assertRaisesRegex(RuntimeError, 'incomplete or invalid'):
            VoiceInput(seconds=1)._record(sd)
    def test_short(self):
        self.check_invalid(np.zeros(15999, dtype=np.float32))
    def test_nan(self):
        self.check_invalid(np.full(16000, np.nan, dtype=np.float32))
    def test_infinity(self):
        self.check_invalid(np.full(16000, np.inf, dtype=np.float32))
    def test_empty(self):
        self.check_invalid(np.array([], dtype=np.float32))
