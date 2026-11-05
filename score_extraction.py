"""Collected from the EDU 1.0 pipeline by gen_evaluate_judge_code.py."""
import re
from typing import Optional


class ScoreExtractor:
    """从LLM响应中提取评分和理由"""

    @staticmethod
    def extract_score(response: str, max_score: float) -> Optional[float]:
        """
        从评分响应中提取数字分数

        支持多种格式，并优先处理回复开头的内容
        """
        if not response:
            return None
        clean_response = response.replace('**', '').strip()
        clean_response = re.sub('\\{(\\d+(?:\\.\\d+)?)\\}', '\\1', clean_response)
        first_line = clean_response.split('\n')[0].strip()
        first_line_match = re.search('(?:得分|分数|Score|评分)[：:]?\\s*(\\d+(?:\\.\\d+)?)', first_line)
        if first_line_match:
            score = float(first_line_match.group(1))
            return min(score, max_score)
        patterns = ['得分[：:]\\s*(\\d+(?:\\.\\d+)?)', '分数[：:]\\s*(\\d+(?:\\.\\d+)?)', '[Ss]core[：:]\\s*(\\d+(?:\\.\\d+)?)', '评分[：:]\\s*(\\d+(?:\\.\\d+)?)', '(\\d+(?:\\.\\d+)?)\\s*分']
        last_score = None
        for pattern in patterns:
            match = re.search(pattern, clean_response)
            if match:
                score = float(match.group(1))
                if 0 <= score <= max_score * 1.2:
                    last_score = min(score, max_score)
        return last_score

    @staticmethod
    def extract_reasoning(response: str) -> str:
        """
        从评分响应中提取理由

        查找"理由"、"原因"、"说明"等字段后的内容
        """
        patterns = ['理由[：:]\\s*(.+?)(?=\\n\\n|$)', '原因[：:]\\s*(.+?)(?=\\n\\n|$)', '说明[：:]\\s*(.+?)(?=\\n\\n|$)', '[Rr]easoning[：:]\\s*(.+?)(?=\\n\\n|$)']
        for pattern in patterns:
            match = re.search(pattern, response, re.DOTALL)
            if match and match.group(1):
                reasoning = match.group(1).strip()
                return reasoning[:500]
        return response[:300]
