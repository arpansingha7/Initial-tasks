import json

# Appends the turn data to call_log.jsonl and outputs a human-readable summary of the current turn to the console.
def log_turn(turn_data: dict):
    # Append the dictionary as a single JSON line to call_log.jsonl
    with open("call_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(turn_data) + "\n")
        
    # Print a highly readable summary to the console
    print(f"\n--- [TURN {turn_data.get('turn')}] ---")
    print(f"Phase: {turn_data.get('phase')}")
    print(f"Goal: {turn_data.get('goal')}")
    print(f"User Input: {turn_data.get('user_utterance')}")
    print(f"Agent Response: {turn_data.get('llm_response')}")
    print(f"Transitions Fired: {turn_data.get('transitions_fired')}")
    print(f"Latency: {turn_data.get('latency_ms')} ms")
    print("-" * 25 + "\n")
