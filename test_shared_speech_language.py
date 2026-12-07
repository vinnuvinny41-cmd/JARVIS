import unittest
from jarvis_language import detect_language, speech_language
from jarvis_speech import choose_voice, VOICES
from jarvis_offline_speech import voice_language

class SharedLanguageTests(unittest.TestCase):
    def test_hinglish(self):
        for text in ('Aaj kya karna hai?', 'Mujhe batao', 'Tum kaise ho?'):
            self.assertEqual(detect_language(text), 'Hinglish')
            self.assertEqual(choose_voice(text), VOICES['hi'])
            self.assertEqual(voice_language(text), 'hi')
    def test_existing_languages(self):
        for text, lang in [('Hello world','en'), ('नमस्ते','hi'), ('నమస్తే','te'), ('','en')]:
            self.assertEqual(speech_language(text), lang)
            self.assertEqual(choose_voice(text), VOICES[lang])
            self.assertEqual(voice_language(text), lang)
    def test_explicit_override(self):
        from jarvis_speech import SpeechOutput
        async def synth(text, voice, path):
            self.assertEqual(voice, VOICES['en'])
            path.write_bytes(b"fake")
        SpeechOutput('en', synth, lambda p: None).speak('Aaj kya karna hai?')
