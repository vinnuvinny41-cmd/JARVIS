import io, json, unittest
from jarvis_benchmark import measure

class TimingTests(unittest.TestCase):
    def result(self, **metrics):
        return measure('en', opener=lambda *a, **k: io.BytesIO(json.dumps({'message': {'content': 'ok'}, **metrics}).encode()))
    def test_phase_conversion(self):
        r = self.result(load_duration=2000000000, prompt_eval_duration=500000000, eval_duration=1000000000, total_duration=3500000000)
        self.assertEqual([r[k+'_seconds'] for k in ('load','prompt_eval','eval','total')], [2,.5,1,3.5])
    def test_invalid_metrics(self):
        r = self.result(load_duration=-1, prompt_eval_duration=True, eval_duration='bad')
        self.assertTrue(all(r[k+'_seconds'] is None for k in ('load','prompt_eval','eval','total')))
