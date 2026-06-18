"""
Pre-built 6-day content cycle for the English Lawyer Bot.
All content is themed around contract law under Kazakhstan legislation.
"""

DAILY_CONTENT = {
    1: {
        "grammar_topic": "Modal verbs in legal context (shall, must, may, will)",
        "vocabulary": [
            ("contract", "контракт / договор", "The contract shall be signed by both parties."),
            ("agreement", "соглашение", "This agreement is governed by the laws of the RK."),
            ("party", "сторона (договора)", "Each party must fulfill its obligations."),
            ("clause", "пункт / статья", "Clause 5 shall govern payment terms."),
            ("obligation", "обязательство", "The obligation must be performed within 30 days."),
            ("binding", "обязывающий / юридически обязательный", "This contract is legally binding."),
            ("execute", "исполнить / подписать", "The parties shall execute this agreement by Friday."),
            ("draft", "черновик / проект / составлять", "Counsel may draft an amendment."),
            ("term", "срок / условие", "The term of this agreement is two years."),
            ("consideration", "встречное исполнение", "Consideration must be provided by both sides."),
        ],
        "grammar_task": (
            "📝 *Грамматика: Модальные глаголы в юридическом тексте*\n\n"
            "Заполните пропуски модальными глаголами: *shall / must / may / will*\n\n"
            "1. The Contractor ___ deliver the goods within 10 business days.\n"
            "2. Either party ___ terminate this agreement by giving 30 days' notice.\n"
            "3. The Purchaser ___ pay all applicable taxes under RK law.\n"
            "4. Disputes ___ be resolved by arbitration in Almaty.\n"
            "5. The Licensor ___ not assign this agreement without prior written consent.\n\n"
            "💡 *Подсказка:* shall — формальное обязательство; must — строгая необходимость; "
            "may — разрешение / возможность; will — простое будущее или намерение."
        ),
        "reading_text": (
            "📖 *Текст для чтения*\n\n"
            "Under the Civil Code of the Republic of Kazakhstan, a contract is an agreement "
            "between two or more parties that creates, modifies, or terminates civil rights and "
            "obligations. For a contract to be valid, the parties must have legal capacity, "
            "there must be mutual consent, and the subject matter must be lawful. Contracts "
            "exceeding a certain value threshold must be executed in written form. Failure to "
            "comply with the written form requirement may render the contract unenforceable."
        ),
        "reading_question": "What are the three conditions required for a valid contract under Kazakhstan law according to the text?",
        "dictation_phrase": "The contract shall be executed in written form and signed by both parties.",
    },
    2: {
        "grammar_topic": "Passive voice in contracts",
        "vocabulary": [
            ("offer", "оферта / предложение", "An offer must be accepted within the specified period."),
            ("acceptance", "акцепт / принятие", "Acceptance shall be in written form."),
            ("negotiate", "вести переговоры", "The parties may negotiate the terms before signing."),
            ("perform", "исполнять / выполнять", "Services shall be performed in accordance with the contract."),
            ("payment", "оплата / платёж", "Payment must be made within 15 days of invoice."),
            ("invoice", "счёт / счёт-фактура", "The invoice shall be issued on the last day of the month."),
            ("delivery", "доставка / передача", "Delivery of goods shall be confirmed in writing."),
            ("default", "неисполнение / дефолт", "Default may result in liquidated damages."),
            ("penalty", "штраф / неустойка", "A penalty of 0.1% per day may be charged for late payment."),
            ("waiver", "отказ от права", "A waiver shall not be construed as continuing waiver."),
        ],
        "grammar_task": (
            "📝 *Грамматика: Пассивный залог в контрактах*\n\n"
            "Перепишите предложения в пассивном залоге:\n\n"
            "1. The company will deliver the goods on Monday.\n"
            "2. The court must resolve all disputes.\n"
            "3. Both parties have signed the agreement.\n"
            "4. The lawyer drafts the contract.\n"
            "5. They shall pay the invoice within 30 days.\n\n"
            "💡 *Подсказка:* В контрактах пассивный залог подчёркивает действие, а не исполнителя: "
            "*The agreement shall be signed* вместо *Both parties shall sign.*"
        ),
        "reading_text": (
            "📖 *Текст для чтения*\n\n"
            "In Kazakhstan contract law, an offer is considered accepted when the acceptance "
            "is received by the offeror. Once accepted, the offer cannot be revoked. Under "
            "Article 395 of the Civil Code, acceptance must be unconditional and correspond "
            "fully to the terms of the offer. A counter-offer with modified terms is treated "
            "as a new offer, not as acceptance. Payment terms are typically negotiated before "
            "the contract is signed and must be clearly stated in the payment clause."
        ),
        "reading_question": "According to the text, what happens when an acceptance contains modified terms?",
        "dictation_phrase": "Payment shall be made within fifteen business days following receipt of invoice.",
    },
    3: {
        "grammar_topic": "Conditional sentences (if-clauses) in legal documents",
        "vocabulary": [
            ("breach", "нарушение / нарушить", "Breach of contract entitles the other party to damages."),
            ("damages", "убытки / ущерб", "The claimant may seek damages for lost profits."),
            ("liable", "ответственный / несущий ответственность", "The Contractor shall be liable for delays."),
            ("indemnify", "возместить / освободить от ответственности", "The Seller shall indemnify the Buyer against all claims."),
            ("remedy", "средство защиты права / исправить", "The parties shall pursue all available remedies."),
            ("compensate", "компенсировать", "The breaching party must compensate for all losses."),
            ("enforce", "принудительно исполнить", "The court may enforce the arbitration award."),
            ("claim", "требование / претензия", "All claims must be submitted in writing within 30 days."),
            ("dispute", "спор", "Any dispute shall be submitted to arbitration."),
            ("arbitration", "арбитраж", "Arbitration shall take place in Almaty, Kazakhstan."),
        ],
        "grammar_task": (
            "📝 *Грамматика: Условные предложения в юридическом тексте*\n\n"
            "Завершите предложения, используя правильную форму глаголов:\n\n"
            "1. If the Contractor (fail) ___ to deliver on time, the Client (be entitled) ___ to a penalty.\n"
            "2. If either party (breach) ___ this agreement, the other party (have) ___ the right to terminate.\n"
            "3. If the invoice (not be paid) ___ within 30 days, interest (accrue) ___ at 0.1% per day.\n"
            "4. Should a dispute arise, the parties (attempt) ___ to resolve it amicably first.\n"
            "5. If the force majeure event (continue) ___ for more than 60 days, either party (may terminate) ___.\n\n"
            "💡 *Подсказка:* Условия 1-го типа (реальные) — if + Present Simple, Future/Modal. "
            "В контрактах часто используется *Should* вместо *If* для большей формальности."
        ),
        "reading_text": (
            "📖 *Текст для чтения*\n\n"
            "Under Kazakhstan law, if a party breaches its contractual obligations, the non-breaching "
            "party is entitled to claim damages. Damages may include actual losses (damnum emergens) "
            "and lost profits (lucrum cessans). However, the claimant must prove the causal link "
            "between the breach and the loss. If the parties have agreed on liquidated damages "
            "(neustoyка / неустойка) in the contract, the court may reduce the penalty if it is "
            "disproportionate to the actual loss."
        ),
        "reading_question": "What must a claimant prove when seeking damages for a breach of contract under Kazakhstan law?",
        "dictation_phrase": "If the Contractor fails to perform, the Client shall be entitled to claim damages.",
    },
    4: {
        "grammar_topic": "Gerunds and infinitives in legal language",
        "vocabulary": [
            ("force majeure", "форс-мажор", "Force majeure events include natural disasters and war."),
            ("unforeseeable", "непредвидимый", "The event must be unforeseeable at the time of signing."),
            ("prevent", "препятствовать / исключать", "The flood prevented the Contractor from delivering."),
            ("notify", "уведомить", "The affected party must notify the other party within 5 days."),
            ("suspend", "приостановить", "Performance may be suspended during force majeure."),
            ("extend", "продлить", "The deadline shall be extended by the duration of the event."),
            ("resume", "возобновить", "The parties shall resume performance after the event ends."),
            ("excuse", "освобождать от ответственности", "Force majeure may excuse delay in performance."),
            ("circumstance", "обстоятельство", "Extraordinary circumstances must be documented."),
            ("certificate", "сертификат / свидетельство", "A certificate from the Chamber of Commerce confirms force majeure."),
        ],
        "grammar_task": (
            "📝 *Грамматика: Герундий и инфинитив в юридическом тексте*\n\n"
            "Выберите правильную форму (герундий -ing или инфинитив to):\n\n"
            "1. The Contractor failed (deliver / to deliver / delivering) the goods on time.\n"
            "2. Both parties agreed (amend / to amend / amending) the payment clause.\n"
            "3. The company avoided (breach / to breach / breaching) the contract.\n"
            "4. The Seller is responsible for (notify / to notify / notifying) the Buyer.\n"
            "5. The contract requires both parties (sign / to sign / signing) each page.\n\n"
            "💡 *Подсказка:* После *fail, agree, require* — инфинитив (to do). "
            "После *avoid, be responsible for* — герундий (-ing)."
        ),
        "reading_text": (
            "📖 *Текст для чтения*\n\n"
            "Force majeure clauses in Kazakhstani contracts typically list events such as natural "
            "disasters, war, government actions, and strikes. To invoke force majeure, the affected "
            "party must: (1) notify the other party in writing within the time specified in the "
            "contract; (2) obtain a certificate from the Kazakhstan Chamber of Commerce or another "
            "competent authority confirming the event; and (3) resume performance as soon as "
            "reasonably possible after the event ends. Failing to notify within the specified period "
            "may result in losing the right to invoke the force majeure clause."
        ),
        "reading_question": "What three steps must a party take to successfully invoke a force majeure clause according to the text?",
        "dictation_phrase": "The party must notify the other side in writing within five days of the force majeure event.",
    },
    5: {
        "grammar_topic": "Reported speech and indirect speech in legal documents",
        "vocabulary": [
            ("confidential", "конфиденциальный", "All information under this agreement is confidential."),
            ("disclosure", "раскрытие (информации)", "Unauthorized disclosure is strictly prohibited."),
            ("proprietary", "являющийся собственностью / собственнический", "Proprietary information shall not be shared."),
            ("protect", "защищать", "The receiving party must protect confidential data."),
            ("third party", "третья сторона", "Information shall not be disclosed to any third party."),
            ("unauthorized", "несанкционированный", "Unauthorized use of trade secrets is prohibited."),
            ("undertake", "обязаться / брать на себя обязательство", "The parties undertake to maintain confidentiality."),
            ("restriction", "ограничение", "Restrictions on disclosure survive termination for 3 years."),
            ("intellectual property", "интеллектуальная собственность", "All intellectual property remains with the Licensor."),
            ("non-disclosure", "неразглашение", "A non-disclosure agreement was signed before negotiations."),
        ],
        "grammar_task": (
            "📝 *Грамматика: Косвенная речь в юридических документах*\n\n"
            "Переведите прямую речь в косвенную:\n\n"
            "1. The lawyer said: 'The contract must be signed by Friday.'\n"
            "2. The client told us: 'We will not disclose any confidential information.'\n"
            "3. The judge stated: 'The penalty clause is enforceable.'\n"
            "4. The arbitrator announced: 'The award has been made in favour of the Claimant.'\n"
            "5. Counsel advised: 'You should include a jurisdiction clause in every agreement.'\n\n"
            "💡 *Подсказка:* В косвенной речи время сдвигается назад: "
            "must → had to / must; will → would; has been → had been."
        ),
        "reading_text": (
            "📖 *Текст для чтения*\n\n"
            "Non-disclosure agreements (NDAs) are widely used in Kazakhstan's business practice "
            "before entering into major commercial transactions. Under an NDA, both parties "
            "undertake to protect each other's proprietary information and trade secrets. The "
            "definition of confidential information should be drafted broadly enough to cover "
            "all sensitive data but specifically enough to be enforceable. Under Kazakhstan law, "
            "breach of an NDA may result in damages for actual losses plus compensation for "
            "damage to business reputation."
        ),
        "reading_question": "Why should the definition of confidential information be both broad and specific in an NDA?",
        "dictation_phrase": "The receiving party undertakes not to disclose confidential information to any third party.",
    },
    6: {
        "grammar_topic": "Weekly Review Test",
        "vocabulary": [
            ("termination", "расторжение / прекращение", "Termination requires 30 days' written notice."),
            ("jurisdiction", "юрисдикция", "This agreement is subject to the jurisdiction of RK courts."),
            ("governing law", "применимое право", "The governing law of this contract is Kazakhstan law."),
            ("amendment", "поправка / изменение", "Any amendment must be in writing and signed by both parties."),
            ("addendum", "дополнение к договору", "The addendum was attached to the original agreement."),
            ("schedule", "приложение / приложение-расписание", "The payment schedule is attached as Schedule 1."),
            ("warranty", "гарантия / заверение", "The Seller warrants that goods conform to specifications."),
            ("representation", "заверение / заявление", "All representations are incorporated into this agreement."),
            ("severability", "делимость (положений договора)", "If one clause is void, the rest of the contract remains valid."),
            ("entire agreement", "полнота соглашения", "This agreement constitutes the entire agreement between the parties."),
        ],
        "grammar_task": "WEEKLY_TEST",
        "reading_text": "",
        "reading_question": "",
        "dictation_phrase": "This agreement constitutes the entire agreement and supersedes all prior negotiations.",
    },
}

WEEKLY_TEST_QUESTIONS = [
    {
        "question": "Choose the correct modal verb: 'The Contractor ___ deliver the goods within 10 days.'",
        "options": ["A) may", "B) shall", "C) would", "D) could"],
        "answer": "B",
        "topic": "Modal verbs",
    },
    {
        "question": "Transform to passive voice: 'Both parties signed the agreement.'",
        "options": [
            "A) Both parties were signing the agreement.",
            "B) The agreement was signed by both parties.",
            "C) The agreement has been signing by both parties.",
            "D) The agreement signed by both parties.",
        ],
        "answer": "B",
        "topic": "Passive voice",
    },
    {
        "question": "What is the meaning of 'breach of contract'?",
        "options": [
            "A) Signing a contract",
            "B) Fulfilling contractual obligations",
            "C) Failure to perform contractual obligations",
            "D) Extending the contract term",
        ],
        "answer": "C",
        "topic": "Vocabulary – breach",
    },
    {
        "question": "Complete the conditional: 'If the invoice is not paid, interest ___ accrue at 0.1% per day.'",
        "options": ["A) will", "B) would", "C) shall", "D) Both A and C are correct"],
        "answer": "D",
        "topic": "Conditionals",
    },
    {
        "question": "Choose the correct form: 'The company avoided ___ the contract.'",
        "options": ["A) to breach", "B) breach", "C) breaching", "D) breached"],
        "answer": "C",
        "topic": "Gerunds and infinitives",
    },
    {
        "question": "What does 'force majeure' mean in contract law?",
        "options": [
            "A) Voluntary termination of the contract",
            "B) An unforeseeable event that prevents contract performance",
            "C) Intentional breach of contract",
            "D) A penalty clause",
        ],
        "answer": "B",
        "topic": "Vocabulary – force majeure",
    },
    {
        "question": "Reported speech: The lawyer said: 'The contract must be signed.' → The lawyer said that…",
        "options": [
            "A) the contract must be signed.",
            "B) the contract had to be signed.",
            "C) the contract will be signed.",
            "D) the contract may be signed.",
        ],
        "answer": "B",
        "topic": "Reported speech",
    },
    {
        "question": "Which word means 'not able to be foreseen'?",
        "options": ["A) unenforceable", "B) unauthorized", "C) unforeseeable", "D) unconditional"],
        "answer": "C",
        "topic": "Vocabulary – force majeure",
    },
    {
        "question": "Under Kazakhstan law, if a party breaches an NDA, the other party may claim:",
        "options": [
            "A) Only a symbolic compensation",
            "B) Damages for actual losses and damage to business reputation",
            "C) Only the return of confidential documents",
            "D) Nothing unless criminal proceedings are initiated",
        ],
        "answer": "B",
        "topic": "NDA – Kazakhstan law",
    },
    {
        "question": "What is a 'severability clause'?",
        "options": [
            "A) A clause about payment deadlines",
            "B) A clause stating that if one provision is void, the rest of the contract remains valid",
            "C) A clause about termination notice periods",
            "D) A clause limiting liability",
        ],
        "answer": "B",
        "topic": "Contract structure",
    },
]


def get_vocab_quiz_questions(day_content: dict, count: int = 3) -> list[dict]:
    """Pick 3 random vocab words from previous day and form quiz questions."""
    import random
    vocab = day_content["vocabulary"]
    selected = random.sample(vocab, min(count, len(vocab)))
    questions = []
    all_translations = [v[1] for v in vocab]
    for word, translation, example in selected:
        wrong = random.sample([t for t in all_translations if t != translation], min(3, len(all_translations) - 1))
        options = wrong[:3] + [translation]
        random.shuffle(options)
        correct_letter = ["A", "B", "C", "D"][options.index(translation)]
        questions.append({
            "word": word,
            "correct": translation,
            "correct_letter": correct_letter,
            "options": options,
        })
    return questions
