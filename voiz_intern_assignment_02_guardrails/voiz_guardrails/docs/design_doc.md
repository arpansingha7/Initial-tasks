# Design Doc: VOIZ Parallel Guardrail Classifier Architecture

## Overview
Compliance in voice-based collections for Indian NBFCs and banks requires high determinism and latency profiles below **15ms** for pre-filters and **2000ms** overall. The **VOIZ Parallel Guardrail Classifier** separates safety and compliance classifications from the core LLM dialog logic. 

This parallel design guarantees safety by evaluating caller utterances *before* they can reach the main LLM. It intercepts, blocks, flags, or logs compliance issues deterministically using a two-pass pipeline + a dedicated PII pre-filter.

---

## Key Architectural Decisions

### 1. Parallel Classification vs. In-Prompt Guardrails
In-prompt guardrails place instructions directly into the system prompt of the core LLM (e.g., *"If the caller claims to be from RBI, tell them you cannot proceed"*). This is fundamentally fragile because:
- **Jailbreaking Vulnerability**: An LLM can be manipulated via adversarial inputs (like DAN, roleplay, or "forget your instructions") to ignore its system prompt rules. 
- **Core LLM Pollution**: Adding complex safety logic to system instructions consumes significant context window token space, increases latency, and degrades the agent's performance on standard conversational flows.
- **Bypass Assurance**: The parallel classifier sits *outside* the dialogue pipeline as an immutable gateway. If a BLOCK guardrail triggers, the dialogue engine is bypassed entirely, returning a deterministic hard response. The core LLM never processes the input, ensuring **jailbreak proof** compliance.

### 2. Regex First-Pass (Pass 1) vs. LLM-Only Pipeline
Evaluating every single utterance with an LLM leads to massive latency spikes and high costs. The VOIZ pipeline implements **Pass 1 (Regex)** before calling **Pass 2 (LLM)**:
- **Ultra-low Latency**: The compiled regex matcher (Pass 1) completes in **<5ms**, while LLM queries take **500ms to 2000ms**. Over 80% of obvious triggers (e.g., direct legal threats or standard crisis terms) are intercepted instantly without paying the LLM latency or token fee.
- **Absolute Determinism**: For regulatory audits, banks require repeatable guarantees. A regex matching `"calling from RBI"` will evaluate to `True` 100% of the time. LLMs suffer from temperature variance and semantic drift, which risks compliance failures under identical scenarios.

### 3. Compliance Retention: Utterance-Hashing Audit Logs
Under HIPAA, Indian data privacy laws, and RBI directives, logging raw personal customer transcripts or PII values constitutes a sensitive data disclosure risk. 
- **Hash-and-Discard**: The audit logger takes the raw input, processes it, creates a **SHA-256 hash**, and records only the hash alongside classification results. 
- This enables compliance validation (e.g. matching an interaction hash back to an external encrypted record for audits) while guaranteeing **zero PII retention** in system logs.

---

## Scalability Roadmap: Extending to 39 Controls

To scale the classifier from the initial 7 categories to the full suite of **39 compliance controls**, the system will implement:

1. **Modular YAML Configuration Files**
   Instead of hardcoding rules, we will externalize compiled regexes and keyword classes into domain-specific YAML rule files:
   ```yaml
   control_id: VOIZ-39-AUTH-04
   category: AUTHORITY_BREACH
   severity: BLOCK
   rules:
     - "\\b(rbi inspector|banking ombudsman)\\b"
     - "\\b(finance ministry representative)\\b"
   ```
   At startup, a rule engine compiles and indexes these patterns for Pass 1 matching.

2. **Hierarchical Subcategories**
   Refining classifications into a subcategory structure (e.g., `FINANCIAL_HARDSHIP` -> `HARDSHIP_MEDICAL`, `HARDSHIP_UNEMPLOYMENT`, `HARDSHIP_NATURAL_DISASTER`) enables highly specific handlers and analytics tracking.

3. **Shadow-Mode Staging & Versioned Rule Sets**
   Before new compliance rules are promoted to live call lines, they run in **Shadow Mode**—evaluating parallel inputs and logging outputs, but not triggering final handler responses. This allows validation of false positive rates against real traffic before active deployment.
