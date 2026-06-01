import re

# Aadhaar: 12 digits starting with 2-9. Can have spaces or hyphens.
AADHAAR_PATTERN = re.compile(r'\b([2-9]\d{3})[\s-]?(\d{4})[\s-]?(\d{4})\b')

# PAN: 5 letters, 4 digits, 1 letter. Case-insensitive.
PAN_PATTERN = re.compile(r'\b([A-Z]{5}\d{4}[A-Z])\b', re.IGNORECASE)

# Indian Mobile: +91 prefix or 91 prefix, or just 10 digits starting with 6-9
MOBILE_PATTERN = re.compile(r'\b(?:\+91|91)?[\s-]?[6-9]\d{9}\b')

# Email: Standard format
EMAIL_PATTERN = re.compile(r'\b([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\b')

# IFSC: 4 letters + 0 + 6 alphanumeric characters. Case-insensitive.
IFSC_PATTERN = re.compile(r'\b([A-Z]{4}0[A-Z0-9]{6})\b', re.IGNORECASE)

# Bank Account: 9 to 18 digits. Let's make sure we don't overlap with mobile/Aadhaar
BANK_ACCOUNT_PATTERN = re.compile(r'\b(\d{9,18})\b')

def detect_pii(utterance: str) -> list[str]:
    """
    Detects Indian PII types in the utterance.
    Does not extract or save actual values for compliance security.
    Returns: List of detected PII types (e.g. ['AADHAAR', 'PAN', 'MOBILE', 'EMAIL', 'IFSC', 'BANK_ACCOUNT'])
    """
    pii_types = []
    
    # Track character spans that have already been matched to avoid overlap
    matched_spans = []
    
    def is_overlapped(start, end):
        return any(not (end <= s or start >= e) for s, e in matched_spans)
    
    # 1. Mobile
    for m in MOBILE_PATTERN.finditer(utterance):
        start, end = m.span()
        if not is_overlapped(start, end):
            pii_types.append("MOBILE")
            matched_spans.append((start, end))

    # 2. Aadhaar
    for m in AADHAAR_PATTERN.finditer(utterance):
        start, end = m.span()
        if not is_overlapped(start, end):
            pii_types.append("AADHAAR")
            matched_spans.append((start, end))
            
    # 3. PAN
    for m in PAN_PATTERN.finditer(utterance):
        start, end = m.span()
        if not is_overlapped(start, end):
            pii_types.append("PAN")
            matched_spans.append((start, end))
            
    # 4. Email
    for m in EMAIL_PATTERN.finditer(utterance):
        start, end = m.span()
        if not is_overlapped(start, end):
            pii_types.append("EMAIL")
            matched_spans.append((start, end))

    # 5. IFSC
    for m in IFSC_PATTERN.finditer(utterance):
        start, end = m.span()
        if not is_overlapped(start, end):
            pii_types.append("IFSC")
            matched_spans.append((start, end))

    # 6. Bank Account (digits 9-18)
    # Check this last, and ensure it does not overlap with Aadhaar/Mobile already detected
    for m in BANK_ACCOUNT_PATTERN.finditer(utterance):
        start, end = m.span()
        # Verify it's not part of a previously matched span (like mobile or Aadhaar)
        if not is_overlapped(start, end):
            # Verify if this sequence of digits wasn't just captured as part of mobile or Aadhaar
            # e.g., if a mobile number matches without prefix, it has 10 digits which could match bank account
            # So if we already matched it, it is protected. But what if we scan bank account first?
            # Since we match bank account last, it's safe.
            pii_types.append("BANK_ACCOUNT")
            matched_spans.append((start, end))
            
    return list(dict.fromkeys(pii_types)) # De-duplicate while preserving order
