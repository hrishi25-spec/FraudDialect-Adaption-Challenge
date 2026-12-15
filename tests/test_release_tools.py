"""Regression tests for release alignment and integrity."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from align_export import align, rows

def sample():
    baseline = [
        {'id': 'one', 'language_style': 'en', 'messages': [
            {'role': 'user', 'content': 'Synthetic question A'},
            {'role': 'assistant', 'content': 'Original A'}]},
        {'id': 'two', 'language_style': 'bn', 'messages': [
            {'role': 'user', 'content': 'Synthetic question B'},
            {'role': 'assistant', 'content': 'Earlier reply'},
            {'role': 'user', 'content': 'Follow-up'},
            {'role': 'assistant', 'content': 'Original B'}]},
    ]
    export = [{
        'original_prompt': json.dumps(r['messages'][:-1]),
        'original_completion': r['messages'][-1]['content'],
        'enhanced_prompt': None,
        'enhanced_completion': 'Refined ' + r['id'],
    } for r in baseline]
    return baseline, export

class AlignmentTests(unittest.TestCase):
    def test_reordered_export_preserves_context_metadata_and_original(self):
        baseline, export = sample()
        snapshot = copy.deepcopy(baseline)
        export[0]['original_prompt'] = json.loads(export[0]['original_prompt'])
        aligned = align(baseline, export[::-1])
        self.assertEqual(baseline, snapshot)
        self.assertEqual([r['id'] for r in aligned], ['one', 'two'])
        for old, new in zip(baseline, aligned):
            self.assertEqual(old['messages'][:-1], new['messages'][:-1])
            self.assertEqual(old['language_style'], new['language_style'])
            self.assertEqual(new['messages'][-1]['content'], 'Refined ' + old['id'])

    def test_row_count_mismatch(self):
        baseline, export = sample()
        with self.assertRaises(ValueError):
            align(baseline, export[:1])

    def test_duplicate_export(self):
        baseline, export = sample()
        with self.assertRaises(ValueError):
            align(baseline, [export[0], export[0]])

    def test_duplicate_ids(self):
        baseline, export = sample()
        baseline[1]['id'] = baseline[0]['id']
        with self.assertRaises(ValueError):
            align(baseline, export)

    def test_ambiguous_conversations(self):
        baseline, export = sample()
        baseline[1]['messages'] = copy.deepcopy(baseline[0]['messages'])
        with self.assertRaises(ValueError):
            align(baseline, export)

    def test_unknown_original(self):
        baseline, export = sample()
        export[0]['original_completion'] = 'Unknown'
        with self.assertRaises(ValueError):
            align(baseline, export)

    def test_unexpected_prompt_change(self):
        baseline, export = sample()
        export[0]['enhanced_prompt'] = 'Altered'
        with self.assertRaises(ValueError):
            align(baseline, export)

    def test_missing_completion(self):
        for invalid in ('', '   ', None, 42):
            with self.subTest(invalid=invalid):
                baseline, export = sample()
                export[0]['enhanced_completion'] = invalid
                with self.assertRaises(ValueError):
                    align(baseline, export)

class ReleaseTests(unittest.TestCase):
    def test_integrity_manifest_and_pairs(self):
        result = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'verify_release.py')],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('137 paired records', result.stdout)

    def test_schema_fields_match_across_paired_release(self):
        before = rows(ROOT / 'data' / 'frauddialect_before_adaption.jsonl')
        after = rows(ROOT / 'data' / 'frauddialect_after_adaption.jsonl')
        expected = {'id', 'scenario', 'fraud_domain', 'language_style', 'example_type',
                    'risk', 'exposure_state', 'verdict', 'tactics', 'disclosed_state',
                    'uncertainty', 'action_tier', 'group_id', 'counterfactual_of',
                    'guidance_refs', 'messages'}
        for record in before + after:
            self.assertEqual(set(record), expected)
            self.assertIn(record['language_style'], {'bn', 'banglish', 'en'})
            self.assertEqual(record['messages'][-1]['role'], 'assistant')

if __name__ == '__main__':
    unittest.main()
