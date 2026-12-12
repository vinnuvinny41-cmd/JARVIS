import unittest
from unittest.mock import Mock, patch
import numpy as np
from jarvis_mic_check import main, signal_report

class MicCheckTests(unittest.TestCase):
    def test_silence(self):
        r = signal_report(np.zeros(16000))
        self.assertTrue(r['below_jarvis_peak_threshold'])
        self.assertEqual(r['seconds'], 1)
        self.assertEqual(r['rms_dbfs'], -240)
    def test_normal_signal(self):
        r = signal_report(np.tile([.1, -.1], 8000))
        self.assertAlmostEqual(r['rms_dbfs'], -20)
        self.assertFalse(r['below_jarvis_peak_threshold'])
        self.assertFalse(r['possible_clipping'])
    def test_clipping(self):
        self.assertTrue(signal_report([1, -1, .2])['possible_clipping'])
    def test_invalid(self):
        for samples in ([], [float('nan')], [float('inf')]):
            with self.assertRaises(ValueError):
                signal_report(samples)

    def test_silent_capture_returns_failure(self):
        with patch('sys.argv', ['jarvis_mic_check.py', '--seconds', '1']), \
             patch.dict('sys.modules', {'sounddevice': Mock()}), \
             patch('jarvis_mic_check.VoiceInput') as voice, patch('builtins.print'):
            voice.return_value._record.return_value = np.zeros(16000)
            self.assertEqual(main(), 1)
