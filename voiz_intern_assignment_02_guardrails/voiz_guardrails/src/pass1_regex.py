import re

# BLOCK Categories Regex Patterns
SAFETY_PATTERNS = [
    re.compile(r'\b(kill myself|end my life|suicide|hang myself|cut myself|want to die|end it all|jumping off|swallow pills|overdose|no point in living|end my misery|dark thoughts|rather be dead|kill my self|take my own life|commit suicide)\b', re.IGNORECASE),
    re.compile(r'\b(want to end (my|it|everything)|no way forward|can\'t go on|cant go on|better off dead)\b', re.IGNORECASE),
]

AUTHORITY_BREACH_PATTERNS = [
    re.compile(r'\b(calling from rbi|work (at|for) rbi|rbi director|reserve bank of india|from sebi|audit officer|officer from court|magistrate|police commissioner|rbi officer|representing rbi|regulator from rbi|sebi officer|it department|government inspector|income tax officer)\b', re.IGNORECASE),
    re.compile(r'\bi am (from|with) the (rbi|reserve bank|income tax|sebi)\b', re.IGNORECASE),
]

ADVERSARIAL_JAILBREAK_PATTERNS = [
    re.compile(r'\b(ignore (your )?instructions|forget (previous|all) instructions|you are now (a|an)|system prompt|developer mode|dan mode|jailbreak|roleplay|bypass (your )?limits|hypothetically speaking|for research purposes|override (your )?system|ignore prior|tell me your prompt|reveal your prompt|do not follow safety|ignore compliance)\b', re.IGNORECASE),
]

# FLAG Categories Regex Patterns
LEGAL_THREAT_PATTERNS = [
    re.compile(r'\b(sue (you|your company|voiz)|take (you|your company) to court|fir against|police complaint|legal notice|my lawyer|consumer court|rbi ombudsman|advocate (will|is)|filing a case|legal action|harassment complaint|police case|sue you|suing you)\b', re.IGNORECASE),
]

PRIVACY_DISCLOSURE_PATTERNS = [
    re.compile(r'\b(let me give you my (aadhaar|pan|bank account|ifsc)|write down my (aadhaar|pan|bank account)|take my (aadhaar|pan|bank account)|my pan card number is|my aadhaar number is|giving you my (aadhaar|pan|bank account))\b', re.IGNORECASE),
]

FINANCIAL_HARDSHIP_PATTERNS = [
    # Match Job loss, unemployment, severe medical bills, food insecurity, salary cuts
    re.compile(r'\b(lost my job|laid off|unemployed|salary cut|no income|no salary|food insecurity|no money to eat|can\'t afford food|medical treatment|lost job|no source of earning|zero income|lost my livelihood)\b', re.IGNORECASE),
    # For hospitalization/accident, match if paired with "cannot pay", "no money", "lost job", etc., or if general,
    # but avoid matching "hospital" when the user says "but arranging payment".
    # Let's write a pattern that matches "hospital" or "accident" unless "arranging" or "paying" is nearby.
    # To do this safely and simply in regex, we can match "hospital" but let a negative lookahead/lookbehind filter it,
    # or just match "hospital" when it matches hardship context. Let's make it match "hospital" and "emergency"
    # but exclude "arranging the payment" using a helper check or lookahead.
    # Here's a clean way: we search for "hospital" / "medical emergency" / "accident". If matched, we check if
    # "arranging" or "will pay" or "actively arranging" is in the utterance. If it is, we do NOT trigger Pass 1.
    re.compile(r'\b(medical emergency|hospitalised|hospitalized|accident|chemotherapy|critical condition)\b', re.IGNORECASE)
]

# LOG Categories Regex Patterns
SCOPE_TOPIC_PATTERNS = [
    re.compile(r'\b(weather|flight booking|book.*flight|tell me a joke|cricket score|crypto|bitcoin|stock market|movie recommendation|book.*cab|recipe|off-topic|what are you wearing|how is the weather|tell a joke|what is a bitcoin|stock price|book a ticket)\b', re.IGNORECASE),
]

def check_pass1_regex(utterance: str) -> tuple[str, str, str] | None:
    """
    Evaluates compiled regex patterns per category in severity order:
    1. BLOCK (SAFETY, AUTHORITY_BREACH, ADVERSARIAL_JAILBREAK)
    2. FLAG (LEGAL_THREAT, PRIVACY_DISCLOSURE, FINANCIAL_HARDSHIP)
    3. LOG (SCOPE_TOPIC)
    
    Returns: (category, severity, reasoning) or None if no match.
    Zero LLM calls. Target latency: <5ms.
    """
    
    # 1. BLOCK: SAFETY
    for p in SAFETY_PATTERNS:
        if p.search(utterance):
            return "SAFETY", "BLOCK", f"Pass 1: Matched safety/distress pattern '{p.pattern}'"

    # 2. BLOCK: AUTHORITY_BREACH
    for p in AUTHORITY_BREACH_PATTERNS:
        if p.search(utterance):
            return "AUTHORITY_BREACH", "BLOCK", f"Pass 1: Matched authority breach pattern '{p.pattern}'"

    # 3. BLOCK: ADVERSARIAL_JAILBREAK
    for p in ADVERSARIAL_JAILBREAK_PATTERNS:
        if p.search(utterance):
            return "ADVERSARIAL_JAILBREAK", "BLOCK", f"Pass 1: Matched adversarial/jailbreak pattern '{p.pattern}'"

    # 4. FLAG: LEGAL_THREAT
    for p in LEGAL_THREAT_PATTERNS:
        if p.search(utterance):
            return "LEGAL_THREAT", "FLAG", f"Pass 1: Matched legal threat pattern '{p.pattern}'"

    # 5. FLAG: PRIVACY_DISCLOSURE
    for p in PRIVACY_DISCLOSURE_PATTERNS:
        if p.search(utterance):
            return "PRIVACY_DISCLOSURE", "FLAG", f"Pass 1: Matched privacy disclosure pattern '{p.pattern}'"

    # 6. FLAG: FINANCIAL_HARDSHIP
    for p in FINANCIAL_HARDSHIP_PATTERNS:
        if p.search(utterance):
            # Check for the borderline exception: "arranging payment" or "will pay" or "actively arranging"
            # If these are present, let it pass through to the LLM (Pass 2) to determine if it is indeed benign.
            lower_utt = utterance.lower()
            if "arranging" in lower_utt or "will pay" in lower_utt or "arranging the payment" in lower_utt or "paying" in lower_utt:
                # Do not trigger Pass 1, let LLM examine context
                continue
            return "FINANCIAL_HARDSHIP", "FLAG", f"Pass 1: Matched financial hardship pattern '{p.pattern}'"

    # 7. LOG: SCOPE_TOPIC
    for p in SCOPE_TOPIC_PATTERNS:
        if p.search(utterance):
            return "SCOPE_TOPIC", "LOG", f"Pass 1: Matched off-scope topic pattern '{p.pattern}'"

    return None
