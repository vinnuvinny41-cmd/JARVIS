import io
import unittest
from unittest.mock import Mock
from jarvis_hardware import gpu_report, residency_report

class HardwareTests(unittest.TestCase):
    def test_gpu(self):
        run = Mock(return_value=Mock(stdout='RTX test, 8192, 1024, 123\n'))
        self.assertEqual(gpu_report(run)['gpus'][0]['total_mib'], '8192')
    def test_no_gpu(self):
        self.assertIn('error', gpu_report(Mock(side_effect=FileNotFoundError())))
    def test_residency(self):
        result = residency_report(lambda *a, **k: io.BytesIO(b'{"models":[{"name":"jarvis","size":100,"size_vram":75}]}'))
        self.assertEqual(result['loaded_models'][0]['reported_vram_percent'],75)
    def test_empty(self):
        self.assertEqual(residency_report(lambda *a, **k: io.BytesIO(b'{"models":[]}')), {'loaded_models': []})
    def test_unavailable(self):
        self.assertIn('error', residency_report(Mock(side_effect=ConnectionRefusedError())))
    def test_invalid_size(self):
        result = residency_report(lambda *a, **k: io.BytesIO(b'{"models":[{"size":0,"size_vram":0}]}'))
        self.assertIsNone(result['loaded_models'][0]['reported_vram_percent'])

    def test_malformed_model_list(self):
        for payload in (b'{"models":{}}', b'{"models":""}', b'{"models":[null]}'):
            with self.subTest(payload=payload):
                self.assertIn('error', residency_report(lambda *a, **k: io.BytesIO(payload)))

    def test_boolean_sizes(self):
        result = residency_report(lambda *a, **k: io.BytesIO(b'{"models":[{"size":true,"size_vram":true}]}'))
        self.assertIsNone(result['loaded_models'][0]['reported_vram_percent'])
