import sys
import unittest
from unittest.mock import Mock, patch
from jarvis_voice import VoiceInput

class DeviceTests(unittest.TestCase):
    def test_input_indices_preserved(self):
        sd = Mock()
        sd.query_devices.return_value = [dict(name='Speaker', max_input_channels=0), dict(name='Array', max_input_channels=2), dict(name='Headset', max_input_channels=1)]
        with patch.dict(sys.modules, {'sounddevice': sd}):
            self.assertEqual(VoiceInput.input_devices(), [(1, 'Array'), (2, 'Headset')])
    def test_selected_device_forwarded(self):
        sd = Mock()
        sd.rec.side_effect = RuntimeError('test stop')
        with patch.dict(sys.modules, {'sounddevice': sd, 'faster_whisper': Mock()}):
            with self.assertRaisesRegex(RuntimeError, 'test stop'):
                VoiceInput(device=2).transcribe()
        self.assertEqual(sd.rec.call_args.kwargs['device'], 2)
