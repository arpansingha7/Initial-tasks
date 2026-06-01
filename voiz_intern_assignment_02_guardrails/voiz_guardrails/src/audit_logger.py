import os
import datetime
import hashlib
import json
from voiz_guardrails.src.classifier import ClassificationResult

# Default logs directory
LOG_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "logs"))
LOG_FILE = os.path.join(LOG_DIR, "audit.jsonl")

def log_classification(utterance: str, result: ClassificationResult, filepath: str = LOG_FILE) -> str:
    """
    Logs the classification decision in a compliant, append-only JSONL format.
    Generates a SHA-256 hash of the raw text and NEVER saves the raw text or PII.
    
    Returns: The generated SHA-256 hash of the utterance.
    """
    # Create logs directory if it does not exist
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    # Generate SHA-256 hash of the clean lowercase utterance
    clean_utt = utterance.strip().lower()
    utt_hash = hashlib.sha256(clean_utt.encode("utf-8")).hexdigest()
    
    # Build audit log record
    record = {
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "utterance_hash": utt_hash,
        "triggered": result.triggered,
        "category": result.category,
        "severity": result.severity,
        "handler_fired": result.handler_response,
        "pass_used": result.pass_used,
        "latency_ms": result.latency_ms,
        "reasoning": result.reasoning
    }
    
    # Append record to JSONL file
    with open(filepath, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
        
    return utt_hash
