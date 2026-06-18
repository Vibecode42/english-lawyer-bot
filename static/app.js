// ─── English Lawyer Bot — client ─────────────────────────────────────────────

let STATE = { audio_available: false };

const $ = (sel) => document.querySelector(sel);
const el = (tag, cls, html) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html !== undefined) e.innerHTML = html;
    return e;
};
const esc = (s) => (s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

async function api(url, opts = {}) {
    const res = await fetch(url, {
        method: opts.method || "GET",
        headers: { "Content-Type": "application/json" },
        body: opts.body ? JSON.stringify(opts.body) : undefined,
    });
    return res.json();
}

function toast(msg) {
    const t = $("#toast");
    t.textContent = msg;
    t.classList.remove("hidden");
    setTimeout(() => t.classList.add("hidden"), 2600);
}

// ─── Navigation ──────────────────────────────────────────────────────────────

function showScreen(name) {
    document.querySelectorAll(".screen").forEach((s) => s.classList.remove("active"));
    document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
    $("#screen-" + name).classList.add("active");
    const btn = document.querySelector(`.nav-btn[data-screen="${name}"]`);
    if (btn) btn.classList.add("active");
    if (name === "vocabulary") loadVocabulary();
    if (name === "progress") loadProgress();
}

document.querySelectorAll(".nav-btn").forEach((b) => {
    b.addEventListener("click", () => showScreen(b.dataset.screen));
});

// ─── Init ────────────────────────────────────────────────────────────────────

async function init() {
    const data = await api("/api/init", { method: "POST" });
    STATE = data;
    $("#stat-day").textContent = "День " + data.day;
    $("#stat-week").textContent = data.week;
    $("#stat-diff").textContent = data.difficulty_label.split(" ")[0];
    if (data.first_name && data.first_name !== "Юрист") {
        $("#hero-name").textContent = ", " + data.first_name;
    }
    $("#audio-note").textContent = data.audio_available
        ? "🎙 Доступны ответы голосом и аудио-диктант."
        : "ℹ️ Аудио-ответы выключены (нет ключа OpenAI) — доступны все текстовые форматы.";
}

// ─── Lesson flow ─────────────────────────────────────────────────────────────

async function startLesson() {
    showScreen("lesson");
    $("#lesson-empty").classList.add("hidden");
    $("#lesson-feed").innerHTML = "";
    $("#input-area").classList.add("hidden");
    const loader = el("div", "block", '<span class="spinner"></span> Готовлю занятие…');
    $("#lesson-feed").appendChild(loader);
    const data = await api("/api/lesson/start", { method: "POST" });
    loader.remove();
    renderResponse(data);
}

async function submitAnswer(answer) {
    setInputBusy(true);
    const loader = el("div", "block", '<span class="spinner"></span> Проверяю…');
    $("#lesson-feed").appendChild(loader);
    scrollFeed();
    const data = await api("/api/lesson/answer", { method: "POST", body: { answer } });
    loader.remove();
    renderResponse(data);
}

async function startDictation() {
    const data = await api("/api/dictation/start", { method: "POST" });
    renderResponse(data);
}

function renderResponse(data) {
    (data.blocks || []).forEach((b) => $("#lesson-feed").appendChild(renderBlock(b)));
    renderInput(data.await || { type: "none" });
    scrollFeed();
}

function scrollFeed() {
    window.scrollTo({ top: document.body.scrollHeight, behavior: "smooth" });
}

// ─── Block renderers ─────────────────────────────────────────────────────────

function renderBlock(b) {
    switch (b.type) {
        case "info": return blkInfo(b);
        case "vocab": return blkVocab(b);
        case "vocab_quiz": return blkVocabQuiz(b);
        case "reading": return blkReading(b);
        case "task": return blkTask(b);
        case "feedback": return blkFeedback(b);
        case "quiz_result": return blkQuizResult(b);
        case "dictation_prompt": return blkDictationPrompt(b);
        case "dictation_result": return blkDictationResult(b);
        case "weekly_question": return blkWeeklyQuestion(b);
        case "weekly_result": return blkWeeklyResult(b);
        case "complete": return blkComplete(b);
        default: return el("div", "block", esc(JSON.stringify(b)));
    }
}

function blkInfo(b) {
    const d = el("div", "block");
    d.appendChild(el("div", "block-title", esc(b.title)));
    d.appendChild(el("div", "block-text", esc(b.text)));
    return d;
}

function blkVocab(b) {
    const d = el("div", "block");
    d.appendChild(el("div", "block-title", esc(b.title)));
    const list = el("div", "vocab-list");
    b.words.forEach((w) => {
        const item = el("div", "vocab-item");
        item.appendChild(el("div", "", `<span class="vocab-word">${esc(w.word)}</span> — <span class="vocab-tr">${esc(w.translation)}</span>`));
        item.appendChild(el("div", "vocab-ex", esc(w.example)));
        list.appendChild(item);
    });
    d.appendChild(list);
    return d;
}

function blkVocabQuiz(b) {
    const d = el("div", "block");
    d.dataset.quiz = "1";
    d.appendChild(el("div", "block-title", esc(b.title)));
    b.questions.forEach((q, qi) => {
        const wrap = el("div", "quiz-q");
        wrap.appendChild(el("div", "quiz-q-word", `${qi + 1}. ${esc(q.word)}`));
        const opts = el("div", "quiz-opts");
        q.options.forEach((opt, oi) => {
            const letter = "ABCD"[oi];
            const lbl = el("label", "quiz-opt");
            lbl.innerHTML = `<input type="radio" name="q${qi}" value="${letter}"><span>${letter}) ${esc(opt)}</span>`;
            lbl.addEventListener("click", () => {
                wrap.querySelectorAll(".quiz-opt").forEach((o) => o.classList.remove("sel"));
                lbl.classList.add("sel");
            });
            opts.appendChild(lbl);
        });
        wrap.appendChild(opts);
        d.appendChild(wrap);
    });
    return d;
}

function blkReading(b) {
    const d = el("div", "block");
    d.appendChild(el("div", "block-title", esc(b.title)));
    d.appendChild(el("div", "reading-text", esc(b.text)));
    d.appendChild(el("div", "reading-q", "❓ " + esc(b.question)));
    return d;
}

function blkTask(b) {
    const d = el("div", "block");
    d.appendChild(el("div", "block-title", esc(b.title)));
    d.appendChild(el("div", "block-text", esc(b.text)));
    return d;
}

function blkFeedback(b) {
    const d = el("div", "block");
    d.appendChild(el("div", "block-title", "✅ Проверка ответа"));
    const s = b.scores;
    const pills = el("div", "fb-scores");
    pills.innerHTML =
        `<span class="score-pill">Грамматика <b>${s.grammar}/30</b></span>` +
        `<span class="score-pill">Словарь <b>${s.vocab}/30</b></span>` +
        `<span class="score-pill">Релевантность <b>${s.relevance}/20</b></span>` +
        `<span class="score-pill">Структура <b>${s.structure}/20</b></span>` +
        `<span class="score-pill score-total">Итого <b>${s.total}/100</b></span>`;
    d.appendChild(pills);
    if (b.corrections?.length) d.appendChild(fbSection("❌ Исправления", b.corrections, "fb-corrections"));
    if (b.positives?.length) d.appendChild(fbSection("💪 Что хорошо", b.positives, "fb-positives"));
    if (b.recommendations?.length) d.appendChild(fbSection("📌 Рекомендации", b.recommendations, "fb-recommend"));
    if (b.summary) d.appendChild(el("div", "fb-summary", "💬 " + esc(b.summary)));
    return d;
}

function fbSection(title, items, cls) {
    const sec = el("div", "fb-section");
    sec.appendChild(el("h4", "", esc(title)));
    const ul = el("ul", "fb-list " + cls);
    items.forEach((i) => ul.appendChild(el("li", "", esc(i))));
    sec.appendChild(ul);
    return sec;
}

function blkQuizResult(b) {
    const d = el("div", "block");
    d.appendChild(el("div", "qr-head", `Проверка словаря: ${b.score}/${b.total}`));
    b.items.forEach((it) => {
        const row = el("div", "qr-item");
        const mark = it.ok ? '<span class="qr-ok">✓</span>' : '<span class="qr-bad">✕</span>';
        const extra = it.ok ? "" : ` <span class="qr-bad">(вы: ${esc(it.user)})</span>`;
        row.innerHTML = `${mark} <b>${esc(it.word)}</b> — ${esc(it.translation)}${extra}`;
        d.appendChild(row);
    });
    return d;
}

function blkDictationPrompt(b) {
    const d = el("div", "block");
    d.appendChild(el("div", "block-title", esc(b.title)));
    d.appendChild(el("div", "block-text", esc(b.text)));
    const phrase = el("div", "dictation-phrase", esc(b.phrase));
    d.appendChild(phrase);
    const timer = el("div", "dictation-timer", `⏳ Спрячу фразу через ${b.seconds} сек…`);
    d.appendChild(timer);
    let left = b.seconds;
    const iv = setInterval(() => {
        left--;
        if (left <= 0) {
            clearInterval(iv);
            phrase.textContent = "• • • • • • •";
            timer.textContent = "Воспроизведите фразу по памяти ниже 👇";
        } else {
            timer.textContent = `⏳ Спрячу фразу через ${left} сек…`;
        }
    }, 1000);
    return d;
}

function blkDictationResult(b) {
    const d = el("div", "block");
    d.appendChild(el("div", "block-title", "🎙 Результат диктанта"));
    d.appendChild(el("div", "", `<b>Точность: ${b.accuracy}%</b>`));
    const bar = el("div", "accuracy-bar");
    bar.appendChild(el("div", "accuracy-fill")).style.width = b.accuracy + "%";
    d.appendChild(bar);
    d.appendChild(el("div", "block-text", "Оригинал: " + esc(b.original)));
    if (b.missing?.length) d.appendChild(el("div", "fb-section", "Пропущено: " + esc(b.missing.join(", "))));
    if (b.wrong?.length) {
        const w = b.wrong.map((x) => `${esc(x.original)}→${esc(x.written)}`).join(", ");
        d.appendChild(el("div", "fb-section", "Ошибки: " + w));
    }
    if (b.feedback) d.appendChild(el("div", "fb-summary", "💬 " + esc(b.feedback)));
    return d;
}

function blkWeeklyQuestion(b) {
    const d = el("div", "block");
    d.appendChild(el("div", "weekly-progress", `Вопрос ${b.index} из ${b.total}`));
    d.appendChild(el("div", "weekly-q", esc(b.question)));
    const grid = el("div", "choice-grid");
    b.options.forEach((opt, oi) => {
        const letter = "ABCD"[oi];
        const btn = el("button", "choice-btn", esc(opt));
        btn.addEventListener("click", () => {
            grid.querySelectorAll("button").forEach((x) => (x.disabled = true));
            btn.style.borderColor = "var(--gold)";
            submitAnswer(letter);
        });
        grid.appendChild(btn);
    });
    d.appendChild(grid);
    return d;
}

function blkWeeklyResult(b) {
    const d = el("div", "block weekly-result");
    d.appendChild(el("div", "big", "🏆"));
    d.appendChild(el("div", "complete-score", `${b.score}/${b.total}`));
    if (b.strong?.length) {
        const s = el("div", "fb-section");
        s.innerHTML = "<h4>Сильные темы</h4>" + b.strong.map((t) => `<span class="tag tag-strong">${esc(t)}</span>`).join("");
        d.appendChild(s);
    }
    if (b.weak?.length) {
        const w = el("div", "fb-section");
        w.innerHTML = "<h4>Слабые темы</h4>" + b.weak.map((t) => `<span class="tag tag-weak">${esc(t)}</span>`).join("");
        d.appendChild(w);
    }
    if (b.next_focus) d.appendChild(el("div", "fb-section", "<h4>📌 Фокус следующей недели</h4>" + esc(b.next_focus)));
    if (b.feedback) d.appendChild(el("div", "fb-summary", "💬 " + esc(b.feedback)));
    d.appendChild(el("div", "fb-section", `<b>${esc(b.difficulty_change)}</b>`));
    return d;
}

function blkComplete(b) {
    const d = el("div", "block complete-card");
    d.appendChild(el("div", "big", "🎉"));
    d.appendChild(el("div", "block-title", esc(b.title)));
    d.appendChild(el("div", "complete-score", `${b.score}/100`));
    d.appendChild(el("div", "block-text", `Время занятия: ~${b.time_min} мин`));
    d.appendChild(el("div", "fb-summary", esc(b.text)));
    return d;
}

// ─── Input area ──────────────────────────────────────────────────────────────

let currentAwait = { type: "none" };

function renderInput(spec) {
    currentAwait = spec;
    const area = $("#input-area");
    area.innerHTML = "";
    area.classList.remove("hidden");

    if (spec.type === "none") {
        if (spec.actions?.length) {
            spec.actions.forEach((a) => {
                const btn = el("button", "btn btn-primary", esc(a.label));
                btn.addEventListener("click", () => { if (a.action === "home") { showScreen("home"); init(); } });
                area.appendChild(btn);
            });
        } else {
            area.classList.add("hidden");
        }
        return;
    }

    if (spec.type === "weekly_choice") {
        area.classList.add("hidden"); // answered via question buttons
        return;
    }

    if (spec.type === "vocab_quiz") {
        const btn = el("button", "btn btn-primary", "Проверить ответы");
        btn.addEventListener("click", () => {
            const quizBlock = [...document.querySelectorAll('[data-quiz="1"]')].pop();
            const answers = [];
            for (let i = 0; i < spec.count; i++) {
                const sel = quizBlock.querySelector(`input[name="q${i}"]:checked`);
                answers.push(sel ? sel.value : "?");
            }
            if (answers.includes("?")) { toast("Ответьте на все вопросы"); return; }
            quizBlock.querySelectorAll("input").forEach((x) => (x.disabled = true));
            submitAnswer(answers);
        });
        area.appendChild(btn);
        return;
    }

    if (spec.type === "text") {
        const row = el("div", "input-row");
        const ta = el("textarea");
        ta.placeholder = spec.placeholder || "Введите ответ…";
        row.appendChild(ta);
        if (spec.allow_audio) row.appendChild(buildMicButton(ta));
        area.appendChild(row);

        const actions = el("div", "input-actions");
        const send = el("button", "btn btn-primary", "Отправить ✓");
        send.addEventListener("click", () => {
            const val = ta.value.trim();
            if (!val) { toast("Введите ответ"); return; }
            submitAnswer(val);
        });
        actions.appendChild(send);

        if (spec.allow_dictation) {
            const dict = el("button", "btn btn-secondary", "🎙 Режим диктанта");
            dict.addEventListener("click", startDictation);
            actions.appendChild(dict);
        }
        area.appendChild(actions);
        ta.focus();
        ta.addEventListener("keydown", (e) => {
            if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) send.click();
        });
    }
}

function setInputBusy(busy) {
    const area = $("#input-area");
    area.querySelectorAll("button, textarea").forEach((e) => (e.disabled = busy));
}

// ─── Audio recording (MediaRecorder → Whisper) ───────────────────────────────

function buildMicButton(textarea) {
    const btn = el("button", "icon-btn", "🎙");
    let recorder = null;
    let chunks = [];

    btn.addEventListener("click", async () => {
        if (recorder && recorder.state === "recording") {
            recorder.stop();
            return;
        }
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            recorder = new MediaRecorder(stream);
            chunks = [];
            recorder.ondataavailable = (e) => chunks.push(e.data);
            recorder.onstop = async () => {
                stream.getTracks().forEach((t) => t.stop());
                btn.classList.remove("recording");
                btn.innerHTML = '<span class="spinner"></span>';
                const blob = new Blob(chunks, { type: "audio/webm" });
                const fd = new FormData();
                fd.append("audio", blob, "answer.webm");
                try {
                    const res = await fetch("/api/transcribe", { method: "POST", body: fd });
                    const data = await res.json();
                    if (data.text) {
                        textarea.value = (textarea.value + " " + data.text).trim();
                        toast("🗣 Распознано");
                    } else {
                        toast(data.error || "Не удалось распознать");
                    }
                } catch { toast("Ошибка распознавания"); }
                btn.innerHTML = "🎙";
            };
            recorder.start();
            btn.classList.add("recording");
            btn.textContent = "⏹";
        } catch {
            toast("Нет доступа к микрофону");
        }
    });
    return btn;
}

// ─── Vocabulary screen ───────────────────────────────────────────────────────

async function loadVocabulary() {
    const c = $("#vocab-content");
    c.innerHTML = '<span class="spinner"></span>';
    const data = await api("/api/vocabulary");
    c.innerHTML = "";
    data.days.forEach((d) => {
        const card = el("div", "vocab-day");
        card.appendChild(el("div", "vocab-day-title", `День ${d.day} — ${esc(d.topic)}`));
        d.words.forEach((w) => {
            const item = el("div", "vocab-item");
            item.innerHTML = `<span class="vocab-word">${esc(w.word)}</span> — <span class="vocab-tr">${esc(w.translation)}</span><div class="vocab-ex">${esc(w.example)}</div>`;
            card.appendChild(item);
        });
        c.appendChild(card);
    });
}

// ─── Progress screen ─────────────────────────────────────────────────────────

async function loadProgress() {
    const c = $("#progress-content");
    c.innerHTML = '<span class="spinner"></span>';
    const d = await api("/api/progress");
    const min = Math.floor(d.avg_time_sec / 60);
    const sec = String(d.avg_time_sec % 60).padStart(2, "0");
    let html = `<div class="prog-grid">
        <div class="prog-card"><div class="prog-val">${d.avg_score}</div><div class="prog-label">Средний балл /100</div></div>
        <div class="prog-card"><div class="prog-val">${d.total_tasks}</div><div class="prog-label">Заданий выполнено</div></div>
        <div class="prog-card"><div class="prog-val">${min}:${sec}</div><div class="prog-label">Среднее время</div></div>
        <div class="prog-card"><div class="prog-val" style="font-size:16px">${esc(d.difficulty_label)}</div><div class="prog-label">Сложность</div></div>
    </div>`;
    html += `<h3 class="screen-title" style="font-size:17px">Недельные тесты</h3>`;
    if (d.recent_tests.length === 0) {
        html += `<p style="color:var(--ink-soft)">Тестов пока нет. Недельный тест появится на 6-й день цикла.</p>`;
    } else {
        d.recent_tests.forEach((t) => {
            html += `<div class="test-row"><div class="test-row-head"><span>Неделя ${t.week_number}</span><span>${t.score}/10</span></div>`;
            if (t.next_week_focus) html += `<div style="font-size:13px;color:var(--ink-soft);margin-top:6px">${esc(t.next_week_focus)}</div>`;
            html += `</div>`;
        });
    }
    c.innerHTML = html;
}

// ─── Wire up ─────────────────────────────────────────────────────────────────

$("#btn-start-lesson").addEventListener("click", startLesson);
$("#btn-start-lesson-2").addEventListener("click", startLesson);

init();
