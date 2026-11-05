"""Score collected constructed responses with the judge model.

Run: python run_constructed_response_judge.py --model claude-sonnet-5-5 --judge gpt-6-sol --region us --limit 3
Input:  <results_dir>/constructed_response/<model>/model_response/<region>.jsonl
Output: <results_dir>/constructed_response/<model>/judge/<judge>/<region>.jsonl
Finished items are skipped, so an interrupted run can be repeated.
"""
import argparse

from edu_items import (CR_REGIONS, MODEL_RESPONSE_PLACEHOLDER, append_record, build_judge_prompt, load_items,
                       load_successful, run_with_retry, strip_think_blocks)
from llm_client import DEFAULT_CONFIG, call_model, data_path, get_model_settings, load_config
from score_extraction import ScoreExtractor


def fill_judge_prompt(item, model_response, replacements):
    template, max_score = build_judge_prompt(item)
    prompt = template.replace(MODEL_RESPONSE_PLACEHOLDER, model_response)
    for word, replacement in replacements.items():
        prompt = prompt.replace(word, replacement)
    return prompt, max_score


def run_one(item, model_response, model_alias, judge_alias, judge_settings, replacements):
    prompt, max_score = fill_judge_prompt(item, model_response, replacements)
    record = {'id': item['id'], 'l3': item['l3'], 'model': model_alias, 'judge_model': judge_alias,
              'max_score': max_score, 'model_response': model_response, 'judge_prompt': prompt}
    try:
        result = call_model(judge_settings, prompt)
    except Exception as error:
        return {**record, 'error': repr(error)}
    judge_response, _ = strip_think_blocks(result.response)
    score = ScoreExtractor.extract_score(judge_response, float(max_score))
    return {**record, 'judge_response': judge_response, 'judge_reasoning': result.reasoning, 'score': score,
            'percentage': None if score is None else score / max_score * 100,
            'latency_ms': result.latency_ms, 'usage': result.usage,
            'error': None if score is not None else 'score not found in judge response'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True, help='model whose responses are scored')
    parser.add_argument('--judge', default='gpt-6-sol')
    parser.add_argument('--region', required=True, choices=CR_REGIONS)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--config', default=DEFAULT_CONFIG)
    args = parser.parse_args()

    config = load_config(args.config)
    judge_settings = get_model_settings(config, args.judge)
    replacements = config.get('judge_prompt_replacements') or {}
    base_dir = data_path(config, 'results_dir') / 'constructed_response' / args.model
    responses = load_successful(base_dir / 'model_response' / f'{args.region}.jsonl')
    items = [item for item in load_items(config, args.region, 'constructed_response') if item['id'] in responses]
    items = items[:args.limit]
    out_path = base_dir / 'judge' / args.judge / f'{args.region}.jsonl'
    done = load_successful(out_path)
    todo = [item for item in items if item['id'] not in done]
    print(f'{args.region}: {len(items)} responses, {len(todo)} to judge; output {out_path}', flush=True)
    for index, item in enumerate(todo, 1):
        response = responses[item['id']]['model_response']
        record = run_with_retry(
            lambda row: run_one(row, response, args.model, args.judge, judge_settings, replacements), item)
        append_record(out_path, record)
        status = record['error'] or f'{record["score"]}/{record["max_score"]}'
        print(f'{index}/{len(todo)} {item["id"]}: {status}', flush=True)


if __name__ == '__main__':
    main()
