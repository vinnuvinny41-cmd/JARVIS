import unittest
from jarvis_speech import SpeechOutput, choose_voice, VOICES
from jarvis_desktop import Session
class SpeechTests(unittest.TestCase):
    def test_languages(self):
        for text, lang in [('hello','en'),('नमस्ते','hi'),('నమస్కారం','te')]:
            self.assertEqual(choose_voice(text), VOICES[lang])
    def test_synthesis_and_cleanup(self):
        paths=[]
        async def synth(text, voice, path):
            self.assertEqual(voice, VOICES['hi']); path.write_bytes(b'fake'); paths.append(path)
        SpeechOutput('hi', synth, lambda p: self.assertEqual(p.read_bytes(), b'fake')).speak('hello')
        self.assertFalse(paths[0].exists())
    def test_failure_preserves_answer(self):
        class Bad:
            def speak(self, text): raise RuntimeError('offline')
        s=Session(lambda *a,**k:'answer'); self.assertTrue(s.submit('hello', speaker=Bad()))
        self.assertEqual(s.events.get(timeout=2),('answer','answer'))
        self.assertEqual(s.events.get(timeout=2),('status','Speaking…'))
        self.assertEqual(s.events.get(timeout=2),('error','Speech unavailable: offline'))
        self.assertEqual(s.events.get(timeout=2),('done',None))

    def test_missing_or_empty_audio_never_plays(self):
        for create in (False, True):
            with self.subTest(create=create):
                paths = []
                async def synth(text, voice, path):
                    paths.append(path)
                    if create: path.touch()
                with self.assertRaisesRegex(RuntimeError, 'no audio'):
                    SpeechOutput('hi', synth, lambda p: self.fail('unexpected playback')).speak('hello')
                self.assertFalse(paths[0].parent.exists())
