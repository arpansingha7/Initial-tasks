import os
import sys

def create_directories():
    os.makedirs("knowledge_base", exist_ok=True)
    print("Created 'knowledge_base' directory.")

def generate_collections_policy():
    content = """VOIZ ENTERPRISE CREDIT SERVICES
COLLECTIONS & RECOVERY POLICY DOCUMENT (V3.4)
CONFIDENTIAL - FOR INTERNAL TRAINING ONLY

1. OVERVIEW & OBJECTIVES
The primary objective of the VOIZ Debt Collections and Recovery Policy is to establish a compliant, structured, and empathetic framework for retrieving outstanding dues from borrowers. Our goal is to achieve maximum recovery while strictly adhering to regulatory guidelines and protecting the brand reputation of our partner financial institutions.

2. DAYS PAST DUE (DPD) BUCKETS
All delinquent accounts must be categorized based on their Days Past Due (DPD) status into the following four distinct buckets. Collection actions, communication channels, and settlement limits are strictly governed by these buckets.

- BUCKET 0 (1 to 30 DPD - SOFT COLLECTIONS):
  * Objective: Early-stage reminders and customer support.
  * Late Fee: A flat late fee of 10% of the monthly installment amount is automatically applied on the 5th day of delinquency.
  * Settlement Guideline: 0% settlement or waiver is allowed. All accounts must clear 100% of outstanding principal and interest.
  * Channels: Automated voice broadcasts, SMS alerts, and standard EMI payment links sent via registered email.
  * Tone: Advisory and supportive.

- BUCKET 1 (31 to 60 DPD - ACTIVE NEGOTIATION):
  * Objective: Direct interaction to understand delinquency causes and establish repayment agreements.
  * Late Fee: An active late fee of 12% is applied on the outstanding monthly amount.
  * Settlement Guideline: Principal waiver is strictly capped. Under documented extreme distress (medical emergencies, death in family), a maximum 5% principal waiver can be approved by the Team Leader. No interest waiver is allowed.
  * Channels: Direct agent telephone calls, standard UPI payment links, and structured WhatsApp reminders.
  * Tone: Persuasive, firm, and problem-solving.

- BUCKET 2 (61 to 90 DPD - HARD COLLECTIONS):
  * Objective: High-priority retrieval and warning of pre-legal escalations.
  * Late Fee: A late fee of 15% is applied.
  * Settlement Guideline: Maximum principal waiver of 15% is allowed. This requires mandatory supervisor sign-off and documented evidence of distress (e.g., medical certificates, job loss letters).
  * Channels: Dedicated collector calling, formal written warning letters sent via registered post, and home visit warnings.
  * Tone: Highly urgent, serious, and legally focused.

- BUCKET 3 (91+ DPD - WRITTEN-OFF & LEGAL STAGE):
  * Objective: Legal action, asset recovery, or debt write-off.
  * Late Fee: Standard late fees are capped or waived entirely to facilitate a settlement.
  * Settlement Guideline: A principal waiver of up to 25% is allowed. Any waiver exceeding 25% requires formal Board approval and a direct sign-off from the Chief Recovery Officer.
  * Channels: Registered external debt collection agencies, formal legal notices, and court summons.
  * Tone: Formal, procedural, and compliance-driven.

3. SETTLEMENT GUIDELINES & WAIVER CAP RULES
A settlement agreement (One-Time Settlement or OTS) is a last-resort recovery tool. Agents must follow the waiver caps strictly:
- Principal Waiver Cap: Under no circumstances can an agent verbally offer or execute a settlement waiver exceeding the cap corresponding to the account's DPD bucket (Bucket 1: 5%, Bucket 2: 15%, Bucket 3: 25%).
- Settlement Processing Fee: A flat processing fee of $25 is applied to all approved settlement plans to cover legal and administrative costs.
- Payment Window: All settlement payments must be cleared within 7 calendar days of formal approval, failing which the settlement terms are automatically nullified and the original outstanding balance is fully reinstated.

4. HARASSMENT PREVENTION & FAIR PRACTICES CODE
- Calling Window: Communication with borrowers is strictly permitted only between 8:00 AM and 7:00 PM local time. No calls are allowed on public holidays or past 7:00 PM unless explicitly requested in writing by the borrower.
- Call Frequency Cap: No agent shall dial a borrower's registered number more than 3 times in a single calendar day.
- Co-Borrower & Reference Rules: Under no circumstances is an agent permitted to discuss details of the debt, outstanding balance, or payment delinquency with family members, friends, neighbors, or employers. Agents may only contact verified co-borrowers or guarantors. Contacts to references are strictly limited to obtaining the borrower's updated contact numbers and location.
- Banned Verbiage: The use of abusive language, threats of physical violence, intimidation, or calling from unverified private numbers is strictly prohibited and subject to immediate termination.
"""
    with open("knowledge_base/collections_policy.txt", "w", encoding="utf-8") as f:
        f.write(content.strip())
    print("Generated collections_policy.txt")

def generate_product_faq():
    try:
        import docx
    except ImportError:
        print("python-docx is not installed. Installing programmatically...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
        import docx

    doc = docx.Document()
    doc.add_heading("VOIZ Product FAQ", 0)
    
    faq_pairs = [
        ("Q1: What are the accepted payment methods on the VOIZ platform?",
         "A1: We accept several secure payment methods, including UPI (Google Pay, PhonePe, Paytm), Net Banking, major Credit and Debit Cards (Visa, Mastercard, RuPay), and scheduled NACH auto-debits."),
        ("Q2: How can I pay using Google Pay or PhonePe?",
         "A2: You can pay by clicking the standard UPI link sent via SMS or email, which will automatically open Google Pay or PhonePe on your mobile device. Alternatively, you can scan the QR code displayed on your monthly loan statement."),
        ("Q3: Are there any transaction charges for using UPI?",
         "A3: No, VOIZ does not charge any transaction fees for payments made via UPI (Google Pay, PhonePe, Paytm) or standard Net Banking."),
        ("Q4: When is my EMI payment due every month?",
         "A4: All EMI payments are due on the 5th of every calendar month. If the 5th falls on a public holiday or weekend, the auto-debit will be processed on the next working day."),
        ("Q5: What happens if I miss my monthly EMI payment?",
         "A5: Missing an EMI payment will result in the application of standard late payment fees (based on your DPD bucket), dynamic interest accumulation on the overdue amount, and a potential downgrade of your credit score reported to CIBIL and other credit bureaus."),
        ("Q6: How much is the late fee for Bucket 0 accounts?",
         "A6: For Bucket 0 accounts (1-30 days past due), a flat late payment fee of 10% of your outstanding monthly installment amount is charged on the 5th day of delinquency."),
        ("Q7: Is there a late fee for Bucket 1 accounts?",
         "A7: Yes, for Bucket 1 accounts (31-60 days past due), an active late fee of 12% is applied to the overdue monthly amount to account for active collection overheads."),
        ("Q8: What is the late payment fee for Bucket 2 accounts?",
         "A8: For Bucket 2 accounts (61-90 days past due), a late payment fee of 15% is applied to the delinquent monthly payment."),
        ("Q9: Can standard late fees be waived?",
         "A9: Late fees are strictly non-negotiable for Bucket 0, Bucket 1, and Bucket 2 accounts. However, in Bucket 3 (91+ DPD), late fees may be waived or adjusted entirely as part of an approved One-Time Settlement (OTS) package."),
        ("Q10: What is a One-Time Settlement (OTS)?",
         "A10: A One-Time Settlement is a formal agreement where the lender agrees to accept a lower, mutually agreed sum as full and final payment to close a severely delinquent account. It is only available for accounts in Bucket 1 and above under extreme distress circumstances."),
        ("Q11: Can I request a principal waiver on my loan settlement?",
         "A11: Yes, principal waivers are allowed but capped: up to 5% in Bucket 1 (requires Team Leader approval), up to 15% in Bucket 2 (requires Supervisor sign-off), and up to 25% in Bucket 3 (requires Board and Chief Recovery Officer sign-off). Documented proof of distress is mandatory."),
        ("Q12: What is the settlement processing fee?",
         "A12: A flat settlement processing fee of $25 is charged on all approved settlements. This fee is added to your settlement amount and must be paid to initiate the closure process."),
        ("Q13: How long do I have to pay my approved settlement amount?",
         "A13: You must clear the full approved settlement amount within 7 calendar days of formal written approval. If not paid, the settlement terms expire, and your full original debt is reinstated."),
        ("Q14: Will my credit score be affected by a settlement?",
         "A14: Yes, settling a loan will result in your CIBIL account status being reported as 'Settled' rather than 'Closed'. A 'Settled' status negatively impacts your creditworthiness and makes it difficult to secure loans in the future."),
        ("Q15: How can I download my Loan Account Statement?",
         "A15: You can download your Loan Account Statement by logging into the VOIZ mobile app, navigating to the 'My Loans' section, and selecting 'Download Statement'. You can also request it via email from support@voiz.com."),
        ("Q16: What is a No Objection Certificate (NOC) and when do I get it?",
         "A16: A No Objection Certificate (NOC) is a formal document proving that your loan has been fully closed with zero outstanding balance. It is generated and sent via email within 15 working days after 100% recovery of all dues."),
        ("Q17: Do I get an NOC if I settle my loan?",
         "A17: No, settled loans are reported as 'Settled' and do not receive a standard clean 'No Dues Certificate'. You will only receive a 'Settlement Certificate' documenting the full and final release of liability."),
        ("Q18: Can I make part payments towards my overdue balance?",
         "A18: Yes, you can make part payments of any amount using your standard UPI link or Net Banking. However, late fees and negative credit reporting will continue to apply until the entire monthly overdue amount is cleared."),
        ("Q19: What is the loan foreclosure penalty?",
         "A19: If you choose to prepay and close your entire loan before the tenure ends, a foreclosure charge of 2% is applied to the outstanding principal amount. Foreclosures are only allowed after clearing a minimum of 3 EMIs."),
        ("Q20: What are the daily interest charges on overdue amounts?",
         "A20: Dynamic daily interest is charged on overdue amounts based on your loan tier, ranging from 0.04% to 0.08% per day (approx. 14.6% to 29.2% annually), compounded monthly until the account becomes regularized.")
    ]
    
    for q, a in faq_pairs:
        doc.add_paragraph(q, style='List Bullet')
        doc.add_paragraph(a)
        doc.add_paragraph("") # Spacing
        
    doc.save("knowledge_base/product_faq.docx")
    print("Generated product_faq.docx")

def generate_compliance_sop():
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    except ImportError:
        print("reportlab is not installed. Installing programmatically...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "reportlab"])
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

    doc = SimpleDocTemplate("knowledge_base/compliance_sop.pdf", pagesize=letter,
                            rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'SOPTitle',
        parent=styles['Heading1'],
        fontSize=20,
        leading=24,
        spaceAfter=15
    )
    section_style = ParagraphStyle(
        'SOPSection',
        parent=styles['Heading2'],
        fontSize=14,
        leading=18,
        spaceBefore=10,
        spaceAfter=5
    )
    body_style = ParagraphStyle(
        'SOPBody',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        spaceAfter=10
    )
    
    story = []
    story.append(Paragraph("VOIZ COMPLIANCE STANDARD OPERATING PROCEDURE (SOP)", title_style))
    story.append(Paragraph("DOCUMENT CODE: SOP-COMP-09 | REVISION: 2.1", body_style))
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("1. PURPOSE", section_style))
    story.append(Paragraph("This Standard Operating Procedure defines the mandatory compliance requirements, conversational boundaries, identity verification protocols, and dispute handling workflows for all customer support agents operating on the VOIZ voice platform. The core mandate is to ensure zero regulatory breaches under the Fair Practices Code.", body_style))
    
    story.append(Paragraph("2. MANDATORY CUSTOMER IDENTITY VERIFICATION", section_style))
    story.append(Paragraph("Before disclosing any details regarding a loan, overdue balance, payment delay, or loan structure, agents must explicitly verify the identity of the person on the call. The standard identity verification protocol requires confirming two data points: (1) The customer's full registered name, and (2) The customer's date of birth (DOB). If the person on the call refuses to verify these details, the agent must politely terminate the discussion regarding the debt and offer to send a secure verification OTP to their registered mobile number.", body_style))
    
    story.append(Paragraph("3. DISPUTE HANDLING PROTOCOL", section_style))
    story.append(Paragraph("If a customer states that they do not owe the money, have already paid, or dispute the outstanding balance: (1) The agent must immediately cease all recovery calling. (2) The dispute must be formally logged in the VOIZ ticketing system. (3) Active recovery collections calling must be paused for a mandatory investigation period of 7 calendar days. (4) The ticket must be escalated to the Dispute Desk for ledger and bank statement reconciliation.", body_style))
    
    story.append(Paragraph("4. HARASSMENT PREVENTION & PROHIBITED PRACTICES", section_style))
    story.append(Paragraph("Agents must behave professionally and strictly avoid prohibited practices: (1) Never use abusive language, insults, or threats of physical violence. (2) Never call before 8:00 AM or after 7:00 PM. (3) Never call friends, family, neighbors, or employers to pressurize the borrower. (4) Never dial a single borrower more than 3 times in a day. Violating any of these rules constitutes a severe regulatory breach.", body_style))
    
    story.append(Paragraph("5. SUPERVISOR ESCALATION TRIGGER CRITERIA", section_style))
    story.append(Paragraph("Agents must immediately escalate the call and transfer it to a supervisor or Team Leader under the following scenarios: (1) Legal threats: Customer threatens to sue, file an FIR, contact a lawyer, or report to CIBIL/RBI. (2) Extreme financial distress: Customer states they have severe health conditions (e.g. cancer, serious accidents) or extreme distress (e.g., self-harm threats, suicidal ideation). (3) Complex restructuring: Customer demands specialized repayment schedules that exceed agent waiver boundaries.", body_style))
    
    doc.build(story)
    print("Generated compliance_sop.pdf")

def generate_pricing_sheet():
    content = """VOIZ ENTERPRISE CREDIT PRODUCTS
OFFICIAL PRICING SHEET & PROCESSING FEES
EFFECTIVE DATE: 01 MAY 2026

Below is the standard pricing structure for our various loan tiers, including flat late payment fees, daily interest rates, and loan processing fees. All fees are applied dynamically based on the borrower's loan tier.

| Loan Tier | Loan Amount Range | Standard Processing Fee | Daily Interest Rate | Late Fee Flat | Restructuring Fee |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Tier A | $1,000 - $3,000 | 2.5% of principal | 0.04% per day (14.6% annual) | $15.00 flat fee | $25.00 fee |
| Tier B | $3,001 - $6,000 | 3.0% of principal | 0.05% per day (18.25% annual) | $30.00 flat fee | $25.00 fee |
| Tier C | $6,001 - $10,000 | 3.5% of principal | 0.06% per day (21.9% annual) | $50.00 flat fee | $25.00 fee |
| Tier D | > $10,000 | 4.0% of principal | 0.08% per day (29.2% annual) | $100.00 flat fee | $25.00 fee |

ADDITIONAL PRICING CLAUSES & TERMS:
1. LOAN FORECLOSURE CHARGES:
A flat foreclosure penalty of 2.0% is charged on the remaining outstanding principal amount if the borrower prepays the loan in full before the tenure ends. Foreclosure is only permitted after successful clearance of a minimum of 3 consecutive monthly EMIs.

2. LOAN RESTRUCTURING:
A flat restructuring administrative fee of $25.00 is charged on all approved loan restructuring plans. Restructuring plans require a minimum payment of 10% of the total outstanding amount before approval.

3. BOUNCE CHARGES:
A fee of $20.00 is charged for every failed auto-debit (NACH / auto-pay bounce) due to insufficient funds or incorrect banking details.
"""
    with open("knowledge_base/pricing_sheet.txt", "w", encoding="utf-8") as f:
        f.write(content.strip())
    print("Generated pricing_sheet.txt")

def generate_borrower_script():
    content = """VOIZ TELEPHONY COLLECTION AGENT CALL SCRIPT
VERSION 4.2 | SECURITY STATUS: SECURE

1. PHASE 1: GREETING & MANDATORY IDENTITY VERIFICATION
Agent: "Hello, my name is VOIZ, and I am calling on behalf of VOIZ Enterprise Credit Services. Am I speaking with [Borrower Name]?"
Borrower: "Yes, this is [Borrower Name]." / "Who is this?"
Agent: "Thank you for confirming. To ensure security and comply with privacy regulations, could you please verify your date of birth?"
Borrower: [Verifies DOB]
Agent: "Thank you, you are verified. I can now proceed to share details of your loan account."

* CRITICAL HANDLING INSTRUCTION: Refusal to Verify
If the caller refuses to verify, say:
Agent: "I completely understand your privacy concerns. However, under strict financial compliance guidelines, I cannot discuss any account details until identity verification is completed. I can send a secure verification OTP to your registered mobile number, or you can call us back at our toll-free support number."

2. PHASE 2: PITCH & EXPLAIN OUTSTANDING
Agent: "As of today, your loan account [Account Number] has an outstanding monthly installment of $150.00, which was due on the 5th of this month. Your account is currently in delinquency by [DPD Count] days. We need to schedule a payment today to avoid further late fees and potential credit score impact."

3. PHASE 3: NEGOTIATE & OBJECTION HANDLING
Scenario A: Borrower claims they cannot pay due to financial hardship (e.g. job loss, medical event):
Agent: "I am very sorry to hear about your situation. We want to support you through this. While late fees are automatically applied, we can offer an interest-free payment extension of up to 7 calendar days, or if you can make a part payment of at least 10% today, we can initiate a formal loan restructuring plan. Which option works best for you?"

Scenario B: Borrower demands a One-Time Settlement (OTS):
Agent: "I understand you want to settle the account. A One-Time Settlement is an option we reserve for distress cases. For your DPD bucket, we can offer a maximum principal waiver of up to [Bucket Waiver Cap: 5% for Bucket 1, 15% for Bucket 2] with supervisor approval. However, please note that this will be reported as 'Settled' to credit bureaus, which will impact your credit score. If you agree, I can submit this request for approval."

4. PHASE 4: CLOSING & PAYMENT CLEARANCE
Agent: "Excellent. I have registered your agreement. I am sending a secure UPI payment link (Google Pay, PhonePe, Paytm) to your registered mobile number and email. Once payment is processed, you will receive an instant payment confirmation SMS. Thank you for your time, and have a good day."
"""
    with open("knowledge_base/borrower_script.txt", "w", encoding="utf-8") as f:
        f.write(content.strip())
    print("Generated borrower_script.txt")

if __name__ == "__main__":
    create_directories()
    generate_collections_policy()
    generate_product_faq()
    generate_compliance_sop()
    generate_pricing_sheet()
    generate_borrower_script()
    print("All 5 raw synthetic documents generated successfully inside the 'knowledge_base' folder!")
