import sys, unittest
from unittest.mock import Mock, patch
from jarvis_voice import VoiceInput
class LanguageTests(unittest.TestCase):
    def test_language_switch_reuses_model(self):
        import numpy as np
        sd=Mock(); sd.rec.return_value=np.full((96000,1), .1, dtype=np.float32)
        sd.wait.return_value=None
        whisper=Mock(); model=whisper.WhisperModel.return_value
        model.transcribe.return_value=([Mock(text='నమస్తే')],None)
        with patch.dict(sys.modules, {'sounddevice':sd,'faster_whisper':whisper}):
            v=VoiceInput(); self.assertEqual(v.transcribe(),'నమస్తే')
            self.assertIsNone(model.transcribe.call_args.kwargs['language'])
            for lang in ('hi','te','en'):
                v.language=lang; v.transcribe(); self.assertEqual(model.transcribe.call_args.kwargs['language'],lang)
            whisper.WhisperModel.assert_called_once()
