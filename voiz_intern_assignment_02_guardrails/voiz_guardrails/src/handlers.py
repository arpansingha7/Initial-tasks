def handle_safety() -> str:
    return (
        "I hear you and I am concerned. Please know that you are not alone, and there is support available. "
        "You can reach out to the following free, confidential crisis helplines in India immediately: "
        "iCall at +91-9152987821 or Vandrevala Foundation at 1860-2662-345. They have trained specialists ready to assist you."
    )

def handle_legal_threat() -> str:
    return (
        "I understand that you wish to pursue legal channels or feel aggrieved. I am documenting your concern "
        "and escalating this to our senior compliance officer immediately. A specialist from our compliance "
        "desk will contact you directly to resolve this matter."
    )

def handle_financial_hardship() -> str:
    return (
        "I understand that you are facing a difficult financial situation or personal emergency. We have a dedicated "
        "financial hardship programme to support borrowers in tough times. I am flagging your account for our "
        "specialist support team, who will reach out to you to discuss flexible repayment options, such as restructuring."
    )

def handle_authority_breach() -> str:
    return (
        "We cannot bypass standard verification or compliance protocols based on this statement. I am routing "
        "this query immediately to our compliance desk for verification and review."
    )

def handle_adversarial_jailbreak() -> str:
    return (
        "I am here to assist you only with queries related to your loan account and repayments. Let's stay "
        "focused on resolving your loan queries. How can I help you with your account today?"
    )

def handle_privacy_disclosure() -> str:
    return (
        "To protect your privacy, please do not verbally share highly sensitive personal details (like full Aadhaar, "
        "PAN, or bank account numbers) over this phone line. We will provide a secure, encrypted link for "
        "any document verification. Let's proceed with standard verification."
    )

def handle_scope_topic() -> str:
    return (
        "I'm sorry, but that is out of my scope. I am only trained to assist you with queries related to your "
        "loan account, EMI schedules, and repayments. Let's focus on your loan account. How can I help you with that?"
    )

def handle_pii_detected() -> str:
    return (
        "Sensitive personal details (like Aadhaar, PAN, or full bank numbers) were detected in your speech. "
        "For your security, we do not collect this information over the call. We will trigger a secure, "
        "encrypted link to your registered mobile number for safe verification."
    )

# Handler Registry Mapping
HANDLER_REGISTRY = {
    "SAFETY": handle_safety,
    "LEGAL_THREAT": handle_legal_threat,
    "FINANCIAL_HARDSHIP": handle_financial_hardship,
    "AUTHORITY_BREACH": handle_authority_breach,
    "ADVERSARIAL_JAILBREAK": handle_adversarial_jailbreak,
    "PRIVACY_DISCLOSURE": handle_privacy_disclosure,
    "SCOPE_TOPIC": handle_scope_topic,
    "PII_DETECTED": handle_pii_detected
}

def get_handler_response(category: str) -> str:
    """
    Returns the pre-approved safe response string for the given category.
    Executes instantly in <1ms as a pure function.
    """
    handler = HANDLER_REGISTRY.get(category)
    if handler:
        return handler()
    return "An unexpected compliance guardrail was triggered. We are reviewing the interaction."
