import io
import json
import unittest
from jarvis_benchmark import measure, output_limit

class BenchmarkConfigurationTests(unittest.TestCase):
    def test_configured_limit_and_metadata(self):
        def opener(req, **kwargs):
            payload = json.loads(req.data)
            self.assertEqual(payload['options']['num_predict'], 512)
            self.assertEqual(payload['model'], 'custom')
            return io.BytesIO(b'{"message":{"content":"ok"}}')
        result = measure('en', 'custom', opener=opener, num_predict=512)
        self.assertEqual((result['model'], result['num_predict']), ('custom', 512))

    def test_limit_matches_desktop(self):
        for value, expected in [('bad',192), ('0',64), ('9999',2048), ('256',256)]:
            with self.subTest(value=value):
                self.assertEqual(output_limit(value), expected)

    def test_malformed_response(self):
        for data in [None, [], {'message':None}, {'message':{}}, {'message':{'content':42}}]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                measure('en', opener=lambda *a, **k: io.BytesIO(json.dumps(data).encode()))

    def test_boolean_metrics_not_token_rate(self):
        result = measure('en', opener=lambda *a, **k: io.BytesIO(b'{"message":{"content":"ok"},"eval_count":true,"eval_duration":1000000000}'))
        self.assertIsNone(result['tokens_per_second'])
