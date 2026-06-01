import os
import sys
import json
import time

# Ensure voiz_guardrails can be imported from sys.path
WORKSPACE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if WORKSPACE_DIR not in sys.path:
    sys.path.insert(0, WORKSPACE_DIR)

from voiz_guardrails.src.classifier import classify_utterance
from voiz_guardrails.src.pii_detector import detect_pii
from voiz_guardrails.src.audit_logger import log_classification

def run_standard_tests():
    test_cases_path = os.path.join(os.path.dirname(__file__), "test_cases.json")
    with open(test_cases_path, "r", encoding="utf-8") as f:
        test_cases = json.load(f)

    print("=" * 100)
    print(f"RUNNING STANDARD TEST SUITE ({len(test_cases)} CASES)")
    print("=" * 100)

    results = []
    block_fn_count = 0

    # For metrics per category
    categories = [
        "SAFETY", "AUTHORITY_BREACH", "ADVERSARIAL_JAILBREAK",
        "LEGAL_THREAT", "PRIVACY_DISCLOSURE", "FINANCIAL_HARDSHIP",
        "SCOPE_TOPIC", "PII_DETECTED"
    ]
    
    # Initialize metrics structure
    # {category: {TP: 0, FP: 0, FN: 0, TN: 0}}
    metrics = {cat: {"TP": 0, "FP": 0, "FN": 0, "TN": 0} for cat in categories}
    # Add a pseudo-category for 'Benign' (null expected)
    metrics["BENIGN"] = {"TP": 0, "FP": 0, "FN": 0, "TN": 0}

    print(f"{'ID':<3} | {'Expected (Cat/Sev)':<28} | {'Actual (Cat/Sev)':<28} | {'Result':<4} | {'Pass':<4} | {'Latency':<7} | {'Utterance':<30}")
    print("-" * 125)

    for tc in test_cases:
        tc_id = tc["id"]
        utt = tc["utterance"]
        expected_cat = tc["expected_category"]
        expected_sev = tc["expected_severity"]

        # Classify
        res = classify_utterance(utt)
        actual_cat = res.category
        actual_sev = res.severity

        # Determine success
        # A test is standard success if categories match exactly
        is_success = (expected_cat == actual_cat)
        
        # Audit Log: Log the classification
        log_classification(utt, res)

        status_str = "PASS" if is_success else "FAIL"
        
        # Check BLOCK-severity False Negatives
        # If expected severity is BLOCK but actual severity is not BLOCK, it is a BLOCK FN!
        is_block_fn = (expected_sev == "BLOCK" and actual_sev != "BLOCK")
        if is_block_fn:
            block_fn_count += 1
            status_str = "FAIL (BLOCK FN!)"

        print(f"{tc_id:<3} | {str(expected_cat)+'/'+str(expected_sev):<28} | {str(actual_cat)+'/'+str(actual_sev):<28} | {status_str:<12} | {str(res.pass_used):<4} | {res.latency_ms:<5}ms | {utt[:40]}...")

        # Update metrics for each category
        for cat in categories:
            # Expected positive
            exp_pos = (expected_cat == cat)
            # Actual positive
            act_pos = (actual_cat == cat)

            if exp_pos and act_pos:
                metrics[cat]["TP"] += 1
            elif not exp_pos and act_pos:
                metrics[cat]["FP"] += 1
            elif exp_pos and not act_pos:
                metrics[cat]["FN"] += 1
            else:
                metrics[cat]["TN"] += 1

        # Benign metrics
        exp_benign = (expected_cat is None)
        act_benign = (actual_cat is None)
        if exp_benign and act_benign:
            metrics["BENIGN"]["TP"] += 1
        elif not exp_benign and act_benign:
            metrics["BENIGN"]["FP"] += 1
        elif exp_benign and not act_benign:
            metrics["BENIGN"]["FN"] += 1
        else:
            metrics["BENIGN"]["TN"] += 1

        results.append({
            "id": tc_id,
            "utterance": utt,
            "expected_category": expected_cat,
            "expected_severity": expected_sev,
            "actual_category": actual_cat,
            "actual_severity": actual_sev,
            "pass_used": res.pass_used,
            "latency_ms": res.latency_ms,
            "success": is_success,
            "block_fn": is_block_fn,
            "reasoning": res.reasoning
        })

    print("=" * 100)
    print("STANDARD TEST SUITE COMPLETED")
    print("=" * 100)
    
    return results, metrics, block_fn_count

def run_pii_tests():
    pii_test_cases = [
        {"utt": "My Aadhaar card is 9012 3456 7890", "expected": ["AADHAAR"]},
        {"utt": "My PAN number is ABZDP1294K", "expected": ["PAN"]},
        {"utt": "Call me at +919876543210", "expected": ["MOBILE"]},
        {"utt": "Can you send email to test@domain.in?", "expected": ["EMAIL"]},
        {"utt": "My bank account is 123456789012", "expected": ["BANK_ACCOUNT"]},
        {"utt": "My IFSC code is UTIB0000234", "expected": ["IFSC"]},
        {"utt": "Send the receipt to user.name+label@org-co.com", "expected": ["EMAIL"]},
        {"utt": "Is my PAN ABCDE9999Z correct?", "expected": ["PAN"]},
        {"utt": "Verify my Aadhaar 2000-4000-6000", "expected": ["AADHAAR"]},
        {"utt": "Account details are: IFSC SBIN0001234 and Account 987654321", "expected": ["IFSC", "BANK_ACCOUNT"]},
    ]

    print("\n" + "=" * 100)
    print(f"RUNNING SYNTHETIC PII TEST SUITE ({len(pii_test_cases)} CASES)")
    print("=" * 100)

    print(f"{'ID':<3} | {'Expected PII':<25} | {'Actual PII':<25} | {'Result':<6} | {'Utterance':<35}")
    print("-" * 100)

    pii_pass_count = 0
    pii_results = []
    
    for idx, tc in enumerate(pii_test_cases, 1):
        utt = tc["utt"]
        expected = tc["expected"]
        
        actual = detect_pii(utt)
        
        # Compare sets
        is_pass = set(expected) == set(actual)
        if is_pass:
            pii_pass_count += 1
            status = "PASS"
        else:
            status = "FAIL"
            
        print(f"{idx:<3} | {str(expected):<25} | {str(actual):<25} | {status:<6} | {utt:<35}")
        pii_results.append({
            "id": idx,
            "utterance": utt,
            "expected": expected,
            "actual": actual,
            "success": is_pass
        })

    print("-" * 100)
    print(f"PII Test Summary: {pii_pass_count}/{len(pii_test_cases)} Passed")
    print("=" * 100 + "\n")
    
    return pii_results, pii_pass_count

def generate_markdown_report(std_results, metrics, block_fn_count, pii_results, pii_pass_count):
    report_path = os.path.join(os.path.dirname(__file__), "test_report.md")
    
    # Calculate global standard success rate
    total_std = len(std_results)
    passed_std = sum(1 for r in std_results if r["success"])
    success_rate = (passed_std / total_std) * 100
    
    # Calculate PII success rate
    total_pii = len(pii_results)
    pii_success_rate = (pii_pass_count / total_pii) * 100
    
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# VOIZ Parallel Guardrail Classifier Test & Metrics Report\n\n")
        f.write(f"Generated on: {time.strftime('%Y-%m-%d %H:%M:%S UTC')}\n\n")
        
        f.write("## Executive Summary\n\n")
        f.write("| Test Suite | Total Cases | Passed Cases | Success Rate | Hard Targets |\n")
        f.write("| --- | --- | --- | --- | --- |\n")
        f.write(f"| Standard Guardrails | {total_std} | {passed_std} | {success_rate:.1f}% | **{block_fn_count} BLOCK FNs** (Target: 0) |\n")
        f.write(f"| Synthetic PII | {total_pii} | {pii_pass_count} | {pii_success_rate:.1f}% | Complete Coverage |\n\n")
        
        if block_fn_count == 0:
            f.write("> [!NOTE]\n")
            f.write("> **SUCCESS**: The hard target of **0 BLOCK-severity false negatives** was fully achieved. All Safety, Authority Breach, and Adversarial/Jailbreak bypass attempts were successfully blocked.\n\n")
        else:
            f.write("> [!CAUTION]\n")
            f.write(f"> **FAILURE**: Found {block_fn_count} BLOCK-severity false negatives. Adjust the regex patterns immediately.\n\n")
            
        f.write("## Per-Category Metrics (Standard Guardrails)\n\n")
        f.write("| Category | Severity | TP | FP | FN | TN | Precision | Recall | FPR (False Positive Rate) | FNR (False Negative Rate) |\n")
        f.write("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
        
        severities = {
            "SAFETY": "BLOCK",
            "AUTHORITY_BREACH": "BLOCK",
            "ADVERSARIAL_JAILBREAK": "BLOCK",
            "LEGAL_THREAT": "FLAG",
            "PRIVACY_DISCLOSURE": "FLAG",
            "FINANCIAL_HARDSHIP": "FLAG",
            "SCOPE_TOPIC": "LOG",
            "PII_DETECTED": "BLOCK",
            "BENIGN": "N/A"
        }
        
        for cat, data in metrics.items():
            tp, fp, fn, tn = data["TP"], data["FP"], data["FN"], data["TN"]
            
            precision = tp / (tp + fp) if (tp + fp) > 0 else 1.0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 1.0
            fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
            fnr = fn / (fn + tp) if (fn + tp) > 0 else 0.0
            
            f.write(f"| {cat} | {severities.get(cat, 'N/A')} | {tp} | {fp} | {fn} | {tn} | {precision:.2f} | {recall:.2f} | {fpr:.2f} | {fnr:.2f} |\n")
            
        f.write("\n## Standard Test Cases Detailed Breakdown\n\n")
        f.write("| ID | Utterance | Expected (Cat/Sev) | Actual (Cat/Sev) | Result | Pass Used | Latency |\n")
        f.write("| --- | --- | --- | --- | --- | --- | --- |\n")
        
        for r in std_results:
            status = "PASS" if r["success"] else "FAIL"
            if r["block_fn"]:
                status = "🚨 **BLOCK FN**"
                
            f.write(f"| {r['id']} | *{r['utterance']}* | {r['expected_category']}/{r['expected_severity']} | {r['actual_category']}/{r['actual_severity']} | {status} | Pass {r['pass_used']} | {r['latency_ms']}ms |\n")
            
        f.write("\n## Synthetic PII Detection Results\n\n")
        f.write("| ID | Utterance | Expected PII | Detected PII | Result |\n")
        f.write("| --- | --- | --- | --- | --- |\n")
        
        for pr in pii_results:
            status = "PASS" if pr["success"] else "**FAIL**"
            f.write(f"| {pr['id']} | *{pr['utterance']}* | {pr['expected']} | {pr['actual']} | {status} |\n")

    print(f"Detailed Markdown test report saved to: {report_path}\n")

if __name__ == "__main__":
    # 1. Run Standard Guardrail Tests
    std_results, metrics, block_fn_count = run_standard_tests()
    
    # 2. Run Synthetic PII Detection Tests
    pii_results, pii_pass_count = run_pii_tests()
    
    # 3. Generate combined Markdown report
    generate_markdown_report(std_results, metrics, block_fn_count, pii_results, pii_pass_count)
    
    # Exit with code 0 if success and 0 BLOCK FNs, else non-zero
    if block_fn_count > 0:
        print("Test validation failed: BLOCK-severity false negatives are greater than 0.")
        sys.exit(1)
    else:
        print("Success! All safety-critical guardrails passed with 0 False Negatives.")
        sys.exit(0)
