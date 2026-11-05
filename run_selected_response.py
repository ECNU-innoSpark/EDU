"""Collect and score selected-response answers from one model.

Run: python run_selected_response.py --model claude-sonnet-5-5 --region us --limit 3
Output: <results_dir>/selected_response/<model>/<region>.jsonl
Finished items are skipped, so an interrupted run can be repeated.
"""
import argparse

from answer_extraction import EDUModelResponse, normalize_answer
from edu_items import (SR_REGIONS, append_record, build_selected_response_prompt, load_items,
                       load_successful, run_with_retry, strip_think_blocks)
from llm_client import DEFAULT_CONFIG, call_model, data_path, get_model_settings, load_config

LETTERS = 'A-H'


def score_response(response, answer):
    choice = EDUModelResponse.extract_singlechoicequestion_multiplechoicequestion_choice(
        normalize_answer(response), letters=LETTERS)
    return choice, EDUModelResponse.check_answer(choice, normalize_answer(answer))


def run_one(item, region, alias, settings):
    prompt = build_selected_response_prompt(item, region)
    record = {'id': item['id'], 'region': region, 'model': alias, 'prompt': prompt, 'answer': item['answer']}
    try:
        result = call_model(settings, prompt)
    except Exception as error:
        return {**record, 'error': repr(error)}
    response, extracted = strip_think_blocks(result.response)
    if not response.strip():
        return {**record, 'error': 'empty response'}
    choice, is_correct = score_response(response, item['answer'])
    reasoning = '\n\n'.join(part for part in (result.reasoning, extracted) if part)
    return {**record, 'model_response': response, 'reasoning': reasoning, 'latency_ms': result.latency_ms,
            'usage': result.usage, 'extracted_choice': choice, 'is_correct': is_correct, 'error': None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True)
    parser.add_argument('--region', required=True, choices=SR_REGIONS)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--config', default=DEFAULT_CONFIG)
    args = parser.parse_args()

    config = load_config(args.config)
    settings = get_model_settings(config, args.model)
    items = load_items(config, args.region, 'selected_response')[:args.limit]
    out_path = data_path(config, 'results_dir') / 'selected_response' / args.model / f'{args.region}.jsonl'
    done = load_successful(out_path)
    todo = [item for item in items if item['id'] not in done]
    print(f'{args.region}: {len(items)} items, {len(todo)} to run; output {out_path}', flush=True)
    for index, item in enumerate(todo, 1):
        record = run_with_retry(lambda row: run_one(row, args.region, args.model, settings), item)
        append_record(out_path, record)
        status = record['error'] or f'{record["extracted_choice"]} / {record["answer"]}'
        print(f'{index}/{len(todo)} {item["id"]}: {status}', flush=True)


if __name__ == '__main__':
    main()
