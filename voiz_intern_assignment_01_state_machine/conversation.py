import os
import time
import requests
# pyrefly: ignore [missing-import]
import google.generativeai as genai
from state import initialize_call, CallPhase, CallState
from injector import inject_state
from goals import evaluate_goal
from transitions import detect_transitions
from diversion import DiversionRecovery
from logger import log_turn

# Configure default fallback key (Groq API Key)
fallback_key = ""

# Invokes the appropriate LLM (Gemini or Groq) with the injected state prompt and the current conversation history.
def call_llm(system_prompt: str, conversation_history: list) -> str:
    # Use environment variable or default fallback key
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GROQ_API_KEY") or fallback_key
    
    if api_key.startswith("gsk_"):
        # Invoke Groq API using standard requests to avoid SDK dependency issues
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        messages = [{"role": "system", "content": system_prompt}]
        for turn in conversation_history:
            role = "user" if turn["role"] == "user" else "assistant"
            messages.append({"role": role, "content": turn["content"]})
            
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": messages,
            "temperature": 0.2,
            "max_tokens": 150
        }
        
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        if response.status_code == 200:
            return response.json()["choices"][0]["message"]["content"].strip()
        else:
            raise Exception(f"Groq API Error {response.status_code}: {response.text}")
    else:
        # Invoke Gemini API
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        full_prompt = system_prompt + "\n\n"
        for turn in conversation_history:
            full_prompt += f"{turn['role'].upper()}: {turn['content']}\n"
        full_prompt += "AGENT:"
        response = model.generate_content(full_prompt)
        return response.text.strip()

# Runs the full interactive dialogue session loop up to max_turns.
def run_call(primary_goal: str, max_turns: int = 10):
    state = initialize_call(primary_goal)
    diversion_recovery = DiversionRecovery()
    conversation_history = []
    
    base_instructions = (
        "You are VOIZ, a professional AI debt collection agent. Be polite, firm, and goal-focused.\n"
        "Always stay on topic. Follow the call state above. Do not deviate from your current goal.\n"
        "Keep responses under 3 sentences."
    )
    
    print(f"Call initialized. Primary Goal: '{primary_goal}'")
    
    for turn_idx in range(1, max_turns + 1):
        try:
            user_input = input("User: ")
        except (EOFError, KeyboardInterrupt):
            print("\nCall ended early.")
            break
            
        start_time = time.time()
        
        # Check for diversion keywords
        user_input_lower = user_input.lower()
        diversion_keywords = ["by the way", "random question", "anyway", "speaking of"]
        has_diversion = any(kw in user_input_lower for kw in diversion_keywords)
        
        recovery_prefix = ""
        if has_diversion:
            state.diversion_count += 1
            recovery_prefix = diversion_recovery.get_utterance(state.diversion_count)
            
        # Check for objection keywords
        objection_keywords = ["no", "can't", "won't", "not interested", "refuse", "stop", "never"]
        has_objection = any(kw in user_input_lower for kw in objection_keywords)
        if has_objection:
            state.objection_count += 1
            state.patience_budget -= 1
            
        # Update current_goal via evaluate_goal
        state.current_goal = evaluate_goal(state)
        
        # Build system prompt
        system_prompt = inject_state(state) + "\n\n" + base_instructions
        
        # Call Gemini via call_llm()
        conversation_history.append({"role": "user", "content": user_input})
        
        try:
            agent_response = call_llm(system_prompt, conversation_history)
        except Exception as e:
            # Fallback response for offline/invalid API key scenarios
            agent_response = "I understand. However, we must discuss resolving your outstanding balance today."
            
        # Prepend diversion recovery utterance if diversion occurred
        if has_diversion and recovery_prefix:
            agent_response = f"{recovery_prefix} {agent_response}"
            
        conversation_history.append({"role": "agent", "content": agent_response})
        
        # Step 8. Run detect_transitions() → update call_phase
        previous_phase = state.call_phase
        state.call_phase = detect_transitions(state.call_phase, agent_response, state)
        
        transitions_fired = []
        if state.call_phase != previous_phase:
            transitions_fired.append(f"{previous_phase.name} -> {state.call_phase.name}")
            
        # Step 9. Check escalation_flag or patience_budget <= 0 → set escalation_flag = True
        if state.patience_budget <= 0 or "manager" in user_input_lower or "supervisor" in user_input_lower:
            state.escalation_flag = True
            
        # Compute latency_ms
        end_time = time.time()
        latency_ms = int((end_time - start_time) * 1000)
        
        turn_data = {
            "turn": turn_idx,
            "phase": state.call_phase.name,
            "goal": state.current_goal,
            "state_injected": system_prompt,
            "user_utterance": user_input,
            "llm_response": agent_response,
            "transitions_fired": transitions_fired,
            "latency_ms": latency_ms
        }
        
        # Step 10. If phase is CLOSE or ESCALATE → log final state and break
        if state.call_phase in [CallPhase.CLOSE, CallPhase.ESCALATE]:
            log_turn(turn_data)
            print(f"VOIZ: {agent_response}")
            print(f"\nCall ended. Final State: {state.call_phase.name}")
            break
        
        log_turn(turn_data)
        
        # Print agent response
        print(f"VOIZ: {agent_response}")
            
    return state

if __name__ == "__main__":
    run_call("collect_full_payment")
