"""Optional, explicitly configured offline Vosk speech backend."""
import json
from pathlib import Path


class VoskBackend:
    def __init__(self, model_path, language):
        self.path = Path(model_path).expanduser()
        self.language = language
        self.model = None

    def prepare(self, requested_language):
        if self.language not in ('en', 'hi', 'te'):
            raise RuntimeError('Set JARVIS_VOSK_LANGUAGE to en, hi, or te for your local model.')
        if requested_language is not None and requested_language != self.language:
            raise RuntimeError(f'The configured Vosk model is {self.language}. Select Auto or {self.language}.')
        if self.model is None:
            if not (self.path / 'am' / 'final.mdl').is_file():
                raise RuntimeError('JARVIS_VOSK_MODEL must point to an extracted Vosk model folder.')
            try:
                from vosk import Model
            except ImportError as exc:
                raise RuntimeError('The optional Vosk package is unavailable. Install it in the JARVIS Python environment.') from exc
            self.model = Model(str(self.path))

    def decode(self, audio):
        import numpy as np
        from vosk import KaldiRecognizer
        pcm = np.rint(np.clip(audio, -1, 1) * 32767).astype('<i2').tobytes()
        recognizer = KaldiRecognizer(self.model, 16000)
        parts = []
        for offset in range(0, len(pcm), 4000):
            if recognizer.AcceptWaveform(pcm[offset:offset + 4000]):
                parts.append(json.loads(recognizer.Result()).get('text', '').strip())
        parts.append(json.loads(recognizer.FinalResult()).get('text', '').strip())
        return ' '.join(part for part in parts if part)
