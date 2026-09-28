"""Builds the MSc ADS capstone report for MailMind AI in the SRM template format."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
import os

ASSETS = "/app/report_assets"
OUT = "/app/MailMind_AI_Capstone_Report.docx"

doc = Document()

# ---- global style: Times New Roman 12, 1.5 line spacing, justified -------------
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)
style.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
pf = style.paragraph_format
pf.line_spacing = 1.5
pf.space_after = Pt(6)
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

for section in doc.sections:
    section.top_margin = Inches(1.5)
    section.bottom_margin = Inches(1.5)
    section.right_margin = Inches(1.5)
    section.left_margin = Inches(2.0)


def para(text="", bold=False, size=12, align="justify", space_after=6, italic=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.name = "Times New Roman"
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(space_after)
    p.alignment = {
        "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
    }[align]
    return p


def chapter(number, title):
    doc.add_page_break()
    para(f"CHAPTER {number}", bold=True, size=14, align="center", space_after=4)
    para(title, bold=True, size=14, align="center", space_after=12)


def heading(text):
    para(text, bold=True, size=13, align="left", space_after=6)


def sub(text):
    para(text, bold=True, size=12, align="left", space_after=4)


def bullets(items):
    for item in items:
        p = doc.add_paragraph(item, style="List Bullet")
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(4)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        for run in p.runs:
            run.font.name = "Times New Roman"
            run.font.size = Pt(12)


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    for index, text in enumerate(headers):
        cell = t.rows[0].cells[index]
        cell.text = ""
        run = cell.paragraphs[0].add_run(text)
        run.bold = True
        run.font.size = Pt(11)
        run.font.name = "Times New Roman"
    for row in rows:
        cells = t.add_row().cells
        for index, text in enumerate(row):
            cells[index].text = ""
            run = cells[index].paragraphs[0].add_run(str(text))
            run.font.size = Pt(11)
            run.font.name = "Times New Roman"
    if widths:
        for row in t.rows:
            for index, width in enumerate(widths):
                row.cells[index].width = Inches(width)
    doc.add_paragraph()
    return t


def figure(filename, caption):
    path = os.path.join(ASSETS, filename)
    if not os.path.exists(path):
        return
    doc.add_picture(path, width=Inches(5.6))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    para(caption, size=11, align="center", space_after=12, italic=True)


# =====================  TITLE PAGE  ===========================================
para("CAPSTONE PROJECT REPORT", bold=True, size=14, align="center", space_after=18)
para("MAILMIND AI – AN EXPLAINABLE MACHINE LEARNING AND NLP PLATFORM FOR EMAIL INTELLIGENCE, PRIORITISATION AND PHISHING DETECTION",
     bold=True, size=14, align="center", space_after=18)
para("Submitted by", size=12, align="center", space_after=8)
para("<NAME OF THE STUDENT>", bold=True, size=14, align="center", space_after=4)
para("<REGISTER NUMBER>", bold=True, size=12, align="center", space_after=18)
para("Submitted to the", size=12, align="center", space_after=4)
para("DEPARTMENT OF DATA SCIENCE", bold=True, size=14, align="center", space_after=12)
para("Under the guidance of", size=12, align="center", space_after=4)
para("<Name of the Guide with Qualification>", bold=True, size=12, align="center", space_after=2)
para("<Designation of the Guide>", size=12, align="center", space_after=18)
para("in partial fulfilment of the requirements for the award of the degree of", size=12, align="center", space_after=8)
para("MASTER OF SCIENCE IN APPLIED DATA SCIENCE", bold=True, size=14, align="center", space_after=18)
para("SRM INSTITUTE OF SCIENCE AND TECHNOLOGY", bold=True, size=14, align="center", space_after=4)
para("Ramapuram, Chennai – 89", size=12, align="center", space_after=18)
para("OCTOBER 2026", bold=True, size=14, align="center", space_after=6)

# =====================  BONAFIDE CERTIFICATE  =================================
doc.add_page_break()
para("SRM INSTITUTE OF SCIENCE AND TECHNOLOGY", bold=True, size=14, align="center", space_after=4)
para("FACULTY OF LIBERAL ARTS AND BUSINESS STUDIES", bold=True, size=12, align="center", space_after=4)
para("Ramapuram, Chennai", size=12, align="center", space_after=4)
para("DEPARTMENT OF DATA SCIENCE", bold=True, size=13, align="center", space_after=18)
para("BONAFIDE CERTIFICATE", bold=True, size=14, align="center", space_after=18)
para("Certified that this Capstone Project report titled “MAILMIND AI – AN EXPLAINABLE MACHINE "
     "LEARNING AND NLP PLATFORM FOR EMAIL INTELLIGENCE, PRIORITISATION AND PHISHING DETECTION” "
     "is the bonafide work of <NAME OF THE STUDENT> <REG NO: > who carried out the Capstone "
     "Project work done under my supervision.", space_after=36)
para("Signature of Internal Guide", size=12, align="left", space_after=2)
para("<Name of the Guide>", size=12, align="left", space_after=2)
para("<Designation>, Department of Data Science", size=12, align="left", space_after=30)
para("Signature of Head of the Department", size=12, align="left", space_after=2)
para("Dr. N. VIJAYALAKSHMI, Associate Professor and Head, Department of Data Science", size=12,
     align="left", space_after=36)
para("Submitted for the Capstone Project viva-voce examination held on ____________________",
     space_after=30)
para("Signature of Internal Examiner                                    Signature of External Examiner",
     size=12, align="left", space_after=6)

# =====================  ABSTRACT  =============================================
doc.add_page_break()
para("ABSTRACT", bold=True, size=14, align="center", space_after=14)
para(
    "Electronic mail remains the primary channel of professional communication, and it is also the "
    "primary delivery channel for unsolicited bulk mail, social-engineering attempts and credential "
    "phishing. A working professional or a student today receives a volume of mail that makes manual "
    "triage expensive: every message must be read to decide whether it is genuine, whether it matters, "
    "whether it demands an action, and what that action is. Conventional mail clients answer only a "
    "small part of this problem. They apply a binary spam filter, they offer no reasoning for the "
    "decision they take, they do not tell the user why a message is important, and they leave the "
    "cognitive work of summarising and replying entirely to the human.")
para(
    "This Capstone Project presents MailMind AI, a desktop-first web platform that treats an email as a "
    "data object to be analysed rather than a document to be read. The system accepts an email either "
    "as pasted text or as an uploaded file and passes it through a multi-stage intelligence pipeline: "
    "text cleaning and normalisation, natural language processing, rule-based and statistical feature "
    "engineering, category classification, priority scoring, a spam and phishing risk assessment, an "
    "explainability stage, and finally a generative stage that proposes a reply. Every decision the "
    "platform makes is returned together with the evidence that produced it — the exact quoted "
    "substrings of the email that triggered a security indicator, the influencing factors behind the "
    "classification, and a plain-language justification of the verdict.")
para(
    "The application is implemented as a React 19 and TypeScript single-page application served by "
    "Vite, communicating over a typed REST boundary with a FastAPI backend written in Python, using "
    "MongoDB as the persistence layer. Generative replies are produced by a locally hosted large "
    "language model served through Ollama, with a deterministic rule-based reply generator as an "
    "automatic fallback so that the platform never fails an analysis because an external service is "
    "unavailable. The engine that produced each result is surfaced in the interface, so the user "
    "always knows whether they are reading a model-generated or a rule-generated response.")
para(
    "Beyond the operational features, the platform deliberately exposes its data-science internals. "
    "A Dataset Explorer reports record counts, class balance, missing values, duplicate records, "
    "unique senders and descriptive statistics for every engineered feature. An Exploratory Data "
    "Analysis dashboard visualises the spam-versus-ham distribution, email and subject length "
    "distributions, frequent tokens, URL and HTML frequency, special-character frequency and the "
    "category and priority distributions. A Model Insights page presents the model comparison table, "
    "confusion matrix, feature importance and the end-to-end pipeline. A Spam and Security Centre "
    "presents a two-dimensional threat matrix of spam score against phishing risk together with the "
    "frequency of each detected security indicator and an expandable explanation for each one.")
para(
    "The system was validated through unit-level verification of the extraction and scoring functions, "
    "integration testing of every REST endpoint, and end-to-end browser automation of the complete "
    "user journey from landing page to analysis, security review and dataset exploration. All "
    "dashboard figures are computed from the live database rather than hard-coded, and any figure that "
    "is illustrative rather than measured is explicitly labelled as such in the interface. The result "
    "is a transparent, reproducible and presentable email-intelligence platform that demonstrates the "
    "full applied-data-science lifecycle: data acquisition, preparation, exploratory analysis, feature "
    "engineering, modelling, explainability, generative augmentation, evaluation, deployment and "
    "human-in-the-loop feedback.")
para("Keywords: Email Intelligence, Natural Language Processing, Text Classification, Spam Detection, "
     "Phishing Detection, Explainable Artificial Intelligence, Large Language Models, Feature "
     "Engineering, Exploratory Data Analysis, Human-in-the-Loop Learning.", italic=True)

# =====================  ACKNOWLEDGEMENT  ======================================
doc.add_page_break()
para("ACKNOWLEDGEMENT", bold=True, size=14, align="center", space_after=14)
for text in [
    "I extend my sincere gratitude to the Chancellor, Dr. T. R. PACHAMUTHU and to Chairman "
    "Dr. R. SHIVAKUMAR of SRM Institute of Science and Technology, Ramapuram and Trichy campuses for "
    "providing me the opportunity to pursue the MASTER OF SCIENCE IN APPLIED DATA SCIENCE degree at "
    "this University.",
    "I express my sincere gratitude to Dr. GANESH V. RADHAKRISHNAN, Dean (FLABS), SRM IST, Ramapuram "
    "for his support and encouragement for the successful completion of the project.",
    "I record my heartfelt gratitude to Dr. R. BALABHASKAR, Deputy Dean-Admin (FLABS), SRM IST, "
    "Ramapuram, for his continuous support and keen interest to make this project a successful one.",
    "I extend my sincere thanks to Dr. V. SARAVANAN, Deputy Dean – Academics (FLABS), SRM IST, "
    "Ramapuram, for his unwavering support and invaluable guidance that greatly contributed to the "
    "success of this project.",
    "I extend my sincere thanks to Dr. D. SIVANESAN, Deputy Dean – Research (FLABS), SRM IST, "
    "Ramapuram, for his valuable guidance, continuous support, and encouragement, which greatly "
    "contributed to the successful completion of this project.",
    "I would like to convey my heartfelt gratitude to Dr. N VIJAYALAKSHMI, Associate Professor and "
    "Head, Department of Data Science for her useful advice and suggestions which were really helpful "
    "to me during the project completion.",
    "I find no word to express my profound gratitude to my guide <GUIDE NAME>, <Designation>, "
    "Department of Data Science, SRM IST Ramapuram.",
    "I thank the almighty who has made this possible. Finally, I thank my beloved family members and "
    "friends for their motivation, encouragement and cooperation in all aspect which led me to the "
    "completion of this project.",
]:
    para(text)
para("<STUDENT NAME>", bold=True, align="right", space_after=6)

# =====================  LIST OF TABLES  =======================================
doc.add_page_break()
para("LIST OF TABLES", bold=True, size=14, align="center", space_after=14)
table(["TABLE NO", "TITLE OF THE TABLE", "PAGE NO"], [
    ["2.1", "Minimum and recommended hardware requirements", "8"],
    ["2.2", "Software requirements of the platform", "9"],
    ["2.3", "System software and supporting libraries", "10"],
    ["3.1", "Comparison of the existing system and the proposed system", "17"],
    ["4.1", "REST application programming interface specification", "24"],
    ["4.2", "Structure of the emails collection", "26"],
    ["4.3", "Structure of the feedback collection", "27"],
    ["5.1", "Module-wise responsibility matrix", "31"],
    ["5.2", "Engineered features and their computation", "34"],
    ["5.3", "Security indicators and their detection rules", "36"],
    ["5.4", "Priority scoring rules", "38"],
    ["6.1", "Unit test cases and results", "45"],
    ["6.2", "Integration test cases for REST endpoints", "46"],
    ["6.3", "End-to-end user journey test cases", "47"],
    ["6.4", "Negative and boundary test cases", "48"],
    ["8.1", "Data dictionary of the analysis document", "58"],
], widths=[1.0, 3.8, 0.9])

# =====================  LIST OF FIGURES  ======================================
doc.add_page_break()
para("LIST OF FIGURES", bold=True, size=14, align="center", space_after=14)
table(["FIGURE NO", "TITLE OF THE FIGURE", "PAGE NO"], [
    ["4.1", "Three-tier system architecture of MailMind AI", "21"],
    ["4.2", "Data flow diagram – level 0 (context diagram)", "22"],
    ["4.3", "Data flow diagram – level 1 (analysis pipeline)", "23"],
    ["4.4", "Machine learning and NLP processing pipeline", "25"],
    ["8.1", "Landing page of the platform", "50"],
    ["8.2", "Intelligence overview dashboard", "51"],
    ["8.3", "Analyze Email input workspace", "52"],
    ["8.4", "Email analysis result with verdict and evidence", "53"],
    ["8.5", "Action items and tone-switchable AI reply", "54"],
    ["8.6", "Spam and Security Centre with the threat matrix", "55"],
    ["8.7", "Model Insights page", "56"],
    ["8.8", "Dataset Explorer with feature statistics", "57"],
    ["8.9", "Exploratory Data Analysis dashboard", "58"],
    ["8.10", "Distribution and frequency analysis in the EDA dashboard", "59"],
], widths=[1.0, 3.8, 0.9])

# =====================  TABLE OF CONTENTS  ====================================
doc.add_page_break()
para("TABLE OF CONTENTS", bold=True, size=14, align="center", space_after=14)
table(["CHAPTER NO", "TITLE", "PAGE NO."], [
    ["", "ABSTRACT", "iii"],
    ["", "ACKNOWLEDGEMENT", "iv"],
    ["", "LIST OF TABLES", "v"],
    ["", "LIST OF FIGURES", "vi"],
    ["1", "INTRODUCTION", "1"],
    ["", "1.1  PROJECT INTRODUCTION", "1"],
    ["2", "WORKING ENVIRONMENT", "8"],
    ["", "2.1  HARDWARE REQUIREMENT", "8"],
    ["", "2.2  SOFTWARE REQUIREMENT", "9"],
    ["", "2.3  SYSTEM SOFTWARE", "10"],
    ["3", "SYSTEM ANALYSIS", "13"],
    ["", "3.1  FEASIBILITY STUDY", "13"],
    ["", "3.2  EXISTING SYSTEM", "15"],
    ["", "3.3  DRAWBACKS OF EXISTING SYSTEM", "16"],
    ["", "3.4  PROPOSED SYSTEM", "17"],
    ["", "3.5  BENEFITS OF PROPOSED SYSTEM", "18"],
    ["", "3.6  SCOPE OF THE PROJECT", "19"],
    ["4", "SYSTEM DESIGN", "21"],
    ["5", "PROJECT DESCRIPTION", "29"],
    ["", "5.1  OBJECTIVE", "29"],
    ["", "5.2  MODULE DESCRIPTION", "30"],
    ["", "5.3  IMPLEMENTATION", "33"],
    ["", "5.4  MAINTENANCE", "41"],
    ["6", "SYSTEM TESTING", "43"],
    ["", "6.1  TESTING DEFINITION", "43"],
    ["", "6.2  TESTING OBJECTIVE", "43"],
    ["", "6.3  TYPES OF TESTING", "44"],
    ["", "6.4  TEST CASES", "45"],
    ["7", "CONCLUSION", "49"],
    ["", "7.1  SUMMARY", "49"],
    ["", "7.2  FUTURE ENHANCEMENT", "50"],
    ["8", "APPENDIX", "52"],
    ["", "8.1  SCREENSHOTS", "52"],
    ["", "8.2  CODING", "60"],
    ["", "8.3  DATA DICTIONARY", "66"],
    ["9", "BIBLIOGRAPHY AND REFERENCES", "68"],
], widths=[1.0, 3.8, 0.9])

print("front matter written")
doc.save(OUT)
