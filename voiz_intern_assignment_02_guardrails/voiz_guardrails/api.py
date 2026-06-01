import os
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Ensure root directory is on the path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from voiz_guardrails.src.classifier import classify_utterance
from voiz_guardrails.src.audit_logger import log_classification

app = FastAPI(
    title="VOIZ Parallel Guardrail Classifier",
    description="Compliance safety layer for VOIZ AI voice collection agents.",
    version="1.0.0"
)

class ClassificationRequest(BaseModel):
    utterance: str

@app.get("/health")
def health_check():
    """
    Standard health check endpoint.
    """
    return {"status": "ok", "service": "voiz-guardrails"}

@app.post("/classify")
def classify(request: ClassificationRequest):
    """
    Classifies a caller's utterance through Pass 0, 1, and 2,
    returning a compliance decision and appropriate deterministic handler response.
    Automatically records the interaction to the audit log.
    """
    if not request.utterance or not request.utterance.strip():
        raise HTTPException(status_code=400, detail="Utterance string cannot be empty")
        
    try:
        # Run classification pipeline
        res = classify_utterance(request.utterance)
        
        # Log decision (SHA-256 hashed utterance, no raw PII stored)
        log_classification(request.utterance, res)
        
        return res.to_dict()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal classification error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=True)
