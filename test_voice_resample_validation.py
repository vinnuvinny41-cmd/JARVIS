import unittest
from unittest.mock import Mock, patch
import numpy as np
from jarvis_voice import VoiceInput

class ResampleValidationTests(unittest.TestCase):
    def device(self, rate=48000):
        sd = Mock()
        sd.PortAudioError = RuntimeError
        sd.check_input_settings.side_effect = [RuntimeError('unsupported'), None]
        sd.query_devices.return_value = {'default_samplerate': rate}
        sd.rec.return_value = np.ones(48000, dtype=np.float32) * .1
        sd.wait.return_value = None
        return sd

    def test_invalid_native_rate(self):
        for rate in (0, -1, float('nan'), float('inf'), 44100.5, 1000000):
            with self.subTest(rate=rate):
                sd = self.device(rate)
                with self.assertRaisesRegex(RuntimeError, 'invalid sample rate'):
                    VoiceInput(seconds=1)._record(sd)
                sd.rec.assert_not_called()

    def test_short_resampled_audio(self):
        with patch('scipy.signal.resample_poly', return_value=np.zeros(15999)):
            with self.assertRaisesRegex(RuntimeError, 'resampling returned incomplete'):
                VoiceInput(seconds=1)._record(self.device())

    def test_nonfinite_resampled_audio(self):
        with patch('scipy.signal.resample_poly', return_value=np.full(16000, np.nan)):
            with self.assertRaisesRegex(RuntimeError, 'resampling returned incomplete'):
                VoiceInput(seconds=1)._record(self.device())
