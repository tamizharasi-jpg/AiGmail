"""Chapters 4–5."""
exec(open("/app/scripts/build_report_part2.py").read())

# =====================  CHAPTER 4  ============================================
chapter(4, "SYSTEM DESIGN")
para(
    "This chapter presents the design of the system: the architectural decomposition, the flow of data "
    "through it, the analytical pipeline, the external interface and the persistent schema. The design "
    "goal throughout was separation of concerns — the presentation tier holds no analytical logic, the "
    "analytical tier holds no presentation logic, and the two communicate only through an explicitly "
    "typed contract.")

heading("4.1  ARCHITECTURAL DESIGN")
para(
    "The system follows a three-tier architecture. The presentation tier is a React single-page "
    "application. The application tier is a FastAPI service exposing a versioned REST interface under a "
    "single path prefix. The data tier is a MongoDB instance. An auxiliary service — the local Ollama "
    "model server — is attached to the application tier and is treated as optional: the application "
    "tier detects its availability and adapts.")
para("Figure 4.1  Three-tier system architecture of MailMind AI", bold=True, align="center",
     space_after=4)
para(
    "    +-----------------------------------------------------------+\n"
    "    |  PRESENTATION TIER — React 19 + TypeScript + Vite         |\n"
    "    |  Landing · Dashboard · Analyze · Analysis view            |\n"
    "    |  Spam & Security · Model Insights · Dataset · EDA         |\n"
    "    |  Typed fetch layer  +  TanStack Query cache               |\n"
    "    +---------------------------+-------------------------------+\n"
    "                                |  HTTPS / JSON over /api\n"
    "    +---------------------------v-------------------------------+\n"
    "    |  APPLICATION TIER — FastAPI on Uvicorn (Python 3.11)      |\n"
    "    |  Pydantic validation  ·  analysis router                  |\n"
    "    |  Cleaning · NLP · Feature engineering · Classification    |\n"
    "    |  Security scanner · Priority scoring · Explainability     |\n"
    "    |  Extraction  ->  Generation (gated)  ->  Persistence      |\n"
    "    +------+--------------------------------------+-------------+\n"
    "           |                                      |\n"
    "    +------v---------+                   +--------v-----------+\n"
    "    |  DATA TIER     |                   |  LOCAL LLM SERVICE |\n"
    "    |  MongoDB       |                   |  Ollama (optional) |\n"
    "    |  emails,       |                   |  rule-based        |\n"
    "    |  feedback      |                   |  fallback if down  |\n"
    "    +----------------+                   +--------------------+",
    size=10, align="left", space_after=12)
para(
    "Three design rules govern the boundary between the tiers. Every backend route is registered on a "
    "single router mounted under the /api prefix, so the surface of the service is enumerable in one "
    "place. Every client request is issued through one typed fetch helper against a relative path, so "
    "the client is independent of the deployment host and the same build works in development behind a "
    "proxy and in production behind a single origin. Every request and response body is a declared "
    "schema on the server with a hand-written counterpart interface on the client, so a change to a "
    "field is a change in two files that are edited together and verified by the type-checking gate.")

heading("4.2  DATA FLOW DESIGN")
sub("4.2.1  Level 0 — context diagram")
para("Figure 4.2  Data flow diagram – level 0 (context diagram)", bold=True, align="center",
     space_after=4)
para(
    "        +--------+        email (sender, subject, body)        +-------------------+\n"
    "        |        | ------------------------------------------> |                   |\n"
    "        |  USER  |                                             |   MAILMIND  AI    |\n"
    "        |        | <------------------------------------------ |     PLATFORM      |\n"
    "        +--------+   verdict, evidence, category, priority,    +---------+---------+\n"
    "                     summary, action items, draft reply                  |\n"
    "                                                                         v\n"
    "                                                              +---------------------+\n"
    "                                                              |  analysis corpus    |\n"
    "                                                              |  (MongoDB)          |\n"
    "                                                              +---------------------+",
    size=10, align="left", space_after=12)
sub("4.2.2  Level 1 — analysis pipeline")
para("Figure 4.3  Data flow diagram – level 1 (analysis pipeline)", bold=True, align="center",
     space_after=4)
para(
    "   email text\n"
    "       |\n"
    "       v\n"
    "  [1 INGEST] --> raw sender / subject / body\n"
    "       |\n"
    "       v\n"
    "  [2 CLEAN] --> normalised text (original preserved for evidence quoting)\n"
    "       |\n"
    "       v\n"
    "  [3 NLP] --> tokens, stop-word-filtered term list\n"
    "       |\n"
    "       v\n"
    "  [4 FEATURES] --> lengths, link count, special-character count, markup flag\n"
    "       |\n"
    "       +--------------------------+--------------------------+\n"
    "       v                          v                          v\n"
    "  [5 CATEGORY]             [6 SECURITY SCAN]          [7 PRIORITY]\n"
    "  category + confidence    indicators, evidence,       priority level\n"
    "                           spam probability,\n"
    "                           phishing risk, verdict\n"
    "       |                          |                          |\n"
    "       +--------------------------+--------------------------+\n"
    "                                  v\n"
    "                        [8 FACT EXTRACTION]\n"
    "                dates, times, venues, amounts, deadlines,\n"
    "                requests, links, named organisations\n"
    "                                  |\n"
    "                verdict == safe ?  |  verdict != safe\n"
    "              +-------------------+--------------------+\n"
    "              v                                        v\n"
    "     [9 GENERATION]                          [9' SUPPRESS REPLY]\n"
    "  Ollama with strict schema                 recommend report /\n"
    "  -> validate -> accept                     verify sender / ignore\n"
    "  on failure -> rule-based draft\n"
    "              |                                        |\n"
    "              +-------------------+--------------------+\n"
    "                                  v\n"
    "                        [10 PERSIST + RESPOND]\n"
    "                   store analysis document, return schema",
    size=10, align="left", space_after=12)

heading("4.3  PROCESSING PIPELINE DESIGN")
para("Figure 4.4  Machine learning and NLP processing pipeline", bold=True, align="center",
     space_after=4)
para(
    "  Raw email -> Cleaning -> NLP -> Feature engineering -> Category model\n"
    "            -> Spam / phishing model -> Priority model -> Explainability\n"
    "            -> Information extraction -> Generative AI -> Final intelligence",
    size=11, align="center", space_after=10)
para(
    "The pipeline is deliberately staged so that each stage has a single responsibility and a "
    "well-defined input and output. This yields three practical advantages. The stages are "
    "independently testable, because each is a pure function of its input. A failure is localisable, "
    "because the stage boundaries are the natural points at which to inspect intermediate state. And "
    "the generative stage receives a structured fact set rather than raw prose, which is the single "
    "most effective measure taken against fabricated content in the drafted reply.")

heading("4.4  INTERFACE DESIGN")
para(
    "The interface is organised around a persistent desktop shell: a two-hundred-and-fifty-pixel "
    "collapsible sidebar carrying the workspace navigation and the model-status panel, a top bar "
    "carrying the breadcrumb, and a main content region. A command palette bound to Control-K or "
    "Command-K provides keyboard navigation to every route. The visual language is dark-first, using a "
    "near-black background, dark charcoal translucent panels, an electric cyan primary accent and a "
    "soft violet secondary accent, with a restrained motion vocabulary. The following nine routes make "
    "up the application.")
table(["Route", "View", "Purpose"], [
    ["/", "Landing", "Product introduction and entry point to the workspace"],
    ["/dashboard", "Intelligence overview", "Aggregate metrics, inbox health, distributions, recent analyses"],
    ["/analyze", "Analyze Email", "Paste or upload an email and start an analysis"],
    ["/inbox/:id", "Analysis view", "Verdict, evidence, action items, recommendation and draft reply"],
    ["/spam", "Spam & Security Centre", "Threat matrix, indicator frequencies, flagged-mail table"],
    ["/model-insights", "Model Insights", "Model comparison, confusion matrix, feature importance, pipeline"],
    ["/dataset", "Dataset Explorer", "Record counts, data quality, feature statistics, row preview"],
    ["/eda", "Exploratory Data Analysis", "Class balance, length and token distributions, signal frequency"],
    ["*", "Redirect", "Unknown paths return to the landing page"],
], widths=[1.3, 1.8, 3.1])

heading("4.5  REST INTERFACE SPECIFICATION")
para("Table 4.1  REST application programming interface specification", bold=True, align="left",
     space_after=4)
table(["Method and path", "Request", "Response"], [
    ["POST /api/analysis", "sender, subject, body", "Complete analysis document for the submitted email"],
    ["GET /api/emails", "page, page size, filter", "Paginated list of stored analyses with the total count"],
    ["GET /api/emails/{id}", "path identifier", "A single stored analysis, or 404 if it does not exist"],
    ["DELETE /api/emails/{id}", "path identifier", "Deletion acknowledgement"],
    ["POST /api/emails/{id}/reply", "tone", "Regenerated draft reply, subject, tone and engine used"],
    ["GET /api/overview", "—", "Aggregate counters, inbox health, trend and distributions"],
    ["GET /api/analytics", "period", "Time-series volume, confidence distribution, correction counts"],
    ["GET /api/security", "—", "Security totals, threat matrix, indicator frequencies, flagged mail"],
    ["GET /api/dataset", "—", "Record counts, quality measures, feature statistics, row preview"],
    ["GET /api/eda", "—", "Class balance, length distributions, token and character frequencies"],
    ["GET /api/model-insights", "—", "Model comparison, confusion matrix, feature importance"],
    ["GET /api/ai-status", "—", "Availability of the local model server and the model name"],
    ["POST /api/feedback", "email id, correction, undo", "Stored feedback acknowledgement and message"],
], widths=[2.0, 1.6, 2.6])

heading("4.6  DATABASE DESIGN")
para(
    "Two collections are used. The emails collection stores one document per analysis; the document is "
    "the analysis, so a read of a stored analysis requires no joins. The feedback collection stores one "
    "document per human correction, retaining the original and corrected labels so that the corrections "
    "form an auditable, reversible labelled set. Identifiers are application-generated universally "
    "unique identifiers rather than database object identifiers, so that an identifier can be embedded "
    "in a client route without exposing database internals.")
para("Table 4.2  Structure of the emails collection", bold=True, align="left", space_after=4)
table(["Field", "Type", "Description"], [
    ["id", "String (UUID)", "Primary identifier used in client routes"],
    ["sender, sender_email", "String", "Display name and address of the sender as submitted"],
    ["subject, body, preview", "String", "Original subject, original body and a truncated preview"],
    ["category", "Enumerated string", "Work, Finance, Career, Education, Personal, Shopping or Travel"],
    ["category_confidence", "Integer", "Confidence of the category decision, expressed as a percentage"],
    ["priority", "Enumerated string", "Critical, High, Medium, Low or Informational"],
    ["verdict", "Enumerated string", "safe, suspicious or dangerous"],
    ["spam_status", "Enumerated string", "Legitimate, Suspicious or Spam (presentation label)"],
    ["spam_probability", "Integer", "Aggregate spam score from the indicator scanner"],
    ["phishing_risk, phishing_score", "String, Integer", "Low, Medium or High risk band and its numeric score"],
    ["security_indicators", "Array of strings", "Names of every indicator that fired"],
    ["evidence", "Array of objects", "Quotation and reason pairs; each quotation is an exact substring"],
    ["reason", "String", "Plain-language justification of the verdict"],
    ["summary", "String", "One-sentence statement of what the sender wants"],
    ["intent", "String", "Detected communicative intent of the message"],
    ["action_items", "Array of objects", "Task text with an optional deadline"],
    ["key_information, entities", "Array of strings", "Extracted facts and detected named entities"],
    ["recommended_action", "Enumerated string", "reply, ignore, report or verify_sender"],
    ["recommendation_text", "String", "The specific next step suggested to the user"],
    ["generated_response", "String or null", "Draft reply body; null when generation is suppressed"],
    ["reply_subject, reply_tone", "String", "Subject of the draft and the tone it was written in"],
    ["engine", "Enumerated string", "ollama or builtin — which generator produced the result"],
    ["confidence", "Integer", "Overall confidence of the analysis as a percentage"],
    ["low_content", "Boolean", "True when the message is too short to analyse meaningfully"],
    ["user_correction", "Enumerated string or null", "Human correction: Safe, Spam or Phishing"],
    ["action_required", "Boolean", "Whether the analysis concluded that a response is needed"],
    ["model_version", "String", "Version label of the analytical logic that produced the record"],
    ["is_simulated", "Boolean", "Marks records that are demonstration rather than user data"],
    ["date, created_at", "String, Date", "Display date and the server-anchored creation timestamp"],
], widths=[1.7, 1.4, 3.1])
para("Table 4.3  Structure of the feedback collection", bold=True, align="left", space_after=4)
table(["Field", "Type", "Description"], [
    ["id", "String (UUID)", "Primary identifier of the feedback record"],
    ["email_id", "String (UUID)", "Identifier of the analysis being corrected"],
    ["is_correct", "Boolean", "Whether the platform's original verdict agreed with the human"],
    ["correction", "Enumerated string or null", "Corrected label: Safe, Spam or Phishing"],
    ["corrected_category", "String or null", "Corrected semantic category where the user supplied one"],
    ["undo", "Boolean", "Marks a record that reverses a previous correction"],
    ["created_at", "Date", "Server-anchored timestamp of the correction"],
], widths=[1.7, 1.6, 2.9])

heading("4.7  DESIGN OF NON-FUNCTIONAL BEHAVIOUR")
bullets([
    "Performance: the analytical stages are linear in message length and complete in milliseconds; "
    "charts are rendered from pre-aggregated server responses so the client performs no heavy "
    "computation; the decorative pointer effect is lazily loaded and animates only while the pointer "
    "moves.",
    "Accessibility: every interactive element is reachable by keyboard and carries an accessible label; "
    "status is never communicated by colour alone but always paired with a text label; the pointer "
    "effect and entrance animations are disabled under a reduced-motion preference.",
    "Resilience: a failure of the local model server degrades reply quality but never fails an "
    "analysis; a legacy document with an unrecognised enumeration value is normalised by a tolerant "
    "loader rather than failing the aggregate request.",
    "Maintainability: models live in a models package, routes in a routers package, and client views in "
    "a pages directory with shared presentational components, so a change is localised.",
    "Security of the interface: no credentials are collected, no mailbox is connected, and the "
    "generative stage is gated on the verdict so the platform cannot be used to converse with an "
    "attacker.",
])

# =====================  CHAPTER 5  ============================================
chapter(5, "PROJECT DESCRIPTION")
heading("5.1  OBJECTIVE")
para(
    "The objective of the project is to build a working, explainable email-intelligence platform that "
    "converts a single unstructured email into a structured, evidence-backed assessment and an "
    "actionable draft response, while simultaneously exposing the dataset, the exploratory analysis and "
    "the model information that underlie its decisions. The objective is considered met when the "
    "following conditions hold simultaneously: an arbitrary email submitted through the interface "
    "returns a complete analysis conforming to the declared schema; every evidence quotation in that "
    "analysis is verifiably an exact substring of the submitted email; a message containing a "
    "credential or payment request is never assigned a safe verdict and never receives a drafted reply; "
    "every figure presented on the analytical dashboards is computed from the stored corpus at request "
    "time; and the complete user journey from the landing page through analysis, security review and "
    "dataset exploration completes without an error in an automated browser run.")

heading("5.2  MODULE DESCRIPTION")
para(
    "The system is decomposed into eight modules. The first six are analytical and reside in the "
    "application tier; the seventh is the presentation tier; the eighth is the feedback subsystem that "
    "spans both.")
sub("5.2.1  Module 1 — Ingestion and preprocessing")
para(
    "Accepts the sender, subject and body, either from the paste editor or from an uploaded plain-text "
    "or .eml file whose text is loaded into the body field. Normalises line endings and collapses "
    "runs of whitespace, produces a lower-cased copy for matching and a truncated preview for list "
    "views, and — critically — retains the original text unmodified so that evidence quotations "
    "extracted later remain exact substrings of what the user submitted. Detects the low-content "
    "condition in which a message carries fewer than five meaningful words and flags it, because such "
    "a message cannot support a confident verdict.")
sub("5.2.2  Module 2 — Natural language processing and feature engineering")
para(
    "Tokenises the combined subject and body, discards a curated stop-word list, and produces the term "
    "list used by the frequency analyses. Computes the quantitative feature vector: body length, "
    "subject length, hyperlink count, special-character count across a defined set of characters "
    "associated with promotional and deceptive text, the presence of hypertext markup, and the ratio "
    "of upper-case characters as a proxy for shouting. These features feed both the security scanner "
    "and the corpus-level statistics published by the Dataset Explorer and the EDA dashboard.")
sub("5.2.3  Module 3 — Category classification")
para(
    "Assigns one of seven semantic categories using weighted lexical evidence: a curated indicative "
    "term set for each category is matched against the normalised text, the matches are weighted by "
    "position — a match in the subject counts for more than a match deep in the body — and the highest "
    "scoring category is selected. The margin between the best and the second-best score is converted "
    "into a confidence value, so a message with balanced evidence is reported with low confidence "
    "rather than with false certainty.")
sub("5.2.4  Module 4 — Security analysis")
para(
    "Runs the indicator scanner enumerated in Table 5.3. Each indicator is a named pattern family; when "
    "an indicator fires, the scanner records the indicator name and captures the matching span of the "
    "original text as an evidence quotation together with a short reason. The indicator set produces an "
    "aggregate spam score and a separate phishing score, the latter weighted towards credential and "
    "payment solicitation and sender-domain inconsistency. The scores are banded into the phishing risk "
    "level and combined into the three-valued verdict under a hard constraint: a message that requests "
    "a password, a one-time code, card or bank details, that demands a fee in order to receive "
    "something, that uses an urgency threat, or whose sending domain contradicts the organisation it "
    "claims to represent, cannot be assigned a safe verdict regardless of its other properties.")
sub("5.2.5  Module 5 — Priority scoring and explainability")
para(
    "Derives the priority level from explicit signals: stated deadlines and dates, urgency vocabulary, "
    "the category assigned by Module 3, whether the message poses a direct question or request, and the "
    "verdict from Module 4. The explainability component then ranks the factors that contributed to the "
    "decisions and renders them as labelled proportional bars. Because the underlying logic is "
    "rule-based, the factors reported are the actual contributions of the rules that fired; the "
    "visualisation is labelled as model influencing factors rather than as attribution values of a "
    "learned model, and no attribution values are fabricated.")
sub("5.2.6  Module 6 — Information extraction and generative reply")
para(
    "Extracts the structured fact set from the email: calendar dates and clock times in several written "
    "forms, monetary amounts, deadlines, venues, named organisations, hyperlinks, explicit requests and "
    "questions. The fact set, the category, the verdict and the requested tone are assembled into a "
    "prompt for the local language model under a strict system instruction that fixes the output as a "
    "single JSON object, prohibits any fact not present in the email or the fact set, requires every "
    "quotation to be an exact substring, and applies a category-specific playbook — an interview "
    "invitation is answered differently from an invoice, a support ticket differently from a personal "
    "note. The returned object is parsed and validated; quotations are re-verified against the source "
    "text; on any failure the deterministic generator composes the draft from the fact set alone. "
    "Generation is skipped entirely when the verdict is not safe.")
sub("5.2.7  Module 7 — Presentation and analytics interface")
para(
    "Implements the eight views listed in Section 4.4. The analytical dashboards request pre-aggregated "
    "responses and render them as donut, line and bar visualisations, proportional distributions, the "
    "confusion matrix and the two-dimensional threat matrix whose quadrants filter the flagged-mail "
    "table in place. Loading states are rendered as skeletons, error states as recoverable messages "
    "rather than raw diagnostics, and empty states as instructions that tell the user what to do next.")
sub("5.2.8  Module 8 — Human-in-the-loop feedback")
para(
    "Presents a direct correction control on every analysis — the user marks the message as spam or not "
    "spam and may correct the category. The correction updates the stored analysis, is recorded as a "
    "feedback document retaining both the original and the corrected label, and can be undone. The "
    "accumulated corrections constitute a labelled dataset for future supervised retraining and are "
    "counted in the analytics response.")
para("Table 5.1  Module-wise responsibility matrix", bold=True, align="left", space_after=4)
table(["Module", "Input", "Output", "Location"], [
    ["Ingestion and preprocessing", "Raw submission", "Normalised text and preview", "routers/mailmind.py"],
    ["NLP and feature engineering", "Normalised text", "Token list and feature vector", "routers/mailmind.py"],
    ["Category classification", "Text and features", "Category and confidence", "routers/mailmind.py"],
    ["Security analysis", "Text, sender, features", "Indicators, evidence, scores, verdict", "routers/mailmind.py"],
    ["Priority and explainability", "All of the above", "Priority and influencing factors", "routers/mailmind.py"],
    ["Extraction and generation", "Text, facts, verdict, tone", "Draft reply and engine used", "lib/ollama.py"],
    ["Presentation and analytics", "REST responses", "Rendered views", "frontend/src/pages"],
    ["Feedback", "User correction", "Updated analysis and feedback record", "routers/mailmind.py"],
], widths=[1.7, 1.4, 1.9, 1.3])

heading("5.3  IMPLEMENTATION")
sub("5.3.1  Implementation of preprocessing and feature engineering")
para(
    "Preprocessing is implemented as a set of pure functions. The original body is never mutated; "
    "normalisation produces derived copies. This is not a stylistic preference but a correctness "
    "requirement, because the evidence contract demands that every quotation be an exact substring of "
    "the original. The feature functions are likewise pure and are therefore directly unit-testable "
    "with literal inputs, which is how the unit tests in Table 6.1 are written.")
para("Table 5.2  Engineered features and their computation", bold=True, align="left", space_after=4)
table(["Feature", "Computation", "Analytical use"], [
    ["Body length", "Character count of the original body", "Spam scoring, corpus statistics, length distribution"],
    ["Subject length", "Character count of the subject", "Corpus statistics, subject-length distribution"],
    ["Link count", "Count of hypertext scheme occurrences", "Suspicious-link indicator and URL frequency"],
    ["Special-character count", "Occurrences of a defined promotional character set", "Spam scoring and character-frequency analysis"],
    ["Markup presence", "Detection of hypertext element tags", "HTML frequency analysis"],
    ["Capitalisation ratio", "Upper-case characters over total letters", "Urgency and shouting signal"],
    ["Token frequency", "Stop-word-filtered term counts", "Top-word analysis and category evidence"],
    ["Urgency term count", "Matches against an urgency lexicon", "Priority scoring and the urgency indicator"],
    ["Credential term count", "Matches against a credential-solicitation lexicon", "Phishing scoring, hard safety constraint"],
    ["Financial term count", "Matches against a payment and fee lexicon", "Phishing scoring and the financial indicator"],
    ["Domain consistency", "Sender domain against claimed organisation terms", "Sender and brand mismatch indicator"],
], widths=[1.5, 2.3, 2.4])
sub("5.3.2  Implementation of the security scanner")
para(
    "The scanner iterates a table of indicator definitions. Each definition carries a name, a pattern "
    "family, a weight contributed to the spam score, a weight contributed to the phishing score, and "
    "an explanation string shown in the Spam and Security Centre. When a pattern matches, the scanner "
    "appends the indicator name, captures the matched span of the original text as an evidence "
    "quotation and accumulates both weights. The verdict is then derived from the accumulated scores "
    "subject to the hard constraints described in Section 5.2.4, which override the numeric outcome. "
    "This ordering — hard constraints after scoring — is deliberate: it guarantees that a single "
    "unambiguous attack signal cannot be diluted by an otherwise innocuous message body.")
para("Table 5.3  Security indicators and their detection rules", bold=True, align="left", space_after=4)
table(["Indicator", "Detection rule", "Effect on the verdict"], [
    ["Credential request", "Solicitation of a password, one-time code, PIN, card or bank detail",
     "Precludes a safe verdict; strong phishing weight"],
    ["Suspicious link", "Hyperlink whose host is inconsistent with the claimed sender or is obfuscated",
     "Strong phishing and spam weight"],
    ["Sender or brand domain mismatch", "Sending domain contradicts the organisation named in the text",
     "Precludes a safe verdict; strong phishing weight"],
    ["Urgency pattern", "Deadline threats, account-closure warnings, countdown language",
     "Moderate phishing weight; raises priority"],
    ["Financial request", "Requests for a fee, transfer, refund or payment confirmation",
     "Moderate to strong phishing weight"],
    ["Risky attachment reference", "Reference to an unexpected attachment or download",
     "Moderate phishing weight"],
    ["Free email domain for a business claim", "Consumer mailbox used for an organisational claim",
     "Moderate spam and phishing weight"],
    ["Prize or lottery pattern", "Unsolicited winnings, inheritance or gift claims",
     "Strong spam weight"],
    ["Promotional character density", "High density of promotional special characters and capitals",
     "Spam weight only"],
], widths=[1.7, 2.6, 1.9])
sub("5.3.3  Implementation of category classification and priority scoring")
para(
    "Each category owns an indicative term set. A match contributes a weight scaled by the field in "
    "which it occurs, the subject being weighted more heavily than the body. The highest total selects "
    "the category and the normalised margin over the runner-up becomes the confidence. Priority is then "
    "assigned by an ordered rule cascade, so that the priority of a message is always attributable to "
    "the first rule that matched.")
para("Table 5.4  Priority scoring rules", bold=True, align="left", space_after=4)
table(["Priority", "Condition"], [
    ["Critical", "Verdict is dangerous, or an explicit deadline falls within twenty-four hours of the "
                 "server-anchored current date"],
    ["High", "A stated deadline or scheduled date exists, or urgency vocabulary is present in the "
             "subject, or the category is Career and the message requests a confirmation"],
    ["Medium", "The message poses a direct question or request without a stated deadline"],
    ["Low", "Informational correspondence that expects no action"],
    ["Informational", "Automated notification, receipt or newsletter with no addressed request"],
], widths=[1.3, 4.9])
sub("5.3.4  Implementation of the generative stage")
para(
    "The generative stage is implemented in a dedicated module so that the prompt, the schema and the "
    "transport are not entangled with the analytical code. The system instruction is long and "
    "deliberately restrictive: it fixes the output as a single JSON object with named fields, forbids "
    "the invention of availability, dates, prices, links, names and commitments, requires that no "
    "commitment be made on the user's behalf, mandates that unavailable details be requested politely "
    "or represented by a bracketed placeholder, fixes the greeting convention so that an organisational "
    "sender is never addressed as a person, bounds the reply length, and requires that each evidence "
    "quotation be an exact substring of the source text. It further encodes category playbooks so that "
    "the reply to an interview invitation, an invoice, a support ticket, an academic notice and a "
    "personal message are each handled appropriately, and it requires the model to set the recommended "
    "action to report, ignore or verify sender — and to leave the reply body empty — whenever the "
    "verdict is not safe.")
para(
    "The response is parsed as JSON and validated against the Pydantic schema. Every quotation is then "
    "re-checked against the original email text and any quotation that does not verify is discarded "
    "rather than displayed. If the transport fails, the parse fails, the validation fails or the model "
    "server is not configured at all, the deterministic generator composes the draft from the extracted "
    "fact set using category-appropriate templates, and the engine field of the stored analysis records "
    "builtin instead of ollama. The interface renders that value as a badge, so the provenance of the "
    "text is always visible to the user.")
sub("5.3.5  Implementation of the analytical dashboards")
para(
    "Each dashboard is backed by a single aggregation endpoint so that the client never performs "
    "corpus-level computation. The overview endpoint counts analyses, spam and suspicious verdicts, "
    "high-priority messages and messages awaiting a response, derives a composite inbox-health score "
    "with its textual breakdown, and returns the volume trend together with the priority and category "
    "distributions. The security endpoint computes the totals, populates the four quadrants of the "
    "threat matrix by cross-tabulating the spam score against the phishing risk band, ranks the "
    "frequency of each indicator with its explanation, and returns the flagged-mail table ordered by "
    "descending risk. The dataset endpoint computes record counts, the class split, the number of "
    "records with missing required fields, the number of duplicate records detected by comparing "
    "normalised subject and body prefixes, the number of unique senders and the five-number descriptive "
    "summary of each engineered feature, plus a fifty-row preview. The exploratory endpoint computes "
    "the class balance, the binned body-length and subject-length distributions, the most frequent "
    "stop-word-filtered tokens, the proportion of messages containing a hyperlink, the proportion "
    "containing markup, the special-character frequencies and the category and priority distributions.")
para(
    "One point requires explicit statement for the purposes of academic honesty. The Model Insights "
    "page reports a comparison of Naive Bayes, Logistic Regression, Random Forest and Linear Support "
    "Vector Machine models together with a confusion matrix and a feature-importance ranking. These "
    "values are a reference evaluation used to illustrate the model-selection stage of the lifecycle; "
    "they are not produced by a training run executed inside the web application, and the interface "
    "states this next to the table. All other figures in the product — every count, proportion, "
    "distribution, statistic and matrix cell on the overview, security, dataset and exploratory pages — "
    "are computed from the live corpus at request time.")
sub("5.3.6  Implementation of the presentation tier")
para(
    "The presentation tier is a strict-mode TypeScript React application. Server state is read "
    "exclusively through query hooks keyed per endpoint; writes are mutations that invalidate precisely "
    "the keys they affect. The design system is expressed as a single stylesheet of design tokens and "
    "component classes, so a panel, a badge, a table row or a segmented control has one definition "
    "used everywhere. Every interactive element and every element that displays a user-facing value "
    "carries a stable test identifier, which is what allows the end-to-end suite in Chapter 6 to drive "
    "the real interface rather than a test harness. A decorative pointer-trail effect is lazily loaded "
    "on the landing, dashboard, analysis-input and analysis-result views; it renders on a "
    "pointer-transparent layer, animates only while the pointer moves, and is disabled entirely under "
    "a reduced-motion preference or on a coarse pointer device.")

heading("5.4  MAINTENANCE")
sub("5.4.1  Corrective maintenance")
para(
    "Defects are localised by the module boundaries of Section 5.2. Because the analytical stages are "
    "pure functions, a misclassification is reproduced by a unit test with the offending text as a "
    "literal, fixed in the single rule responsible, and the test is retained as a regression. Interface "
    "defects are reproduced by the end-to-end suite, which drives the real views by their test "
    "identifiers.")
sub("5.4.2  Adaptive maintenance")
para(
    "Two forms of change are anticipated. Schema evolution is handled by editing the server model and "
    "its client interface counterpart in the same change and running the type-checking gate, which "
    "detects any drift. Historical documents that predate a schema change are handled by the tolerant "
    "loader, which normalises unrecognised enumeration values so that an aggregate request over a mixed "
    "corpus cannot fail. Changing the underlying language model requires only a configuration change, "
    "because the generative module depends on the server contract and not on a specific model.")
sub("5.4.3  Perfective maintenance")
para(
    "The indicator table, the category term sets and the priority cascade are data rather than control "
    "flow, so improving detection quality is a matter of extending a table and adding the corresponding "
    "test case. The accumulated human corrections provide the evidence for which rules most need "
    "attention, since a correction records both what the platform concluded and what the human "
    "concluded.")
sub("5.4.4  Preventive maintenance")
para(
    "The type-checking gate, the endpoint smoke tests and the end-to-end journey run before any change "
    "is accepted. Dependencies are pinned. The specification document maintained alongside the code "
    "records the data model, the endpoint list and the key flows, so that a later maintainer does not "
    "have to reverse-engineer the system from its source.")

print("chapters 4-5 written")
doc.save(OUT)
