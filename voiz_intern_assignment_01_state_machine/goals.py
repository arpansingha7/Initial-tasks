from state import CallState

# Ordered list of goals from highest priority to lowest priority
GOALS_ORDER = [
    "collect_full_payment",
    "collect_partial_payment",
    "schedule_callback",
    "log_refusal"
]

# Evaluates the call state and returns the first reachable goal, printing a message if the goal has been demoted.
def evaluate_goal(state: CallState) -> str:
    # 1. collect_full_payment — reachable if objection_count <= 2
    # 2. collect_partial_payment — reachable if objection_count <= 4
    # 3. schedule_callback — reachable if objection_count <= 6
    # 4. log_refusal — always reachable
    
    new_goal = "log_refusal"
    if state.objection_count <= 2:
        new_goal = "collect_full_payment"
    elif state.objection_count <= 4:
        new_goal = "collect_partial_payment"
    elif state.objection_count <= 6:
        new_goal = "schedule_callback"
    else:
        new_goal = "log_refusal"
        
    # Check if the goal was demoted (i.e., its index in GOALS_ORDER is greater than the current goal's index)
    try:
        current_idx = GOALS_ORDER.index(state.current_goal)
        new_idx = GOALS_ORDER.index(new_goal)
        if new_idx > current_idx:
            print(f"Goal demoted from '{state.current_goal}' to '{new_goal}'")
    except ValueError:
        # If state.current_goal was not in GOALS_ORDER, do not print demotion
        pass
        
    return new_goal
