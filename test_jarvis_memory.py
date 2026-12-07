import unittest, tempfile
from pathlib import Path
from jarvis_memory import Memory
from jarvis_desktop import Session
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.m=Memory(Path(self.tmp.name)/'history.json')
    def test_empty(self): self.assertEqual(self.m.load(),[])
    def test_unicode_and_limit(self):
        data=[{'role':'user','content':f'हिंदी తెలుగు {i}'} for i in range(20)]
        self.m.save(data); self.assertEqual(self.m.load(),data[-12:])
    def test_clear(self):
        self.m.save([]); self.m.clear(); self.m.clear(); self.assertFalse(self.m.path.exists())
    def test_invalid(self):
        self.m.path.write_text('{}'); self.assertRaises(ValueError,self.m.load)
    def test_session(self):
        def engine(text,history,**kw): history.append({'role':'user','content':text}); return 'ok'
        s=Session(engine); s.memory=self.m; s.submit('hello')
        self.assertEqual(s.events.get(timeout=2),('answer','ok')); self.assertEqual(s.events.get(timeout=2),('done',None)); self.assertEqual(self.m.load(),s.history)
    def test_disabled(self):
        s=Session(lambda *a,**kw:'ok'); s.submit('hello'); s.events.get(timeout=2); s.events.get(timeout=2); self.assertFalse(self.m.path.exists())
