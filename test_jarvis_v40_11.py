import ast, unittest
from pathlib import Path
from unittest.mock import Mock
source=Path(__file__).with_name('jarvis_online_v40_11.py').read_text(encoding="utf-8")
node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='process_turn')


class WindowsShellTests(unittest.TestCase):
    def test_registered_uri_is_passed_intact_to_windows_shell(self):
        nodes = ast.parse(source).body
        launcher = next(n for n in nodes if isinstance(n, ast.FunctionDef) and n.name == '_windows_start')
        shell = Mock()
        namespace = {'os': shell}
        exec(compile(ast.Module(body=[launcher], type_ignores=[]), 'core', 'exec'), namespace)
        uri = 'ms-settings:display'
        namespace['_windows_start'](uri)
        shell.startfile.assert_called_once_with(uri)


class TerminalConsentTests(unittest.TestCase):
    def test_pc_prefix_is_per_turn_and_requires_interactive_input(self):
        terminal = next(n for n in ast.parse(source).body
                        if isinstance(n, ast.FunctionDef) and n.name == 'parse_terminal_turn')
        namespace = {}
        exec(compile(ast.Module(body=[terminal], type_ignores=[]), 'terminal', 'exec'), namespace)
        parse = namespace['parse_terminal_turn']
        self.assertEqual(parse('/pc open calculator', True), ('open calculator', True))
        self.assertEqual(parse('open calculator', True), ('open calculator', False))
        self.assertEqual(parse('/pc open calculator', False), ('/pc open calculator', False))


class Tests(unittest.TestCase):
    def setUp(self):
        self.ns={k:Mock() for k in ['detect_language','deterministic_identity','is_time_question','answer_time_question','local_action','_v34_expand_followup_query','needs_search','internet_search','ask_ollama']}
        for k in ['deterministic_identity','is_time_question','local_action','needs_search']: self.ns[k].return_value=False
        self.ns['detect_language'].return_value='Telugu'
        self.ns['ask_ollama'].return_value='answer'
        exec(compile(ast.Module(body=[node],type_ignores=[]),'core','exec'),self.ns)
        self.run_turn=self.ns['process_turn']; self.history=[]
    def test_empty(self):
        self.assertIsNone(self.run_turn(' ',self.history)); self.ns['detect_language'].assert_not_called()
    def test_identity(self):
        self.ns['deterministic_identity'].return_value='identity'; self.assertEqual(self.run_turn('hi',self.history),'identity'); self.ns['local_action'].assert_not_called()
    def test_time(self):
        self.ns['is_time_question'].return_value=True; self.run_turn('time',self.history); self.ns['answer_time_question'].assert_called_once(); self.ns['ask_ollama'].assert_not_called()
    def test_action(self):
        self.ns['local_action'].return_value='opened'; self.assertEqual(self.run_turn('open',self.history,allow_actions=True),'opened'); self.ns['ask_ollama'].assert_not_called()
    def test_core_defaults_to_no_pc_actions(self):
        self.run_turn('open', self.history)
        self.run_turn('open', self.history, allow_actions='true')
        self.ns['local_action'].assert_not_called()
    def test_remote(self):
        self.run_turn('open',self.history,allow_actions=False); self.ns['local_action'].assert_not_called()
    def test_search(self):
        self.ns['needs_search'].return_value=True; status=Mock(); self.run_turn('news',self.history,on_status=status); status.assert_called_once(); self.ns['internet_search'].assert_called_once(); self.assertEqual(self.ns['ask_ollama'].call_args.kwargs['search_data'],self.ns['internet_search'].return_value)
    def test_language(self):
        self.run_turn('తెలుగు',self.history); self.assertEqual(self.ns['ask_ollama'].call_args.kwargs['language'],'Telugu')
    def test_history(self):
        for i in range(20): self.run_turn(str(i),self.history)
        self.assertEqual(len(self.history),12); self.assertEqual(self.history[0]['content'],'14')
    def test_error_no_history(self):
        self.ns['ask_ollama'].side_effect=RuntimeError('failure'); self.assertRaises(RuntimeError,self.run_turn,'hi',self.history); self.assertEqual(self.history,[])
if __name__=='__main__': unittest.main()
