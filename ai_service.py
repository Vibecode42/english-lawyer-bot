import json
import anthropic
from config import ANTHROPIC_API_KEY, CLAUDE_MODEL


_client = None


def _get_client():
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    return _client


def _chat(prompt: str, max_tokens: int = 1024) -> str:
    message = _get_client().messages.create(
        model=CLAUDE_MODEL,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


def check_answer(task_text: str, user_answer: str, difficulty_level: int = 0) -> dict:
    """
    Check a user's answer to a grammar/reading task.
    Returns scores and feedback in Russian.
    """
    prompt = f"""You are an English language teacher for a corporate lawyer at A2-B1 level.
The learner is a Kazakhstan-based corporate lawyer learning legal English.

TASK:
{task_text}

LEARNER'S ANSWER:
{user_answer}

Evaluate the answer and respond ONLY with a valid JSON object (no markdown, no extra text) with this exact structure:
{{
  "grammar_score": <0-30>,
  "vocab_score": <0-30>,
  "relevance_score": <0-20>,
  "structure_score": <0-20>,
  "total_score": <0-100>,
  "corrections": ["<specific error 1 in Russian>", "<error 2>"],
  "positives": ["<what was done well, in Russian>"],
  "recommendations": ["<recommendation 1 in Russian>", "<recommendation 2>"],
  "summary": "<2-3 sentence overall feedback in Russian>"
}}

Difficulty level is {difficulty_level} on a scale from -1 (simplified) to 3 (advanced B2).
Be encouraging but precise. All text fields must be in Russian."""

    try:
        raw = _chat(prompt, max_tokens=800)
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        data = json.loads(raw)
        data["total_score"] = (
            data.get("grammar_score", 0) +
            data.get("vocab_score", 0) +
            data.get("relevance_score", 0) +
            data.get("structure_score", 0)
        )
        return data
    except Exception as e:
        return {
            "grammar_score": 15, "vocab_score": 15,
            "relevance_score": 10, "structure_score": 10,
            "total_score": 50,
            "corrections": ["Не удалось провести детальный анализ."],
            "positives": ["Ответ получен."],
            "recommendations": ["Продолжайте практику!"],
            "summary": f"Ответ принят. Технический сбой при детальном анализе: {str(e)[:60]}",
        }


def check_dictation(original: str, user_answer: str) -> dict:
    """Compare dictation original with user's reproduction."""
    prompt = f"""You are checking a dictation exercise for a Kazakhstan corporate lawyer learning English.

ORIGINAL PHRASE:
{original}

LEARNER'S VERSION:
{user_answer}

Compare word by word and respond ONLY with a valid JSON object:
{{
  "accuracy_percent": <0-100>,
  "missing_words": ["<word>"],
  "wrong_words": [{{"original": "<word>", "written": "<word>"}}],
  "extra_words": ["<word>"],
  "feedback": "<2-3 sentences in Russian explaining mistakes and tips>"
}}"""

    try:
        raw = _chat(prompt, max_tokens=500)
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return json.loads(raw)
    except Exception:
        return {
            "accuracy_percent": 50,
            "missing_words": [],
            "wrong_words": [],
            "extra_words": [],
            "feedback": "Диктант принят. Продолжайте практику!"
        }


def analyze_weekly_test(questions: list, user_answers: list) -> dict:
    """Analyze weekly test results and return detailed feedback."""
    qa_pairs = []
    correct_count = 0
    for i, (q, ua) in enumerate(zip(questions, user_answers)):
        correct = q["answer"] == ua.upper()
        if correct:
            correct_count += 1
        qa_pairs.append(
            f"Q{i+1} [{q['topic']}]: {q['question']}\n"
            f"  Correct: {q['answer']}. User answered: {ua.upper()}. {'✅' if correct else '❌'}"
        )

    prompt = f"""A Kazakhstan corporate lawyer (A2-B1 English) just completed a weekly test.
Results:
{chr(10).join(qa_pairs)}

Score: {correct_count}/10

Respond ONLY with a valid JSON object:
{{
  "score": {correct_count},
  "weak_topics": ["<topic>"],
  "strong_topics": ["<topic>"],
  "next_week_focus": "<1-2 sentences in Russian about what to focus on next week>",
  "overall_feedback": "<3-4 sentences in Russian: encouraging, specific, actionable>"
}}"""

    try:
        raw = _chat(prompt, max_tokens=600)
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        data = json.loads(raw)
        data["score"] = correct_count
        return data
    except Exception:
        return {
            "score": correct_count,
            "weak_topics": [],
            "strong_topics": [],
            "next_week_focus": "Продолжайте изучение грамматики и словаря контрактного права.",
            "overall_feedback": f"Вы набрали {correct_count} из 10. Отличная работа — продолжайте практику!",
        }


def generate_adaptive_task(day: int, difficulty_level: int, grammar_topic: str) -> str:
    """Generate a custom task for non-standard difficulty levels."""
    difficulty_desc = {
        -1: "very simple, short sentences, basic vocabulary only, A2 level",
        1: "slightly harder than standard, more complex sentences, upper B1",
        2: "advanced B1, complex grammar structures, professional vocabulary",
        3: "B2 level, sophisticated legal drafting style, complex conditionals",
    }
    desc = difficulty_desc.get(difficulty_level, "standard A2-B1")
    prompt = f"""Create a grammar exercise about '{grammar_topic}' for a Kazakhstan corporate lawyer.
Difficulty: {desc}
Context: contract law, Kazakhstan Civil Code, legal English.
Format: 5 fill-in-the-blank or transformation sentences.
Write the task in English (instructions may include Russian hints).
Keep it under 200 words."""

    return _chat(prompt, max_tokens=400)
