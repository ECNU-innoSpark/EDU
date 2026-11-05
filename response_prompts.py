"""Collected from the EDU 1.0 pipeline by gen_evaluate_judge_code.py."""

PROMPT_TEMPLATES = {
        "zh": ("下面是一道单项选择题，只有一个选项是正确的。\n\n{question}\n\n{options}\n\n"
               "不要思考和解释，直接给出“答案：X”的格式给出正确选项的字母（A–H 之一）。"),
        "en": ("The following is a single-answer multiple-choice question; exactly one option is correct.\n\n"
               "{question}\n\n{options}\n\n"
               "No need to think or explain. Directly write \"Answer: X\", where X is the letter (A–H) of the correct option."),
}

REGION_LANG = {"china": "zh", "us": "en", "india": "en"}


def fmt_question_text(q: dict) -> str:
    """统一取题干文本，兼容 question / question_text / material+sub_questions 三种结构"""
    if 'question' in q and q['question']:
        return q['question']
    if 'question_text' in q and q['question_text']:
        return q['question_text']
    parts = []
    if q.get('material'):
        parts.append(q['material'])
    if q.get('sub_questions'):
        subs = q['sub_questions']
        if isinstance(subs, list):
            for i, sq in enumerate(subs, 1):
                parts.append(f'（{i}）{sq}')
        else:
            parts.append(str(subs))
    if not parts:
        raise ValueError(f'题目缺少题干字段（question/question_text/material）: id={q.get('id')}')
    return '\n'.join(parts)


def fmt_writing_en(q: dict) -> str:
    """简答题 / 辨析题"""
    lines = ['[Quesion]', fmt_question_text(q), '', 'Write your essay here.']
    return '\n'.join(lines)


def fmt_passage_constructed_response_en(q: dict) -> str:
    lines = ['[Question]', q['question'], 'Write your essay here.']
    passage = q.get('passage')
    if passage:
        lines = ['[Material]', passage, ''] + lines
    return '\n'.join(lines)


def fmt_structured_interview_cn(q: dict) -> str:
    """结构化面试题"""
    lines = ['【面试情境】', fmt_question_text(q), '', '请以教师应聘者的身份，给出你的回答。要求：观点明确，逻辑清晰，体现教育情怀与职业素养。']
    return '\n'.join(lines)


def fmt_teaching_demo_cn(q: dict) -> str:
    """试讲题"""
    parts = []
    if q.get('lesson_title'):
        parts.append(f'课题：{q['lesson_title']}')
    if q.get('subject'):
        parts.append(f'学科：{q['subject']}')
    if q.get('level'):
        parts.append(f'学段：{q['level']}')
    if q.get('content'):
        parts.append(f'\n【教学内容】\n{q['content']}')
    if q.get('requirements'):
        reqs = q['requirements']
        if isinstance(reqs, list):
            reqs = '\n'.join((f'  {i + 1}. {r}' for i, r in enumerate(reqs)))
        parts.append(f'\n【教学要求】\n{reqs}')
    lines = ['【试讲任务】', '\n'.join(parts), '', '请根据以上内容完成一份完整的试讲稿，包括：', '1. 导入环节：创设情境，引出课题', '2. 新授环节：讲解核心知识，注意师生互动', '3. 巩固练习：设计练习或讨论活动', '4. 小结与作业：总结要点，布置课后任务', '要求：语言自然流畅，体现师生互动，符合课标理念。']
    return '\n'.join(lines)
