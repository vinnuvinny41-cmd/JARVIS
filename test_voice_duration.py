import unittest
from unittest.mock import Mock
import numpy as np
from jarvis_voice import VoiceInput

class DurationTests(unittest.TestCase):
    def test_selected_duration(self):
        sd = Mock()
        for seconds in (3, 6, 12, 20):
            sd.rec.return_value = np.zeros((16000*seconds, 1), dtype=np.float32)
            self.assertEqual(len(VoiceInput(seconds=seconds)._record(sd)), 16000*seconds)
            self.assertEqual(sd.rec.call_args.args[0], 16000*seconds)
    def test_invalid_duration(self):
        sd = Mock()
        for seconds in (0, -1, 31):
            with self.assertRaises(ValueError):
                VoiceInput(seconds=seconds)._record(sd)
        sd.rec.assert_not_called()
