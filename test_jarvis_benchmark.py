import io, json, unittest
from jarvis_benchmark import measure, PROMPTS

class BenchmarkTests(unittest.TestCase):
    def test_languages_and_metrics(self):
        for language in PROMPTS:
            with self.subTest(language=language):
                def opener(req, timeout):
                    self.assertEqual(req.full_url, 'http://127.0.0.1:11434/api/chat')
                    self.assertEqual(timeout, 120)
                    self.assertEqual(json.loads(req.data)['messages'][0]['content'], PROMPTS[language])
                    return io.BytesIO(json.dumps({'message': {'content': 'తెలుగు'}, 'eval_count': 20, 'eval_duration': 1000000000}).encode())
                result = measure(language, opener=opener, clock=iter([1, 3]).__next__)
                self.assertEqual(result['tokens_per_second'], 20)
                self.assertEqual(result['wall_seconds'], 2)
    def test_missing_metrics(self):
        result = measure('en', opener=lambda *a, **k: io.BytesIO(b'{"message":{"content":"ok"}}'))
        self.assertIsNone(result['tokens_per_second'])
    def test_empty_response(self):
        with self.assertRaises(ValueError):
            measure('en', opener=lambda *a, **k: io.BytesIO(b'{"message":{"content":" "}}'))
    def test_connection_failure(self):
        def fail(*a, **k): raise OSError('offline')
        with self.assertRaises(OSError): measure('en', opener=fail)
