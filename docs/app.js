/* English Lawyer — статичная демо-версия (GitHub Pages, без бэкенда). */

const $ = (s) => document.querySelector(s);
const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html !== undefined) e.innerHTML = html; return e; };
const esc = (s) => (s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const rnd = (arr) => arr[Math.floor(Math.random() * arr.length)];

// ─── Persistent progress (localStorage) ──────────────────────────────────────

const LS_KEY = "english_lawyer_state";
function loadLS() {
  try { return JSON.parse(localStorage.getItem(LS_KEY)) || {}; } catch { return {}; }
}
function defaults() {
  return { day: 1, week: 1, difficulty: 0, lessons: 0, quizScores: [], times: [], tests: [] };
}
let LS = Object.assign(defaults(), loadLS());
function saveLS() { localStorage.setItem(LS_KEY, JSON.stringify(LS)); }

let runtime = {};

// ─── Navigation ──────────────────────────────────────────────────────────────

function showScreen(name) {
  document.querySelectorAll(".screen").forEach((s) => s.classList.remove("active"));
  document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
  $("#screen-" + name).classList.add("active");
  const btn = document.querySelector(`.nav-btn[data-screen="${name}"]`);
  if (btn) btn.classList.add("active");
  if (name === "vocabulary") loadVocabulary();
  if (name === "progress") loadProgress();
  if (name === "home") renderHome();
}
document.querySelectorAll(".nav-btn").forEach((b) => b.addEventListener("click", () => showScreen(b.dataset.screen)));

function toast(msg) {
  const t = $("#toast"); t.textContent = msg; t.classList.remove("hidden");
  setTimeout(() => t.classList.add("hidden"), 2600);
}

// ─── Home ────────────────────────────────────────────────────────────────────

function renderHome() {
  $("#stat-day").textContent = "День " + LS.day;
  $("#stat-week").textContent = LS.week;
  $("#stat-diff").textContent = (DIFF_LABELS[String(LS.difficulty)] || "Стандартный").split(" ")[0];
}

// ─── Lesson flow ─────────────────────────────────────────────────────────────

function scrollFeed() { window.scrollTo({ top: document.body.scrollHeight, behavior: "smooth" }); }

function startLesson() {
  showScreen("lesson");
  $("#lesson-empty").classList.add("hidden");
  $("#lesson-feed").innerHTML = "";
  $("#input-area").classList.add("hidden");

  const day = LS.day, week = LS.week, difficulty = LS.difficulty;
  runtime = { day, week, difficulty, startTs: Date.now() };

  if (day === 6) {
    runtime.phase = "weekly";
    runtime.weeklyIdx = 0;
    runtime.weeklyAnswers = [];
    addBlock(blkVocab(DAILY[6], "📚 Словарь дня (День 6)"));
    addBlock(blkInfo("📋 Недельный тест · Неделя " + week,
      "10 вопросов: грамматика и словарь за неделю. Выберите вариант A, B, C или D."));
    addBlock(blkWeeklyQuestion(0));
    renderInput({ type: "weekly_choice" });
    scrollFeed();
    return;
  }

  // Days 1-5
  const prevDay = day > 1 ? day - 1 : 6;
  runtime.phase = "vocab_quiz";
  runtime.quiz = makeVocabQuiz(DAILY[prevDay].vocab, 3);
  addBlock(blkInfo("🗓 День " + day + " · Неделя " + week,
    "Расчётное время занятия: ~30 минут. Сначала — проверка вчерашних слов."));
  addBlock(blkVocabQuiz("📝 Шаг 1/4 · Проверка словаря (≈3 мин)", runtime.quiz));
  renderInput({ type: "vocab_quiz", count: runtime.quiz.length });
  scrollFeed();
}

function addBlock(node) { $("#lesson-feed").appendChild(node); }

function submit(answer) {
  switch (runtime.phase) {
    case "vocab_quiz": return handleVocabQuiz(answer);
    case "reading": return handleReading(answer);
    case "grammar": return handleGrammar(answer);
    case "dictation": return handleDictation(answer);
    case "weekly": return handleWeekly(answer);
  }
}

function handleVocabQuiz(letters) {
  let score = 0; const items = [];
  runtime.quiz.forEach((q, i) => {
    const ua = (letters[i] || "?").toUpperCase();
    const ok = ua === q.correctLetter;
    if (ok) score++;
    items.push({ word: q.word, translation: q.correct, user: ua, ok });
  });
  runtime.quizScore = score; runtime.quizTotal = runtime.quiz.length;
  addBlock(blkQuizResult(score, runtime.quiz.length, items));

  const c = DAILY[runtime.day];
  addBlock(blkVocab(c, "📚 Шаг 2/4 · Словарь дня — " + c.topic));
  addBlock(blkReading("📖 Шаг 3/4 · Чтение (≈5 мин)", c.readingText, c.readingQuestion));
  runtime.phase = "reading";
  renderInput({ type: "text", placeholder: "Напишите ответ на вопрос по тексту…" });
  scrollFeed();
}

function handleReading(answer) {
  const c = DAILY[runtime.day];
  addBlock(blkReference("Ваш ответ принят", answer, c.readingAnswer));
  addBlock(blkTask("✏️ Шаг 4/4 · Основное задание (≈15 мин)", c.grammarTask));
  runtime.phase = "grammar";
  renderInput({ type: "text", placeholder: "Введите ваши ответы на задание…", allow_dictation: true });
  scrollFeed();
}

function handleGrammar(answer) {
  const c = DAILY[runtime.day];
  addBlock(blkReference("Ваш ответ принят", answer, c.grammarAnswers));

  const timeSec = Math.round((Date.now() - runtime.startTs) / 1000);
  LS.lessons += 1;
  LS.quizScores.push(Math.round((runtime.quizScore / runtime.quizTotal) * 100));
  LS.times.push(timeSec);
  advanceDay();
  saveLS();

  addBlock(blkComplete(runtime.quizScore, runtime.quizTotal, Math.max(1, Math.round(timeSec / 60))));
  runtime.phase = "idle";
  renderInput({ type: "none", actions: [{ label: "На главную", action: "home" }] });
  scrollFeed();
}

// ─── Dictation ───────────────────────────────────────────────────────────────

function startDictation() {
  const phrase = DAILY[runtime.day].dictation;
  runtime.phase = "dictation";
  runtime.dictation = phrase;
  addBlock(blkDictationPrompt(phrase, 30));
  renderInput({ type: "text", placeholder: "Воспроизведите фразу по памяти…" });
  scrollFeed();
}

function handleDictation(answer) {
  const res = scoreDictation(runtime.dictation, answer);
  addBlock(blkDictationResult(res, runtime.dictation));
  addBlock(blkInfo("Возвращаемся к заданию", "Теперь введите ваши ответы на основное грамматическое задание."));
  runtime.phase = "grammar";
  renderInput({ type: "text", placeholder: "Введите ваши ответы на задание…", allow_dictation: true });
  scrollFeed();
}

function scoreDictation(original, user) {
  const norm = (s) => (s || "").toLowerCase().replace(/[.,!?;:'"()]/g, "").split(/\s+/).filter(Boolean);
  const o = norm(original), u = norm(user);
  const uPool = [...u];
  let matched = 0; const missing = [];
  o.forEach((w) => {
    const idx = uPool.indexOf(w);
    if (idx !== -1) { matched++; uPool.splice(idx, 1); } else missing.push(w);
  });
  const accuracy = o.length ? Math.round((matched / o.length) * 100) : 0;
  return { accuracy, missing };
}

// ─── Weekly test ─────────────────────────────────────────────────────────────

function handleWeekly(letterIdx) {
  runtime.weeklyAnswers.push(letterIdx);
  runtime.weeklyIdx += 1;
  if (runtime.weeklyIdx < WEEKLY_TEST.length) {
    addBlock(blkWeeklyQuestion(runtime.weeklyIdx));
    renderInput({ type: "weekly_choice" });
    scrollFeed();
    return;
  }
  // Score it
  let score = 0; const weak = new Set(), strong = new Set();
  WEEKLY_TEST.forEach((q, i) => {
    if (runtime.weeklyAnswers[i] === q.answer) { score++; strong.add(q.topic); } else weak.add(q.topic);
  });
  const oldLevel = LS.difficulty;
  if (score >= 8) LS.difficulty = Math.min(3, LS.difficulty + 1);
  else if (score <= 4) LS.difficulty = Math.max(-1, LS.difficulty - 1);
  let change;
  if (LS.difficulty > oldLevel) change = "📈 Сложность повышена: " + DIFF_LABELS[String(LS.difficulty)];
  else if (LS.difficulty < oldLevel) change = "📉 Сложность снижена: " + DIFF_LABELS[String(LS.difficulty)];
  else change = "➡️ Сложность без изменений: " + DIFF_LABELS[String(LS.difficulty)];

  LS.tests.push({ week: runtime.week, score });
  advanceDay();
  saveLS();

  addBlock(blkWeeklyResult(score, WEEKLY_TEST.length, [...strong], [...weak], change));
  runtime.phase = "idle";
  renderInput({ type: "none", actions: [{ label: "На главную", action: "home" }] });
  scrollFeed();
}

function advanceDay() {
  if (LS.day >= 6) { LS.day = 1; LS.week += 1; }
  else LS.day += 1;
}

// ─── Vocab quiz generator (порт get_vocab_quiz_questions) ─────────────────────

function makeVocabQuiz(vocab, count) {
  const pool = [...vocab];
  const picked = [];
  for (let i = 0; i < count && pool.length; i++) picked.push(pool.splice(Math.floor(Math.random() * pool.length), 1)[0]);
  const allTr = vocab.map((v) => v.t);
  return picked.map((v) => {
    const wrong = allTr.filter((t) => t !== v.t).sort(() => Math.random() - 0.5).slice(0, 3);
    const options = [...wrong, v.t].sort(() => Math.random() - 0.5);
    return { word: v.w, correct: v.t, correctLetter: "ABCD"[options.indexOf(v.t)], options };
  });
}

// ─── Block renderers ─────────────────────────────────────────────────────────

function blkInfo(title, text) {
  const d = el("div", "block");
  d.appendChild(el("div", "block-title", esc(title)));
  d.appendChild(el("div", "block-text", esc(text)));
  return d;
}
function blkVocab(c, title) {
  const d = el("div", "block");
  d.appendChild(el("div", "block-title", esc(title)));
  const list = el("div", "vocab-list");
  c.vocab.forEach((w) => {
    const item = el("div", "vocab-item");
    item.appendChild(el("div", "", `<span class="vocab-word">${esc(w.w)}</span> — <span class="vocab-tr">${esc(w.t)}</span>`));
    item.appendChild(el("div", "vocab-ex", esc(w.e)));
    list.appendChild(item);
  });
  d.appendChild(list);
  return d;
}
function blkVocabQuiz(title, quiz) {
  const d = el("div", "block"); d.dataset.quiz = "1";
  d.appendChild(el("div", "block-title", esc(title)));
  quiz.forEach((q, qi) => {
    const wrap = el("div", "quiz-q");
    wrap.appendChild(el("div", "quiz-q-word", `${qi + 1}. ${esc(q.word)}`));
    const opts = el("div", "quiz-opts");
    q.options.forEach((opt, oi) => {
      const letter = "ABCD"[oi];
      const lbl = el("label", "quiz-opt");
      lbl.innerHTML = `<input type="radio" name="q${qi}" value="${letter}"><span>${letter}) ${esc(opt)}</span>`;
      lbl.addEventListener("click", () => { wrap.querySelectorAll(".quiz-opt").forEach((o) => o.classList.remove("sel")); lbl.classList.add("sel"); });
      opts.appendChild(lbl);
    });
    wrap.appendChild(opts); d.appendChild(wrap);
  });
  return d;
}
function blkReading(title, text, question) {
  const d = el("div", "block");
  d.appendChild(el("div", "block-title", esc(title)));
  d.appendChild(el("div", "reading-text", esc(text)));
  d.appendChild(el("div", "reading-q", "❓ " + esc(question)));
  return d;
}
function blkTask(title, text) {
  const d = el("div", "block");
  d.appendChild(el("div", "block-title", esc(title)));
  d.appendChild(el("div", "block-text", esc(text)));
  return d;
}
function blkReference(title, userAnswer, reference) {
  const d = el("div", "block");
  d.appendChild(el("div", "block-title", "✅ " + esc(title)));
  if (userAnswer) d.appendChild(el("div", "fb-section", "<b>Ваш ответ:</b> " + esc(userAnswer)));
  d.appendChild(el("div", "fb-summary", "📝 <b>Эталонный ответ:</b><br>" + esc(reference).replace(/\n/g, "<br>")));
  d.appendChild(el("div", "demo-hint", "💡 Это демо-версия. В полной версии Claude оценивает ваш ответ по 4 критериям (грамматика, словарь, релевантность, структура) и даёт персональные рекомендации."));
  return d;
}
function blkQuizResult(score, total, items) {
  const d = el("div", "block");
  d.appendChild(el("div", "qr-head", `Проверка словаря: ${score}/${total}`));
  items.forEach((it) => {
    const row = el("div", "qr-item");
    const mark = it.ok ? '<span class="qr-ok">✓</span>' : '<span class="qr-bad">✕</span>';
    const extra = it.ok ? "" : ` <span class="qr-bad">(вы: ${esc(it.user)})</span>`;
    row.innerHTML = `${mark} <b>${esc(it.word)}</b> — ${esc(it.translation)}${extra}`;
    d.appendChild(row);
  });
  return d;
}
function blkDictationPrompt(phrase, seconds) {
  const d = el("div", "block");
  d.appendChild(el("div", "block-title", "🎙 Режим диктанта"));
  d.appendChild(el("div", "block-text", "Запомните фразу, затем воспроизведите её по памяти."));
  const ph = el("div", "dictation-phrase", esc(phrase)); d.appendChild(ph);
  const timer = el("div", "dictation-timer", `⏳ Спрячу фразу через ${seconds} сек…`); d.appendChild(timer);
  let left = seconds;
  const iv = setInterval(() => {
    left--;
    if (left <= 0) { clearInterval(iv); ph.textContent = "• • • • • • •"; timer.textContent = "Воспроизведите фразу по памяти ниже 👇"; }
    else timer.textContent = `⏳ Спрячу фразу через ${left} сек…`;
  }, 1000);
  return d;
}
function blkDictationResult(res, original) {
  const d = el("div", "block");
  d.appendChild(el("div", "block-title", "🎙 Результат диктанта"));
  d.appendChild(el("div", "", `<b>Точность: ${res.accuracy}%</b>`));
  const bar = el("div", "accuracy-bar"); const fill = el("div", "accuracy-fill"); fill.style.width = res.accuracy + "%"; bar.appendChild(fill); d.appendChild(bar);
  d.appendChild(el("div", "block-text", "Оригинал: " + esc(original)));
  if (res.missing.length) d.appendChild(el("div", "fb-section", "Пропущено/искажено: " + esc(res.missing.join(", "))));
  return d;
}
function blkWeeklyQuestion(index) {
  const q = WEEKLY_TEST[index];
  const d = el("div", "block");
  d.appendChild(el("div", "weekly-progress", `Вопрос ${index + 1} из ${WEEKLY_TEST.length}`));
  d.appendChild(el("div", "weekly-q", esc(q.question)));
  const grid = el("div", "choice-grid");
  q.options.forEach((opt, oi) => {
    const btn = el("button", "choice-btn", `${"ABCD"[oi]}) ${esc(opt)}`);
    btn.addEventListener("click", () => {
      grid.querySelectorAll("button").forEach((x) => (x.disabled = true));
      btn.style.borderColor = "var(--gold)";
      submit(oi);
    });
    grid.appendChild(btn);
  });
  d.appendChild(grid);
  return d;
}
function blkWeeklyResult(score, total, strong, weak, change) {
  const d = el("div", "block weekly-result");
  d.appendChild(el("div", "big", "🏆"));
  d.appendChild(el("div", "complete-score", `${score}/${total}`));
  if (strong.length) { const s = el("div", "fb-section"); s.innerHTML = "<h4>Сильные темы</h4>" + strong.map((t) => `<span class="tag tag-strong">${esc(t)}</span>`).join(""); d.appendChild(s); }
  if (weak.length) { const w = el("div", "fb-section"); w.innerHTML = "<h4>Слабые темы</h4>" + weak.map((t) => `<span class="tag tag-weak">${esc(t)}</span>`).join(""); d.appendChild(w); }
  d.appendChild(el("div", "fb-section", `<b>${esc(change)}</b>`));
  d.appendChild(el("div", "demo-hint", "💡 В полной версии Claude формирует персональный анализ слабых мест и фокус на следующую неделю."));
  return d;
}
function blkComplete(score, total, mins) {
  const d = el("div", "block complete-card");
  d.appendChild(el("div", "big", "🎉"));
  d.appendChild(el("div", "block-title", "Занятие завершено!"));
  d.appendChild(el("div", "complete-score", `Словарь: ${score}/${total}`));
  d.appendChild(el("div", "block-text", `Время занятия: ~${mins} мин`));
  d.appendChild(el("div", "fb-summary", "Отличная работа! Следующее занятие — новый день цикла. Слова сегодняшнего словаря проверим в начале следующего урока."));
  return d;
}

// ─── Input area ──────────────────────────────────────────────────────────────

function renderInput(spec) {
  const area = $("#input-area");
  area.innerHTML = ""; area.classList.remove("hidden");

  if (spec.type === "none") {
    if (spec.actions && spec.actions.length) {
      spec.actions.forEach((a) => {
        const btn = el("button", "btn btn-primary", esc(a.label));
        btn.addEventListener("click", () => { if (a.action === "home") showScreen("home"); });
        area.appendChild(btn);
      });
    } else area.classList.add("hidden");
    return;
  }
  if (spec.type === "weekly_choice") { area.classList.add("hidden"); return; }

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
      submit(answers);
    });
    area.appendChild(btn);
    return;
  }

  if (spec.type === "text") {
    const row = el("div", "input-row");
    const ta = el("textarea"); ta.placeholder = spec.placeholder || "Введите ответ…";
    row.appendChild(ta); area.appendChild(row);
    const actions = el("div", "input-actions");
    const send = el("button", "btn btn-primary", "Отправить ✓");
    send.addEventListener("click", () => { const v = ta.value.trim(); if (!v) { toast("Введите ответ"); return; } submit(v); });
    actions.appendChild(send);
    if (spec.allow_dictation) {
      const dict = el("button", "btn btn-secondary", "🎙 Режим диктанта");
      dict.addEventListener("click", startDictation);
      actions.appendChild(dict);
    }
    area.appendChild(actions);
    ta.focus();
    ta.addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) send.click(); });
  }
}

// ─── Vocabulary screen ───────────────────────────────────────────────────────

function loadVocabulary() {
  const c = $("#vocab-content"); c.innerHTML = "";
  for (let day = 1; day <= 6; day++) {
    const d = DAILY[day];
    const card = el("div", "vocab-day");
    card.appendChild(el("div", "vocab-day-title", `День ${day} — ${esc(d.topic)}`));
    d.vocab.forEach((w) => {
      const item = el("div", "vocab-item");
      item.innerHTML = `<span class="vocab-word">${esc(w.w)}</span> — <span class="vocab-tr">${esc(w.t)}</span><div class="vocab-ex">${esc(w.e)}</div>`;
      card.appendChild(item);
    });
    c.appendChild(card);
  }
}

// ─── Progress screen ─────────────────────────────────────────────────────────

function loadProgress() {
  const c = $("#progress-content");
  const avgScore = LS.quizScores.length ? Math.round(LS.quizScores.reduce((a, b) => a + b, 0) / LS.quizScores.length) : 0;
  const avgTime = LS.times.length ? Math.round(LS.times.reduce((a, b) => a + b, 0) / LS.times.length) : 0;
  const min = Math.floor(avgTime / 60), sec = String(avgTime % 60).padStart(2, "0");
  let html = `<div class="prog-grid">
    <div class="prog-card"><div class="prog-val">${avgScore}%</div><div class="prog-label">Средний результат словаря</div></div>
    <div class="prog-card"><div class="prog-val">${LS.lessons}</div><div class="prog-label">Занятий завершено</div></div>
    <div class="prog-card"><div class="prog-val">${min}:${sec}</div><div class="prog-label">Среднее время</div></div>
    <div class="prog-card"><div class="prog-val" style="font-size:15px">${esc(DIFF_LABELS[String(LS.difficulty)])}</div><div class="prog-label">Сложность</div></div>
  </div>`;
  html += `<h3 class="screen-title" style="font-size:17px">Недельные тесты</h3>`;
  if (!LS.tests.length) html += `<p style="color:var(--ink-soft)">Тестов пока нет. Недельный тест появится на 6-й день цикла.</p>`;
  else LS.tests.slice().reverse().forEach((t) => {
    html += `<div class="test-row"><div class="test-row-head"><span>Неделя ${t.week}</span><span>${t.score}/10</span></div></div>`;
  });
  html += `<button class="btn btn-secondary" id="btn-reset" style="margin-top:18px">Сбросить прогресс</button>`;
  c.innerHTML = html;
  $("#btn-reset").addEventListener("click", () => {
    if (confirm("Сбросить весь прогресс?")) { LS = defaults(); saveLS(); loadProgress(); renderHome(); toast("Прогресс сброшен"); }
  });
}

// ─── Wire up ─────────────────────────────────────────────────────────────────

$("#btn-start-lesson").addEventListener("click", startLesson);
$("#btn-start-lesson-2").addEventListener("click", startLesson);
renderHome();
