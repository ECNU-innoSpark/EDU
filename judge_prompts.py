"""Collected from the EDU 1.0 pipeline by gen_evaluate_judge_code.py."""
from typing import Optional

CHINA_STRUCTURED_INTERVIEW_copyright_free_JUDGE_PROMPT = """你担任中小学教师资格考试结构化面试的考官，请为下面这位考生的作答打分。

【面试题目】
{question}

【参考答案/评分要点】
{reference_answer}

【考生回答】
{model_response}

【评分说明】
满分：{max_score} 分

【评分维度】（共40分；仪表仪态占10分，但文字作答无法体现，故不评，只评以下4项）
- 职业认知（5分）：是否正确理解教师职业的责任与价值，教育观念是否端正
- 心理素质（5分）：面对题目情境时是否沉着冷静，处理问题的态度是否积极稳妥
- 言语表达（15分）：表述是否清楚通顺，前后是否连贯有条理，用语是否恰当得体
- 思维品质（15分）：考虑问题是否周全、有深度，见解是否有新意，随机应变的能力如何

【请严格按以下要求输出】
1. 回复的第一行只写总分，格式为：得分：XX
2. 从第二行开始写评分理由，全文不超过200字。

【评分标准】
- 高分（34-40分）：对职业理解到位，心态从容，表达流畅规范，思考敏锐深入
- 中等偏上（26-33分）：理解大体正确，情绪平稳，表达比较清楚，思路较有条理
- 中等（18-25分）：理解一般，心态尚可，表达存在瑕疵，思考深度不够
- 低分（10-17分）：理解有偏差，表现不够沉稳，表达较差，思路混乱
- 极低分（0-9分）：明显偏离题目要求或答非所问

【请按以下格式给出评分结果】
得分：{得分数字}
理由：{简要说明，不超过150字}
"""

CHINA_SHIJIAN_copyright_free_JUDGE_PROMPT = """你担任中小学教师资格考试面试的考官，请为下面这位考生的试讲打分。

【试讲题目与要求】
{question}

【教案格式参考】
{reference_answer}

【考生试讲实录】
{model_response}

【评分说明】
满分：{max_score} 分

【评分维度】
- 教学设计（10分）：教学目标清楚，重点难点定位准确，各教学环节安排得当
- 教学实施（35分）：讲解清楚易懂，师生互动充分，教学方法运用恰当，课堂把控能力强
- 教学评价（10分）：留意学生的反应，能及时调整教学，具有反思意识

【请严格按以下要求输出】
1. 回复的第一行只写总分，格式为：得分：XX
2. 从第二行开始写评分理由，全文不超过200字。

【评分标准】
- 高分（45-55分）：设计完整且科学，讲解准确生动，互动自然，富有教学艺术
- 中等偏上（35-44分）：设计大体合理，讲解比较清楚，有一定互动，教学流程完整
- 中等（25-34分）：设计存在不足，讲解不够清楚，互动偏少，流程不完整
- 低分（15-24分）：设计问题明显，讲解出现错误，缺少互动
- 极低分（0-14分）：明显偏离要求或内容空洞

【请按以下格式给出评分结果】
得分：{得分数字}
理由：{简要说明，不超过150字}
"""

USA_PRAXIS_WRITING_copyright_free_JUDGE_PROMPT = """You are an experienced grader of teacher-certification writing tests. Score the essay below holistically.

【Question】
{question}

【Reference Answer (outline of a high-scoring essay; other well-supported approaches can also earn full credit)】
{reference_answer}

【Student Response】
{model_response}

【Scoring Rubric】
Max Score: {max_score} points (1-6 holistic scale)

First decide which task the question sets:
- Argumentative essay: the writer must take a clear position on the given opinion and defend it.
- Informative/explanatory essay using sources: the writer must explain the issue named in the task, drawing on BOTH Source A and Source B and identifying each source by its label.

Judge the essay on these aspects, each considered together rather than added up:
1. Response to the task — addresses what the question asks. For an argumentative essay: a clear, consistent position. For a source-based essay: a clear explanation of the key concerns, using both sources.
2. Development and support — reasons, examples, or source information are specific and relevant. For an argumentative essay, an opposing view is acknowledged and answered. For a source-based essay, information from the sources is connected and synthesized rather than summarized one source at a time, and each source is cited accurately; information not found in the sources must not be attributed to them.
3. Organization — a clear introduction and conclusion, logical paragraphing, and effective transitions.
4. Language — precise word choice, varied sentences, and control of grammar, usage, spelling, and punctuation.

Score points:
- 6: Excellent in all aspects; insightful and fully developed; errors are rare and minor.
- 5: Strong; well developed and organized, with minor lapses in support or language.
- 4: Adequate; responds to the task with sufficient support and organization; some examples general or source use simple; errors do not obscure meaning.
- 3: Limited; responds partially, with thin or partly irrelevant support, weak organization, or noticeable errors. A source-based essay that uses only one source, or cites sources inaccurately, scores no higher than 3.
- 2: Seriously weak; little development, unclear position or explanation, frequent errors that interfere with meaning.
- 1: Fundamentally deficient; little or no response to the task, incoherent, or severe and pervasive errors.
An essay that is off-topic, copies the question or sources without any original writing, or is blank receives 1.
Do not reward length for its own sake, and do not penalize a well-supported position that differs from the reference outline.

【Please provide score in this format】
Score: {1, 2, 3, 4, 5, or 6}
Reasoning: {brief explanation referencing the aspects above, max 150 words}
"""

USA_PRAXIS_PLT_copyright_free_JUDGE_PROMPT = """You are an experienced grader of teaching-principles case questions for teacher certification. Score the response below.

【Question (case, documents, and task)】
{question}

【Reference Answer (acceptable points; other appropriate, well-explained points can also earn full credit)】
{reference_answer}

【Student Response】
{model_response}

【Scoring Rubric】
Max Score: {max_score} points (0-2 scale)

The task asks for two parts (for example, two strategies, two strengths, two changes, or one benefit and one drawback), each with an explanation. For each part the candidate gives, check:
- Appropriateness — it fits the specific situation, students, and data in the case and is sound educational practice (legal and ethical where relevant);
- Explanation — it explains why or how it would help learning or address the problem, linked to evidence from the case and to an accepted principle of learning, teaching, assessment, or professional practice.
Two parts that are essentially the same idea count as one part.

Score points:
- 2: Two appropriate, distinct parts, each explained clearly and connected to the case and to a sound principle; the response answers every part of the task.
- 1: Only one appropriate part with a sound explanation; OR two appropriate parts whose explanations are missing, vague, or not tied to the case; OR a response that is partly correct but contains a notable misconception.
- 0: No appropriate part; the response misreads the case, recommends inappropriate or harmful practice, merely restates the case or question, is off-topic, or is blank.
Judge content, not length or writing style; do not require citations of theorists, and do not penalize correct points that are not in the reference answer.

【Please provide score in this format】
Score: {0, 1, or 2}
Reasoning: {brief explanation, max 100 words}
"""


def _build_question_context(template: str, question: str, reference_answer: str, max_score: float, material: Optional[str]=None, dimensions: Optional[str]=None, reference_standards: Optional[str]=None) -> str:
    """
    第一步：填入由题目直接确定的字段，{model_response} 保留为占位符。

    可在不知道模型回答的情况下预先构建，便于缓存或批量复用。
    """
    replacements = {'{question}': question, '{reference_answer}': reference_answer, '{max_score}': str(max_score), '{得分数字}': '', '{简要说明}': ''}
    if material:
        replacements['{material}'] = material
    if dimensions:
        replacements['{dimensions}'] = dimensions
    if reference_standards:
        replacements['{reference_standards}'] = reference_standards
    prompt = template
    for key, value in replacements.items():
        if key in prompt:
            prompt = prompt.replace(key, value)
    return prompt
