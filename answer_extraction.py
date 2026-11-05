"""Collected from the EDU 1.0 pipeline by gen_evaluate_judge_code.py."""
import ast
import re
from dataclasses import dataclass
from typing import Any, Optional


def normalize_answer(ans) -> Optional[str]:
    """将标准答案标准化"""
    if ans is None:
        return None
    ans = str(ans).strip()
    if not ans or ans.lower() in ['none', 'nan', 'null']:
        return None
    if ans.startswith('['):
        try:
            items = ast.literal_eval(ans)
            if isinstance(items, list):
                return ''.join((str(x).strip().upper() for x in sorted(items)))
        except:
            pass
    if ',' in ans:
        parts = [p.strip().upper() for p in ans.split(',')]
        if all((len(p) == 1 and p.isalpha() for p in parts)):
            return ''.join(sorted(parts))
    if re.match('^[A-Ea-e]$', ans):
        return ans.upper()
    return ans


@dataclass(frozen=True)
class EDUModelResponse(object):
    value: str
    reasoning_field_name = 'reasoning'
    model_response_field_name = 'model_response'

    @staticmethod
    def extract_think_blocks(response: Any) -> tuple[str, str]:
        response = '' if response is None else str(response)
        think_blocks = [match.strip() for match in re.findall('<think>(.*?)</think>', response, flags=re.DOTALL | re.IGNORECASE) if match.strip()]
        cleaned_response = re.sub('<think>.*?</think>', '', response, flags=re.DOTALL | re.IGNORECASE).strip()
        return (cleaned_response, '\n\n'.join(think_blocks))

    @staticmethod
    def extract_orphan_think_end(response: Any) -> tuple[str, str]:
        response = '' if response is None else str(response)
        reasoning, cleaned_response = re.split('</think>', response, maxsplit=1, flags=re.IGNORECASE)
        return (cleaned_response.strip(), reasoning.strip())

    @staticmethod
    def set_extracted_reasoning(record: dict, extracted_reasoning: str) -> None:
        if not extracted_reasoning:
            return
        existing_reasoning = str(record.get(EDUModelResponse.reasoning_field_name, '') or '').strip()
        if existing_reasoning and existing_reasoning != extracted_reasoning:
            record[EDUModelResponse.reasoning_field_name] = f'{existing_reasoning}\n\n{extracted_reasoning}'
        else:
            record[EDUModelResponse.reasoning_field_name] = extracted_reasoning

    @staticmethod
    def extract_singlechoicequestion_multiplechoicequestion_choice(response: str, letters: str='A-E') -> Optional[str]:
        """从模型回复中提取选项字母；letters 为正则字符区间，八选一题传 "A-H"。"""
        L = letters
        if not response or str(response).startswith('[ERROR]'):
            return None
        response = str(response).strip()
        separated_choices = f'[{L}](?:(?:\\s*[,，、/]\\s*|\\s*(?:和|及|与)\\s*|\\s+)[{L}])+'
        choice_sequence = f'(?:{separated_choices}|[{L}]+)'

        def compact_choices(value: str) -> str:
            """把已由严格正则限定的选项表达式压缩为连续大写字母。"""
            return ''.join(re.findall(f'[{L}]', value.upper()))
        m = re.search(f'(?:the\\s+)?(?:correct\\s+|final\\s+)?answer(?:\\s+is)?(?:\\s*[:=])?\\s*[\\(（]?({choice_sequence})', response, re.I)
        if m:
            return compact_choices(m.group(1))
        m = re.search(f'(?:【\\s*)?(?:正确答案|答案)(?:\\s*】)?(?:\\s*[:：=])?\\s*[\\(（]?({choice_sequence})', response, re.I)
        if m:
            return compact_choices(m.group(1))
        m = re.search(f'<\\|begin_of_box\\|>\\s*({choice_sequence})\\s*<\\|end_of_box\\|>', response, re.I)
        if m:
            return compact_choices(m.group(1))
        lines = response.strip().split('\n')
        last_line = lines[-1].strip()
        if re.match(f'^\\(?[{L}]+\\)?$', last_line):
            return re.search(f'[{L}]+', last_line).group().upper()
        m = re.fullmatch(f'\\s*[\\(（\\[]?\\s*({separated_choices})\\s*[\\)）\\]]?\\s*[。.]?\\s*', last_line, re.I)
        if m:
            return compact_choices(m.group(1))
        matches = re.findall(f'(?:^|[^A-Za-z])([{L}]+)(?:[^A-Za-z]|$)', response)
        if matches:
            return matches[-1].upper()
        return 'Z'

    @staticmethod
    def check_answer(model_choice: Optional[str], standard: Optional[str]) -> bool:
        """判断模型答案是否正确"""
        if not model_choice or not standard:
            return False
        if len(standard) < 2:
            return model_choice in standard or model_choice == standard
        if ',' in standard:
            standard = [el.strip() for el in standard.split(',')]
        return sorted(model_choice) == sorted(standard)
