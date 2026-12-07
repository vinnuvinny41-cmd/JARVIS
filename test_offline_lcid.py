import unittest
from types import SimpleNamespace
from jarvis_offline_speech import select_voice

class OfflineLCIDTests(unittest.TestCase):
    def test_padded(self):
        for raw, lang in [('0409','en'), ('0439','hi'), ('044A','te'), ('0x044a','te')]:
            with self.subTest(raw=raw):
                self.assertEqual(select_voice([SimpleNamespace(languages=[raw],id='v')],lang),'v')
    def test_multiple(self):
        self.assertEqual(select_voice([SimpleNamespace(languages=[b'\x050409; 0439'],id='v')],'hi'),'v')
    def test_no_wrong_language(self):
        with self.assertRaises(RuntimeError):
            select_voice([SimpleNamespace(languages=['0409;0809'],id='v')],'te')
