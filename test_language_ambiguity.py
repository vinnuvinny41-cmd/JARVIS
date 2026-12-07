import unittest
from jarvis_language import detect_language, speech_language

class LanguageAmbiguityTests(unittest.TestCase):
    def test_english_ambiguous_tokens(self):
        for text in ('Explain the PE ratio', 'The results are on par', 'Where is Ho Chi Minh City?', 'What is Ni in chemistry?'):
            with self.subTest(text=text):
                self.assertEqual(detect_language(text), 'English')
                self.assertEqual(speech_language(text), 'en')
    def test_hinglish_with_context(self):
        for text in ('Tum kaise ho?', 'Mujhe PE ratio batao', 'Kya hai?', 'Aaj kya krna hai?', 'Ho kya gaya?'):
            with self.subTest(text=text):
                self.assertEqual(detect_language(text), 'Hinglish')
    def test_two_ambiguous_cues(self):
        self.assertEqual(detect_language('hai ni'), 'Hinglish')
