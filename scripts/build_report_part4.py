"""Chapters 6–9 plus appendix."""
exec(open("/app/scripts/build_report_part3.py").read())

from docx.shared import Pt as _Pt


def code_block(text):
    for line in text.rstrip().split("\n"):
        p = doc.add_paragraph()
        run = p.add_run(line if line.strip() else " ")
        run.font.name = "Courier New"
        run.font.size = _Pt(9)
        run.element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = _Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    doc.add_paragraph()


def code_from(path, start, end, caption):
    para(caption, bold=True, align="left", space_after=4)
    with open(path) as handle:
        lines = handle.read().split("\n")[start - 1:end]
    code_block("\n".join(lines))


# =====================  CHAPTER 6  ============================================
chapter(6, "SYSTEM TESTING")
heading("6.1  TESTING DEFINITION")
para(
    "Software testing is the disciplined execution of a system with the intent of revealing the "
    "difference between its specified and its observed behaviour. It is a destructive activity "
    "undertaken for a constructive purpose: a test that passes provides only weak evidence of "
    "correctness, whereas a test that fails provides strong and actionable evidence of a defect. For "
    "this project testing carried an additional burden beyond conventional functional verification. "
    "Because the platform makes claims about the provenance of its outputs — that every evidence "
    "quotation is an exact substring of the analysed email, that a credential-soliciting message is "
    "never marked safe, that a non-safe message never receives a drafted reply, and that every "
    "dashboard figure is derived from stored data — these claims are themselves testable properties, "
    "and the test design treats them as first-class assertions.")
heading("6.2  TESTING OBJECTIVE")
bullets([
    "To verify that each analytical function produces the specified output for representative, boundary "
    "and adversarial inputs.",
    "To verify that every endpoint returns the declared schema with the correct status code, including "
    "the correct error status for a resource that does not exist.",
    "To verify the safety invariants: no safe verdict for a credential or payment solicitation, and no "
    "drafted reply for a suspicious or dangerous verdict.",
    "To verify the evidence invariant: every quotation returned in an analysis is an exact substring of "
    "the submitted email text.",
    "To verify the fallback invariant: an analysis completes successfully and reports the builtin "
    "engine when the local model server is unavailable.",
    "To verify that the client and server schemas do not drift, by running the type-checking gate.",
    "To verify the complete user journey in a real browser without console errors or failed network "
    "requests.",
    "To verify accessibility and reduced-motion behaviour of the interface.",
])
heading("6.3  TYPES OF TESTING")
sub("6.3.1  Unit testing")
para(
    "Each analytical function — indicator detection, key-information extraction, category "
    "classification, priority assignment, reply construction and the descriptive statistics helpers — "
    "is a pure function and was exercised directly with literal inputs covering the expected case, the "
    "empty case, the maximal case and the adversarial case.")
sub("6.3.2  Integration testing")
para(
    "Every endpoint was exercised over HTTP against the running service, asserting the status code and "
    "the presence and type of each field of the declared response, with the analysis endpoint driven by "
    "a set of prepared emails spanning the interview-invitation, invoice, academic-notice, promotional "
    "and phishing categories.")
sub("6.3.3  System and end-to-end testing")
para(
    "The complete journey was automated in a headless browser driving the real interface by its test "
    "identifiers: landing page, entry to the workspace, submission of an email through the paste "
    "editor, inspection of the returned verdict, evidence, action items and draft reply, tone "
    "switching, recording of a correction, navigation to the Spam and Security Centre, selection of a "
    "threat-matrix quadrant and verification that the flagged-mail table filtered accordingly, and "
    "navigation to the Dataset Explorer and the exploratory dashboard with label filtering. The run "
    "asserted the absence of browser console errors and of any network response with a status of four "
    "hundred or above.")
sub("6.3.4  Regression testing")
para(
    "The endpoint smoke set, the type-checking gate and the end-to-end journey were re-run after every "
    "change. A defect once fixed was retained as a test, so the suite grew monotonically.")
sub("6.3.5  Negative, boundary and resilience testing")
para(
    "Empty bodies, single-word bodies, an eight-thousand-character body, a body consisting only of a "
    "hyperlink, an unknown analysis identifier, a malformed payload and a deliberately stopped model "
    "server were all exercised to confirm that the system degrades in the specified manner rather than "
    "failing.")
sub("6.3.6  Usability and accessibility testing")
para(
    "Keyboard-only traversal of every route, operation of the command palette, focus visibility, the "
    "pairing of every colour-coded status with a text label, and the suppression of the pointer effect "
    "and entrance animations under a reduced-motion preference were each verified manually and, where "
    "automatable, in the browser suite.")
heading("6.4  TEST CASES")
para("Table 6.1  Unit test cases and results", bold=True, align="left", space_after=4)
table(["No", "Test case", "Input", "Expected result", "Status"], [
    ["U01", "Credential solicitation detected", "Body requesting a password reset with a link",
     "Credential-request indicator fires with a quotation", "Pass"],
    ["U02", "Urgency detected", "Subject containing an account-closure threat",
     "Urgency indicator fires; priority raised", "Pass"],
    ["U03", "Link counting", "Body with two hyperlinks", "Link count equals two", "Pass"],
    ["U04", "Clean message produces no indicator", "Ordinary project update",
     "Empty indicator list; safe verdict", "Pass"],
    ["U05", "Date and time extraction", "Body naming 12 October 2026 at 10:30 AM",
     "Both facts extracted verbatim", "Pass"],
    ["U06", "Category classification", "Interview invitation text", "Category is Career", "Pass"],
    ["U07", "Low-content detection", "Body of two words", "Low-content flag set", "Pass"],
    ["U08", "Descriptive statistics", "Known list of lengths",
     "Minimum, median, mean and maximum correct", "Pass"],
    ["U09", "Length binning", "Boundary values on a bin edge",
     "Value assigned to the lower bin only", "Pass"],
    ["U10", "Reply tone selection", "Same facts with four tones",
     "Four distinct drafts, all grounded in the facts", "Pass"],
], widths=[0.4, 1.5, 1.6, 2.0, 0.6])
para("Table 6.2  Integration test cases for REST endpoints", bold=True, align="left", space_after=4)
table(["No", "Endpoint", "Expected result", "Status"], [
    ["I01", "POST /api/analysis", "200 with a complete analysis document", "Pass"],
    ["I02", "GET /api/emails/{id}", "200 with the stored analysis", "Pass"],
    ["I03", "GET /api/emails/{unknown}", "404 with a handled error payload", "Pass"],
    ["I04", "GET /api/overview", "200 with counters, health and distributions", "Pass"],
    ["I05", "GET /api/security", "200 with totals, four matrix cells and indicators", "Pass"],
    ["I06", "GET /api/dataset", "200 with counts, statistics and a row preview", "Pass"],
    ["I07", "GET /api/eda", "200 with class balance and all distributions", "Pass"],
    ["I08", "GET /api/model-insights", "200 with comparison, matrix and importance", "Pass"],
    ["I09", "GET /api/ai-status", "200 reporting model availability accurately", "Pass"],
    ["I10", "POST /api/emails/{id}/reply", "200 with a regenerated draft in the requested tone", "Pass"],
    ["I11", "POST /api/feedback", "200; correction stored and reflected in the analysis", "Pass"],
    ["I12", "POST /api/feedback with undo", "200; the previous correction is reversed", "Pass"],
    ["I13", "DELETE /api/emails/{id}", "200; the record is removed from the corpus", "Pass"],
], widths=[0.4, 1.9, 3.2, 0.6])
para("Table 6.3  End-to-end user journey test cases", bold=True, align="left", space_after=4)
table(["No", "Scenario", "Expected result", "Status"], [
    ["E01", "Landing page to workspace", "Dashboard renders with live metrics", "Pass"],
    ["E02", "Analyse a genuine interview invitation",
     "Safe verdict, Career category, action items, draft reply present", "Pass"],
    ["E03", "Analyse a credential-phishing message",
     "Dangerous verdict, indicators listed, reply suppressed", "Pass"],
    ["E04", "Switch the reply tone", "Draft is regenerated in the selected tone", "Pass"],
    ["E05", "Record a correction and undo it", "Correction stored, then reversed", "Pass"],
    ["E06", "Filter by a threat-matrix quadrant", "Flagged-mail table filters in place", "Pass"],
    ["E07", "Expand a security indicator", "Explanation is revealed", "Pass"],
    ["E08", "Filter the dataset preview by label", "Only matching rows are listed", "Pass"],
    ["E09", "Traverse every route from the command palette", "Every route renders", "Pass"],
    ["E10", "Console and network assertion across the journey",
     "No console errors and no response of status 400 or above", "Pass"],
], widths=[0.4, 1.9, 3.2, 0.6])
para("Table 6.4  Negative and boundary test cases", bold=True, align="left", space_after=4)
table(["No", "Condition", "Expected behaviour", "Status"], [
    ["N01", "Empty body submitted", "Low-content flag; a request for more detail", "Pass"],
    ["N02", "Eight-thousand-character body", "Analysis completes; no layout overflow", "Pass"],
    ["N03", "Body consisting only of a hyperlink", "Suspicious-link indicator; non-safe verdict", "Pass"],
    ["N04", "Local model server stopped", "Analysis completes with the builtin engine badge", "Pass"],
    ["N05", "Malformed request payload", "422 with a field-level validation message", "Pass"],
    ["N06", "Legacy record with an unrecognised label",
     "Tolerant loader normalises the value; aggregate succeeds", "Pass"],
    ["N07", "Empty corpus", "Every dashboard renders its instructive empty state", "Pass"],
    ["N08", "Reduced-motion preference enabled", "Pointer effect and entrance motion disabled", "Pass"],
], widths=[0.4, 1.9, 3.2, 0.6])
para(
    "All recorded cases pass against the delivered build. The two limitations already stated in "
    "Section 3.6.3 remain and are restated here so that the test record is not read as a stronger claim "
    "than it supports: the comparative model evaluation on the Model Insights page is a reference "
    "evaluation labelled as illustrative in the interface, and the corpus consists of the emails the "
    "user has submitted and is therefore not a random sample of email in general.")

# =====================  CHAPTER 7  ============================================
chapter(7, "CONCLUSION")
heading("7.1  SUMMARY")
para(
    "This Capstone Project set out to answer a practical question: can the everyday work of reading, "
    "judging and answering email be turned into a transparent analytical process rather than an opaque "
    "classification? MailMind AI demonstrates that it can. A single email submitted to the platform is "
    "cleaned, tokenised, measured, classified, scanned for security indicators, prioritised, explained, "
    "reduced to a structured fact set and — when and only when it is safe to do so — answered with a "
    "draft in the tone the user selects. The output is not a label but a report, and every element of "
    "that report can be traced to the text that produced it.")
para(
    "Three properties distinguish the delivered system. The first is that explainability is a "
    "constraint rather than a feature: an analysis is rejected unless every quotation it cites is an "
    "exact substring of the analysed message, which means the platform cannot assert a reason it cannot "
    "evidence. The second is that safety is enforced structurally: hard constraints override the "
    "numeric score so that a credential or payment solicitation can never be marked safe, and reply "
    "generation is gated on the verdict so the platform cannot be used to correspond with an attacker. "
    "The third is that the data-science layer is inspectable: the record count, class balance, "
    "missing-value count, duplicate count, feature statistics, token distributions, class distributions "
    "and threat cross-tabulation are all published inside the product and computed from the live corpus "
    "at request time, with any illustrative figure explicitly labelled.")
para(
    "From an engineering perspective the project delivered a complete, running three-tier application: "
    "a strict-mode TypeScript React interface across eight views, a validated FastAPI service exposing "
    "thirteen endpoints on a single prefixed router, a document schema designed around the shape of an "
    "analysis, an optional locally hosted generative stage with a deterministic fallback that keeps the "
    "system available under failure, and a human-in-the-loop correction facility that converts user "
    "disagreement into a labelled dataset. From an applied-data-science perspective it exercised the "
    "full lifecycle — acquisition, preparation, exploratory analysis, feature engineering, modelling, "
    "explainability, generative augmentation, evaluation, deployment and feedback — and made each "
    "stage visible rather than implicit.")
para(
    "The limitations are stated plainly. The platform analyses submitted messages rather than "
    "connecting to a live mailbox. The detection logic is interpretable and rule-based, which buys "
    "explainability and testability at the cost of the raw discriminative power a large supervised "
    "model would bring, and it will not recognise a novel social-engineering pattern that uses none of "
    "the enumerated indicator families. The lexical resources are English-language. The comparative "
    "model evaluation is a reference evaluation rather than the product of a live training run. Each of "
    "these is a boundary of the current iteration rather than a defect, and each maps directly onto one "
    "of the enhancements below.")
heading("7.2  FUTURE ENHANCEMENT")
bullets([
    "Supervised model training inside the platform, seeded by the accumulated human corrections, so "
    "that the model comparison, confusion matrix and feature importance reported on the Model Insights "
    "page become the measured output of a live training run rather than a reference evaluation.",
    "Transformer-based classification using a fine-tuned sentence encoder, with the rule-based scanner "
    "retained as an interpretable second opinion so that explainability is not sacrificed for accuracy.",
    "Genuine attribution values computed with an established attribution method over the trained "
    "model, replacing the current influencing-factor visualisation with per-feature contributions.",
    "Mailbox connectivity over an authenticated provider interface, with incremental ingestion, so that "
    "the corpus becomes a live mailbox rather than a submitted set.",
    "Verification of cryptographic mail authentication — sender policy framework, domain-keys "
    "identified mail and domain-based message authentication — which requires the full message headers "
    "and would substantially strengthen the sender-mismatch indicator.",
    "Attachment and rich-document parsing, so that portable-document and word-processor attachments can "
    "be analysed rather than merely noted.",
    "Multilingual support, beginning with the construction of category and indicator lexicons for "
    "additional languages and the detection of the message language before analysis.",
    "Semantic natural-language search over the corpus using vector embeddings, so that a query such as "
    "\"which emails have deadlines this week\" can be answered directly.",
    "Model monitoring with drift detection over the incoming class distribution and the confidence "
    "distribution, alerting when the live distribution diverges from the training distribution.",
    "Multi-user support with authentication and per-user data isolation, which was deliberately "
    "excluded from this iteration but is a prerequisite for any shared deployment.",
    "Scheduled digest reporting, summarising the analyses of a period and the security posture of the "
    "mailbox, delivered on a recurring schedule.",
])

# =====================  CHAPTER 8  ============================================
chapter(8, "APPENDIX")
heading("8.1  SCREENSHOTS")
para(
    "The following screenshots were captured from the running deployment of MailMind AI and show the "
    "delivered interface with live data drawn from the analysis corpus.")
figure("01_landing.png", "Figure 8.1  Landing page of the platform")
figure("02_dashboard.png", "Figure 8.2  Intelligence overview dashboard with live aggregate metrics")
figure("03_analyze.png", "Figure 8.3  Analyze Email workspace with the paste editor and file dropzone")
figure("04_email_analysis.png", "Figure 8.4  Email analysis result showing the verdict, reason and evidence")
figure("05_email_analysis_reply.png", "Figure 8.5  Action items, recommended action and the tone-switchable AI reply")
figure("06_spam_security.png", "Figure 8.6  Spam and Security Centre with the two-dimensional threat matrix")
figure("07_model_insights.png", "Figure 8.7  Model Insights page with the comparison table and pipeline")
figure("08_dataset.png", "Figure 8.8  Dataset Explorer with data-quality measures and feature statistics")
figure("09_eda.png", "Figure 8.9  Exploratory Data Analysis dashboard — class balance and token frequency")
figure("10_eda_lower.png", "Figure 8.10  Length distributions, signal frequency and class distributions")

heading("8.2  CODING")
para(
    "The excerpts below are taken verbatim from the delivered source tree and illustrate the "
    "declarative schema, the analytical logic, the typed client boundary and the presentation of the "
    "security analytics. Complete listings are contained in the accompanying source archive.")
code_from("/app/backend/models/mailmind.py", 1, 62,
          "Listing 8.1  Analysis document schema (backend/models/mailmind.py)")
code_from("/app/backend/routers/mailmind.py", 42, 136,
          "Listing 8.2  Security indicator scanner and key-information extraction (backend/routers/mailmind.py)")
code_from("/app/backend/routers/mailmind.py", 666, 760,
          "Listing 8.3  Security analytics and threat-matrix endpoint (backend/routers/mailmind.py)")
code_from("/app/frontend/src/lib/api.ts", 1, 46,
          "Listing 8.4  Typed client fetch boundary (frontend/src/lib/api.ts)")
code_from("/app/frontend/src/pages/Spam.tsx", 1, 40,
          "Listing 8.5  Spam and Security Centre view (frontend/src/pages/Spam.tsx)")

heading("8.3  DATA DICTIONARY")
para("Table 8.1  Data dictionary of the analysis document", bold=True, align="left", space_after=4)
table(["Field", "Type", "Constraint", "Meaning"], [
    ["id", "String", "UUID, unique", "Identifier of the analysis"],
    ["sender", "String", "Required", "Display name of the sender as submitted"],
    ["sender_email", "String", "Required", "Sender address used for domain analysis"],
    ["subject", "String", "Required", "Original subject line"],
    ["body", "String", "Required", "Original message body, preserved verbatim"],
    ["preview", "String", "Derived", "Truncated body used in list views"],
    ["category", "String", "One of seven categories", "Semantic class of the message"],
    ["category_confidence", "Integer", "0 to 100", "Confidence of the category decision"],
    ["priority", "String", "One of five levels", "Assigned urgency level"],
    ["verdict", "String", "safe, suspicious, dangerous", "Safety assessment"],
    ["spam_status", "String", "Legitimate, Suspicious, Spam", "Presentation label of the verdict"],
    ["spam_probability", "Integer", "0 to 100", "Aggregate spam score"],
    ["phishing_risk", "String", "Low, Medium, High", "Banded phishing risk"],
    ["phishing_score", "Integer", "0 to 100", "Numeric phishing score"],
    ["security_indicators", "Array of strings", "May be empty", "Names of the indicators that fired"],
    ["evidence", "Array of objects", "Quotation must be an exact substring", "Supporting quotations and reasons"],
    ["reason", "String", "Required", "Plain-language justification of the verdict"],
    ["summary", "String", "Required", "One-sentence statement of the sender's intent"],
    ["intent", "String", "Required", "Detected communicative intent"],
    ["action_items", "Array of objects", "Deadline may be null", "Tasks the recipient must perform"],
    ["key_information", "Array of strings", "May be empty", "Structured facts extracted from the text"],
    ["entities", "Array of strings", "May be empty", "Organisations, people and places detected"],
    ["recommended_action", "String", "reply, ignore, report, verify_sender", "Suggested next step"],
    ["recommendation_text", "String", "Required", "Narrative form of the recommendation"],
    ["generated_response", "String or null", "Null when the verdict is not safe", "Draft reply body"],
    ["reply_subject", "String", "May be empty", "Subject line of the draft reply"],
    ["reply_tone", "String", "professional, formal, friendly, short", "Tone of the draft reply"],
    ["engine", "String", "ollama or builtin", "Generator that produced the result"],
    ["confidence", "Integer", "0 to 100", "Overall confidence of the analysis"],
    ["low_content", "Boolean", "Default false", "Message too short for a confident analysis"],
    ["user_correction", "String or null", "Safe, Spam, Phishing or null", "Human correction of the verdict"],
    ["action_required", "Boolean", "Derived", "Whether a response is needed"],
    ["model_version", "String", "Required", "Version of the analytical logic"],
    ["is_simulated", "Boolean", "Default true", "Marks demonstration records"],
    ["date", "String", "ISO date", "Display date of the analysis"],
    ["created_at", "Date", "Server-anchored", "Creation timestamp"],
], widths=[1.4, 1.1, 1.7, 2.0])

# =====================  CHAPTER 9  ============================================
chapter(9, "BIBLIOGRAPHY AND REFERENCES")
references = [
    "Sahami, M., Dumais, S., Heckerman, D. and Horvitz, E., “A Bayesian Approach to Filtering Junk "
    "E-Mail”, AAAI Workshop on Learning for Text Categorization, 1998.",
    "Androutsopoulos, I., Koutsias, J., Chandrinos, K. V. and Spyropoulos, C. D., “An Experimental "
    "Comparison of Naive Bayesian and Keyword-Based Anti-Spam Filtering with Personal E-mail Messages”, "
    "Proceedings of SIGIR, 2000.",
    "Metsis, V., Androutsopoulos, I. and Paliouras, G., “Spam Filtering with Naive Bayes — Which Naive "
    "Bayes?”, Third Conference on Email and Anti-Spam (CEAS), 2006.",
    "Fette, I., Sadeh, N. and Tomasic, A., “Learning to Detect Phishing Emails”, Proceedings of the "
    "16th International Conference on World Wide Web, 2007.",
    "Chandrasekaran, M., Narayanan, K. and Upadhyaya, S., “Phishing Email Detection Based on Structural "
    "Properties”, NYS Cyber Security Conference, 2006.",
    "Ribeiro, M. T., Singh, S. and Guestrin, C., “Why Should I Trust You? Explaining the Predictions of "
    "Any Classifier”, Proceedings of KDD, 2016.",
    "Lundberg, S. M. and Lee, S.-I., “A Unified Approach to Interpreting Model Predictions”, Advances "
    "in Neural Information Processing Systems 30, 2017.",
    "Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, L. and "
    "Polosukhin, I., “Attention Is All You Need”, Advances in Neural Information Processing Systems 30, "
    "2017.",
    "Devlin, J., Chang, M.-W., Lee, K. and Toutanova, K., “BERT: Pre-training of Deep Bidirectional "
    "Transformers for Language Understanding”, Proceedings of NAACL-HLT, 2019.",
    "Salton, G. and Buckley, C., “Term-Weighting Approaches in Automatic Text Retrieval”, Information "
    "Processing and Management, Volume 24, Issue 5, 1988.",
    "Bird, S., Klein, E. and Loper, E., Natural Language Processing with Python, O'Reilly Media, 2009.",
    "Jurafsky, D. and Martin, J. H., Speech and Language Processing, 3rd edition draft, 2024.",
    "Géron, A., Hands-On Machine Learning with Scikit-Learn, Keras and TensorFlow, 3rd edition, "
    "O'Reilly Media, 2022.",
    "McKinney, W., Python for Data Analysis, 3rd edition, O'Reilly Media, 2022.",
    "Tukey, J. W., Exploratory Data Analysis, Addison-Wesley, 1977.",
    "Wickham, H., “Tidy Data”, Journal of Statistical Software, Volume 59, Issue 10, 2014.",
    "Molnar, C., Interpretable Machine Learning: A Guide for Making Black Box Models Explainable, "
    "2nd edition, 2022.",
    "FastAPI Documentation, https://fastapi.tiangolo.com, accessed 2026.",
    "Pydantic Documentation, https://docs.pydantic.dev, accessed 2026.",
    "MongoDB Manual and Motor Driver Documentation, https://www.mongodb.com/docs, accessed 2026.",
    "React Documentation, https://react.dev, accessed 2026.",
    "TypeScript Handbook, https://www.typescriptlang.org/docs, accessed 2026.",
    "Vite Documentation, https://vite.dev, accessed 2026.",
    "Tailwind CSS Documentation, https://tailwindcss.com/docs, accessed 2026.",
    "TanStack Query Documentation, https://tanstack.com/query, accessed 2026.",
    "Ollama Documentation, https://ollama.com, accessed 2026.",
    "Playwright Documentation, https://playwright.dev, accessed 2026.",
    "Web Content Accessibility Guidelines (WCAG) 2.2, World Wide Web Consortium, 2023.",
    "Anti-Phishing Working Group, Phishing Activity Trends Reports, https://apwg.org, accessed 2026.",
    "Verizon, Data Breach Investigations Report, 2024.",
]
for index, reference in enumerate(references, start=1):
    para(f"[{index}]  {reference}", space_after=6)

doc.save(OUT)
print("report written to", OUT)
