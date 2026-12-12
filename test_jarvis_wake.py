import unittest
from unittest.mock import Mock

from jarvis_desktop import Session
from jarvis_voice import QuietInputError
from jarvis_wake import WakePhraseCapture, WakePhraseNotice, wake_draft


class WakeTests(unittest.TestCase):
    def test_wake_name_only_at_start_and_requires_request(self):
        self.assertEqual(wake_draft('  Hey, JARVIS, open Calculator. '), 'open Calculator.')
        self.assertEqual(wake_draft('जार्विस, समय बताओ'), 'समय बताओ')
        self.assertEqual(wake_draft('జార్విస్, సమయం చెప్పు'), 'సమయం చెప్పు')
        for text in ('Jarvis!', 'do not say Jarvis', 'Jarvista open Calculator'):
            self.assertEqual(wake_draft(text), '')

    def test_quiet_and_unrelated_audio_are_not_drafts(self):
        recognizer = Mock()
        recognizer.transcribe.side_effect = [QuietInputError(), 'background speech', 'Jarvis: hello']
        capture = WakePhraseCapture(recognizer)
        self.assertEqual(capture.transcribe(), 'hello')
        self.assertEqual(recognizer.transcribe.call_count, 3)

    def test_stopping_during_capture_discards_even_a_match(self):
        recognizer = Mock()
        capture = WakePhraseCapture(recognizer)

        def transcribe():
            capture.stop()
            return 'Jarvis: open Calculator'

        recognizer.transcribe.side_effect = transcribe
        with self.assertRaisesRegex(WakePhraseNotice, 'stopped'):
            capture.transcribe()
        recognizer.transcribe.assert_called_once()

    def test_window_is_bounded_and_device_errors_are_not_hidden(self):
        recognizer = Mock()
        recognizer.transcribe.return_value = 'unrelated'
        with self.assertRaisesRegex(WakePhraseNotice, 'No wake phrase'):
            WakePhraseCapture(recognizer).transcribe()
        self.assertEqual(recognizer.transcribe.call_count, 4)
        recognizer.transcribe.side_effect = OSError('disconnected')
        with self.assertRaisesRegex(OSError, 'disconnected'):
            WakePhraseCapture(recognizer).transcribe()

    def test_desktop_worker_returns_a_draft_without_calling_the_engine(self):
        engine = Mock()
        session = Session(engine)
        recognizer = Mock()
        recognizer.transcribe.return_value = 'Hey Jarvis, open Notepad'
        self.assertTrue(session.listen(WakePhraseCapture(recognizer)))
        self.assertEqual(session.events.get(timeout=2)[0], 'status')
        self.assertEqual(session.events.get(timeout=2), ('transcript', 'open Notepad'))
        self.assertEqual(session.events.get(timeout=2), ('done', None))
        engine.assert_not_called()
