import unittest
from datetime import datetime
from unittest.mock import patch

import jarvis_online_v40_11 as engine


class LiveClockTests(unittest.TestCase):
    def test_spoken_hindi_bypasses_model_and_search(self):
        phrases = (
            'अभी कितने बजे हैं।', 'अभी कितने बजे है', 'कितने बजे',
            'Jarvis अभी कितने बजे', 'जार्विस, अभी कितने बजे हैं?',
            'अभी समय क्या है', 'क्या समय हुआ है',
        )
        with patch.object(engine, 'ask_ollama', side_effect=AssertionError('model called')), patch.object(
            engine, 'internet_search', side_effect=AssertionError('search called')
        ):
            for phrase in phrases:
                with self.subTest(phrase=phrase):
                    self.assertTrue(engine.is_time_question(phrase))
                    answer = engine.process_turn(phrase, [], allow_actions=False)
                    self.assertIn('अभी', answer)

    def test_hindi_clock_uses_minutes_and_local_daypart(self):
        now = {'datetime': datetime(2026, 12, 12, 21, 51, 22), 'time_12': '09:51:22 PM'}
        with patch.object(engine, 'get_current_datetime', return_value=now):
            self.assertEqual(engine.answer_time_question('कितने बजे', 'Hindi'), 'अभी रात के 9 बजकर 51 मिनट हैं।')

    def test_unrelated_phrase_is_not_clock(self):
        for phrase in ('कल कितने बजे बैठक है', 'कितने बजे हैं यह मत बताओ'):
            self.assertFalse(engine.is_time_question(phrase))
