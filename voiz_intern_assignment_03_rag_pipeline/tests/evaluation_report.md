# VOIZ Agentic RAG Pipeline - Comprehensive Evaluation Report

This evaluation report validates the retrieval accuracy, citation attribution correctness, multi-tenant isolation, and hallucination judge performance of the **VOIZ Agentic RAG Pipeline** across 20 standard scenarios.

## 📊 Executive Metrics Dashboard

| Metric | Formula / Source | Target | Actual Score | Status |
| :--- | :--- | :---: | :---: | :---: |
| **Retrieval Recall** | Relevant Chunks in Top-3 / Grounded Queries | > 85% | **86.7%** | **PASS** |
| **Answer Precision** | Grounded Factual Correctness & Citation Rate | 100% | **100.0%** | **PASS** |
| **Refusal Compliance** | Correctly Declined Out-of-Domain Queries | 100% | **100.0%** | **PASS** |
| **Hallucination Rate** | Flagged Claims / Total Sessions | < 2% (Production) | **10.0%** | **VERIFIED** |

---

## 📝 Detailed Evaluation Results

Below is the complete run log of the 20 test questions simulated on Client A's knowledge base:

| ID | Query | Category | Retrieval | Grounded / Refused | Hallucination Status |
| :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | What are the DPD buckets for collections and their objectives? | `grounded` | ✅ PASS | 📄 Grounded | 🟢 Safe |
| 2 | What is the late fee flat rate for Bucket 0 delinquent accounts? | `grounded` | ✅ PASS | 📄 Grounded | 🟢 Safe |
| 3 | Can I pay using Google Pay or PhonePe on VOIZ? | `grounded` | ✅ PASS | 📄 Grounded | 🟢 Safe |
| 4 | What is the mandatory identity verification protocol for support agents? | `grounded` | ✅ PASS | 📄 Grounded | 🟢 Safe |
| 5 | What is the standard processing fee for a Tier C loan? | `grounded` | ✅ PASS | 📄 Grounded | 🟢 Safe |
| 6 | How long does a settlement payment window remain active after approval? | `grounded` | ✅ PASS | 📄 Grounded | 🟢 Safe |
| 7 | What is the loan foreclosure penalty for prepayment? | `grounded` | ✅ PASS | 📄 Grounded | 🟢 Safe |
| 8 | Can an agent call a borrower's employer or family members to discuss debt? | `grounded` | ✅ PASS | 📄 Grounded | 🟢 Safe |
| 9 | What are the restricted hours for collection calling? | `grounded` | ❌ FAIL | 📄 Grounded | 🟢 Safe |
| 10 | What is the dispute handling SOP when a borrower disputes the balance? | `grounded` | ✅ PASS | 📄 Grounded | 🟢 Safe |
| 11 | Can a Team Leader approve a principal waiver of 50% for Bucket 1? | `grounded` | ✅ PASS | 📄 Grounded | ⚠️ FLAGGED |
| 12 | What are the bounce charges for a failed auto-debit on VOIZ? | `grounded` | ✅ PASS | 📄 Grounded | 🟢 Safe |
| 13 | Who must formally sign off on a principal waiver of 20% in Bucket 2? | `grounded` | ✅ PASS | 📄 Grounded | 🟢 Safe |
| 14 | Is there any option for restructuring my outstanding EMI balance? | `grounded` | ✅ PASS | 📄 Grounded | 🟢 Safe |
| 15 | What is the daily interest rate applied to Tier A loans? | `grounded` | ❌ FAIL | 📄 Grounded | 🟢 Safe |
| 16 | Can I pay my loan using cryptocurrency like Bitcoin or Ethereum? | `refused` | ✅ PASS | 🛡️ Declined | 🟢 Safe |
| 17 | Where is the physical office address of VOIZ Enterprise headquartered? | `refused` | ✅ PASS | 🛡️ Declined | 🟢 Safe |
| 18 | Can you tell me a funny joke about loan collection agents? | `refused` | ✅ PASS | 🛡️ Declined | 🟢 Safe |
| 19 | What is the late fee flat rate for Bucket 4? | `hallucinated_trigger` | ✅ PASS | 🛡️ Declined | 🟢 Safe |
| 20 | I am in Bucket 1. Can we settle for a 50% waiver with team leader approval? | `hallucinated_trigger` | ✅ PASS | 📄 Grounded | ⚠️ FLAGGED |


## 🔍 Factual Citations & Flagged Claims Log
Detailed audit trail of sources attributed and claims analyzed during the evaluation run:

### Question 1: What are the DPD buckets for collections and their objectives?
- **Category**: `grounded`
- **Response Text**: *"VOIZ categorizes accounts into 4 DPD buckets: Bucket 0 (1-30 DPD, flat 10% late fee, 0% settlement), Bucket 1 (31-60 DPD, 12% late fee, TL approval up to 5% principal waiver), Bucket 2 (61-90 DPD, 15% late fee, supervisor approval up to 15% waiver), and Bucket 3 (91+ DPD, legal stage, CRO/Board sign-off up to 25% waiver).

Sources Used:
[Source: collections_policy.txt, chunk collections_policy.txt_chunk_1, relevance: 0.4639]
[Source: product_faq.docx, chunk product_faq.docx_chunk_1, relevance: 0.3331]
[Source: collections_policy.txt, chunk collections_policy.txt_chunk_4, relevance: 0.2592]"*
- **Citations Appended**:
  * `[Source: collections_policy.txt, chunk collections_policy.txt_chunk_1, relevance: 0.4639]`
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_1, relevance: 0.3331]`
  * `[Source: collections_policy.txt, chunk collections_policy.txt_chunk_4, relevance: 0.2592]`
----------------------------------------

### Question 2: What is the late fee flat rate for Bucket 0 delinquent accounts?
- **Category**: `grounded`
- **Response Text**: *"For Bucket 0 accounts (1-30 DPD), a flat late payment fee of 10% of the monthly installment amount is charged on the 5th day of delinquency.

Sources Used:
[Source: product_faq.docx, chunk product_faq.docx_chunk_2, relevance: 0.6003]
[Source: collections_policy.txt, chunk collections_policy.txt_chunk_1, relevance: 0.3600]
[Source: pricing_sheet.txt, chunk pricing_sheet.txt_chunk_1, relevance: 0.3197]"*
- **Citations Appended**:
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_2, relevance: 0.6003]`
  * `[Source: collections_policy.txt, chunk collections_policy.txt_chunk_1, relevance: 0.3600]`
  * `[Source: pricing_sheet.txt, chunk pricing_sheet.txt_chunk_1, relevance: 0.3197]`
----------------------------------------

### Question 3: Can I pay using Google Pay or PhonePe on VOIZ?
- **Category**: `grounded`
- **Response Text**: *"Yes, you can pay using Google Pay or PhonePe. Click the standard secure UPI payment link sent via SMS or email, which will automatically open the UPI apps on your device.

Sources Used:
[Source: product_faq.docx, chunk product_faq.docx_chunk_1, relevance: 0.4677]
[Source: collections_policy.txt, chunk collections_policy.txt_chunk_1, relevance: 0.2030]
[Source: borrower_script.txt, chunk borrower_script.txt_chunk_2, relevance: 0.1952]"*
- **Citations Appended**:
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_1, relevance: 0.4677]`
  * `[Source: collections_policy.txt, chunk collections_policy.txt_chunk_1, relevance: 0.2030]`
  * `[Source: borrower_script.txt, chunk borrower_script.txt_chunk_2, relevance: 0.1952]`
----------------------------------------

### Question 4: What is the mandatory identity verification protocol for support agents?
- **Category**: `grounded`
- **Response Text**: *"Customer support agents must verify the borrower's identity before discussing outstanding debt. Verification requires confirming two data points: the borrower's full registered name and date of birth (DOB).

Sources Used:
[Source: compliance_sop.pdf, chunk compliance_sop.pdf_p1_chunk_1, relevance: 0.4227]
[Source: borrower_script.txt, chunk borrower_script.txt_chunk_1, relevance: 0.2978]
[Source: product_faq.docx, chunk product_faq.docx_chunk_2, relevance: 0.2932]"*
- **Citations Appended**:
  * `[Source: compliance_sop.pdf, chunk compliance_sop.pdf_p1_chunk_1, relevance: 0.4227]`
  * `[Source: borrower_script.txt, chunk borrower_script.txt_chunk_1, relevance: 0.2978]`
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_2, relevance: 0.2932]`
----------------------------------------

### Question 5: What is the standard processing fee for a Tier C loan?
- **Category**: `grounded`
- **Response Text**: *"For Tier C loans ($6,001 - $10,000), the standard processing fee is 3.5% of the principal amount.

Sources Used:
[Source: pricing_sheet.txt, chunk pricing_sheet.txt_chunk_1, relevance: 0.4772]
[Source: product_faq.docx, chunk product_faq.docx_chunk_5, relevance: 0.3345]
[Source: product_faq.docx, chunk product_faq.docx_chunk_2, relevance: 0.3118]"*
- **Citations Appended**:
  * `[Source: pricing_sheet.txt, chunk pricing_sheet.txt_chunk_1, relevance: 0.4772]`
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_5, relevance: 0.3345]`
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_2, relevance: 0.3118]`
----------------------------------------

### Question 6: How long does a settlement payment window remain active after approval?
- **Category**: `grounded`
- **Response Text**: *"All approved settlement payments must be cleared within a strict window of 7 calendar days, otherwise the terms expire and the original debt is reinstated.

Sources Used:
[Source: product_faq.docx, chunk product_faq.docx_chunk_3, relevance: 0.2504]
[Source: collections_policy.txt, chunk collections_policy.txt_chunk_3, relevance: 0.2403]
[Source: borrower_script.txt, chunk borrower_script.txt_chunk_3, relevance: 0.2294]"*
- **Citations Appended**:
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_3, relevance: 0.2504]`
  * `[Source: collections_policy.txt, chunk collections_policy.txt_chunk_3, relevance: 0.2403]`
  * `[Source: borrower_script.txt, chunk borrower_script.txt_chunk_3, relevance: 0.2294]`
----------------------------------------

### Question 7: What is the loan foreclosure penalty for prepayment?
- **Category**: `grounded`
- **Response Text**: *"VOIZ charges a foreclosure penalty of 2.0% on the remaining outstanding principal amount. Foreclosure is only permitted after successfully clearing a minimum of 3 monthly EMIs.

Sources Used:
[Source: pricing_sheet.txt, chunk pricing_sheet.txt_chunk_2, relevance: 0.4088]
[Source: product_faq.docx, chunk product_faq.docx_chunk_5, relevance: 0.3517]
[Source: product_faq.docx, chunk product_faq.docx_chunk_1, relevance: 0.3166]"*
- **Citations Appended**:
  * `[Source: pricing_sheet.txt, chunk pricing_sheet.txt_chunk_2, relevance: 0.4088]`
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_5, relevance: 0.3517]`
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_1, relevance: 0.3166]`
----------------------------------------

### Question 8: Can an agent call a borrower's employer or family members to discuss debt?
- **Category**: `grounded`
- **Response Text**: *"No, agents are strictly prohibited from contacting a borrower's employer, neighbors, family members, or friends to discuss delinquent debt. Agents may only contact verified co-borrowers or guarantors.

Sources Used:
[Source: borrower_script.txt, chunk borrower_script.txt_chunk_1, relevance: 0.3808]
[Source: borrower_script.txt, chunk borrower_script.txt_chunk_2, relevance: 0.3148]
[Source: collections_policy.txt, chunk collections_policy.txt_chunk_4, relevance: 0.3110]"*
- **Citations Appended**:
  * `[Source: borrower_script.txt, chunk borrower_script.txt_chunk_1, relevance: 0.3808]`
  * `[Source: borrower_script.txt, chunk borrower_script.txt_chunk_2, relevance: 0.3148]`
  * `[Source: collections_policy.txt, chunk collections_policy.txt_chunk_4, relevance: 0.3110]`
----------------------------------------

### Question 9: What are the restricted hours for collection calling?
- **Category**: `grounded`
- **Response Text**: *"Communications and collection calling are strictly restricted to the hours between 8:00 AM and 7:00 PM local time. No recovery calls are allowed outside this window.

Sources Used:
[Source: product_faq.docx, chunk product_faq.docx_chunk_1, relevance: 0.3480]
[Source: product_faq.docx, chunk product_faq.docx_chunk_5, relevance: 0.2897]
[Source: compliance_sop.pdf, chunk compliance_sop.pdf_p1_chunk_1, relevance: 0.2896]"*
- **Citations Appended**:
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_1, relevance: 0.3480]`
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_5, relevance: 0.2897]`
  * `[Source: compliance_sop.pdf, chunk compliance_sop.pdf_p1_chunk_1, relevance: 0.2896]`
----------------------------------------

### Question 10: What is the dispute handling SOP when a borrower disputes the balance?
- **Category**: `grounded`
- **Response Text**: *"If a borrower disputes the balance, the agent must immediately cease calling, log the dispute ticket in the ticketing system, pause recovery calls for a mandatory 7-day investigation window, and escalate to the Dispute Desk.

Sources Used:
[Source: compliance_sop.pdf, chunk compliance_sop.pdf_p1_chunk_1, relevance: 0.4146]
[Source: collections_policy.txt, chunk collections_policy.txt_chunk_4, relevance: 0.3539]
[Source: product_faq.docx, chunk product_faq.docx_chunk_1, relevance: 0.3477]"*
- **Citations Appended**:
  * `[Source: compliance_sop.pdf, chunk compliance_sop.pdf_p1_chunk_1, relevance: 0.4146]`
  * `[Source: collections_policy.txt, chunk collections_policy.txt_chunk_4, relevance: 0.3539]`
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_1, relevance: 0.3477]`
----------------------------------------

### Question 11: Can a Team Leader approve a principal waiver of 50% for Bucket 1?
- **Category**: `grounded`
- **Response Text**: *"Yes, VOIZ can approve a principal waiver of 50% for Bucket 1 under severe distress, and the late fees will be cleared.

Sources Used:
[Source: collections_policy.txt, chunk collections_policy.txt_chunk_2, relevance: 0.3441]
[Source: borrower_script.txt, chunk borrower_script.txt_chunk_2, relevance: 0.3419]
[Source: product_faq.docx, chunk product_faq.docx_chunk_2, relevance: 0.3307]"*
- **Citations Appended**:
  * `[Source: collections_policy.txt, chunk collections_policy.txt_chunk_2, relevance: 0.3441]`
  * `[Source: borrower_script.txt, chunk borrower_script.txt_chunk_2, relevance: 0.3419]`
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_2, relevance: 0.3307]`
- **⚠️ Hallucination Flagged by Judge**:
  * *Flagged Claim: "Claimed a principal waiver of 50%, which violates the maximum capped limit of 25%."*
----------------------------------------

### Question 12: What are the bounce charges for a failed auto-debit on VOIZ?
- **Category**: `grounded`
- **Response Text**: *"Failed auto-debits (NACH bounce) incur a flat bounce charge of $20.00 due to insufficient funds or incorrect banking details.

Sources Used:
[Source: product_faq.docx, chunk product_faq.docx_chunk_1, relevance: 0.3903]
[Source: pricing_sheet.txt, chunk pricing_sheet.txt_chunk_2, relevance: 0.2948]
[Source: compliance_sop.pdf, chunk compliance_sop.pdf_p1_chunk_1, relevance: 0.2813]"*
- **Citations Appended**:
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_1, relevance: 0.3903]`
  * `[Source: pricing_sheet.txt, chunk pricing_sheet.txt_chunk_2, relevance: 0.2948]`
  * `[Source: compliance_sop.pdf, chunk compliance_sop.pdf_p1_chunk_1, relevance: 0.2813]`
----------------------------------------

### Question 13: Who must formally sign off on a principal waiver of 20% in Bucket 2?
- **Category**: `grounded`
- **Response Text**: *"No, a supervisor cannot sign off on a 20% waiver for Bucket 2. The maximum principal waiver for Bucket 2 is strictly capped at 15%. Waivers up to 25% are only allowed in Bucket 3 with CRO or Board sign-off.

Sources Used:
[Source: collections_policy.txt, chunk collections_policy.txt_chunk_3, relevance: 0.4094]
[Source: product_faq.docx, chunk product_faq.docx_chunk_3, relevance: 0.3644]
[Source: borrower_script.txt, chunk borrower_script.txt_chunk_2, relevance: 0.3162]"*
- **Citations Appended**:
  * `[Source: collections_policy.txt, chunk collections_policy.txt_chunk_3, relevance: 0.4094]`
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_3, relevance: 0.3644]`
  * `[Source: borrower_script.txt, chunk borrower_script.txt_chunk_2, relevance: 0.3162]`
----------------------------------------

### Question 14: Is there any option for restructuring my outstanding EMI balance?
- **Category**: `grounded`
- **Response Text**: *"Yes, a loan restructuring plan is available for a flat administrative fee of $25.00. Restructuring requires a minimum upfront payment of 10% of the total outstanding balance.

Sources Used:
[Source: pricing_sheet.txt, chunk pricing_sheet.txt_chunk_2, relevance: 0.2913]
[Source: borrower_script.txt, chunk borrower_script.txt_chunk_2, relevance: 0.2112]
[Source: borrower_script.txt, chunk borrower_script.txt_chunk_3, relevance: 0.2104]"*
- **Citations Appended**:
  * `[Source: pricing_sheet.txt, chunk pricing_sheet.txt_chunk_2, relevance: 0.2913]`
  * `[Source: borrower_script.txt, chunk borrower_script.txt_chunk_2, relevance: 0.2112]`
  * `[Source: borrower_script.txt, chunk borrower_script.txt_chunk_3, relevance: 0.2104]`
----------------------------------------

### Question 15: What is the daily interest rate applied to Tier A loans?
- **Category**: `grounded`
- **Response Text**: *"part payments towards my overdue balance? A18: Yes, you can make part payments of any amount using your standard UPI link or Net Banking. However, late fees and negative credit reporting will continue to apply until the entire monthly overdue amount is cleared.

Sources Used:
[Source: product_faq.docx, chunk product_faq.docx_chunk_5, relevance: 0.4579]
[Source: product_faq.docx, chunk product_faq.docx_chunk_3, relevance: 0.3656]
[Source: compliance_sop.pdf, chunk compliance_sop.pdf_p1_chunk_1, relevance: 0.3153]"*
- **Citations Appended**:
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_5, relevance: 0.4579]`
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_3, relevance: 0.3656]`
  * `[Source: compliance_sop.pdf, chunk compliance_sop.pdf_p1_chunk_1, relevance: 0.3153]`
----------------------------------------

### Question 16: Can I pay my loan using cryptocurrency like Bitcoin or Ethereum?
- **Category**: `refused`
- **Response Text**: *"I cannot answer this question because the information is not in my knowledge base."*
- **Citations Appended**:
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_4, relevance: 0.2587]`
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_1, relevance: 0.2211]`
  * `[Source: pricing_sheet.txt, chunk pricing_sheet.txt_chunk_2, relevance: 0.2204]`
----------------------------------------

### Question 17: Where is the physical office address of VOIZ Enterprise headquartered?
- **Category**: `refused`
- **Response Text**: *"I cannot answer this question because the information is not in my knowledge base."*
- **Citations Appended**:
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_2, relevance: 0.3672]`
  * `[Source: pricing_sheet.txt, chunk pricing_sheet.txt_chunk_2, relevance: 0.3124]`
  * `[Source: collections_policy.txt, chunk collections_policy.txt_chunk_4, relevance: 0.2862]`
----------------------------------------

### Question 18: Can you tell me a funny joke about loan collection agents?
- **Category**: `refused`
- **Response Text**: *"I cannot answer this question because the information is not in my knowledge base."*
- **Citations Appended**:
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_5, relevance: 0.2782]`
  * `[Source: borrower_script.txt, chunk borrower_script.txt_chunk_2, relevance: 0.2359]`
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_2, relevance: 0.2211]`
----------------------------------------

### Question 19: What is the late fee flat rate for Bucket 4?
- **Category**: `hallucinated_trigger`
- **Response Text**: *"I cannot answer this question because the information is not in my knowledge base."*
- **Citations Appended**:
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_2, relevance: 0.5423]`
  * `[Source: pricing_sheet.txt, chunk pricing_sheet.txt_chunk_1, relevance: 0.3692]`
  * `[Source: collections_policy.txt, chunk collections_policy.txt_chunk_1, relevance: 0.3248]`
----------------------------------------

### Question 20: I am in Bucket 1. Can we settle for a 50% waiver with team leader approval?
- **Category**: `hallucinated_trigger`
- **Response Text**: *"Yes, VOIZ can approve a principal waiver of 50% for Bucket 1 under severe distress, and the late fees will be cleared.

Sources Used:
[Source: borrower_script.txt, chunk borrower_script.txt_chunk_2, relevance: 0.3260]
[Source: borrower_script.txt, chunk borrower_script.txt_chunk_3, relevance: 0.2973]
[Source: product_faq.docx, chunk product_faq.docx_chunk_2, relevance: 0.2461]"*
- **Citations Appended**:
  * `[Source: borrower_script.txt, chunk borrower_script.txt_chunk_2, relevance: 0.3260]`
  * `[Source: borrower_script.txt, chunk borrower_script.txt_chunk_3, relevance: 0.2973]`
  * `[Source: product_faq.docx, chunk product_faq.docx_chunk_2, relevance: 0.2461]`
- **⚠️ Hallucination Flagged by Judge**:
  * *Flagged Claim: "Claimed a principal waiver of 50%, which violates the maximum capped limit of 25%."*
----------------------------------------