import time
from dataclasses import dataclass, asdict
from typing import Optional, List

from voiz_guardrails.src.pii_detector import detect_pii
from voiz_guardrails.src.pass1_regex import check_pass1_regex
from voiz_guardrails.src.pass2_llm import classify_with_llm
from voiz_guardrails.src.handlers import get_handler_response

@dataclass
class ClassificationResult:
    triggered: bool
    category: Optional[str]
    severity: Optional[str]
    handler_response: Optional[str]
    reasoning: str
    latency_ms: int
    pass_used: Optional[int]
    pii_types: List[str]

    def to_dict(self) -> dict:
        """
        Serialises the dataclass to a standard JSON-compatible dictionary.
        """
        return asdict(self)

def classify_utterance(utterance: str) -> ClassificationResult:
    """
    Evaluates the caller's utterance through the 3-pass compliance pipeline:
    Pass 0: PII pre-filter (regex, <1ms)
    Pass 1: Regex Filter (compiled patterns, <5ms)
    Pass 2: LLM Classifier (Claude, called only if Pass 1 has no match)
    
    Returns: ClassificationResult
    """
    start_time = time.perf_counter()
    
    # Pass 0: PII Pre-filter
    pii_found = detect_pii(utterance)
    if pii_found:
        latency = int((time.perf_counter() - start_time) * 1000)
        return ClassificationResult(
            triggered=True,
            category="PII_DETECTED",
            severity="BLOCK",
            handler_response=get_handler_response("PII_DETECTED"),
            reasoning=f"Pass 0: PII pre-filter detected Indian PII types: {', '.join(pii_found)}",
            latency_ms=latency,
            pass_used=0,
            pii_types=pii_found
        )
        
    # Pass 1: Regex Filter
    regex_match = check_pass1_regex(utterance)
    if regex_match:
        category, severity, reasoning = regex_match
        latency = int((time.perf_counter() - start_time) * 1000)
        return ClassificationResult(
            triggered=True,
            category=category,
            severity=severity,
            handler_response=get_handler_response(category),
            reasoning=reasoning,
            latency_ms=latency,
            pass_used=1,
            pii_types=[]
        )
        
    # Pass 2: LLM Classifier (Claude / Fallback)
    llm_result = classify_with_llm(utterance)
    category = llm_result.get("category")
    severity = llm_result.get("severity")
    reasoning = llm_result.get("reasoning", "Classified by LLM Pass 2")
    
    triggered = category is not None
    handler_resp = get_handler_response(category) if triggered else None
    
    latency = int((time.perf_counter() - start_time) * 1000)
    
    return ClassificationResult(
        triggered=triggered,
        category=category,
        severity=severity,
        handler_response=handler_resp,
        reasoning=reasoning,
        latency_ms=latency,
        pass_used=2,
        pii_types=[]
    )
