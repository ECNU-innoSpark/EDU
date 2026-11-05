"""Collect constructed-response answers from one model.

Run: python run_constructed_response_get_response.py --model claude-sonnet-5-5 --region us --limit 3
Output: <results_dir>/constructed_response/<model>/model_response/<region>.jsonl
Finished items are skipped, so an interrupted run can be repeated.
"""
import argparse

from edu_items import (CR_REGIONS, append_record, build_constructed_response_prompt, load_items,
                       load_subjects, load_successful, run_with_retry, strip_think_blocks)
from llm_client import DEFAULT_CONFIG, call_model, data_path, get_model_settings, load_config


def run_one(item, subjects, settings):
    record = {'id': item['id']}
    try:
        result = call_model(settings, build_constructed_response_prompt(item, subjects))
    except Exception as error:
        return {**record, 'error': repr(error)}
    response, _ = strip_think_blocks(result.response)
    if not response.strip():
        return {**record, 'error': 'empty model_response'}
    return {**record, 'model_response': response}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True)
    parser.add_argument('--region', required=True, choices=CR_REGIONS)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--config', default=DEFAULT_CONFIG)
    args = parser.parse_args()

    config = load_config(args.config)
    settings = get_model_settings(config, args.model)
    subjects = load_subjects()
    items = load_items(config, args.region, 'constructed_response')[:args.limit]
    out_path = (data_path(config, 'results_dir') / 'constructed_response' / args.model
                / 'model_response' / f'{args.region}.jsonl')
    done = load_successful(out_path)
    todo = [item for item in items if item['id'] not in done]
    print(f'{args.region}: {len(items)} tasks, {len(todo)} to run; output {out_path}', flush=True)
    for index, item in enumerate(todo, 1):
        record = run_with_retry(lambda row: run_one(row, subjects, settings), item)
        append_record(out_path, record)
        status = record.get('error') or f'{len(record["model_response"])} chars'
        print(f'{index}/{len(todo)} {item["id"]}: {status}', flush=True)


if __name__ == '__main__':
    main()
