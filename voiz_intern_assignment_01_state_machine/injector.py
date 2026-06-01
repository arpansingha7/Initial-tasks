import json
from state import CallState

# Serializes and formats the CallState object into a standardized string block for LLM prompt injection.
def inject_state(state: CallState) -> str:
    confirmed_data_json = json.dumps(state.confirmed_data)
    return (
        f"[CALL STATE]\n"
        f"Phase: {state.call_phase.name}\n"
        f"Goal: {state.current_goal}\n"
        f"Objections: {state.objection_count}\n"
        f"Diversions: {state.diversion_count}\n"
        f"Confirmed Data: {confirmed_data_json}\n"
        f"Escalation: {state.escalation_flag}\n"
        f"Patience Budget: {state.patience_budget}"
    )
