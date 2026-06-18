"""
English Lawyer Bot — Web application (Flask).
Daily legal English practice (A2-B1, Kazakhstan contract law) in the browser.

Reuses the shared content/AI logic:
  - content.py    : 6-day content cycle, weekly test, vocab quizzes
  - ai_service.py : Claude-powered answer checking, dictation, weekly analysis

Run:  python app.py   →   open http://127.0.0.1:5000
"""

import os
import secrets
import tempfile
from datetime import datetime

from flask import Flask, render_template, request, jsonify, session

import web_db as db
from config import DIFFICULTY_LABELS, OPENAI_API_KEY
from content import DAILY_CONTENT, WEEKLY_TEST_QUESTIONS, get_vocab_quiz_questions
from ai_service import check_answer, check_dictation, analyze_weekly_test, generate_adaptive_task

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET", secrets.token_hex(16))

db.init_db()

AUDIO_AVAILABLE = bool(OPENAI_API_KEY)


# ─── helpers ────────────────────────────────────────────────────────────────

def _current_user_id() -> int:
    """Get or create the user bound to this browser session."""
    uid = session.get("user_id")
    if uid and db.get_user(uid):
        return uid
    uid = db.create_user()
    session["user_id"] = uid
    return uid


def _response(blocks, await_spec):
    return jsonify({"blocks": blocks, "await": await_spec})


def _vocab_block(day: int, step_label: str) -> dict:
    content = DAILY_CONTENT[day]
    return {
        "type": "vocab",
        "title": f"{step_label} Словарь дня — {content['grammar_topic']}",
        "words": [
            {"word": w, "translation": t, "example": e}
            for (w, t, e) in content["vocabulary"]
        ],
    }


def _feedback_block(result: dict) -> dict:
    return {
        "type": "feedback",
        "scores": {
            "grammar": result.get("grammar_score", 0),
            "vocab": result.get("vocab_score", 0),
            "relevance": result.get("relevance_score", 0),
            "structure": result.get("structure_score", 0),
            "total": result.get("total_score", 0),
        },
        "corrections": result.get("corrections", []),
        "positives": result.get("positives", []),
        "recommendations": result.get("recommendations", []),
        "summary": result.get("summary", ""),
    }


# ─── routes: pages & meta ────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/init", methods=["POST"])
def api_init():
    uid = _current_user_id()
    user = db.get_user(uid)
    return jsonify({
        "first_name": user["first_name"],
        "day": user["current_day"],
        "week": user["current_week"],
        "difficulty": user["difficulty_level"],
        "difficulty_label": DIFFICULTY_LABELS.get(user["difficulty_level"], "Стандартный"),
        "audio_available": AUDIO_AVAILABLE,
        "in_progress": user["state"] != "idle",
    })


@app.route("/api/vocabulary")
def api_vocabulary():
    days = []
    for day_num in range(1, 7):
        content = DAILY_CONTENT[day_num]
        days.append({
            "day": day_num,
            "topic": content["grammar_topic"],
            "words": [
                {"word": w, "translation": t, "example": e}
                for (w, t, e) in content["vocabulary"]
            ],
        })
    return jsonify({"days": days})


@app.route("/api/progress")
def api_progress():
    uid = _current_user_id()
    user = db.get_user(uid)
    prog = db.get_progress(uid)
    return jsonify({
        "avg_score": prog["avg_score"],
        "total_tasks": prog["total_tasks"],
        "avg_time_sec": prog["avg_time_sec"],
        "recent_tests": prog["recent_tests"],
        "difficulty_label": DIFFICULTY_LABELS.get(user["difficulty_level"], "Стандартный"),
        "current_day": user["current_day"],
        "current_week": user["current_week"],
    })


# ─── routes: lesson flow ─────────────────────────────────────────────────────

@app.route("/api/lesson/start", methods=["POST"])
def api_lesson_start():
    uid = _current_user_id()
    user = db.get_user(uid)
    day, week, difficulty = user["current_day"], user["current_week"], user["difficulty_level"]

    session_id = db.create_session(uid, day, week, difficulty)
    base_state = {
        "session_id": session_id,
        "day": day,
        "week": week,
        "difficulty": difficulty,
        "session_start_ts": datetime.now().timestamp(),
    }

    # ── Day 6: weekly test ──
    if day == 6:
        content = DAILY_CONTENT[6]
        blocks = [
            _vocab_block(6, "📚"),
            {
                "type": "info",
                "title": f"📋 Недельный тест — Неделя {week}",
                "text": "10 вопросов: грамматика и словарь за неделю. Отвечайте, выбирая вариант A, B, C или D.",
            },
            _weekly_question_block(0),
        ]
        db.update_state(uid, "weekly_test", {**base_state, "current_question": 0, "answers": []})
        return _response(blocks, {"type": "weekly_choice"})

    # ── Days 1-5: vocab quiz from previous day ──
    prev_day = day - 1 if day > 1 else 6
    quiz_qs = get_vocab_quiz_questions(DAILY_CONTENT[prev_day], count=3)
    blocks = [
        {
            "type": "info",
            "title": f"🗓 День {day} · Неделя {week}",
            "text": "Расчётное время занятия: ~30 минут. Поехали! Сначала — проверка вчерашних слов.",
        },
        {
            "type": "vocab_quiz",
            "title": "📝 Шаг 1/4 · Проверка словаря (≈3 мин)",
            "questions": [
                {"word": q["word"], "options": q["options"]} for q in quiz_qs
            ],
        },
    ]
    db.update_state(uid, "vocab_quiz", {**base_state, "quiz_questions": quiz_qs})
    return _response(blocks, {"type": "vocab_quiz", "count": len(quiz_qs)})


@app.route("/api/lesson/answer", methods=["POST"])
def api_lesson_answer():
    uid = _current_user_id()
    state, sd = db.get_state(uid)
    answer = request.json.get("answer")

    if state == "vocab_quiz":
        return _handle_vocab_quiz(uid, sd, answer)
    if state == "reading_task":
        return _handle_reading(uid, sd, answer)
    if state == "main_task":
        return _handle_main_task(uid, sd, answer)
    if state == "dictation":
        return _handle_dictation(uid, sd, answer)
    if state == "weekly_test":
        return _handle_weekly(uid, sd, answer)

    return _response(
        [{"type": "info", "title": "Занятие не активно",
          "text": "Нажмите «Начать занятие», чтобы получить сегодняшнее задание."}],
        {"type": "none", "actions": [{"label": "На главную", "action": "home"}]},
    )


def _handle_vocab_quiz(uid, sd, answer):
    quiz_qs = sd["quiz_questions"]
    letters = answer if isinstance(answer, list) else []
    score = 0
    items = []
    for i, q in enumerate(quiz_qs):
        user_letter = (letters[i] if i < len(letters) else "?").upper()
        ok = user_letter == q["correct_letter"]
        if ok:
            score += 1
        items.append({
            "word": q["word"],
            "translation": q["correct"],
            "user": user_letter,
            "ok": ok,
        })

    day = sd["day"]
    content = DAILY_CONTENT[day]
    blocks = [
        {"type": "quiz_result", "score": score, "total": len(quiz_qs), "items": items},
        _vocab_block(day, "📚 Шаг 2/4 ·"),
        {
            "type": "reading",
            "title": "📖 Шаг 3/4 · Чтение (≈5 мин)",
            "text": content["reading_text"].replace("📖 *Текст для чтения*\n\n", ""),
            "question": content["reading_question"],
        },
    ]
    db.update_state(uid, "reading_task", {
        **sd,
        "reading_question": content["reading_question"],
    })
    return _response(blocks, {
        "type": "text",
        "placeholder": "Напишите ответ на вопрос по тексту…",
        "allow_audio": AUDIO_AVAILABLE,
    })


def _handle_reading(uid, sd, answer):
    answer = (answer or "").strip()
    task_text = f"Reading comprehension question: {sd['reading_question']}"
    result = check_answer(task_text, answer, sd["difficulty"])
    db.save_task_response(
        uid, sd["session_id"], "reading", answer, _json(result),
        result["grammar_score"], result["vocab_score"],
        result["relevance_score"], result["structure_score"],
    )

    day = sd["day"]
    content = DAILY_CONTENT[day]
    if sd["difficulty"] == 0:
        grammar_text = content["grammar_task"]
    else:
        try:
            grammar_text = generate_adaptive_task(day, sd["difficulty"], content["grammar_topic"])
        except Exception:
            grammar_text = content["grammar_task"]

    blocks = [
        _feedback_block(result),
        {"type": "task", "title": "✏️ Шаг 4/4 · Основное задание (≈15 мин)", "text": grammar_text},
    ]
    db.update_state(uid, "main_task", {**sd, "grammar_task": grammar_text})
    return _response(blocks, {
        "type": "text",
        "placeholder": "Введите ваши ответы на задание…",
        "allow_audio": AUDIO_AVAILABLE,
        "allow_dictation": True,
    })


def _handle_main_task(uid, sd, answer):
    answer = (answer or "").strip()
    result = check_answer(sd["grammar_task"], answer, sd["difficulty"])
    db.save_task_response(
        uid, sd["session_id"], "grammar", answer, _json(result),
        result["grammar_score"], result["vocab_score"],
        result["relevance_score"], result["structure_score"],
    )

    time_spent = int(datetime.now().timestamp() - sd.get("session_start_ts", datetime.now().timestamp()))
    db.complete_session(sd["session_id"], time_spent)
    db.advance_day(uid)
    db.update_state(uid, "idle")

    blocks = [
        _feedback_block(result),
        {
            "type": "complete",
            "title": "🎉 Занятие завершено!",
            "score": result.get("total_score", 0),
            "time_min": max(1, time_spent // 60),
            "text": "Отличная работа! Новый урок будет доступен завтра. Возвращайтесь — слова из сегодняшнего словаря проверим в начале следующего занятия.",
        },
    ]
    return _response(blocks, {"type": "none", "actions": [{"label": "На главную", "action": "home"}]})


# ─── dictation ───────────────────────────────────────────────────────────────

@app.route("/api/dictation/start", methods=["POST"])
def api_dictation_start():
    uid = _current_user_id()
    state, sd = db.get_state(uid)
    if state not in ("main_task", "dictation"):
        return _response(
            [{"type": "info", "title": "Диктант недоступен",
              "text": "Режим диктанта доступен во время основного задания."}],
            {"type": "none", "actions": []},
        )
    phrase = DAILY_CONTENT[sd["day"]]["dictation_phrase"]
    db.update_state(uid, "dictation", {**sd, "dictation_phrase": phrase, "return_state": "main_task"})
    blocks = [{
        "type": "dictation_prompt",
        "title": "🎙 Режим диктанта",
        "phrase": phrase,
        "seconds": 30,
        "text": "Запомните фразу, затем воспроизведите её по памяти — текстом или голосом.",
    }]
    return _response(blocks, {
        "type": "text",
        "placeholder": "Воспроизведите фразу по памяти…",
        "allow_audio": AUDIO_AVAILABLE,
    })


def _handle_dictation(uid, sd, answer):
    answer = (answer or "").strip()
    original = sd["dictation_phrase"]
    result = check_dictation(original, answer)
    blocks = [
        {
            "type": "dictation_result",
            "accuracy": result.get("accuracy_percent", 0),
            "original": original,
            "missing": result.get("missing_words", []),
            "wrong": result.get("wrong_words", []),
            "feedback": result.get("feedback", ""),
        },
        {
            "type": "info",
            "title": "Возвращаемся к заданию",
            "text": "Теперь введите ваши ответы на основное грамматическое задание.",
        },
    ]
    main_sd = {k: v for k, v in sd.items() if k not in ("dictation_phrase", "return_state")}
    db.update_state(uid, "main_task", main_sd)
    return _response(blocks, {
        "type": "text",
        "placeholder": "Введите ваши ответы на задание…",
        "allow_audio": AUDIO_AVAILABLE,
        "allow_dictation": True,
    })


# ─── weekly test ─────────────────────────────────────────────────────────────

def _weekly_question_block(index: int) -> dict:
    q = WEEKLY_TEST_QUESTIONS[index]
    return {
        "type": "weekly_question",
        "index": index + 1,
        "total": len(WEEKLY_TEST_QUESTIONS),
        "question": q["question"],
        "options": q["options"],
    }


def _handle_weekly(uid, sd, answer):
    letter = (answer or "").strip().upper()
    if letter not in ("A", "B", "C", "D"):
        return _response(
            [{"type": "info", "title": "Выберите вариант", "text": "Пожалуйста, выберите A, B, C или D."}],
            {"type": "weekly_choice"},
        )

    answers = sd["answers"] + [letter]
    next_q = sd["current_question"] + 1

    if next_q < len(WEEKLY_TEST_QUESTIONS):
        db.update_state(uid, "weekly_test", {**sd, "current_question": next_q, "answers": answers})
        return _response([_weekly_question_block(next_q)], {"type": "weekly_choice"})

    # Test complete → analyze
    analysis = analyze_weekly_test(WEEKLY_TEST_QUESTIONS, answers)
    score = analysis["score"]
    old_level, new_level = db.update_difficulty(uid, score)

    if new_level > old_level:
        change = f"📈 Сложность повышена: {DIFFICULTY_LABELS.get(new_level)}"
    elif new_level < old_level:
        change = f"📉 Сложность снижена: {DIFFICULTY_LABELS.get(new_level)}"
    else:
        change = f"➡️ Сложность без изменений: {DIFFICULTY_LABELS.get(new_level)}"

    db.save_weekly_test(
        uid, sd["week"], score,
        analysis.get("weak_topics", []),
        analysis.get("strong_topics", []),
        analysis.get("next_week_focus", ""),
    )
    time_spent = int(datetime.now().timestamp() - sd.get("session_start_ts", datetime.now().timestamp()))
    db.complete_session(sd["session_id"], time_spent)
    db.advance_day(uid)
    db.update_state(uid, "idle")

    blocks = [{
        "type": "weekly_result",
        "score": score,
        "total": len(WEEKLY_TEST_QUESTIONS),
        "weak": analysis.get("weak_topics", []),
        "strong": analysis.get("strong_topics", []),
        "next_focus": analysis.get("next_week_focus", ""),
        "feedback": analysis.get("overall_feedback", ""),
        "difficulty_change": change,
    }]
    return _response(blocks, {"type": "none", "actions": [{"label": "На главную", "action": "home"}]})


# ─── audio transcription (optional) ──────────────────────────────────────────

@app.route("/api/transcribe", methods=["POST"])
def api_transcribe():
    if not AUDIO_AVAILABLE:
        return jsonify({"error": "Аудио недоступно (нет ключа OpenAI)."}), 400
    if "audio" not in request.files:
        return jsonify({"error": "Файл не получен."}), 400

    audio = request.files["audio"]
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        suffix = ".webm"
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            audio.save(tmp.name)
            tmp_path = tmp.name
        try:
            with open(tmp_path, "rb") as f:
                transcript = client.audio.transcriptions.create(
                    model="whisper-1", file=f, language="en"
                )
            return jsonify({"text": transcript.text})
        finally:
            os.unlink(tmp_path)
    except Exception as e:
        return jsonify({"error": f"Ошибка распознавания: {str(e)[:80]}"}), 500


def _json(obj) -> str:
    import json
    return json.dumps(obj, ensure_ascii=False)


if __name__ == "__main__":
    print("=" * 50)
    print("  English Lawyer Bot — Web")
    print("  Открой:  http://127.0.0.1:5000")
    print(f"  Аудио (Whisper): {'включено' if AUDIO_AVAILABLE else 'выключено'}")
    print("=" * 50)
    app.run(host="0.0.0.0", port=5000, debug=False)
