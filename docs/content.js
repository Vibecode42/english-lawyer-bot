/* English Lawyer — статичный контент 6-дневного цикла (порт content.py).
   Тематика: контрактное право, законодательство РК. */

const DIFF_LABELS = {
  "-1": "Упрощённый (ниже A2)",
  "0": "Стандартный A2-B1",
  "1": "Повышенный B1",
  "2": "Продвинутый B1+",
  "3": "Высокий B2",
};

const DAILY = {
  1: {
    topic: "Modal verbs (shall, must, may, will)",
    vocab: [
      { w: "contract", t: "контракт / договор", e: "The contract shall be signed by both parties." },
      { w: "agreement", t: "соглашение", e: "This agreement is governed by the laws of the RK." },
      { w: "party", t: "сторона (договора)", e: "Each party must fulfill its obligations." },
      { w: "clause", t: "пункт / статья", e: "Clause 5 shall govern payment terms." },
      { w: "obligation", t: "обязательство", e: "The obligation must be performed within 30 days." },
      { w: "binding", t: "обязывающий / юридически обязательный", e: "This contract is legally binding." },
      { w: "execute", t: "исполнить / подписать", e: "The parties shall execute this agreement by Friday." },
      { w: "draft", t: "черновик / проект / составлять", e: "Counsel may draft an amendment." },
      { w: "term", t: "срок / условие", e: "The term of this agreement is two years." },
      { w: "consideration", t: "встречное исполнение", e: "Consideration must be provided by both sides." },
    ],
    grammarTask:
`Заполните пропуски модальными глаголами: shall / must / may / will

1. The Contractor ___ deliver the goods within 10 business days.
2. Either party ___ terminate this agreement by giving 30 days' notice.
3. The Purchaser ___ pay all applicable taxes under RK law.
4. Disputes ___ be resolved by arbitration in Almaty.
5. The Licensor ___ not assign this agreement without prior written consent.

Подсказка: shall — формальное обязательство; must — строгая необходимость; may — разрешение; will — будущее/намерение.`,
    grammarAnswers:
`1. shall   2. may   3. shall (или must)   4. shall   5. shall not`,
    readingText:
`Under the Civil Code of the Republic of Kazakhstan, a contract is an agreement between two or more parties that creates, modifies, or terminates civil rights and obligations. For a contract to be valid, the parties must have legal capacity, there must be mutual consent, and the subject matter must be lawful. Contracts exceeding a certain value threshold must be executed in written form. Failure to comply with the written form requirement may render the contract unenforceable.`,
    readingQuestion: "What are the three conditions required for a valid contract under Kazakhstan law according to the text?",
    readingAnswer: "Legal capacity of the parties; mutual consent; and a lawful subject matter.",
    dictation: "The contract shall be executed in written form and signed by both parties.",
  },
  2: {
    topic: "Passive voice in contracts",
    vocab: [
      { w: "offer", t: "оферта / предложение", e: "An offer must be accepted within the specified period." },
      { w: "acceptance", t: "акцепт / принятие", e: "Acceptance shall be in written form." },
      { w: "negotiate", t: "вести переговоры", e: "The parties may negotiate the terms before signing." },
      { w: "perform", t: "исполнять / выполнять", e: "Services shall be performed in accordance with the contract." },
      { w: "payment", t: "оплата / платёж", e: "Payment must be made within 15 days of invoice." },
      { w: "invoice", t: "счёт / счёт-фактура", e: "The invoice shall be issued on the last day of the month." },
      { w: "delivery", t: "доставка / передача", e: "Delivery of goods shall be confirmed in writing." },
      { w: "default", t: "неисполнение / дефолт", e: "Default may result in liquidated damages." },
      { w: "penalty", t: "штраф / неустойка", e: "A penalty of 0.1% per day may be charged for late payment." },
      { w: "waiver", t: "отказ от права", e: "A waiver shall not be construed as continuing waiver." },
    ],
    grammarTask:
`Перепишите предложения в пассивном залоге:

1. The company will deliver the goods on Monday.
2. The court must resolve all disputes.
3. Both parties have signed the agreement.
4. The lawyer drafts the contract.
5. They shall pay the invoice within 30 days.

Подсказка: в контрактах пассив подчёркивает действие, а не исполнителя.`,
    grammarAnswers:
`1. The goods will be delivered (by the company) on Monday.
2. All disputes must be resolved by the court.
3. The agreement has been signed by both parties.
4. The contract is drafted by the lawyer.
5. The invoice shall be paid within 30 days.`,
    readingText:
`In Kazakhstan contract law, an offer is considered accepted when the acceptance is received by the offeror. Once accepted, the offer cannot be revoked. Under Article 395 of the Civil Code, acceptance must be unconditional and correspond fully to the terms of the offer. A counter-offer with modified terms is treated as a new offer, not as acceptance. Payment terms are typically negotiated before the contract is signed and must be clearly stated in the payment clause.`,
    readingQuestion: "According to the text, what happens when an acceptance contains modified terms?",
    readingAnswer: "It is treated as a new offer (a counter-offer), not as an acceptance.",
    dictation: "Payment shall be made within fifteen business days following receipt of invoice.",
  },
  3: {
    topic: "Conditional sentences (if-clauses)",
    vocab: [
      { w: "breach", t: "нарушение / нарушить", e: "Breach of contract entitles the other party to damages." },
      { w: "damages", t: "убытки / ущерб", e: "The claimant may seek damages for lost profits." },
      { w: "liable", t: "ответственный / несущий ответственность", e: "The Contractor shall be liable for delays." },
      { w: "indemnify", t: "возместить / освободить от ответственности", e: "The Seller shall indemnify the Buyer against all claims." },
      { w: "remedy", t: "средство защиты права / исправить", e: "The parties shall pursue all available remedies." },
      { w: "compensate", t: "компенсировать", e: "The breaching party must compensate for all losses." },
      { w: "enforce", t: "принудительно исполнить", e: "The court may enforce the arbitration award." },
      { w: "claim", t: "требование / претензия", e: "All claims must be submitted in writing within 30 days." },
      { w: "dispute", t: "спор", e: "Any dispute shall be submitted to arbitration." },
      { w: "arbitration", t: "арбитраж", e: "Arbitration shall take place in Almaty, Kazakhstan." },
    ],
    grammarTask:
`Завершите предложения, используя правильную форму глаголов:

1. If the Contractor (fail) ___ to deliver on time, the Client (be entitled) ___ to a penalty.
2. If either party (breach) ___ this agreement, the other party (have) ___ the right to terminate.
3. If the invoice (not be paid) ___ within 30 days, interest (accrue) ___ at 0.1% per day.
4. Should a dispute arise, the parties (attempt) ___ to resolve it amicably first.
5. If the force majeure event (continue) ___ for more than 60 days, either party (may terminate) ___.

Подсказка: условие 1-го типа — if + Present Simple, Future/Modal.`,
    grammarAnswers:
`1. fails / will be entitled
2. breaches / has
3. is not paid / accrues (will accrue)
4. shall attempt
5. continues / may terminate`,
    readingText:
`Under Kazakhstan law, if a party breaches its contractual obligations, the non-breaching party is entitled to claim damages. Damages may include actual losses (damnum emergens) and lost profits (lucrum cessans). However, the claimant must prove the causal link between the breach and the loss. If the parties have agreed on liquidated damages (неустойка) in the contract, the court may reduce the penalty if it is disproportionate to the actual loss.`,
    readingQuestion: "What must a claimant prove when seeking damages for a breach of contract under Kazakhstan law?",
    readingAnswer: "The causal link between the breach and the loss — i.e. that the breach actually caused the loss.",
    dictation: "If the Contractor fails to perform, the Client shall be entitled to claim damages.",
  },
  4: {
    topic: "Gerunds and infinitives",
    vocab: [
      { w: "force majeure", t: "форс-мажор", e: "Force majeure events include natural disasters and war." },
      { w: "unforeseeable", t: "непредвидимый", e: "The event must be unforeseeable at the time of signing." },
      { w: "prevent", t: "препятствовать / исключать", e: "The flood prevented the Contractor from delivering." },
      { w: "notify", t: "уведомить", e: "The affected party must notify the other party within 5 days." },
      { w: "suspend", t: "приостановить", e: "Performance may be suspended during force majeure." },
      { w: "extend", t: "продлить", e: "The deadline shall be extended by the duration of the event." },
      { w: "resume", t: "возобновить", e: "The parties shall resume performance after the event ends." },
      { w: "excuse", t: "освобождать от ответственности", e: "Force majeure may excuse delay in performance." },
      { w: "circumstance", t: "обстоятельство", e: "Extraordinary circumstances must be documented." },
      { w: "certificate", t: "сертификат / свидетельство", e: "A certificate from the Chamber of Commerce confirms force majeure." },
    ],
    grammarTask:
`Выберите правильную форму (герундий -ing или инфинитив to):

1. The Contractor failed (deliver / to deliver / delivering) the goods on time.
2. Both parties agreed (amend / to amend / amending) the payment clause.
3. The company avoided (breach / to breach / breaching) the contract.
4. The Seller is responsible for (notify / to notify / notifying) the Buyer.
5. The contract requires both parties (sign / to sign / signing) each page.

Подсказка: после fail, agree, require — инфинитив; после avoid, be responsible for — герундий.`,
    grammarAnswers:
`1. to deliver   2. to amend   3. breaching   4. notifying   5. to sign`,
    readingText:
`Force majeure clauses in Kazakhstani contracts typically list events such as natural disasters, war, government actions, and strikes. To invoke force majeure, the affected party must: (1) notify the other party in writing within the time specified in the contract; (2) obtain a certificate from the Kazakhstan Chamber of Commerce or another competent authority confirming the event; and (3) resume performance as soon as reasonably possible after the event ends. Failing to notify within the specified period may result in losing the right to invoke the force majeure clause.`,
    readingQuestion: "What three steps must a party take to successfully invoke a force majeure clause according to the text?",
    readingAnswer: "(1) Notify the other party in writing within the specified time; (2) obtain a certificate from the Chamber of Commerce; (3) resume performance as soon as reasonably possible after the event ends.",
    dictation: "The party must notify the other side in writing within five days of the force majeure event.",
  },
  5: {
    topic: "Reported speech",
    vocab: [
      { w: "confidential", t: "конфиденциальный", e: "All information under this agreement is confidential." },
      { w: "disclosure", t: "раскрытие (информации)", e: "Unauthorized disclosure is strictly prohibited." },
      { w: "proprietary", t: "являющийся собственностью / собственнический", e: "Proprietary information shall not be shared." },
      { w: "protect", t: "защищать", e: "The receiving party must protect confidential data." },
      { w: "third party", t: "третья сторона", e: "Information shall not be disclosed to any third party." },
      { w: "unauthorized", t: "несанкционированный", e: "Unauthorized use of trade secrets is prohibited." },
      { w: "undertake", t: "обязаться / брать на себя обязательство", e: "The parties undertake to maintain confidentiality." },
      { w: "restriction", t: "ограничение", e: "Restrictions on disclosure survive termination for 3 years." },
      { w: "intellectual property", t: "интеллектуальная собственность", e: "All intellectual property remains with the Licensor." },
      { w: "non-disclosure", t: "неразглашение", e: "A non-disclosure agreement was signed before negotiations." },
    ],
    grammarTask:
`Переведите прямую речь в косвенную:

1. The lawyer said: "The contract must be signed by Friday."
2. The client told us: "We will not disclose any confidential information."
3. The judge stated: "The penalty clause is enforceable."
4. The arbitrator announced: "The award has been made in favour of the Claimant."
5. Counsel advised: "You should include a jurisdiction clause in every agreement."

Подсказка: в косвенной речи время сдвигается назад (must → had to, will → would, has been → had been).`,
    grammarAnswers:
`1. The lawyer said (that) the contract had to be signed by Friday.
2. The client told us (that) they would not disclose any confidential information.
3. The judge stated (that) the penalty clause was enforceable.
4. The arbitrator announced (that) the award had been made in favour of the Claimant.
5. Counsel advised (that) we should include a jurisdiction clause in every agreement.`,
    readingText:
`Non-disclosure agreements (NDAs) are widely used in Kazakhstan's business practice before entering into major commercial transactions. Under an NDA, both parties undertake to protect each other's proprietary information and trade secrets. The definition of confidential information should be drafted broadly enough to cover all sensitive data but specifically enough to be enforceable. Under Kazakhstan law, breach of an NDA may result in damages for actual losses plus compensation for damage to business reputation.`,
    readingQuestion: "Why should the definition of confidential information be both broad and specific in an NDA?",
    readingAnswer: "Broad enough to cover all sensitive data, yet specific enough to be legally enforceable.",
    dictation: "The receiving party undertakes not to disclose confidential information to any third party.",
  },
  6: {
    topic: "Недельный тест",
    vocab: [
      { w: "termination", t: "расторжение / прекращение", e: "Termination requires 30 days' written notice." },
      { w: "jurisdiction", t: "юрисдикция", e: "This agreement is subject to the jurisdiction of RK courts." },
      { w: "governing law", t: "применимое право", e: "The governing law of this contract is Kazakhstan law." },
      { w: "amendment", t: "поправка / изменение", e: "Any amendment must be in writing and signed by both parties." },
      { w: "addendum", t: "дополнение к договору", e: "The addendum was attached to the original agreement." },
      { w: "schedule", t: "приложение / расписание", e: "The payment schedule is attached as Schedule 1." },
      { w: "warranty", t: "гарантия / заверение", e: "The Seller warrants that goods conform to specifications." },
      { w: "representation", t: "заверение / заявление", e: "All representations are incorporated into this agreement." },
      { w: "severability", t: "делимость (положений договора)", e: "If one clause is void, the rest of the contract remains valid." },
      { w: "entire agreement", t: "полнота соглашения", e: "This agreement constitutes the entire agreement between the parties." },
    ],
    grammarTask: "WEEKLY_TEST",
    grammarAnswers: "",
    readingText: "",
    readingQuestion: "",
    readingAnswer: "",
    dictation: "This agreement constitutes the entire agreement and supersedes all prior negotiations.",
  },
};

const WEEKLY_TEST = [
  { question: "Choose the correct modal verb: 'The Contractor ___ deliver the goods within 10 days.'",
    options: ["may", "shall", "would", "could"], answer: 1, topic: "Modal verbs" },
  { question: "Transform to passive voice: 'Both parties signed the agreement.'",
    options: ["Both parties were signing the agreement.", "The agreement was signed by both parties.",
      "The agreement has been signing by both parties.", "The agreement signed by both parties."],
    answer: 1, topic: "Passive voice" },
  { question: "What is the meaning of 'breach of contract'?",
    options: ["Signing a contract", "Fulfilling contractual obligations",
      "Failure to perform contractual obligations", "Extending the contract term"],
    answer: 2, topic: "Vocabulary – breach" },
  { question: "Complete the conditional: 'If the invoice is not paid, interest ___ accrue at 0.1% per day.'",
    options: ["will", "would", "shall", "Both 'will' and 'shall' are correct"], answer: 3, topic: "Conditionals" },
  { question: "Choose the correct form: 'The company avoided ___ the contract.'",
    options: ["to breach", "breach", "breaching", "breached"], answer: 2, topic: "Gerunds and infinitives" },
  { question: "What does 'force majeure' mean in contract law?",
    options: ["Voluntary termination of the contract", "An unforeseeable event that prevents contract performance",
      "Intentional breach of contract", "A penalty clause"], answer: 1, topic: "Vocabulary – force majeure" },
  { question: "Reported speech: The lawyer said: 'The contract must be signed.' → The lawyer said that…",
    options: ["the contract must be signed.", "the contract had to be signed.",
      "the contract will be signed.", "the contract may be signed."], answer: 1, topic: "Reported speech" },
  { question: "Which word means 'not able to be foreseen'?",
    options: ["unenforceable", "unauthorized", "unforeseeable", "unconditional"], answer: 2, topic: "Vocabulary – force majeure" },
  { question: "Under Kazakhstan law, if a party breaches an NDA, the other party may claim:",
    options: ["Only a symbolic compensation", "Damages for actual losses and damage to business reputation",
      "Only the return of confidential documents", "Nothing unless criminal proceedings are initiated"],
    answer: 1, topic: "NDA – Kazakhstan law" },
  { question: "What is a 'severability clause'?",
    options: ["A clause about payment deadlines",
      "A clause stating that if one provision is void, the rest of the contract remains valid",
      "A clause about termination notice periods", "A clause limiting liability"],
    answer: 1, topic: "Contract structure" },
];
