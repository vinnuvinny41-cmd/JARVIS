import unittest
from unittest.mock import Mock
from jarvis_voice_check import check

class VoiceCheckTests(unittest.TestCase):
    def test_languages(self):
        for text, lang in [('hello there','English'),('नमस्ते','Hindi'),('kya hai','Hinglish'),('నమస్కారం','Telugu')]:
            with self.subTest(lang=lang):
                result = check(Mock(transcribe=Mock(return_value=text)), lang, iter([1,8]).__next__)
                self.assertTrue(result['language_match'])
                self.assertEqual(result['elapsed_seconds_including_recording'],7)
    def test_empty(self):
        result = check(Mock(transcribe=Mock(return_value=' ')), 'Hindi')
        self.assertFalse(result['speech_detected'])
        self.assertFalse(result['language_match'])
        self.assertIsNone(result['detected_text_language'])
    def test_no_expected(self):
        self.assertIsNone(check(Mock(transcribe=Mock(return_value='hello')), None)['language_match'])

class WordErrorTests(unittest.TestCase):
    def test_unicode_and_punctuation(self):
        from jarvis_voice_check import word_error_rate
        self.assertEqual(word_error_rate('నమస్కారం!', 'నమస్కారం'), 0)
        self.assertEqual(word_error_rate('नमस्ते दुनिया।', 'नमस्ते दुनिया'), 0)
        self.assertEqual(word_error_rate('Hello, WORLD!', 'hello world'), 0)
    def test_edit_operations(self):
        from jarvis_voice_check import word_error_rate
        self.assertEqual(word_error_rate('a b', 'a'), .5)
        self.assertEqual(word_error_rate('a b', 'a c'), .5)
        self.assertEqual(word_error_rate('a', 'a b c'), 2)
        self.assertEqual(word_error_rate('a b', ''), 1)
    def test_reference_report(self):
        result = check(Mock(transcribe=Mock(return_value='hello')), None, reference='hello world')
        self.assertEqual(result['word_error_rate'], .5)
    def test_empty_reference(self):
        from jarvis_voice_check import word_error_rate
        with self.assertRaises(ValueError):
            word_error_rate(' ! ', 'hello')
