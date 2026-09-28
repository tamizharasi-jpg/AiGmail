"""Chapters 1–3. Executes part 1 first so the helpers and front matter exist."""
exec(open("/app/scripts/build_report_part1.py").read())

# =====================  CHAPTER 1  ============================================
chapter(1, "INTRODUCTION")
heading("1.1  PROJECT INTRODUCTION")
para(
    "Electronic mail is the oldest surviving application of the public internet and, despite four "
    "decades of competition from instant messaging, collaboration suites and social platforms, it "
    "remains the default medium of record for professional communication. Job offers, interview "
    "invitations, examination notices, invoices, bank statements, legal notices, purchase receipts and "
    "project correspondence all arrive as email. The same channel, however, is also the cheapest and "
    "most effective delivery vehicle for unsolicited bulk advertising, lottery and prize scams, "
    "advance-fee fraud and credential phishing. The economics are asymmetric: the cost of sending a "
    "million fraudulent messages is negligible, while the cost of a single successful credential theft "
    "is borne entirely by the victim.")
para(
    "The consequence for an individual user is a persistent triage burden. Each message that arrives "
    "raises four separate questions. First, is this message genuine, or is it an attempt at deception? "
    "Second, what is it about — does it belong to work, finance, career, education, shopping or "
    "personal correspondence? Third, how urgent is it relative to everything else waiting in the "
    "mailbox? Fourth, what concrete action does it demand, and by when? Answering these four questions "
    "requires reading the message, understanding it, comparing it against context, and deciding. "
    "Multiplied across dozens of messages a day, this is a significant and largely unrewarded cognitive "
    "load.")
para(
    "Conventional mail clients address only a fragment of this burden. A spam filter answers the first "
    "question with a binary label and, crucially, without explanation: the message is either delivered "
    "or quarantined, and the user is given no account of why. When the filter is wrong — and every "
    "statistical filter is sometimes wrong — the user has no basis on which to challenge the decision. "
    "Rule-based folders and flags partially address the second and third questions, but they must be "
    "authored and maintained by the user, they are brittle with respect to new senders, and they "
    "collapse as soon as a message does not match a pre-written pattern. The fourth question — what "
    "should I actually do — is left entirely to the human.")
para(
    "This Capstone Project addresses the gap by treating the email not as a document to be filed but as "
    "a data object to be analysed. MailMind AI is a desktop-first web platform that accepts a single "
    "email and returns a structured intelligence report: a safety verdict, a category, a priority, a "
    "one-sentence summary of what the sender wants, an explicit list of action items with deadlines "
    "where the email states them, a list of evidence quotations drawn verbatim from the message that "
    "justify the verdict, a recommended next action, and — where a reply is appropriate and safe — a "
    "drafted response whose tone the user can switch between professional, formal, friendly and "
    "concise.")
para(
    "The design is governed by three principles that also define the academic contribution of the "
    "project. The first is explainability. Every output is accompanied by the evidence that produced "
    "it. When the platform marks an email as dangerous it does not simply assert a probability; it "
    "quotes the exact substring of the email that requested a password, or the exact urgency threat, "
    "and names the indicator that fired. Explainability is treated here not as a visualisation feature "
    "bolted onto a classifier, but as a constraint on the output schema itself: the analysis is not "
    "considered complete unless it can cite itself.")
para(
    "The second principle is honesty about the provenance of every number. A reporting dashboard that "
    "displays impressive but fabricated metrics has negative scientific value. In MailMind AI every "
    "figure on the overview dashboard, the Spam and Security Centre, the Dataset Explorer and the "
    "Exploratory Data Analysis dashboard is computed at request time from the actual documents stored "
    "in the database. Where a figure is illustrative rather than measured — for example the comparative "
    "model evaluation table, which is reported from a reference evaluation rather than from a live "
    "training run inside the web application — the interface states that explicitly, and this report "
    "repeats the statement in Section 5.3.")
para(
    "The third principle is graceful degradation. Generative reply drafting is performed by a large "
    "language model hosted locally through Ollama, which keeps the content of the user's email on the "
    "user's own machine rather than transmitting it to a third-party inference provider. A locally "
    "hosted model, however, may be stopped, unreachable or not yet configured. The platform therefore "
    "implements a deterministic rule-based reply generator that produces a category-appropriate draft "
    "from the extracted facts alone, and it falls back to that generator automatically. The engine that "
    "actually produced the result is reported in the interface as a badge, so the user is never misled "
    "about the origin of the text they are about to send.")
para(
    "From an applied-data-science perspective the project exercises the complete lifecycle rather than "
    "an isolated modelling step. Raw text is acquired and normalised; features are engineered from it; "
    "the resulting corpus is profiled for size, class balance, missing values and duplication; it is "
    "explored visually through distributions and token frequencies; classification and scoring logic is "
    "applied; the decisions are explained; a generative stage augments them; the outcome is evaluated "
    "and tested; the whole system is deployed as a running web service; and a human-in-the-loop "
    "feedback mechanism captures corrections for future retraining. Each of these stages is visible in "
    "the user interface, which makes the platform usable both as a working tool and as an artefact for "
    "academic examination.")
para(
    "The remainder of this report is organised as follows. Chapter 2 documents the working environment, "
    "including the hardware, software and system-software requirements. Chapter 3 analyses the problem "
    "formally: the feasibility of the solution, the existing systems and their drawbacks, the proposed "
    "system and its benefits, and the scope of the work. Chapter 4 presents the system design, covering "
    "the three-tier architecture, the data flow diagrams, the processing pipeline, the REST interface "
    "and the database schema. Chapter 5 describes the objective, the module decomposition, the "
    "implementation of each analytical stage and the maintenance strategy. Chapter 6 presents the "
    "testing methodology and the recorded test cases. Chapter 7 concludes with a summary and a set of "
    "future enhancements. Chapter 8 contains the appendix — screenshots of the running system, "
    "representative source code and the data dictionary — and Chapter 9 lists the references.")

sub("1.1.1  Motivation")
para(
    "Three concrete observations motivated the work. The first is that users do not distrust spam "
    "filters because the filters are inaccurate; they distrust them because the filters are silent. An "
    "explanation transforms a classifier from an oracle into an assistant. The second is that the "
    "expensive part of handling a legitimate email is rarely the reading — it is deciding the response "
    "and composing it. A system that extracts the action items and drafts the reply removes more user "
    "effort than one that merely labels the message. The third is that a data-science project is most "
    "convincing when its internals are inspectable: a reviewer should be able to open a page and see "
    "the record count, the class balance, the missing-value count and the feature distributions that "
    "the conclusions rest on.")

sub("1.1.2  Problem statement")
para(
    "Given a single email consisting of a sender identity, a subject line and a message body, "
    "automatically determine (i) a safety verdict distinguishing safe, suspicious and dangerous "
    "messages, together with the verbatim evidence supporting that verdict; (ii) a semantic category; "
    "(iii) a priority level; (iv) a concise statement of the sender's intent; (v) the set of actions "
    "the recipient must take, with any deadlines stated in the message; and (vi) where and only where "
    "it is safe and appropriate, a draft reply in a tone selected by the user. Present all of the "
    "above through a professional web interface that simultaneously exposes the dataset statistics, "
    "exploratory analysis and model information underlying the decisions.")

sub("1.1.3  Objectives of the project")
bullets([
    "To design and implement a multi-stage email analysis pipeline combining text normalisation, "
    "natural language processing, feature engineering, classification and scoring.",
    "To detect spam and phishing attempts through an interpretable indicator-based scanner whose every "
    "decision can be traced to a quoted fragment of the email.",
    "To classify each email into a semantic category and to assign a priority level derived from "
    "explicit textual signals rather than from opaque heuristics.",
    "To extract structured facts — dates, times, venues, monetary amounts, deadlines, requests and "
    "links — from unstructured email text before any generative stage is invoked.",
    "To integrate a locally hosted large language model for reply drafting, constrained by a strict "
    "output schema, with an automatic deterministic fallback.",
    "To suppress generative replies entirely for suspicious and dangerous messages, so that the "
    "platform never assists a user in engaging with an attacker.",
    "To profile the working corpus and publish its statistics, data-quality measures and feature "
    "distributions through dedicated Dataset Explorer and Exploratory Data Analysis dashboards.",
    "To present a security operations view including a two-dimensional threat matrix of spam score "
    "against phishing risk and the frequency of each detected indicator.",
    "To capture human corrections of the platform's verdicts and categories as labelled feedback for "
    "future supervised retraining.",
    "To deliver the entire system as a responsive, accessible, desktop-first web application with a "
    "measured and verifiable behaviour.",
])

sub("1.1.4  Contributions of the work")
para(
    "The project makes four contributions. First, an evidence-constrained output schema in which an "
    "analysis is invalid unless every quotation it cites is an exact substring of the analysed email; "
    "this converts explainability from a presentational layer into a validation rule. Second, a "
    "mid-pipeline information-extraction stage that converts unstructured email text into a structured "
    "fact set before the generative stage runs, which measurably reduces the tendency of a language "
    "model to invent dates, venues and commitments. Third, a safety-gated generation policy under which "
    "the reply generator is disabled for non-safe verdicts. Fourth, a fully inspectable data-science "
    "surface — dataset profile, exploratory analysis, model information and threat analytics — computed "
    "from live data and explicitly labelled wherever a value is illustrative.")

sub("1.1.5  Organisation of the report")
para(
    "Chapter 2 records the environment in which the system was built and runs. Chapter 3 contains the "
    "system analysis. Chapter 4 contains the design artefacts. Chapter 5 contains the detailed project "
    "description, including the algorithms used at each stage. Chapter 6 documents the testing. "
    "Chapter 7 concludes. Chapter 8 is the appendix and Chapter 9 lists the references consulted.")

# =====================  CHAPTER 2  ============================================
chapter(2, "WORKING ENVIRONMENT")
para(
    "This chapter records the environment in which MailMind AI was developed, executed and tested. The "
    "platform is a web application and therefore has two distinct environments: the server environment, "
    "which hosts the Python application, the database and the optional local language model, and the "
    "client environment, which is any modern desktop browser. The requirements below are stated "
    "separately for the minimum configuration on which the system was verified to run and the "
    "recommended configuration under which the generative stage performs comfortably.")

heading("2.1  HARDWARE REQUIREMENT")
para(
    "The analytical pipeline itself is inexpensive: text normalisation, feature engineering, indicator "
    "scanning, category classification and priority scoring are linear in the length of the email and "
    "complete in milliseconds on commodity hardware. The hardware demand of the platform is dominated "
    "entirely by the optional locally hosted large language model used for reply drafting. When the "
    "local model is not configured, the rule-based fallback keeps the platform fully functional on very "
    "modest hardware.")
para("Table 2.1  Minimum and recommended hardware requirements", bold=True, align="left",
     space_after=4)
table(["Component", "Minimum configuration", "Recommended configuration"], [
    ["Processor", "Dual-core x86-64, 2.0 GHz", "Quad-core or better x86-64 / Apple silicon, 2.5 GHz+"],
    ["Main memory", "4 GB RAM", "16 GB RAM (8 GB free for the local language model)"],
    ["Storage", "2 GB free disk space", "20 GB free SSD space (model weights and database growth)"],
    ["Graphics", "Not required", "Optional GPU with 6 GB VRAM to accelerate local inference"],
    ["Display", "1366 × 768 pixels", "1920 × 1080 pixels or higher (the interface is desktop-first)"],
    ["Network", "Loopback only for a single-machine deployment", "100 Mbps LAN for a shared deployment"],
    ["Input", "Keyboard and pointing device", "Keyboard with command-palette shortcut support"],
], widths=[1.4, 2.2, 2.6])
para(
    "The interface is designed primarily for a desktop or laptop display: the overview dashboard, the "
    "threat matrix, the dataset preview table and the feature statistics table are dense, multi-column "
    "layouts. The layout degrades in a controlled manner on tablet and mobile widths — the sidebar "
    "collapses to an icon rail and the wide tables become horizontally scrollable — but the intended "
    "presentation surface is the desktop.")

heading("2.2  SOFTWARE REQUIREMENT")
para("Table 2.2  Software requirements of the platform", bold=True, align="left", space_after=4)
table(["Layer", "Technology", "Purpose"], [
    ["Presentation", "React 19 with TypeScript (strict mode)", "Component-based single-page user interface"],
    ["Build tooling", "Vite", "Development server, hot module replacement, production bundling"],
    ["Styling", "Tailwind CSS v4 with a custom design system", "Utility-first styling and the dark-first visual language"],
    ["Component library", "shadcn/ui and Lucide React icons", "Accessible primitives and a single consistent icon set"],
    ["Data access", "TanStack Query over a typed fetch layer", "Server-state caching, invalidation and request de-duplication"],
    ["Routing", "React Router", "Client-side routing across the nine application routes"],
    ["Motion", "Motion (Framer Motion successor)", "Entrance transitions and micro-interactions"],
    ["Application server", "FastAPI on Uvicorn (ASGI)", "REST endpoints, request validation, OpenAPI documentation"],
    ["Validation", "Pydantic v2", "Declarative request and response schema enforcement"],
    ["Language", "Python 3.11", "Backend implementation language"],
    ["Database", "MongoDB with the Motor asynchronous driver", "Document persistence for analyses and feedback"],
    ["Generative model", "Ollama serving a local instruction-tuned model", "Schema-constrained reply drafting"],
    ["HTTP client", "HTTPX (asynchronous)", "Communication between the backend and the local model server"],
    ["Process supervision", "Supervisor", "Keeps the backend, frontend and database processes running"],
    ["Testing", "Playwright and HTTP-level endpoint tests", "End-to-end browser automation and API verification"],
], widths=[1.4, 2.3, 2.5])

heading("2.3  SYSTEM SOFTWARE")
para(
    "This section describes the role each major element of the system software plays in the project and "
    "the reason it was selected over the alternatives considered.")
sub("2.3.1  Python 3.11 and FastAPI")
para(
    "Python was selected for the analytical tier because the text-processing, statistical and machine "
    "learning ecosystem is unmatched, and because the same language can express the rule-based scanner, "
    "the feature engineering and the statistical summaries without a language boundary. FastAPI was "
    "selected over a traditional synchronous framework for three reasons. It is natively asynchronous, "
    "which matters because a single analysis request may wait on both a database round trip and a local "
    "language-model inference. It derives request and response validation directly from Pydantic type "
    "annotations, which eliminates an entire class of defect in which a malformed payload propagates "
    "into the analytical code. And it generates an OpenAPI description of the interface automatically, "
    "which was used throughout development to exercise endpoints before the interface existed.")
sub("2.3.2  Pydantic v2")
para(
    "Every request body and every response body in the system is a Pydantic model. Constrained literal "
    "types are used for the closed vocabularies — the verdict is restricted to safe, suspicious or "
    "dangerous; the priority to critical, high, medium, low or informational; the recommended action to "
    "reply, ignore, report or verify sender. Because these constraints are enforced at the boundary, "
    "the analytical code never has to defend against an unexpected label, and the language-model output "
    "is validated against the same schema before it is accepted. Legacy documents that predate a schema "
    "change are handled by a tolerant loader that normalises unknown enumeration values rather than "
    "failing the whole request.")
sub("2.3.3  MongoDB and Motor")
para(
    "A document database was chosen because an analysis is naturally a nested document: it contains "
    "arrays of action items, arrays of evidence objects and arrays of security indicators, all of "
    "variable length. Expressing that in a relational schema would require several join tables for no "
    "analytical benefit, since the analysis is always read as a whole. Motor, the asynchronous MongoDB "
    "driver, is used so that database access does not block the event loop of the ASGI server. Two "
    "collections are used: emails, holding one document per analysis, and feedback, holding one document "
    "per human correction.")
sub("2.3.4  React 19, TypeScript and Vite")
para(
    "The interface is a single-page application because the analytical views are highly interactive: "
    "quadrants of the threat matrix filter a table in place, indicator rows expand to reveal their "
    "explanations, the reply tone is switched without leaving the page. TypeScript is configured in "
    "strict mode, and because the build tool only transpiles rather than type-checks, a dedicated "
    "type-checking step is run as a gate before every release. Each Pydantic model on the server has a "
    "hand-written TypeScript interface counterpart on the client, and the two are edited together; the "
    "type-checking gate is what detects any drift between them.")
sub("2.3.5  TanStack Query")
para(
    "All server state is read through TanStack Query rather than through effects. Each analytical "
    "dashboard declares a query key; each mutation — submitting an analysis, regenerating a reply, "
    "recording a correction — invalidates exactly the keys it affects. This gives automatic caching, "
    "request de-duplication when two components need the same data, loading and error states without "
    "bespoke code, and a single well-defined mechanism for refreshing a view after a write.")
sub("2.3.6  Ollama and the local language model")
para(
    "Ollama is a local model server that exposes an HTTP generation endpoint. Running the model locally "
    "was a deliberate privacy decision: the body of a user's email is often sensitive, and transmitting "
    "it to a third-party inference service would be difficult to justify for a personal-mail tool. The "
    "backend communicates with Ollama over HTTPX with a bounded timeout. The prompt is a strict system "
    "instruction that fixes the output as a single JSON object conforming to the analysis schema, "
    "forbids the invention of facts not present in the email or the extracted fact set, and mandates "
    "that every quotation be an exact substring of the source. The returned JSON is parsed and "
    "validated; if parsing fails, if validation fails, if the quotations do not verify, or if the server "
    "is unreachable, the rule-based generator produces the result instead and the engine field records "
    "the fallback.")
sub("2.3.7  Supporting libraries and tooling")
para("Table 2.3  System software and supporting libraries", bold=True, align="left", space_after=4)
table(["Library or tool", "Role in the project"], [
    ["Uvicorn", "ASGI server process running the FastAPI application"],
    ["python-dotenv", "Loads database, CORS and model configuration from environment files"],
    ["HTTPX", "Asynchronous HTTP client used to call the local model server"],
    ["Motor / PyMongo", "Asynchronous and synchronous MongoDB access"],
    ["Python re and collections modules", "Regular-expression extraction and frequency counting"],
    ["Lucide React", "Single consistent icon family across the whole interface"],
    ["Playwright", "Headless-browser automation for end-to-end testing"],
    ["Supervisor", "Process supervision for the backend, frontend and database"],
    ["python-docx", "Programmatic generation of this project report"],
], widths=[2.0, 4.2])

# =====================  CHAPTER 3  ============================================
chapter(3, "SYSTEM ANALYSIS")
para(
    "System analysis establishes whether the proposed solution is worth building, what already exists, "
    "where the existing solutions fall short, what precisely is being proposed instead, what benefit "
    "the proposal delivers and where the boundary of the work lies. Each of these is addressed in turn.")

heading("3.1  FEASIBILITY STUDY")
sub("3.1.1  Technical feasibility")
para(
    "The technical risk of the project concentrates in two places. The first is the reliability of the "
    "analytical decisions. This risk was mitigated by making the security scanner and the priority and "
    "category logic rule-based and interpretable rather than opaque: each indicator is a named pattern "
    "with a defined trigger, so the behaviour is deterministic, testable and explainable, and a wrong "
    "decision can be traced to the specific rule that produced it. The second risk is dependence on a "
    "generative model. This was mitigated structurally by the fallback generator: the platform's core "
    "function — verdict, evidence, category, priority, summary, action items — never depends on the "
    "language model at all. The model improves the drafted reply; it is not load-bearing. Every "
    "remaining component of the stack is mature and widely deployed, so the project is technically "
    "feasible.")
sub("3.1.2  Economic feasibility")
para(
    "The entire stack is free and open source. The database, the application server, the build tooling, "
    "the component library and the local model server carry no licence cost. Because inference is "
    "performed locally, there is no per-token charge and no cost that scales with usage, which is the "
    "dominant recurring expense in comparable cloud-based products. The only economic input is the "
    "developer effort and the commodity hardware described in Section 2.1, so the project is "
    "economically feasible for an individual or an academic department.")
sub("3.1.3  Operational feasibility")
para(
    "The platform requires no training to operate. A user pastes an email and reads a report; the "
    "vocabulary of the report — safe, suspicious, dangerous, reply, ignore, report, verify sender — is "
    "ordinary language rather than statistical jargon. No account creation, login or configuration is "
    "required before the first analysis, which removes the most common point of abandonment in a "
    "demonstration setting. The corrective feedback mechanism is two buttons. The platform is therefore "
    "operationally feasible.")
sub("3.1.4  Legal, ethical and privacy feasibility")
para(
    "Email content is personal data, and the analysis of personal data imposes obligations. Three "
    "design decisions address them. Inference is local, so message bodies are not transmitted to a "
    "third party. Only the emails the user explicitly submits are stored, and each stored analysis can "
    "be deleted individually. No mailbox credentials are requested, and the platform never connects to "
    "a live mail account, which eliminates the largest category of risk in this problem domain. "
    "Ethically, the platform is careful never to overstate certainty: confidence is presented as a "
    "confidence, low-confidence results are marked as needing human review, and the system never "
    "auto-sends a reply — the human remains the actor.")
sub("3.1.5  Schedule feasibility")
para(
    "The work was decomposed into increments that each produce a usable system: the analytical backend "
    "and the analysis view first, then the overview dashboard, then the security centre, then the "
    "data-science dashboards, then the generative stage and the feedback loop. Because each increment "
    "left the platform working, the schedule contained no phase in which the system was unusable, and "
    "scope could be adjusted without jeopardising the deliverable.")

heading("3.2  EXISTING SYSTEM")
para(
    "Three families of existing system are relevant. The first is the built-in spam filter of a "
    "mainstream mail provider. These are statistically strong, trained on enormous cross-user corpora, "
    "and they operate silently at the point of delivery. The second is the rule engine offered by the "
    "same clients — filters and labels defined by the user on sender, subject or keyword — together "
    "with heuristic importance markers. The third is the recent generation of artificial-intelligence "
    "mail assistants that summarise threads and draft replies using large language models hosted in the "
    "cloud.")
para(
    "Each family solves a genuine problem. The statistical filter removes the bulk of unwanted mail "
    "before the user sees it. The rule engine gives a power user deterministic control over routing. "
    "The generative assistant reduces the cost of composing a response. None of the three, however, "
    "produces a single consolidated, explained, structured assessment of an individual message, and "
    "none exposes the data or the reasoning on which its decisions rest.")

heading("3.3  DRAWBACKS OF EXISTING SYSTEM")
bullets([
    "Opacity of the decision. A message is classified as spam with no stated reason, so the user cannot "
    "evaluate, learn from or contest the decision.",
    "Binary classification. The real distribution of email is not two-valued; a message may be "
    "legitimate but risky, or unwanted but harmless. Collapsing this to a single boundary discards "
    "information the user needs.",
    "No extraction of obligations. Existing clients do not tell the user what the email requires them "
    "to do, or by when; the deadline stays buried in prose.",
    "Priority heuristics are unexplained and unconfigurable. The user is told a message is important "
    "but not why, and cannot inspect the signal that caused it.",
    "Unsafe generative behaviour. A cloud assistant asked to draft a reply to a phishing email will "
    "generally draft one, because it has no safety gate linking the verdict to the generation policy.",
    "Privacy exposure. Cloud-hosted generative assistants transmit the full message body to a "
    "third-party inference service.",
    "No inspectable data layer. The user cannot see the corpus, the class balance, the feature "
    "distributions or the model's evaluation, so the system cannot be audited or defended.",
    "Weak feedback loops. Marking a message as not-spam adjusts a hidden model in an unspecified way; "
    "no record is visible to the user and no analytics are exposed over the corrections.",
])

heading("3.4  PROPOSED SYSTEM")
para(
    "MailMind AI is proposed as a single-message intelligence platform rather than a mailbox "
    "replacement. The user submits one email; the platform returns one structured, explained report and "
    "stores it as a record in an inspectable corpus. The analysis proceeds through nine stages. "
    "Ingestion accepts the sender, subject and body from a paste or an uploaded file. Cleaning "
    "normalises whitespace, unifies case for matching purposes and preserves the original text "
    "verbatim so that evidence quotations remain exact. Natural language processing tokenises the text "
    "and removes stop words for frequency analysis. Feature engineering computes the quantitative "
    "features — body and subject length, link count, special-character count, capitalisation ratio and "
    "the presence of markup. Category classification assigns a semantic class from weighted lexical "
    "evidence. Security analysis runs the indicator scanner and produces a spam probability and a "
    "phishing risk together with the verbatim evidence for each indicator that fired. Priority scoring "
    "combines urgency language, stated deadlines, sender class and the security outcome. The "
    "explainability stage assembles the influencing factors into a ranked, presentable form. Finally "
    "the generative stage — gated on a safe verdict — drafts a reply from the extracted fact set in the "
    "tone the user selects.")
para("Table 3.1  Comparison of the existing system and the proposed system", bold=True, align="left",
     space_after=4)
table(["Aspect", "Existing systems", "MailMind AI"], [
    ["Safety output", "Binary spam or not spam", "Three-valued verdict: safe, suspicious, dangerous"],
    ["Explanation", "None exposed to the user", "Named indicators plus verbatim evidence quotations"],
    ["Category", "User-authored rules and folders", "Automatic classification with a confidence value"],
    ["Priority", "Opaque importance heuristic", "Rule-derived priority traceable to textual signals"],
    ["Obligations", "Not extracted", "Explicit action-item list with deadlines where stated"],
    ["Reply drafting", "Cloud model, no safety gate", "Local model, suppressed for non-safe verdicts"],
    ["Privacy", "Message body sent to a third party", "Inference performed locally on the host machine"],
    ["Data transparency", "No corpus or metric visibility", "Dataset Explorer, EDA and Model Insights pages"],
    ["Feedback", "Hidden model adjustment", "Stored, reversible correction records"],
    ["Failure behaviour", "Feature unavailable on outage", "Automatic rule-based fallback with an engine badge"],
], widths=[1.3, 2.4, 2.5])

heading("3.5  BENEFITS OF PROPOSED SYSTEM")
bullets([
    "Decisions are auditable: every verdict carries the quoted text that produced it, so the user can "
    "agree or disagree on the evidence.",
    "Triage effort is reduced: the summary, action items and deadline extraction remove the need to "
    "re-read a message to establish what it requires.",
    "Phishing exposure is reduced: risky messages are named as risky, their indicators are listed, and "
    "the platform actively refuses to help the user engage with them.",
    "Reply cost is reduced: a tone-appropriate draft grounded in extracted facts is produced, which the "
    "user edits rather than authors.",
    "Privacy is preserved: generation is local, no mailbox credentials are collected and stored "
    "analyses can be deleted.",
    "Availability is high: the analytical core is independent of the language model, so a model outage "
    "degrades quality rather than causing failure.",
    "The system is defensible as science: the corpus, its data-quality measures, its feature "
    "distributions and the model information are all published inside the product.",
    "Learning is captured: human corrections are stored as labelled examples, providing the seed of a "
    "supervised retraining set.",
])

heading("3.6  SCOPE OF THE PROJECT")
sub("3.6.1  In scope")
bullets([
    "Analysis of a single email submitted as pasted text or an uploaded plain-text file.",
    "Three-valued safety verdict with named indicators and verbatim evidence.",
    "Semantic category classification and priority assignment.",
    "Intent summary, action-item extraction and deadline capture.",
    "Locally generated, tone-switchable reply drafting with a deterministic fallback, gated on a safe "
    "verdict.",
    "Overview dashboard, Spam and Security Centre with a threat matrix, Dataset Explorer, Exploratory "
    "Data Analysis dashboard and Model Insights page, all computed from the live corpus.",
    "Human-in-the-loop correction of verdict and category, with an undo facility.",
    "A desktop-first, keyboard-navigable, reduced-motion-aware web interface.",
])
sub("3.6.2  Out of scope")
bullets([
    "Direct connection to a live mailbox over IMAP, POP3 or a provider API, and therefore automatic "
    "ingestion of incoming mail.",
    "Sending of email; the platform drafts but never transmits.",
    "Authentication, multi-user accounts and per-user data isolation, which were explicitly excluded "
    "from this iteration.",
    "Training of a transformer model inside the web application; the platform reports model information "
    "rather than performing live training.",
    "Parsing of binary attachments and of rich office document formats.",
    "Verification of cryptographic mail authentication headers such as SPF, DKIM and DMARC, which "
    "requires the full message headers rather than the visible body.",
])
sub("3.6.3  Assumptions and limitations")
para(
    "The platform assumes the submitted text is the genuine content of the email and that it is in "
    "English; the lexical resources used by the category classifier and the indicator scanner are "
    "English-language. The rule-based scanner recognises the indicator families enumerated in "
    "Section 5.3 and will not recognise a novel social-engineering pattern that uses none of them. The "
    "comparative model evaluation reported on the Model Insights page is a reference evaluation and is "
    "labelled as illustrative in the interface rather than being produced by a training run inside the "
    "web application. The corpus is the set of emails the user has chosen to submit and is therefore "
    "not a random sample of mail in general, which limits the external validity of the aggregate "
    "statistics — a limitation stated explicitly on the dashboards themselves.")

print("chapters 1-3 written")
doc.save(OUT)
