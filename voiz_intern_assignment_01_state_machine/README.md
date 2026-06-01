# VOIZ Call State Machine

VOIZ is a deterministic state management layer for an AI-powered voice debt collection agent built in Python and powered by the Google Gemini API. By coupling strict, rules-based state transitions with generative AI dialogue, it guarantees high compliance and strict goal-following while maintaining high conversational fluidity.

## Installation and Setup

1. **Install Dependencies**
   Install the Google Generative AI library:
   ```bash
   pip install google-generativeai
   ```

2. **Set Up the API Key**
   Configure your Gemini API key in your terminal session before starting:
   - **Windows (Command Prompt):**
     ```cmd
     set GEMINI_API_KEY="your-api-key-here"
     ```
   - **Windows (PowerShell):**
     ```powershell
     $env:GEMINI_API_KEY="your-api-key-here"
     ```
   - **Linux / macOS:**
     ```bash
     export GEMINI_API_KEY="your-api-key-here"
     ```

## How to Run

- **Start an Interactive Call Session (Terminal):**
  ```bash
  python conversation.py
  ```

- **Start the Premium Web Dashboard (Streamlit):**
  ```bash
  streamlit run app.py
  ```

- **Run Automated Mock Tests:**
  ```bash
  python tests.py
  ```

## Architecture Explanation

Relying solely on conversation history makes it highly challenging for LLMs to strictly adhere to regulatory compliance and business logic, leading to goal-drifts, early compliance failures, and infinite conversational loops. 

The VOIZ architecture solves this by using a deterministic, pure-Python state machine to track metadata (such as objections, patience budget, and diversion counters) and inject a serialized `[CALL STATE]` header directly into every prompt turn. This decoupled approach ensures that strict compliance rules (such as phase transitions, agent escalations, and goal demotions) are governed entirely by deterministic code, while the LLM remains responsible solely for fluid natural language processing within that constrained sandbox.

## System Flow Diagram

```
       ┌────────────────────────┐
       │       User Input       │
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │   State Update Loop    │ (Checks for objections/diversions)
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │      Goal Engine       │ (Evaluates and demotes goals)
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │    State Injector      │ (Formats structured context)
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │       Gemini API       │ (Generates fluid response)
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │   Transition Engine    │ (Detects phase movements)
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │      Logger / I/O      │ (Writes to call_log.jsonl)
       └───────────┬────────────┘
                   ▼
       ┌────────────────────────┐
       │       Next Turn        │
       └────────────────────────┘
```
