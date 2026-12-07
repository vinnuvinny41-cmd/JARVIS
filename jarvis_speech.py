"""Opt-in online multilingual speech; Windows playback, no shell commands."""
import asyncio
from jarvis_language import speech_language
import tempfile
from pathlib import Path

VOICES = {'te':'te-IN-ShrutiNeural', 'hi':'hi-IN-SwaraNeural', 'en':'en-IN-NeerjaNeural'}

def choose_voice(text):
    return VOICES[speech_language(text)]

class SpeechOutput:
    def __init__(self, voice='auto', synth=None, play=None):
        self.voice = voice
        self.synth = synth or self._synth
        self.play = play or self._play

    @staticmethod
    async def _synth(text, voice, path):
        import edge_tts
        await asyncio.wait_for(edge_tts.Communicate(text, voice).save(str(path)), timeout=45)

    @staticmethod
    def _play(path):
        import pygame
        import time
        pygame.mixer.init()
        try:
            pygame.mixer.music.load(str(path)); pygame.mixer.music.play()
            deadline = time.monotonic() + 120
            while pygame.mixer.music.get_busy():
                if time.monotonic() > deadline: raise TimeoutError('Playback timed out')
                time.sleep(.05)
        finally:
            pygame.mixer.music.stop(); pygame.mixer.music.unload(); pygame.mixer.quit()

    def speak(self, text):
        text = str(text).strip()[:2000]
        if not text: return
        voice = choose_voice(text) if self.voice == 'auto' else VOICES[self.voice]
        with tempfile.TemporaryDirectory(prefix='jarvis-speech-') as folder:
            path = Path(folder) / 'reply.mp3'
            asyncio.run(self.synth(text, voice, path))
            if not path.is_file() or path.stat().st_size == 0:
                raise RuntimeError("Speech synthesis returned no audio")
            self.play(path)
