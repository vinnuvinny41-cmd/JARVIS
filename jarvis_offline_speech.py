"""Local Windows SAPI speech, with explicit language matching."""
from jarvis_language import speech_language
import subprocess
import sys
from pathlib import Path

LANGS = {'en': {'409','809','4009','en','en-us','en-in','en-gb'}, 'hi': {'439','hi','hi-in'}, 'te': {'44a','te','te-in'}}

def voice_language(text):
    return speech_language(text)

def select_voice(voices, lang):
    for voice in voices:
        for raw in voice.languages:
            if isinstance(raw, bytes): raw = raw.decode('ascii', errors='ignore')
            raw = raw.strip().lstrip(''.join(chr(i) for i in range(32))).lower()
            # SAPI can expose zero-padded hexadecimal LCIDs or a list
            # of semicolon-separated LCIDs for a single installed voice.
            for part in raw.split(';'):
                part = part.strip()
                if part in LANGS[lang]: return voice.id
                if part.startswith('0x'): part = part[2:]
                if part and all(c in '0123456789abcdef' for c in part):
                    if part.lstrip('0') in LANGS[lang]: return voice.id
    raise RuntimeError('No installed offline voice for '+lang+'; install a compatible Windows speech voice.')

class OfflineSpeech:
    def __init__(self, voice='auto', factory=None, timeout=120):
        self.voice, self.factory, self.timeout = voice, factory, timeout
    def speak(self, text):
        text = str(text).strip()[:2000]
        if not text: return
        lang = voice_language(text) if self.voice == 'auto' else self.voice
        if self.factory is None:
            try:
                result = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--worker', lang], input=text.encode('utf-8'), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=self.timeout, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            except subprocess.TimeoutExpired as exc:
                raise RuntimeError('Offline speech timed out; text reply remains available.') from exc
            if result.returncode:
                raise RuntimeError(result.stderr.decode('utf-8', errors='replace').strip() or 'Offline speech worker failed.')
            return
        self._play(text, lang)

    def _play(self, text, lang):
        if self.factory is None:
            import pyttsx3
            engine = pyttsx3.init(driverName='sapi5')
        else: engine = self.factory()
        try:
            engine.setProperty('voice', select_voice(engine.getProperty('voices'), lang))
            engine.say(text)
            engine.runAndWait()
        finally: engine.stop()


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] != '--worker' or sys.argv[2] not in LANGS:
        sys.exit(2)
    try:
        OfflineSpeech()._play(sys.stdin.buffer.read().decode('utf-8'), sys.argv[2])
    except Exception as exc:
        sys.stderr.buffer.write(str(exc).encode('utf-8'))
        sys.exit(1)
