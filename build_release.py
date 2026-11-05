"""Write the JSONL and CSV item files and data dictionary from the released item records.

Run: python build_release.py --items-dir items --out-dir release_build
"""
import argparse
import csv
import json
from pathlib import Path

from release_schema import DICTIONARY

REGIONS = ('china', 'us', 'india')
FIELDS = [row[0] for row in DICTIONARY]


def read_jsonl(path):
    with path.open(encoding='utf-8') as handle:
        return [json.loads(line) for line in handle if line.strip()]


def csv_value(value):
    """Empty values become blank cells, and options are stored as JSON."""
    if value is None:
        return ''
    return json.dumps(value, ensure_ascii=False) if isinstance(value, dict) else value


def write_item_jsonl(rows, path):
    with path.open('w', encoding='utf-8') as handle:
        for row in rows:
            handle.write(json.dumps({field: row[field] for field in FIELDS}, ensure_ascii=False) + '\n')


def write_item_csv(rows, path):
    with path.open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows({field: csv_value(row[field]) for field in FIELDS} for row in rows)


def write_data_dictionary(path):
    with path.open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow(['field', 'description', 'description_en'])
        writer.writerows(DICTIONARY)


def build_release(items_dir, out_dir):
    items_out = Path(out_dir) / 'items'
    items_out.mkdir(parents=True, exist_ok=True)
    for region in REGIONS:
        rows = read_jsonl(Path(items_dir) / f'{region}.jsonl')
        write_item_jsonl(rows, items_out / f'{region}.jsonl')
        write_item_csv(rows, items_out / f'{region}.csv')
        print(f'{region}: wrote {len(rows)} records')
    write_data_dictionary(Path(out_dir) / 'data_dictionary.csv')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--items-dir', default='items')
    parser.add_argument('--out-dir', default='release_build')
    arguments = parser.parse_args()
    build_release(arguments.items_dir, arguments.out_dir)
