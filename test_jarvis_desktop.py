import unittest, threading
from jarvis_desktop import Session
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
