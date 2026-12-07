import unittest
from types import SimpleNamespace
from jarvis_offline_speech import OfflineSpeech, select_voice
class Tests(unittest.TestCase):
    def test_language(self):
        self.assertEqual(select_voice([SimpleNamespace(languages=['439'],id='h')],'hi'),'h')
        self.assertEqual(select_voice([SimpleNamespace(languages=[b'\x05te-in'],id='t')],'te'),'t')
    def test_missing(self):
        with self.assertRaises(RuntimeError): select_voice([], 'hi')
    def test_speak(self):
        calls=[]
        e=SimpleNamespace(getProperty=lambda _: [SimpleNamespace(languages=['409'],id='e')],setProperty=lambda *a:calls.append(a),say=lambda t:calls.append(t),runAndWait=lambda:calls.append('run'),stop=lambda:calls.append('stop'))
        OfflineSpeech(factory=lambda:e).speak('hello')
        self.assertEqual(calls,[('voice','e'),'hello','run','stop'])
    def test_worker_timeout(self):
        from unittest.mock import patch
        import subprocess
        with patch('jarvis_offline_speech.subprocess.run', side_effect=subprocess.TimeoutExpired('worker', 1)):
            with self.assertRaisesRegex(RuntimeError, 'timed out'):
                OfflineSpeech(timeout=1).speak('hello')
    def test_worker_unicode(self):
        from unittest.mock import patch
        with patch('jarvis_offline_speech.subprocess.run', return_value=SimpleNamespace(returncode=0)) as run:
            OfflineSpeech().speak('నమస్తే')
            self.assertEqual(run.call_args.args[0][-1], 'te')
            self.assertEqual(run.call_args.kwargs['input'].decode('utf-8'), 'నమస్తే')
    def test_worker_error(self):
        from unittest.mock import patch
        with patch('jarvis_offline_speech.subprocess.run', return_value=SimpleNamespace(returncode=1, stderr=b'voice missing')):
            with self.assertRaisesRegex(RuntimeError, 'voice missing'):
                OfflineSpeech().speak('hello')
