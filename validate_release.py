"""Check the structure of the released JSONL and CSV item files.

Run: python validate_release.py --items-dir items
The command exits with status 1 and lists the problems if any check fails.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

from build_release import FIELDS, REGIONS, csv_value, read_jsonl

EXPECTED_COUNTS = {'china': 1793, 'us': 1898, 'india': 1701}
ID_PREFIXES = {'china': 'CN-', 'us': 'US-', 'india': 'IN-'}
OPTION_LETTERS = list('ABCDEFGH')
LICENSE_FIELDS = ('license', 'license_en', 'license_url', 'legal_basis', 'legal_basis_en',
                  'legal_text', 'legal_text_en', 'evidence_url')


def check_response_format(item):
    """Return problems with the fields that depend on the response format."""
    if item['response_format'] == 'selected_response':
        problems = []
        if list(item['options'] or {}) != OPTION_LETTERS:
            problems.append('options must be A-H')
        if item['answer'] not in OPTION_LETTERS:
            problems.append('answer must be one of A-H')
        if item['reference_answer'] or item['scoring_rubric']:
            problems.append('selected-response item has constructed-response fields')
        return problems
    if item['response_format'] == 'constructed_response':
        problems = []
        if item['options'] or item['answer']:
            problems.append('constructed-response item has options or an answer')
        if not item['reference_answer'] or not item['scoring_rubric']:
            problems.append('reference answer or rubric is missing')
        return problems
    return [f'unknown response_format {item["response_format"]}']


def check_sources(item):
    """Each source URL must have rights metadata; several URLs use aligned JSON lists."""
    urls = [url.strip() for url in (item['source_url'] or '').splitlines() if url.strip()]
    if not urls:
        return ['source_url is missing']
    if not item['license']:
        return ['license is missing']
    if len(urls) == 1:
        return []
    problems = []
    for field in LICENSE_FIELDS:
        try:
            listed = [entry['source_url'] for entry in json.loads(item[field])]
        except (TypeError, ValueError, KeyError):
            problems.append(f'{field} is not a per-URL JSON list')
            continue
        if listed != urls:
            problems.append(f'{field} does not match source_url')
    return problems


def check_item(item):
    if list(item) != FIELDS:
        return ['fields differ from the data dictionary']
    problems = check_response_format(item) + check_sources(item)
    for field in ('l1', 'l2', 'l3', 'exam', 'language', 'question'):
        if not item[field]:
            problems.append(f'{field} is missing')
    return problems


def check_csv_matches_jsonl(items, csv_path):
    with csv_path.open(encoding='utf-8-sig', newline='') as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != len(items):
        return [f'{csv_path.name}: {len(rows)} rows, expected {len(items)}']
    problems = []
    for row, item in zip(rows, items):
        if row != {field: csv_value(item[field]) for field in FIELDS}:
            problems.append(f'{item["id"]}: CSV differs from JSONL')
    return problems


def validate_release(items_dir):
    problems, seen_ids, total = [], set(), 0
    for region in REGIONS:
        items = read_jsonl(Path(items_dir) / f'{region}.jsonl')
        total += len(items)
        if len(items) != EXPECTED_COUNTS[region]:
            problems.append(f'{region}: {len(items)} records, expected {EXPECTED_COUNTS[region]}')
        for item in items:
            if item['id'] in seen_ids:
                problems.append(f'{item["id"]}: duplicate id')
            seen_ids.add(item['id'])
            if not item['id'].startswith(ID_PREFIXES[region]):
                problems.append(f'{item["id"]}: wrong prefix for {region}')
            problems += [f'{item["id"]}: {problem}' for problem in check_item(item)]
        problems += check_csv_matches_jsonl(items, Path(items_dir) / f'{region}.csv')
    return total, problems


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--items-dir', default='items')
    arguments = parser.parse_args()
    record_count, found = validate_release(arguments.items_dir)
    if found:
        print(f'FAILED: {len(found)} problems in {record_count} records')
        print('\n'.join(found[:50]))
        sys.exit(1)
    print(f'PASSED: {record_count} records')
