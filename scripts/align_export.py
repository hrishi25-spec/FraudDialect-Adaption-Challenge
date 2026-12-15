"""Align an actual Adaption JSONL export; never use row order as an ID."""
import argparse, copy, json
from pathlib import Path

def rows(path):
    return [json.loads(line) for line in Path(path).read_text(encoding='utf-8-sig').splitlines() if line.strip()]

def key(messages):
    return json.dumps(messages, ensure_ascii=False, sort_keys=True, separators=(',', ':'))

def align(before, exported):
    lookup = {key(row['messages']): row for row in before}
    if len(lookup) != len(before) or len({r['id'] for r in before}) != len(before):
        raise ValueError('Ambiguous original conversations or IDs')
    if len(exported) != len(before):
        raise ValueError('Row count mismatch')
    aligned = {}
    for row in exported:
        history = row['original_prompt']
        if isinstance(history, str):
            history = json.loads(history)
        original = history + [{'role': 'assistant', 'content': row['original_completion']}]
        original_row = lookup.get(key(original))
        if original_row is None or original_row['id'] in aligned:
            raise ValueError('Missing or duplicate match')
        if row.get('enhanced_prompt') is not None:
            raise ValueError('Unexpected enhanced_prompt: inspect changes before comparing')
        completion = row['enhanced_completion']
        if not isinstance(completion, str) or not completion.strip():
            raise ValueError('Missing refined completion')
        result = copy.deepcopy(original_row)
        result['messages'][-1]['content'] = completion
        aligned[result['id']] = result
    return [aligned[row['id']] for row in before]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', default='data/frauddialect_before_adaption.jsonl')
    parser.add_argument('--raw', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    result = align(rows(args.before), rows(args.raw))
    with Path(args.out).open('x', encoding='utf-8', newline='\n') as handle:
        for row in result:
            handle.write(json.dumps(row, ensure_ascii=False, separators=(',', ':'))+'\n')
    print(f'Aligned {len(result)} rows. Baseline metadata inherited; not independently relabelled.')

if __name__ == '__main__':
    main()
