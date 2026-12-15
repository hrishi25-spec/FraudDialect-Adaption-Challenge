"""Verify paired training records and the released file manifest."""
import hashlib, json
from pathlib import Path
from align_export import rows
ROOT = Path(__file__).resolve().parents[1]
a = rows(ROOT/'data/frauddialect_before_adaption.jsonl')
b = rows(ROOT/'data/frauddialect_after_adaption.jsonl')
upload = rows(ROOT/'data/adaption_upload.jsonl')
mapping = json.loads((ROOT/'data/adaption_upload_row_mapping.json').read_text(encoding='utf-8'))['rows']
assert len(a) == len(b) == len(upload) == len(mapping) == 137
assert len({x['id'] for x in a}) == 137
changed = 0
for i,(x,y,u,m) in enumerate(zip(a,b,upload,mapping)):
    assert x['id'] == y['id'] == m['record_id'] and m['row'] == i
    assert x['messages'] == u['messages'] and set(u) == {'messages'}
    assert x['messages'][:-1] == y['messages'][:-1]
    assert x['messages'][-1]['role'] == y['messages'][-1]['role'] == 'assistant'
    assert {k:v for k,v in x.items() if k!='messages'} == {k:v for k,v in y.items() if k!='messages'}
    assert y['messages'][-1]['content'].strip()
    changed += x['messages'][-1]['content'] != y['messages'][-1]['content']
assert changed == 137
hashes=json.loads((ROOT/'results/release_manifest.json').read_text(encoding='utf-8'))['sha256']
for name, digest in hashes.items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name
print('PASS: 137 paired records, 137 changed final completions, identical original contexts and metadata; manifest hashes match.')
