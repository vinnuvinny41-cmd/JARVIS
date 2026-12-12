import unittest, threading
from unittest.mock import Mock
from jarvis_desktop import Session, submit_reviewed_turn


class ConsentTests(unittest.TestCase):
    def setUp(self):
        self.session = Session(None)
        self.session.submit = Mock(return_value=True)
        self.confirm = Mock(return_value=True)

    def test_normal_chat_never_prompts_or_grants_pc_access(self):
        self.assertTrue(submit_reviewed_turn(self.session, 'open calculator', False, self.confirm))
        self.confirm.assert_not_called()
        self.session.submit.assert_called_once_with('open calculator', allow_actions=False, speaker=None)

    def test_confirmation_and_execution_use_the_same_reviewed_text(self):
        self.assertTrue(submit_reviewed_turn(self.session, ' open calculator ', True, self.confirm))
        self.confirm.assert_called_once_with('open calculator')
        self.session.submit.assert_called_once_with('open calculator', allow_actions=True, speaker=None)

    def test_decline_does_not_send_draft(self):
        self.confirm.return_value = False
        self.assertFalse(submit_reviewed_turn(self.session, 'open calculator', True, self.confirm))
        self.session.submit.assert_not_called()

    def test_busy_or_blank_never_prompts(self):
        self.assertFalse(submit_reviewed_turn(self.session, ' ', True, self.confirm))
        with self.session.lock:
            self.assertFalse(submit_reviewed_turn(self.session, 'open calculator', True, self.confirm))
        self.confirm.assert_not_called()
        self.session.submit.assert_not_called()


class Tests(unittest.TestCase):
    def test_blank(self):
        self.assertFalse(Session(None).submit(' '))
    def test_success(self):
        def engine(text, history, **kw):
            self.assertFalse(kw['allow_actions']); kw['on_status']('search'); history.append(text); return 'ok'
        s=Session(engine); self.assertTrue(s.submit('తెలుగు'))
        self.assertEqual(s.events.get(timeout=2),('status','search'))
        self.assertEqual(s.events.get(timeout=2),('answer','ok'))
        self.assertEqual(s.events.get(timeout=2),('done',None)); self.assertEqual(s.history,['తెలుగు'])
    def test_busy(self):
        gate=threading.Event()
        def engine(*a,**kw): gate.wait(2); return 'ok'
        s=Session(engine); s.submit('one'); self.assertFalse(s.submit('two')); gate.set(); s.events.get(timeout=3); s.events.get(timeout=3)
    def test_error_recovery(self):
        def engine(*a,**kw): raise ValueError('bad')
        s=Session(engine); s.submit('one'); self.assertEqual(s.events.get(timeout=2),('error','bad')); s.events.get(timeout=2); self.assertTrue(s.submit('two')); s.events.get(timeout=2); s.events.get(timeout=2)
if __name__=='__main__': unittest.main()
