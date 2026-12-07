import ast
import os
import unittest
from pathlib import Path
from unittest.mock import Mock
import requests

class ErrorLanguageTests(unittest.TestCase):
    def setUp(self):
        tree = ast.parse(Path(__file__).with_name('jarvis_online_v40_11.py').read_text(encoding='utf-8'))
        node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'ask_ollama')
        self.http = Mock()
        self.http.exceptions = requests.exceptions
        ns = dict(requests=self.http, os=os, MODEL='jarvis', OLLAMA_URL='local', SYSTEM_PROMPT='', build_context=lambda *a, **k: '')
        exec(compile(ast.Module(body=[node], type_ignores=[]), 'engine', 'exec'), ns)
        self.ask = ns['ask_ollama']
    def test_connection(self):
        self.http.post.side_effect = requests.exceptions.ConnectionError()
        for lang, expected in [('English','Cannot connect'), ('Hindi','कनेक्शन'), ('Telugu','కనెక్ట్'), ('Hinglish','connection nahi')]:
            with self.subTest(lang=lang): self.assertIn(expected,self.ask('test',language=lang))
    def test_timeout(self):
        self.http.post.side_effect = requests.exceptions.Timeout()
        for lang, expected in [('English','timed out'), ('Hindi','समय'), ('Telugu','సమయం'), ('Hinglish','timeout')]:
            with self.subTest(lang=lang): self.assertIn(expected,self.ask('test',language=lang))
    def test_empty(self):
        self.http.post.return_value.json.return_value = {'message':{'content':' '}}
        for lang, expected in [('English','empty response'), ('Hindi','खाली'), ('Telugu','ఖాళీ'), ('Hinglish','empty response diya')]:
            with self.subTest(lang=lang): self.assertIn(expected,self.ask('test',language=lang))
    def test_success_unchanged(self):
        self.http.post.return_value.json.return_value = {'message':{'content':'తెలుగు'}}
        self.assertEqual(self.ask('test',language='Telugu'),'తెలుగు')
