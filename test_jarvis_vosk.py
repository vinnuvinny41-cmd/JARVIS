import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np

from jarvis_vosk import VoskBackend
from jarvis_voice import VoiceInput


class VoskTests(unittest.TestCase):
    def test_model_must_match_selected_language(self):
        backend = VoskBackend('unused', 'hi')
        with self.assertRaisesRegex(RuntimeError, 'Select Auto or hi'):
            backend.prepare('en')

    def test_model_path_is_validated_and_loaded_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            backend = VoskBackend(tmp, 'hi')
            with self.assertRaisesRegex(RuntimeError, 'extracted'):
                backend.prepare(None)
            am = Path(tmp) / 'am'
            am.mkdir()
            (am / 'final.mdl').touch()
            model_factory = Mock()
            with patch.dict('sys.modules', vosk=SimpleNamespace(Model=model_factory)):
                backend.prepare(None)
                backend.prepare('hi')
            model_factory.assert_called_once_with(str(Path(tmp)))

    def test_decode_preserves_completed_segments_and_final_text(self):
        recognizer = Mock()
        recognizer.AcceptWaveform.return_value = True
        recognizer.Result.return_value = '{"text": " पहले "}'
        recognizer.FinalResult.return_value = '{"text": " बाद"}'
        factory = Mock(return_value=recognizer)
        backend = VoskBackend('unused', 'hi')
        backend.model = object()
        with patch.dict('sys.modules', vosk=SimpleNamespace(KaldiRecognizer=factory)):
            self.assertEqual(backend.decode(np.array([1.5, -1.5], dtype=np.float32)), 'पहले बाद')
        factory.assert_called_once_with(backend.model, 16000)
        recognizer.AcceptWaveform.assert_called_once_with(b'\xff\x7f\x01\x80')

    def test_explicit_vosk_choice_does_not_import_whisper(self):
        with patch.dict('os.environ', JARVIS_VOSK_MODEL='local-model', JARVIS_VOSK_LANGUAGE='hi'):
            voice = VoiceInput(language='hi')
        voice.vosk = Mock()
        voice.vosk.decode.return_value = 'नमस्ते'
        with patch.object(voice, '_record', return_value=np.array([0.5])), patch.dict(
            'sys.modules', {'sounddevice': object(), 'faster_whisper': None}
        ):
            self.assertEqual(voice.transcribe(), 'नमस्ते')
        voice.vosk.prepare.assert_called_once_with('hi')
