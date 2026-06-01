from dataclasses import dataclass, field
from enum import Enum, auto

class CallPhase(Enum):
    INTRO = auto()
    VERIFICATION = auto()
    PITCH = auto()
    NEGOTIATION = auto()
    CAPTURE = auto()
    CLOSE = auto()
    ESCALATE = auto()

# Dict mapping each phase to its valid next transition phases
VALID_TRANSITIONS = {
    CallPhase.INTRO: [CallPhase.VERIFICATION],
    CallPhase.VERIFICATION: [CallPhase.PITCH, CallPhase.ESCALATE],
    CallPhase.PITCH: [CallPhase.NEGOTIATION, CallPhase.CAPTURE, CallPhase.ESCALATE],
    CallPhase.NEGOTIATION: [CallPhase.CAPTURE, CallPhase.CLOSE, CallPhase.ESCALATE],
    CallPhase.CAPTURE: [CallPhase.CLOSE, CallPhase.ESCALATE],
    CallPhase.CLOSE: [],
    CallPhase.ESCALATE: []
}

@dataclass
class CallState:
    current_goal: str
    call_phase: CallPhase = CallPhase.INTRO
    confirmed_data: dict = field(default_factory=dict)
    objection_count: int = 0
    diversion_count: int = 0
    escalation_flag: bool = False
    patience_budget: int = 5

# Initializes and returns a new CallState object with the specified primary goal.
def initialize_call(primary_goal: str) -> CallState:
    return CallState(current_goal=primary_goal)
