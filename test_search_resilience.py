import ast
import unittest
from pathlib import Path
from unittest.mock import Mock
from urllib.parse import urlparse

class SearchResilience(unittest.TestCase):
    def search(self, rows):
        tree = ast.parse(Path(__file__).with_name('jarvis_online_v40_11.py').read_text(encoding="utf-8"))
        node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'internet_search')
        ddgs = Mock()
        ddgs.return_value.text.return_value = rows
        ns = dict(DDGS=ddgs, urlparse=urlparse, clean_search_query=lambda x:x,
                  get_domain=lambda x:urlparse(x).hostname, get_domain_score=lambda x:1,
                  relevance_score=lambda *x:1)
        exec(compile(ast.Module(body=[node],type_ignores=[]),'search','exec'),ns)
        return ns['internet_search']('test')
    def row(self, url, body='evidence'):
        return dict(href=url,title='test',body=body)
    def test_malformed_rows_do_not_poison_search(self):
        result=self.search([None, self.row('https://[bad'), self.row('https://example.org:bad'), self.row('https://good.org')])
        self.assertIn('https://good.org',result)
        self.assertNotIn('SEARCH_ERROR',result)
    def test_credentials_rejected(self):
        self.assertTrue(self.search([self.row('https://trusted.org@evil.org')]).startswith('NO_RELIABLE_RESULTS'))
    def test_case_sensitive_paths_preserved(self):
        result=self.search([self.row('https://example.org/A'),self.row('https://example.org/a')])
        self.assertIn('SOURCE 2',result)
    def test_fragment_duplicates(self):
        result=self.search([self.row('https://example.org/a#one'),self.row('https://EXAMPLE.org/a#two')])
        self.assertNotIn('SOURCE 2',result)
    def test_snippet_bounded(self):
        result=self.search([self.row('https://example.org','x'*5000)])
        self.assertEqual(len(result.split('INFO: ')[1]),1200)
    def test_nonstring_fields(self):
        result=self.search([dict(href=42,title=[]),self.row('https://example.org',{})])
        self.assertIn('https://example.org',result)

    def test_partial_provider_failure_preserves_evidence(self):
        def rows():
            yield self.row('https://good.org')
            raise TimeoutError('provider timeout')
        result = self.search(rows())
        self.assertIn('https://good.org', result)
        self.assertNotIn('SEARCH_ERROR', result)

    def test_provider_failure_without_evidence(self):
        def rows():
            yield None
            raise TimeoutError('provider timeout')
        self.assertTrue(self.search(rows()).startswith('SEARCH_ERROR'))
