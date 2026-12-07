import unittest
from unittest.mock import Mock
import numpy as np
from jarvis_voice import VoiceInput

class SampleRateTests(unittest.TestCase):
    def test_native_rate_fallback(self):
        sd = Mock()
        sd.PortAudioError = RuntimeError
        sd.check_input_settings.side_effect = [RuntimeError('unsupported rate'), None]
        sd.query_devices.return_value = {'default_samplerate': 48000}
        sd.rec.return_value = np.ones((48000, 1), dtype=np.float32) * .1
        audio = VoiceInput(seconds=1, device=2)._record(sd)
        self.assertEqual(len(audio), 16000)
        self.assertEqual(audio.dtype, np.float32)
        self.assertEqual(sd.rec.call_args.kwargs['samplerate'], 48000)
        self.assertEqual(sd.rec.call_args.kwargs['device'], 2)
    def test_native_16k_unchanged(self):
        sd = Mock()
        sd.rec.return_value = np.ones((16000, 1), dtype=np.float32)
        audio = VoiceInput(seconds=1)._record(sd)
        self.assertEqual(len(audio), 16000)
        sd.query_devices.assert_not_called()
    def test_other_error_not_hidden(self):
        sd = Mock()
        sd.PortAudioError = RuntimeError
        sd.check_input_settings.side_effect = ValueError('bad device')
        with self.assertRaisesRegex(ValueError, 'bad device'):
            VoiceInput()._record(sd)
        sd.rec.assert_not_called()
