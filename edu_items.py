"""Load released EDU 1.0 items and build the prompts used for responses and judging."""
import json
import re
import time
from pathlib import Path

import judge_prompts
import response_prompts
from answer_extraction import EDUModelResponse
from llm_client import data_path

HERE = Path(__file__).resolve().parent
SUBJECTS_FILE = HERE / 'constructed_response_subjects.json'
SR_REGIONS = ('china', 'us', 'india')
CR_REGIONS = ('china', 'us')
MODEL_RESPONSE_PLACEHOLDER = '{model_response}'
RETRY_DELAYS = (30, 120)

# Released l3 label -> (response prompt function, judge template, maximum score)
CR_TASKS = {
    'Structured Interview': (response_prompts.fmt_structured_interview_cn,
                             judge_prompts.CHINA_STRUCTURED_INTERVIEW_copyright_free_JUDGE_PROMPT, 40),
    'Teaching Demonstration': (response_prompts.fmt_teaching_demo_cn,
                               judge_prompts.CHINA_SHIJIAN_copyright_free_JUDGE_PROMPT, 55),
    'Praxis Core': (response_prompts.fmt_writing_en,
                    judge_prompts.USA_PRAXIS_WRITING_copyright_free_JUDGE_PROMPT, 6),
    'Praxis PLT': (response_prompts.fmt_passage_constructed_response_en,
                   judge_prompts.USA_PRAXIS_PLT_copyright_free_JUDGE_PROMPT, 2),
}


def load_items(config, region, response_format):
    path = data_path(config, 'items_dir') / f'{region}.jsonl'
    with path.open(encoding='utf-8') as handle:
        items = [json.loads(line) for line in handle if line.strip()]
    return [item for item in items if item['response_format'] == response_format]


def build_selected_response_prompt(item, region):
    options = '\n'.join(f'{letter}. {text}' for letter, text in item['options'].items())
    language = response_prompts.REGION_LANG[region]
    return response_prompts.PROMPT_TEMPLATES[language].format(question=item['question'], options=options)


def split_teaching_demo(question):
    """Split a teaching-demonstration task into the fields used by its prompt."""
    match = re.match(r'题目：(?P<title>.*?)\n学段：(?P<level>.*?)\n内容(?P<note>（[^）]*）)?：(?P<content>.*?)\n试讲要求：\n(?P<reqs>.*)\Z',
                     question.strip(), re.S)
    if not match:
        raise ValueError(f'Unexpected teaching-demonstration format: {question[:80]!r}')
    requirements = [re.sub(r'^\d+\.\s*', '', line.strip()) for line in match.group('reqs').splitlines() if line.strip()]
    content = match.group('content').strip()
    if match.group('note'):
        content = f'{match.group("note")}\n{content}'
    return {'lesson_title': match.group('title').strip(), 'level': match.group('level').strip(),
            'content': content, 'requirements': requirements}


def load_subjects():
    return json.loads(SUBJECTS_FILE.read_text(encoding='utf-8'))


def build_constructed_response_prompt(item, subjects):
    format_function = CR_TASKS[item['l3']][0]
    fields = {'id': item['id'], 'question': item['question'], 'subject': subjects.get(item['id'], '')}
    if format_function is response_prompts.fmt_teaching_demo_cn:
        fields.update(split_teaching_demo(item['question']))
    return format_function(fields)


def build_judge_prompt(item):
    """Return the judge prompt with a placeholder for the response, and the maximum score."""
    _, template, max_score = CR_TASKS[item['l3']]
    prompt = judge_prompts._build_question_context(template, item['question'], item['reference_answer'], max_score)
    if prompt.count(MODEL_RESPONSE_PLACEHOLDER) != 1:
        raise ValueError(f'{item["id"]}: expected one response placeholder in the judge prompt')
    return prompt, max_score


def strip_think_blocks(response):
    """Separate reasoning returned inside <think> tags from the answer."""
    if '</think>' not in response.lower():
        return response, ''
    if '<think>' in response.lower():
        return EDUModelResponse.extract_think_blocks(response)
    return EDUModelResponse.extract_orphan_think_end(response)


def load_successful(path):
    """Return id -> record for finished items; items with an error are retried."""
    done = {}
    if path.exists():
        with path.open(encoding='utf-8') as handle:
            for line in handle:
                if line.strip():
                    record = json.loads(line)
                    if not record.get('error'):
                        done[record['id']] = record
    return done


def run_with_retry(run_one, item):
    """Run one item, retrying after the fixed delays while it reports an error."""
    record = run_one(item)
    for delay in RETRY_DELAYS:
        if not record.get('error'):
            break
        print(f'{item["id"]} failed: {record["error"]}; retrying in {delay}s', flush=True)
        time.sleep(delay)
        record = run_one(item)
    return record


def append_record(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a', encoding='utf-8') as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + '\n')
