"""Optional push-to-record speech recognition with local backends."""
import os

from jarvis_vosk import VoskBackend


class QuietInputError(RuntimeError):
    """The input device worked, but the recorded chunk was too quiet."""


class VoiceInput:
    def __init__(self, model='small', seconds=6, device=None, language=None):
        self.model_name, self.seconds, self.device = model, seconds, device
        self.model = None
        self.language = language
        vosk_path = os.environ.get('JARVIS_VOSK_MODEL')
        self.vosk = VoskBackend(vosk_path, os.environ.get('JARVIS_VOSK_LANGUAGE')) if vosk_path else None
    @staticmethod
    def input_devices():
        """Return input-capable PortAudio devices with their actual indices."""
        import sounddevice as sd
        return [(i, d["name"]) for i, d in enumerate(sd.query_devices())
                if d["max_input_channels"] > 0]

    def _record(self, sd):
        # Some Windows/Bluetooth devices reject 16 kHz capture.
        if not 1 <= self.seconds <= 30:
            raise ValueError("Recording duration must be between 1 and 30 seconds.")
        rate = 16000
        try:
            sd.check_input_settings(device=self.device, channels=1, dtype="float32", samplerate=rate)
        except sd.PortAudioError:
            native_rate = sd.query_devices(self.device, "input")["default_samplerate"]
            import math
            if not math.isfinite(native_rate) or not 1 <= native_rate <= 384000 or int(native_rate) != native_rate:
                raise RuntimeError("Microphone reported an invalid sample rate.")
            rate = int(native_rate)
            sd.check_input_settings(device=self.device, channels=1, dtype="float32", samplerate=rate)
        audio = sd.rec(int(rate*self.seconds), samplerate=rate, channels=1,
                       dtype="float32", device=self.device)
        status = sd.wait()
        if status and getattr(status, "input_overflow", False) is True:
            raise RuntimeError("Microphone recording lost audio; try again or close other audio apps.")
        import numpy as np
        audio = np.asarray(audio).reshape(-1)
        if audio.size != int(rate*self.seconds) or not np.isfinite(audio).all():
            raise RuntimeError("Microphone returned incomplete or invalid audio; record again.")
        if rate != 16000:
            from scipy.signal import resample_poly
            from math import gcd
            divisor = gcd(rate, 16000)
            audio = resample_poly(audio, 16000//divisor, rate//divisor).astype(np.float32)
        if audio.size != int(16000*self.seconds) or not np.isfinite(audio).all():
            raise RuntimeError("Microphone resampling returned incomplete or invalid audio; record again.")
        return audio

    def transcribe(self):
        import sounddevice as sd
        if self.vosk is not None:
            self.vosk.prepare(self.language)
        else:
            from faster_whisper import WhisperModel
        audio = self._record(sd)
        if float(abs(audio).max()) < 0.003:
            raise QuietInputError('Microphone input too quiet; check input device.')
        if self.vosk is not None:
            return self.vosk.decode(audio)
        if self.model is None:
            self.model = WhisperModel(self.model_name, device='cpu', compute_type='int8')
        segments, _ = self.model.transcribe(audio, task='transcribe', vad_filter=True, beam_size=3, language=self.language)
        return ' '.join(s.text.strip() for s in segments if s.text.strip()).strip()
