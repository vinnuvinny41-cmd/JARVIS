"""Opt-in local conversation persistence; bounded, atomic JSON storage."""
import json
import os
from pathlib import Path
import tempfile

class Memory:
    def __init__(self, path=None):
        self.path = Path(path) if path is not None else Path.home()/'.jarvis'/ 'history.json'
    def load(self):
        if not self.path.exists(): return []
        data = json.loads(self.path.read_text(encoding='utf-8'))
        if not isinstance(data,list) or any(not isinstance(x,dict) or x.get('role') not in ('user','assistant') or not isinstance(x.get('content'),str) for x in data):
            raise ValueError('Invalid saved conversation history')
        return data[-12:]
    def save(self, history):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        name = None
        try:
            with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=self.path.parent,delete=False) as f:
                name=f.name
                json.dump(history[-12:],f,ensure_ascii=False)
                f.flush(); os.fsync(f.fileno())
            os.replace(name,self.path)
        finally:
            if name and os.path.exists(name): os.unlink(name)
    def clear(self):
        self.path.unlink(missing_ok=True)
