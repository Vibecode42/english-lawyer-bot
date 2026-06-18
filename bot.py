"""
English Lawyer Bot — main entry point.
Telegram bot for daily legal English practice (A2-B1, Kazakhstan contract law).
"""

import asyncio
import logging
import json
from datetime import datetime

import pytz
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Bot
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from config import (
    TELEGRAM_BOT_TOKEN, TIMEZONE, DAILY_SEND_HOUR, DAILY_SEND_MINUTE, DIFFICULTY_LABELS
)
import database as db
from content import DAILY_CONTENT, WEEKLY_TEST_QUESTIONS, get_vocab_quiz_questions
from ai_service import check_answer, check_dictation, analyze_weekly_test, generate_adaptive_task
from audio_service import transcribe_voice, is_audio_available

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

TZ = pytz.timezone(TIMEZONE)


# ─── helpers ────────────────────────────────────────────────────────────────

def _esc(text: str) -> str:
    """Escape MarkdownV2 special characters."""
    special = r"\_*[]()~`>#+-=|{}.!"
    return "".join(f"\\{c}" if c in special else c for c in text)


async def _send(context: ContextTypes.DEFAULT_TYPE, chat_id: int, text: str, **kwargs):
    await context.bot.send_message(chat_id=chat_id, text=text, parse_mode="Markdown", **kwargs)


# ─── /start ─────────────────────────────────────────────────────────────────

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await db.register_user(user.id, user.username or "", user.first_name or "")
    await db.update_user_state(user.id, "idle")
    text = (
        f"👋 Привет, *{user.first_name}*!\n\n"
        "Я ваш персональный бот для изучения юридического английского. "
        "Каждый день в *7:00 (Алматы)* вы будете получать:\n\n"
        "📚 Словарь дня (≤10 слов)\n"
        "📝 Грамматическое задание\n"
        "📖 Текст для чтения\n"
        "🎙 Опция диктанта\n"
        "✅ Проверка ответов через AI\n\n"
        "На *6-й день* — недельный тест с анализом результатов.\n\n"
        "Уровень: *A2-B1 | Контрактное право РК*\n\n"
        "Команды:\n"
        "/today — получить задание прямо сейчас\n"
        "/vocabulary — мой словарь\n"
        "/progress — мой прогресс\n"
        "/settings — настройки\n"
        "/help — справка"
    )
    await _send(context, update.effective_chat.id, text)


# ─── /help ──────────────────────────────────────────────────────────────────

async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "📋 *Справка по боту*\n\n"
        "/start — приветствие и регистрация\n"
        "/today — получить сегодняшнее задание\n"
        "/vocabulary — просмотр всего словаря\n"
        "/progress — ваш прогресс и статистика\n"
        "/settings — настройки\n"
        "/help — эта справка\n\n"
        "*Форматы ответа:*\n"
        "• Текст — просто напишите ответ\n"
        f"• Аудио — отправьте голосовое сообщение {'✅' if is_audio_available() else '⚠️ (недоступно без OpenAI API)'}\n"
        "• После основного задания нажмите *Диктант*, чтобы переключиться в режим диктанта\n\n"
        "*Расписание:*\n"
        "Рассылка каждый день в 7:00 (Алматы).\n"
        "На 6-й день — недельный тест (10 вопросов).\n\n"
        "*Адаптация сложности:*\n"
        "8-10/10 → сложность ↑ | 5-7/10 → без изменений | 0-4/10 → сложность ↓"
    )
    await _send(context, update.effective_chat.id, text)


# ─── /settings ──────────────────────────────────────────────────────────────

async def cmd_settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = await db.get_user(update.effective_user.id)
    level = user["difficulty_level"] if user else 0
    label = DIFFICULTY_LABELS.get(level, "Стандартный")
    text = (
        f"⚙️ *Настройки*\n\n"
        f"Текущая сложность: *{label}* (уровень {level})\n"
        f"Рассылка: каждый день в *7:00 Asia/Almaty*\n\n"
        "Сложность адаптируется автоматически после каждого недельного теста."
    )
    await _send(context, update.effective_chat.id, text)


# ─── /vocabulary ────────────────────────────────────────────────────────────

async def cmd_vocabulary(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lines = ["📚 *Словарь по контрактному праву (недельный цикл)*\n"]
    for day_num in range(1, 7):
        content = DAILY_CONTENT[day_num]
        lines.append(f"*День {day_num} — {content['grammar_topic']}*")
        for word, translation, example in content["vocabulary"]:
            lines.append(f"• *{word}* — {translation}")
        lines.append("")
    await _send(context, update.effective_chat.id, "\n".join(lines))


# ─── /progress ──────────────────────────────────────────────────────────────

async def cmd_progress(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = await db.get_user(user_id)
    if not user:
        await _send(context, update.effective_chat.id, "Пожалуйста, запустите /start сначала.")
        return
    prog = await db.get_user_progress(user_id)
    level = user["difficulty_level"]
    avg_min = prog["avg_time_sec"] // 60 if prog["avg_time_sec"] else 0
    avg_sec = prog["avg_time_sec"] % 60 if prog["avg_time_sec"] else 0

    test_lines = ""
    for t in prog["recent_tests"]:
        test_lines += f"  • Неделя {t['week_number']}: {t['score']}/10\n"
    if not test_lines:
        test_lines = "  Тестов пока нет.\n"

    text = (
        f"📊 *Ваш прогресс*\n\n"
        f"Средний балл за задания: *{prog['avg_score']}/100*\n"
        f"Всего заданий выполнено: *{prog['total_tasks']}*\n"
        f"Среднее время сессии: *{avg_min}:{avg_sec:02d}* мин\n"
        f"Текущая сложность: *{DIFFICULTY_LABELS.get(level, level)}*\n"
        f"Текущий день цикла: *День {user['current_day']}* (Неделя {user['current_week']})\n\n"
        f"*Последние недельные тесты:*\n{test_lines}"
    )
    await _send(context, update.effective_chat.id, text)


# ─── /today — main lesson entry point ───────────────────────────────────────

async def cmd_today(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    await _send_daily_lesson(context, user_id, chat_id=update.effective_chat.id)


async def _send_daily_lesson(context, user_id: int, chat_id: int = None):
    if chat_id is None:
        chat_id = user_id

    user = await db.get_user(user_id)
    if not user:
        await context.bot.send_message(chat_id=chat_id, text="Пожалуйста, запустите /start сначала.")
        return

    day = user["current_day"]
    week = user["current_week"]
    difficulty = user["difficulty_level"]
    content = DAILY_CONTENT[day]

    session_id = await db.create_session(user_id, day, week, difficulty)
    await db.update_user_state(user_id, "session_started", {
        "session_id": session_id,
        "day": day,
        "week": week,
        "difficulty": difficulty,
        "session_start_ts": datetime.now().timestamp(),
    })

    # ── Day 6: weekly test ──
    if day == 6:
        await _send_weekly_test_start(context, user_id, chat_id, session_id, week, content)
        return

    # ── Step 1: Vocabulary quiz from yesterday ──
    yesterday_day = day - 1 if day > 1 else 6
    prev_content = DAILY_CONTENT[yesterday_day]
    quiz_qs = get_vocab_quiz_questions(prev_content, count=3)

    quiz_text = (
        f"🗓 *День {day} | Неделя {week}*\n"
        f"⏱ Расчётное время: ~30 мин\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"*📝 Шаг 1/4 — Проверка словаря (≈3 мин)*\n"
        f"Переведите слова с английского на русский:\n\n"
    )
    for i, q in enumerate(quiz_qs, 1):
        quiz_text += f"*{i}. {q['word']}*\n"
        for j, opt in enumerate(q["options"]):
            quiz_text += f"   {['A', 'B', 'C', 'D'][j]}) {opt}\n"
        quiz_text += "\n"
    quiz_text += "Ответьте одной строкой: например *1B 2A 3C*"

    await db.update_user_state(user_id, "vocab_quiz", {
        "session_id": session_id,
        "day": day,
        "week": week,
        "difficulty": difficulty,
        "quiz_questions": quiz_qs,
        "session_start_ts": datetime.now().timestamp(),
    })
    await context.bot.send_message(chat_id=chat_id, text=quiz_text, parse_mode="Markdown")


# ─── Vocabulary quiz answer ──────────────────────────────────────────────────

async def _handle_vocab_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE, state_data: dict):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    answer_text = update.message.text.strip().upper().replace(" ", "")

    quiz_qs = state_data["quiz_questions"]
    session_id = state_data["session_id"]
    day = state_data["day"]
    difficulty = state_data["difficulty"]

    # Parse answers like "1B2A3C" or "B A C"
    import re
    raw_answers = re.findall(r"[ABCD]", answer_text)
    score = 0
    result_lines = []
    for i, q in enumerate(quiz_qs):
        user_ans = raw_answers[i].upper() if i < len(raw_answers) else "?"
        correct = q["correct_letter"]
        ok = user_ans == correct
        if ok:
            score += 1
        result_lines.append(
            f"{'✅' if ok else '❌'} *{q['word']}* — {q['correct']}"
            + (f" (вы ответили: {user_ans})" if not ok else "")
        )

    feedback = (
        f"*Результат проверки словаря: {score}/{len(quiz_qs)}*\n\n"
        + "\n".join(result_lines)
    )
    await context.bot.send_message(chat_id=chat_id, text=feedback, parse_mode="Markdown")

    await asyncio.sleep(0.5)
    # ── Step 2: Vocabulary of the day ──
    content = DAILY_CONTENT[day]
    vocab_text = (
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"*📚 Шаг 2/4 — Словарь дня (≈2 мин)*\n"
        f"*Тема: {content['grammar_topic']}*\n\n"
    )
    for word, translation, example in content["vocabulary"]:
        vocab_text += f"• *{word}* — {translation}\n  _{example}_\n"
    vocab_text += "\nПрочитайте и запомните — завтра будет проверка! 📖"
    await context.bot.send_message(chat_id=chat_id, text=vocab_text, parse_mode="Markdown")

    await asyncio.sleep(0.5)
    # ── Step 3: Reading text ──
    reading_text = (
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"*📖 Шаг 3/4 — Чтение (≈5 мин)*\n\n"
        f"{content['reading_text']}\n\n"
        f"*❓ Вопрос:* {content['reading_question']}\n\n"
        f"Ответьте на вопрос текстом — AI проверит ваш ответ."
    )
    await context.bot.send_message(chat_id=chat_id, text=reading_text, parse_mode="Markdown")

    await db.update_user_state(user_id, "reading_task", {
        "session_id": session_id,
        "day": day,
        "difficulty": difficulty,
        "reading_question": content["reading_question"],
        "reading_text": content["reading_text"],
        "session_start_ts": state_data.get("session_start_ts", datetime.now().timestamp()),
    })


# ─── Reading task answer ─────────────────────────────────────────────────────

async def _handle_reading_task(update: Update, context: ContextTypes.DEFAULT_TYPE, state_data: dict):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    answer = update.message.text.strip()

    await context.bot.send_message(chat_id=chat_id, text="⏳ Проверяю ваш ответ...")

    task_text = f"Reading comprehension question: {state_data['reading_question']}"
    result = check_answer(task_text, answer, state_data["difficulty"])

    feedback_text = _format_feedback(result)
    await context.bot.send_message(chat_id=chat_id, text=feedback_text, parse_mode="Markdown")

    await db.save_task_response(
        user_id, state_data["session_id"], "reading",
        answer, json.dumps(result, ensure_ascii=False),
        result["grammar_score"], result["vocab_score"],
        result["relevance_score"], result["structure_score"],
    )

    await asyncio.sleep(0.5)
    # ── Step 4: Grammar task ──
    day = state_data["day"]
    content = DAILY_CONTENT[day]
    difficulty = state_data["difficulty"]

    if difficulty == 0:
        grammar_text = content["grammar_task"]
    else:
        grammar_text = generate_adaptive_task(day, difficulty, content["grammar_topic"])

    task_msg = (
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"*✏️ Шаг 4/4 — Основное задание (≈15 мин)*\n\n"
        f"{grammar_text}\n\n"
        f"Напишите ваши ответы — AI проверит каждый."
    )

    keyboard = [[InlineKeyboardButton("🎙 Режим диктанта", callback_data="start_dictation")]]
    await context.bot.send_message(
        chat_id=chat_id, text=task_msg, parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )

    await db.update_user_state(user_id, "main_task", {
        "session_id": state_data["session_id"],
        "day": day,
        "difficulty": difficulty,
        "grammar_task": grammar_text,
        "session_start_ts": state_data.get("session_start_ts", datetime.now().timestamp()),
    })


# ─── Main grammar task answer ────────────────────────────────────────────────

async def _handle_main_task(update: Update, context: ContextTypes.DEFAULT_TYPE, state_data: dict):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    answer = update.message.text.strip()

    await context.bot.send_message(chat_id=chat_id, text="⏳ Анализирую ваш ответ...")

    result = check_answer(state_data["grammar_task"], answer, state_data["difficulty"])
    feedback_text = _format_feedback(result)
    await context.bot.send_message(chat_id=chat_id, text=feedback_text, parse_mode="Markdown")

    time_spent = int(datetime.now().timestamp() - state_data.get("session_start_ts", datetime.now().timestamp()))

    await db.save_task_response(
        user_id, state_data["session_id"], "grammar",
        answer, json.dumps(result, ensure_ascii=False),
        result["grammar_score"], result["vocab_score"],
        result["relevance_score"], result["structure_score"],
    )

    await db.advance_user_day(user_id)

    summary = (
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🎉 *Сессия завершена!*\n\n"
        f"Итоговый балл за задание: *{result['total_score']}/100*\n"
        f"Время сессии: *~{time_spent // 60} мин*\n\n"
        f"До встречи завтра в 7:00! 🌅\n"
        f"Используйте /today для внеплановых занятий."
    )
    await context.bot.send_message(chat_id=chat_id, text=summary, parse_mode="Markdown")
    await db.update_user_state(user_id, "idle")


# ─── Dictation mode ──────────────────────────────────────────────────────────

async def callback_start_dictation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    chat_id = query.message.chat_id

    state, state_data = await db.get_user_state(user_id)
    day = state_data.get("day", 1)
    content = DAILY_CONTENT[day]
    phrase = content["dictation_phrase"]

    await context.bot.send_message(
        chat_id=chat_id,
        text=(
            f"🎙 *Режим диктанта*\n\n"
            f"Запомните и воспроизведите эту фразу (текстом или голосовым сообщением):\n\n"
            f"_{phrase}_\n\n"
            f"У вас 30 секунд, чтобы запомнить. Когда будете готовы — напишите или запишите фразу."
        ),
        parse_mode="Markdown",
    )

    await db.update_user_state(user_id, "dictation", {
        **state_data,
        "dictation_phrase": phrase,
    })


async def _handle_dictation(update: Update, context: ContextTypes.DEFAULT_TYPE, state_data: dict):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    answer = update.message.text.strip()
    original = state_data["dictation_phrase"]

    result = check_dictation(original, answer)
    accuracy = result.get("accuracy_percent", 0)

    missing = ", ".join(result.get("missing_words", [])) or "—"
    wrong = ", ".join(
        f"{w['original']}→{w['written']}" for w in result.get("wrong_words", [])
    ) or "—"

    feedback = (
        f"🎙 *Результат диктанта*\n\n"
        f"*Точность:* {accuracy}%\n"
        f"*Оригинал:* _{original}_\n\n"
        f"Пропущенные слова: {missing}\n"
        f"Ошибочные слова: {wrong}\n\n"
        f"💬 {result.get('feedback', '')}"
    )
    await context.bot.send_message(chat_id=chat_id, text=feedback, parse_mode="Markdown")

    # Return to main task state
    main_state_data = {k: v for k, v in state_data.items() if k != "dictation_phrase"}
    await db.update_user_state(user_id, "main_task", main_state_data)

    await context.bot.send_message(
        chat_id=chat_id,
        text="Теперь ответьте на основное грамматическое задание выше. ✏️",
    )


# ─── Weekly test ─────────────────────────────────────────────────────────────

async def _send_weekly_test_start(context, user_id: int, chat_id: int,
                                   session_id: int, week: int, content: dict):
    vocab_text = "📚 *Словарь дня (День 6)*\n\n"
    for word, translation, example in content["vocabulary"]:
        vocab_text += f"• *{word}* — {translation}\n  _{example}_\n"

    await context.bot.send_message(chat_id=chat_id, text=vocab_text, parse_mode="Markdown")
    await asyncio.sleep(0.5)

    q = WEEKLY_TEST_QUESTIONS[0]
    test_intro = (
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"📋 *НЕДЕЛЬНЫЙ ТЕСТ | Неделя {week}*\n"
        f"10 вопросов | Грамматика + Словарь\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"*Вопрос 1/10*\n{q['question']}\n\n"
    )
    for opt in q["options"]:
        test_intro += f"{opt}\n"
    test_intro += "\nОтветьте буквой: A, B, C или D"

    await context.bot.send_message(chat_id=chat_id, text=test_intro, parse_mode="Markdown")

    await db.update_user_state(user_id, "weekly_test", {
        "session_id": session_id,
        "week": week,
        "current_question": 0,
        "answers": [],
        "session_start_ts": datetime.now().timestamp(),
    })


async def _handle_weekly_test(update: Update, context: ContextTypes.DEFAULT_TYPE, state_data: dict):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    answer = update.message.text.strip().upper()

    if answer not in ["A", "B", "C", "D"]:
        await context.bot.send_message(
            chat_id=chat_id, text="Пожалуйста, ответьте одной буквой: A, B, C или D"
        )
        return

    current_q = state_data["current_question"]
    answers = state_data["answers"] + [answer]
    next_q = current_q + 1

    if next_q < len(WEEKLY_TEST_QUESTIONS):
        q = WEEKLY_TEST_QUESTIONS[next_q]
        text = f"*Вопрос {next_q + 1}/10*\n{q['question']}\n\n"
        for opt in q["options"]:
            text += f"{opt}\n"
        text += "\nОтветьте буквой: A, B, C или D"
        await context.bot.send_message(chat_id=chat_id, text=text, parse_mode="Markdown")
        await db.update_user_state(user_id, "weekly_test", {
            **state_data,
            "current_question": next_q,
            "answers": answers,
        })
    else:
        # Test complete — analyze
        await context.bot.send_message(chat_id=chat_id, text="⏳ Анализирую результаты теста...")
        analysis = analyze_weekly_test(WEEKLY_TEST_QUESTIONS, answers)

        score = analysis["score"]
        weak = ", ".join(analysis.get("weak_topics", [])) or "—"
        strong = ", ".join(analysis.get("strong_topics", [])) or "—"

        result_text = (
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"🏆 *Результаты недельного теста*\n\n"
            f"*Балл: {score}/10*\n\n"
            f"✅ Сильные темы: {strong}\n"
            f"⚠️ Слабые темы: {weak}\n\n"
            f"📌 *Фокус следующей недели:*\n{analysis.get('next_week_focus', '')}\n\n"
            f"💬 *Обратная связь:*\n{analysis.get('overall_feedback', '')}"
        )
        await context.bot.send_message(chat_id=chat_id, text=result_text, parse_mode="Markdown")

        new_level = await db.update_difficulty(user_id, score)
        if new_level is not None:
            user = await db.get_user(user_id)
            old_level = user["difficulty_level"] if user else 0
            if new_level != old_level:
                level_msg = (
                    f"📈 Уровень сложности изменён: *{DIFFICULTY_LABELS.get(new_level, new_level)}*"
                    if new_level > old_level
                    else f"📉 Уровень сложности скорректирован: *{DIFFICULTY_LABELS.get(new_level, new_level)}*"
                )
                await context.bot.send_message(chat_id=chat_id, text=level_msg, parse_mode="Markdown")

        await db.save_weekly_test(
            user_id, state_data["week"], score,
            analysis.get("weak_topics", []),
            analysis.get("strong_topics", []),
            analysis.get("next_week_focus", ""),
        )
        await db.advance_user_day(user_id)
        await db.update_user_state(user_id, "idle")


# ─── Audio / voice message handler ──────────────────────────────────────────

async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id

    if not is_audio_available():
        await context.bot.send_message(
            chat_id=chat_id,
            text="⚠️ Проверка аудио недоступна (нет ключа OpenAI). Пожалуйста, ответьте текстом.",
        )
        return

    await context.bot.send_message(chat_id=chat_id, text="🎙 Распознаю голосовое сообщение...")
    voice_file = await update.message.voice.get_file()
    file_bytes = await voice_file.download_as_bytearray()
    transcribed = await transcribe_voice(bytes(file_bytes), "ogg")

    if not transcribed:
        await context.bot.send_message(
            chat_id=chat_id, text="❌ Не удалось распознать аудио. Пожалуйста, ответьте текстом."
        )
        return

    await context.bot.send_message(
        chat_id=chat_id, text=f"🗣 Распознан текст: _{transcribed}_", parse_mode="Markdown"
    )

    # Treat transcribed text as a regular text answer
    update.message.text = transcribed
    await handle_text(update, context)


# ─── Text message router ─────────────────────────────────────────────────────

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    user_id = update.effective_user.id
    state, state_data = await db.get_user_state(user_id)

    if state == "vocab_quiz":
        await _handle_vocab_quiz(update, context, state_data)
    elif state == "reading_task":
        await _handle_reading_task(update, context, state_data)
    elif state == "main_task":
        await _handle_main_task(update, context, state_data)
    elif state == "dictation":
        await _handle_dictation(update, context, state_data)
    elif state == "weekly_test":
        await _handle_weekly_test(update, context, state_data)
    else:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="Используйте /today чтобы начать сегодняшнее занятие, или /help для справки.",
        )


# ─── Feedback formatter ───────────────────────────────────────────────────────

def _format_feedback(result: dict) -> str:
    corrections = "\n".join(f"  • {c}" for c in result.get("corrections", [])) or "  —"
    positives = "\n".join(f"  • {p}" for p in result.get("positives", [])) or "  —"
    recommendations = "\n".join(f"  • {r}" for r in result.get("recommendations", [])) or "  —"
    return (
        f"✅ *Проверка ответа*\n\n"
        f"*Баллы:*\n"
        f"  Грамматика: {result.get('grammar_score', 0)}/30\n"
        f"  Словарный запас: {result.get('vocab_score', 0)}/30\n"
        f"  Релевантность: {result.get('relevance_score', 0)}/20\n"
        f"  Структура: {result.get('structure_score', 0)}/20\n"
        f"  *Итого: {result.get('total_score', 0)}/100*\n\n"
        f"❌ *Исправления:*\n{corrections}\n\n"
        f"💪 *Что хорошо:*\n{positives}\n\n"
        f"📌 *Рекомендации:*\n{recommendations}\n\n"
        f"💬 {result.get('summary', '')}"
    )


# ─── Scheduler ───────────────────────────────────────────────────────────────

async def scheduled_daily_send(bot: Bot):
    logger.info("Running scheduled daily send...")
    user_ids = await db.get_all_active_users()
    from telegram.ext import ContextTypes

    class FakeContext:
        def __init__(self, b):
            self.bot = b

    fake_ctx = FakeContext(bot)
    for uid in user_ids:
        try:
            await _send_daily_lesson(fake_ctx, uid)
        except Exception as e:
            logger.error(f"Failed to send daily lesson to {uid}: {e}")


# ─── Main ─────────────────────────────────────────────────────────────────────

async def main():
    await db.init_db()

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("today", cmd_today))
    app.add_handler(CommandHandler("vocabulary", cmd_vocabulary))
    app.add_handler(CommandHandler("progress", cmd_progress))
    app.add_handler(CommandHandler("settings", cmd_settings))
    app.add_handler(CallbackQueryHandler(callback_start_dictation, pattern="^start_dictation$"))
    app.add_handler(MessageHandler(filters.VOICE, handle_voice))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    scheduler = AsyncIOScheduler(timezone=pytz.timezone(TIMEZONE))
    scheduler.add_job(
        lambda: asyncio.create_task(scheduled_daily_send(app.bot)),
        CronTrigger(hour=DAILY_SEND_HOUR, minute=DAILY_SEND_MINUTE, timezone=pytz.timezone(TIMEZONE)),
        id="daily_lesson",
        replace_existing=True,
    )
    scheduler.start()
    logger.info(f"Scheduler started. Daily send at {DAILY_SEND_HOUR:02d}:{DAILY_SEND_MINUTE:02d} {TIMEZONE}")

    logger.info("Bot is running...")
    await app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    asyncio.run(main())
