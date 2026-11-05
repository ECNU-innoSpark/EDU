"""Small client for OpenAI-compatible and Anthropic-format chat endpoints.

All endpoints, keys and model IDs come from config.yaml, which is not tracked.
"""
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import requests
import yaml

HERE = Path(__file__).resolve().parent
DEFAULT_CONFIG = HERE / 'config.yaml'
PLACEHOLDER_PREFIX = 'REPLACE_WITH_'


@dataclass
class LLMResult:
    response: str
    reasoning: Optional[str]
    latency_ms: float
    usage: dict


def load_config(path=DEFAULT_CONFIG):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f'{path} not found. Copy config.example.yaml to config.yaml and fill it in.')
    config = yaml.safe_load(path.read_text(encoding='utf-8'))
    config['_base_dir'] = path.resolve().parent
    return config


def data_path(config, key):
    """Resolve items_dir or results_dir relative to the config file."""
    return config['_base_dir'] / config[key]


def get_model_settings(config, alias):
    if alias not in config['models']:
        raise KeyError(f'Unknown model {alias}. Available: {sorted(config["models"])}')
    settings = config['models'][alias]
    for field in ('base_url', 'api_key', 'model'):
        if str(settings[field]).startswith(PLACEHOLDER_PREFIX):
            raise ValueError(f'Fill in {field} for model {alias} in config.yaml')
    return settings


def is_anthropic_url(base_url):
    return base_url.strip().rstrip('/').endswith('/messages')


def build_url(base_url):
    base_url = base_url.strip().rstrip('/')
    if is_anthropic_url(base_url) or base_url.endswith('/chat/completions'):
        return base_url
    return f'{base_url}/chat/completions'


def build_payload(settings, prompt):
    stream = settings.get('stream', True)
    payload = {'model': settings['model'],
               'messages': [{'role': 'user', 'content': prompt}],
               'temperature': settings.get('temperature', 0.1),
               'stream': stream}
    max_tokens = settings.get('max_tokens')
    if is_anthropic_url(settings['base_url']):
        payload['max_tokens'] = max_tokens or 4096
        return payload
    if max_tokens:
        payload['max_tokens'] = max_tokens
    if stream:
        payload['stream_options'] = {'include_usage': True}
    return payload


def normalize_usage(usage):
    usage = usage or {}
    input_tokens = usage.get('prompt_tokens', usage.get('input_tokens'))
    output_tokens = usage.get('completion_tokens', usage.get('output_tokens'))
    total = usage.get('total_tokens')
    if total is None and input_tokens is not None and output_tokens is not None:
        total = input_tokens + output_tokens
    return {'input_tokens': input_tokens, 'output_tokens': output_tokens, 'total_tokens': total}


def parse_full_response(body):
    """Parse a non-streaming response in either format."""
    if 'choices' in body:
        message = body['choices'][0]['message']
        return message.get('content') or '', message.get('reasoning_content'), body.get('usage')
    text = ''.join(part.get('text', '') for part in body['content'] if part.get('type') == 'text')
    reasoning = ''.join(part.get('thinking', '') for part in body['content'] if part.get('type') == 'thinking')
    return text, reasoning or None, body.get('usage')


def parse_stream(lines):
    """Parse server-sent events in either format."""
    text, reasoning, usage = [], [], {}
    for raw_line in lines:
        line = raw_line.decode('utf-8') if isinstance(raw_line, bytes) else raw_line
        if not line.startswith('data:'):
            continue
        data = line[len('data:'):].strip()
        if data == '[DONE]':
            break
        event = json.loads(data)
        usage.update(event.get('usage') or {})
        usage.update((event.get('message') or {}).get('usage') or {})
        for choice in event.get('choices') or []:
            delta = choice.get('delta') or {}
            text.append(delta.get('content') or '')
            reasoning.append(delta.get('reasoning_content') or '')
        if event.get('type') == 'content_block_delta':
            text.append(event['delta'].get('text') or '')
            reasoning.append(event['delta'].get('thinking') or '')
    return ''.join(text), ''.join(reasoning) or None, usage


def call_model(settings, prompt):
    """Send one prompt and return an LLMResult; HTTP and network errors raise."""
    headers = {'Authorization': f'Bearer {settings["api_key"]}', 'Content-Type': 'application/json'}
    if is_anthropic_url(settings['base_url']):
        headers['anthropic-version'] = '2023-06-01'
    payload = build_payload(settings, prompt)
    started = time.perf_counter()
    with requests.post(build_url(settings['base_url']), headers=headers, json=payload,
                       stream=payload['stream'], timeout=settings.get('timeout', 600)) as reply:
        reply.raise_for_status()
        if payload['stream']:
            text, reasoning, usage = parse_stream(reply.iter_lines())
        else:
            text, reasoning, usage = parse_full_response(reply.json())
    return LLMResult(text, reasoning, (time.perf_counter() - started) * 1000.0, normalize_usage(usage))
