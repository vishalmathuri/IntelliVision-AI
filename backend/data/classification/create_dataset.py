import csv
import random
from pathlib import Path

random.seed(42)

examples = {
    "resume": [
        "A candidate curriculum vitae listing education, professional experience, technical skills and qualifications.",
        "A software engineer resume describing programming languages, employment history and completed projects.",
        "A job applicant profile with career summary, academic background and work experience.",
        "A CV outlining previous roles, responsibilities, certifications and technical expertise.",
        "A professional biography containing career achievements, education and employment details.",
        "An application resume highlighting skills, internships, projects and academic qualifications.",
        "A developer profile describing experience with Python, JavaScript, databases and cloud platforms.",
        "A candidate employment history with job titles, organizations, responsibilities and achievements.",
        "A graduate resume presenting university education, coursework, projects and relevant skills.",
        "A curriculum vitae with contact information, career objective, experience and references.",
        "A technical professional resume showing software development experience and engineering skills.",
        "A job seeker's CV containing education, work history, certifications and personal summary.",
    ],
    "invoice": [
        "An invoice listing invoice number, billing date, vendor, customer, line items and total amount due.",
        "A commercial bill showing quantities, unit prices, subtotal, tax and payment instructions.",
        "A sales invoice with product descriptions, customer details and outstanding balance.",
        "A vendor payment document containing invoice reference, billing address and due date.",
        "A purchase invoice listing goods, quantities, tax rate and final payable amount.",
        "A service invoice with hourly charges, service descriptions and payment terms.",
        "A tax invoice showing supplier information, taxable value, GST and grand total.",
        "A billing statement requesting payment for delivered products and completed services.",
        "An accounts payable invoice with purchase order number and payment due date.",
        "A customer invoice detailing item prices, discounts, taxes and amount payable.",
        "A receipt document recording a transaction reference and the amount paid.",
        "A supplier bill containing invoice date, itemized charges and remittance details.",
    ],
    "contract": [
        "A legal agreement between two parties defining obligations, terms, conditions and termination provisions.",
        "An employment contract specifying salary, job responsibilities, working hours and notice period.",
        "A service agreement describing deliverables, payment obligations, liability and dispute resolution.",
        "A confidentiality agreement restricting disclosure of confidential business information.",
        "A software development contract defining scope, milestones, intellectual property and acceptance criteria.",
        "A rental agreement outlining rent, deposit, property responsibilities and lease duration.",
        "A partnership agreement establishing responsibilities, ownership shares and decision-making procedures.",
        "A vendor agreement specifying service levels, payment terms and contractual obligations.",
        "A licensing agreement describing permitted usage, restrictions and intellectual property rights.",
        "A memorandum of understanding setting out the parties' commitments and agreed conditions.",
        "A consulting agreement covering professional services, compensation and termination clauses.",
        "A legal document defining indemnification, governing law and contractual responsibilities.",
    ],
    "report": [
        "An annual business report summarizing revenue, expenses, growth and operational performance.",
        "A technical project report documenting architecture, implementation, testing and recommendations.",
        "A quarterly performance report presenting business metrics, trends and observations.",
        "A financial report analyzing costs, profits, budgets and organizational performance.",
        "A project status report describing completed milestones, risks and outstanding tasks.",
        "An audit report documenting findings, compliance issues and corrective recommendations.",
        "A market analysis report presenting industry trends, competitor activity and business opportunities.",
        "An incident report describing an event, its impact, investigation and corrective actions.",
        "A management report reviewing productivity, performance indicators and operational results.",
        "A research progress report summarizing activities, outcomes and future work.",
        "A system evaluation report containing test results, limitations and improvement suggestions.",
        "A monthly operations report detailing workload, service levels and performance metrics.",
    ],
    "research_paper": [
        "An academic research paper containing an abstract, literature review, methodology, results and references.",
        "A scientific study presenting a hypothesis, experimental design, dataset and research findings.",
        "A journal article discussing related work, statistical analysis and scholarly citations.",
        "A peer reviewed publication describing methods, experiments, results and conclusions.",
        "A conference paper introducing a research problem and evaluating a proposed approach.",
        "A doctoral research manuscript with literature review, methodology and experimental evaluation.",
        "A scientific publication presenting observations, discussion and references to prior studies.",
        "An empirical study describing participants, data collection, analysis and findings.",
        "A scholarly article comparing existing methods and reporting experimental results.",
        "A research manuscript with abstract, keywords, equations, citations and bibliography.",
        "An academic paper evaluating a model using experiments, metrics and a discussion section.",
        "A literature review synthesizing previous scientific publications and identifying research gaps.",
    ],
    "other": [
        "A general personal note containing reminders, miscellaneous observations and informal thoughts.",
        "An announcement sharing general information about an upcoming community event.",
        "A personal letter discussing everyday matters and unrelated topics.",
        "A meeting note listing discussion points and informal follow-up reminders.",
        "A general information sheet describing miscellaneous topics without a specialized document purpose.",
        "A newsletter containing community updates, announcements and general interest information.",
        "A short memo communicating routine administrative information to a group.",
        "A collection of personal notes and reminders about everyday activities.",
        "An informational handout describing general guidance and frequently asked questions.",
        "A correspondence message discussing an ordinary non-contractual matter.",
        "A general document with miscellaneous content, observations and informal commentary.",
        "A notice communicating basic information and general instructions.",
    ],
}

output = Path(__file__).with_name("documents.csv")
with output.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=["text", "label"])
    writer.writeheader()
    rows = [
        {"text": text, "label": label}
        for label, texts in examples.items()
        for text in texts
    ]
    random.shuffle(rows)
    writer.writerows(rows)

print(f"Created {len(rows)} examples at {output}")
for label in sorted(examples):
    print(f"{label}: {len(examples[label])}")
