import ast
import re
import unittest
from pathlib import Path

class RoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tree = ast.parse(Path(__file__).with_name('jarvis_online_v40_11.py').read_text(encoding="utf-8"))
        names = {'is_time_question', 'contains_any', 'needs_search'}
        ns = {'re': re}
        exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names], type_ignores=[]), 'routing', 'exec'), ns)
        cls.clock = staticmethod(ns['is_time_question'])
        cls.search = staticmethod(ns['needs_search'])
    def test_hindi_weather(self):
        self.assertTrue(self.search('आज मौसम कैसा है?'))
    def test_hindi_explicit(self):
        self.assertTrue(self.search('इस विषय को ऑनलाइन खोज करो'))
    def test_telugu_train(self):
        q = 'ఈరోజు రైలు సమయం ఎంత?'
        self.assertFalse(self.clock(q)); self.assertTrue(self.search(q))
    def test_telugu_date_news(self):
        self.assertFalse(self.clock('ఈరోజు తేదీ వార్తలు')); self.assertTrue(self.search('ఈరోజు తేదీ వార్తలు'))
    def test_local_clock(self):
        for q in ['ఇప్పుడు ఎంత సమయం?', 'ఈరోజు తేదీ?', 'अभी समय क्या है?', 'आज तारीख क्या है?', 'what time is it?', 'kitne baje']:
            with self.subTest(q=q):
                self.assertTrue(self.clock(q)); self.assertFalse(self.search(q))
    def test_telugu_explicit(self):
        self.assertTrue(self.search('ఈ విషయం సెర్చ్ చేయి'))
    def test_static(self):
        self.assertFalse(self.search('Explain photosynthesis'))


class LanguageDetectionTests(unittest.TestCase):
    def test_language_and_speech_routing(self):
        from jarvis_language import detect_language, speech_language
        cases = [
            ("Nuvvu ela unnavu?", "Telugu", "te"),
            ("Naaku cheppu", "Telugu", "te"),
            ("మీరు ఎలా ఉన్నారు?", "Telugu", "te"),
            ("Tum kaise ho?", "Hinglish", "hi"),
            ("आप कैसे हैं?", "Hindi", "hi"),
            ("What is your name?", "English", "en"),
            ("on par", "English", "en"),
            ("", "English", "en"),
        ]
        for query, language, speech in cases:
            with self.subTest(query=query):
                self.assertEqual(detect_language(query), language)
                self.assertEqual(speech_language(query), speech)
