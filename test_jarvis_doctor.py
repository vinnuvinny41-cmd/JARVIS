import io
import unittest
from unittest.mock import Mock
from jarvis_doctor import inspect_ollama

class DoctorTests(unittest.TestCase):
    def test_model(self):
        opener = Mock(return_value=io.BytesIO(b'{"models":[{"name":"jarvis:latest"}]}'))
        self.assertTrue(inspect_ollama(opener)[0])
        opener.assert_called_once_with('http://127.0.0.1:11434/api/tags', timeout=4)
    def test_missing(self):
        self.assertFalse(inspect_ollama(lambda *a, **k: io.BytesIO(b'{"models":[]}'))[0])
    def test_unavailable(self):
        self.assertFalse(inspect_ollama(Mock(side_effect=ConnectionRefusedError()))[0])
    def test_invalid(self):
        self.assertFalse(inspect_ollama(lambda *a, **k: io.BytesIO(b'not json'))[0])

    def test_malformed_model_names(self):
        for payload in (b'{"models":[{"name":42}]}', b'{"models":[{"name":""}]}', b'{"models":{}}'):
            with self.subTest(payload=payload):
                ready, detail = inspect_ollama(lambda *a, **k: io.BytesIO(payload))
                self.assertFalse(ready)
                self.assertIn('invalid response', detail)
