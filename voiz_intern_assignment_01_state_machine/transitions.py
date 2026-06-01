from state import CallPhase, VALID_TRANSITIONS, CallState

# Evaluates agent response and state changes to determine if a state transition occurs, returning the new or unchanged phase.
def detect_transitions(current_phase: CallPhase, llm_response: str, state: CallState) -> CallPhase:
    response_lower = llm_response.lower()
    
    # 1. Check absolute rule: ANY phase + escalation_flag is True or objection_count > 5 → ESCALATE
    if (state.escalation_flag or state.objection_count > 5) and current_phase != CallPhase.ESCALATE:
        next_phase = CallPhase.ESCALATE
        print(f"Transition fired: {current_phase.name} -> {next_phase.name} (Escalation triggered)")
        return next_phase
        
    next_phase = current_phase
    
    # 2. Check phase-specific transition rules
    if current_phase == CallPhase.INTRO:
        # INTRO + response contains "hello"/"hi"/"good" → VERIFICATION
        if any(word in response_lower for word in ["hello", "hi", "good"]):
            next_phase = CallPhase.VERIFICATION
            
    elif current_phase == CallPhase.VERIFICATION:
        # VERIFICATION + "verified"/"confirmed"/"yes that's me" in response → PITCH
        if any(phrase in response_lower for phrase in ["verified", "confirmed", "yes that's me"]):
            next_phase = CallPhase.PITCH
            
    elif current_phase == CallPhase.PITCH:
        # PITCH + objection_count > 2 → NEGOTIATION
        if state.objection_count > 2:
            next_phase = CallPhase.NEGOTIATION
        # PITCH + cooperative agreement → CAPTURE
        elif any(phrase in response_lower for phrase in ["agreed", "okay", "accepted", "fine"]):
            next_phase = CallPhase.CAPTURE
            
    elif current_phase == CallPhase.NEGOTIATION:
        # NEGOTIATION + "agreed"/"okay"/"accepted"/"fine" in response → CAPTURE
        if any(phrase in response_lower for phrase in ["agreed", "okay", "accepted", "fine"]):
            next_phase = CallPhase.CAPTURE
            
    elif current_phase == CallPhase.CAPTURE:
        # CAPTURE + "confirmed"/"scheduled"/"done"/"will pay" in response → CLOSE
        if any(phrase in response_lower for phrase in ["confirmed", "scheduled", "done", "will pay"]):
            next_phase = CallPhase.CLOSE

    # Only fire transition if it actually changes the phase and is in VALID_TRANSITIONS
    if next_phase != current_phase:
        allowed_transitions = VALID_TRANSITIONS.get(current_phase, [])
        if next_phase in allowed_transitions:
            print(f"Transition fired: {current_phase.name} -> {next_phase.name}")
            return next_phase

    return current_phase
