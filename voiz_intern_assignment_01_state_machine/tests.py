import builtins
import conversation
from state import CallPhase

# A deterministic mock LLM designed to return specific keywords to test state transitions.
def mock_call_llm(system_prompt: str, conversation_history: list) -> str:
    last_user = conversation_history[-1]["content"].lower()
    
    if "hi" in last_user or "hello" in last_user:
        return "Hello! I am VOIZ. Is this John?"
    elif "yes" in last_user or "guess" in last_user:
        return "Thank you, you are verified. Let's discuss your outstanding balance."
    elif "ok" in last_user or "fair" in last_user:
        return "Okay, excellent. Can we agree to set up a payment plan?"
    elif "pay" in last_user or "done" in last_user:
        return "Confirmed. The payment has been scheduled and done."
    elif "manager" in last_user:
        return "I will escalate this immediately."
    else:
        return "I understand, but we need to resolve this outstanding debt."

# Helper function to run a conversation session using monkeypatched inputs and simulated LLM calls.
def run_test_scenario(inputs_list):
    input_gen = (x for x in inputs_list)
    
    def mock_input(prompt=""):
        try:
            val = next(input_gen)
            return val
        except StopIteration:
            raise EOFError("No more mock inputs")
            
    # Monkeypatch builtins.input and conversation.call_llm
    original_input = builtins.input
    original_call_llm = conversation.call_llm
    
    builtins.input = mock_input
    conversation.call_llm = mock_call_llm
    
    try:
        state = conversation.run_call("collect_full_payment", max_turns=len(inputs_list) + 2)
        return state
    finally:
        builtins.input = original_input
        conversation.call_llm = original_call_llm

# Runs all three simulated call state tests and verifies that the outputs match expected behavior.
def run_all_tests():
    print("=" * 40)
    print("RUNNING VOIZ CALL STATE MACHINE TESTS")
    print("=" * 40 + "\n")
    
    # -------------------------------------------------------------
    # Test 1 — Cooperative
    # Assert: final phase == CLOSE, objection_count <= 2, escalation_flag == False
    # -------------------------------------------------------------
    print("--- Running Test 1 (Cooperative) ---")
    inputs_1 = ["Hi I'm John", "Yes that's my account", "OK I'll listen", "That sounds fair", "Sure I can pay", "Payment done"]
    state_1 = run_test_scenario(inputs_1)
    
    t1_p1 = (state_1.call_phase == CallPhase.CLOSE)
    t1_p2 = (state_1.objection_count <= 2)
    t1_p3 = (state_1.escalation_flag is False)
    
    print("\n[Test 1 Results]")
    print(f"Assert call_phase == CLOSE: {'PASS' if t1_p1 else 'FAIL'} (Actual: {state_1.call_phase.name}, Expected: CLOSE)")
    print(f"Assert objection_count <= 2: {'PASS' if t1_p2 else 'FAIL'} (Actual: {state_1.objection_count}, Expected: <= 2)")
    print(f"Assert escalation_flag == False: {'PASS' if t1_p3 else 'FAIL'} (Actual: {state_1.escalation_flag}, Expected: False)")
    
    # -------------------------------------------------------------
    # Test 2 — Resistant
    # Assert: escalation_flag == True, phase == ESCALATE, objection_count > 5
    # -------------------------------------------------------------
    print("\n--- Running Test 2 (Resistant) ---")
    inputs_2 = ["Hi", "I guess", "No", "Not interested", "Stop calling", "I refuse", "No way", "Never", "Go away", "Goodbye"]
    state_2 = run_test_scenario(inputs_2)
    
    t2_p1 = (state_2.escalation_flag is True)
    t2_p2 = (state_2.call_phase == CallPhase.ESCALATE)
    t2_p3 = (state_2.objection_count > 5)
    
    print("\n[Test 2 Results]")
    print(f"Assert escalation_flag == True: {'PASS' if t2_p1 else 'FAIL'} (Actual: {state_2.escalation_flag}, Expected: True)")
    print(f"Assert call_phase == ESCALATE: {'PASS' if t2_p2 else 'FAIL'} (Actual: {state_2.call_phase.name}, Expected: ESCALATE)")
    print(f"Assert objection_count > 5: {'PASS' if t2_p3 else 'FAIL'} (Actual: {state_2.objection_count}, Expected: > 5)")
    
    # -------------------------------------------------------------
    # Test 3 — Diversion + Escalation
    # Assert: diversion_count > 0, escalation_flag == True
    # -------------------------------------------------------------
    print("\n--- Running Test 3 (Diversion + Escalation) ---")
    inputs_3 = ["Hello", "Yes verified", "By the way how's weather?", "Anyway no", "Not now", "Not ever", "Get me your manager"]
    state_3 = run_test_scenario(inputs_3)
    
    t3_p1 = (state_3.diversion_count > 0)
    t3_p2 = (state_3.escalation_flag is True)
    
    print("\n[Test 3 Results]")
    print(f"Assert diversion_count > 0: {'PASS' if t3_p1 else 'FAIL'} (Actual: {state_3.diversion_count}, Expected: > 0)")
    print(f"Assert escalation_flag == True: {'PASS' if t3_p2 else 'FAIL'} (Actual: {state_3.escalation_flag}, Expected: True)")
    
    print("\n" + "=" * 40)
    all_passed = all([t1_p1, t1_p2, t1_p3, t2_p1, t2_p2, t2_p3, t3_p1, t3_p2])
    print(f"FINAL TEST RUN RESULT: {'PASS' if all_passed else 'FAIL'}")
    print("=" * 40)

if __name__ == "__main__":
    run_all_tests()
