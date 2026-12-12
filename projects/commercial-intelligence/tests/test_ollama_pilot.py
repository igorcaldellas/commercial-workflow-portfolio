import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ollama_pilot import classify, corpus, NoRedirect


class ModelPilotTests(unittest.TestCase):
    def test_corpus_has_distinct_synthetic_groups(self):
        rows, digest = corpus()
        self.assertEqual(len(rows), 48)
        self.assertEqual(len(digest), 64)

    def test_split_and_loopback_contract_preserve_review(self):
        case = {'id': 'DEMO', 'text': 'Pode encaminhar o arquivo?', 'group': 'test'}
        def transport(body):
            self.assertEqual(body['options']['num_gpu'], 0)
            self.assertNotIn('tools', body)
            return {'done': True, 'message': {'content': json.dumps({'decision': 'YES', 'evidence': case['text']})}}
        result = classify(case, transport=transport)
        self.assertFalse(result['failed']); self.assertFalse(result['operational_use']); self.assertFalse(result['approved'])
        with self.assertRaises(ValueError): classify(case, [dict(case, expected='NO')], transport)

    def test_failure_invention_and_redirect_do_not_release_action(self):
        count = []
        def invented(body):
            count.append(1)
            return {'done': True, 'message': {'content': '{"decision":"YES","evidence":"Invented request"}'}}
        result = classify({'text': 'Obrigado.'}, transport=invented)
        self.assertTrue(result['failed']); self.assertEqual(result['decision'], 'REVIEW'); self.assertEqual(len(count), 1)
        with self.assertRaises(ValueError): NoRedirect().redirect_request(None, None, 302, '', {}, 'https://example.com')


if __name__ == '__main__': unittest.main()
