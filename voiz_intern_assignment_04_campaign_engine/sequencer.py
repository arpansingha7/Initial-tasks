import json
import os

class ChannelSequencer:
    def __init__(self, config_path=None):
        if config_path is None:
            config_path = os.path.join(os.path.dirname(__file__), "channel_sequence_config.json")
        self.config_path = config_path
        self.load_config()

    def load_config(self):
        """Loads the sequencer configuration from JSON."""
        try:
            with open(self.config_path, "r") as f:
                self.config = json.load(f)
        except Exception as e:
            print(f"[SEQUENCER] Failed to load config, using hardcoded defaults: {e}")
            self.config = {
                "sequence": ["voice", "whatsapp", "sms"],
                "rules": {
                    "ANSWERED": {"action": "restart", "delay_minutes": 0},
                    "NO_ANSWER": {"action": "next", "voice_to_whatsapp_delay": 120, "whatsapp_to_sms_delay": 360},
                    "CALLBACK_REQUESTED": {"action": "hold_for_callback", "delay_minutes": 0},
                    "DNC": {"action": "remove", "delay_minutes": 0}
                }
            }

    def get_next_action(self, last_outcome: str, last_channel: str = None) -> dict:
        """
        Determines the next channel and delay (in minutes) based on the config.
        Returns a dict: {
            'action': 'call' | 'wait' | 'remove' | 'hold',
            'channel': str,
            'delay_minutes': int
        }
        """
        self.load_config() # Reload config dynamically to catch any runtime changes
        
        sequence = self.config.get("sequence", ["voice", "whatsapp", "sms"])
        rules = self.config.get("rules", {})
        
        if last_outcome == "DNC":
            return {
                "action": "remove",
                "channel": None,
                "delay_minutes": 0,
                "reason": "DNC Enforcement"
            }
            
        elif last_outcome == "ANSWERED":
            # Restart sequence from first channel
            first_channel = sequence[0] if sequence else "voice"
            return {
                "action": "call",
                "channel": first_channel,
                "delay_minutes": 0,
                "reason": "Contact answered, reset sequence"
            }
            
        elif last_outcome == "CALLBACK_REQUESTED":
            return {
                "action": "hold",
                "channel": "voice", # callbacks are always voice
                "delay_minutes": 0,
                "reason": "Customer requested call-back"
            }
            
        elif last_outcome == "NO_ANSWER":
            no_ans_rules = rules.get("NO_ANSWER", {})
            
            # If no previous channel was logged or known, start with sequence[0]
            if not last_channel or last_channel not in sequence:
                first_channel = sequence[0] if sequence else "voice"
                return {
                    "action": "call",
                    "channel": first_channel,
                    "delay_minutes": 0,
                    "reason": "Initial outreach"
                }
                
            current_index = sequence.index(last_channel)
            
            # If we have reached the end of the sequence (SMS)
            if current_index >= len(sequence) - 1:
                # Loop back to voice after 24 hours (1440 minutes)
                first_channel = sequence[0] if sequence else "voice"
                return {
                    "action": "wait",
                    "channel": first_channel,
                    "delay_minutes": 1440,
                    "reason": "Outreach sequence completed, looping back after 24h"
                }
            else:
                next_channel = sequence[current_index + 1]
                
                # Fetch delays from rules
                if last_channel == "voice" and next_channel == "whatsapp":
                    delay = no_ans_rules.get("voice_to_whatsapp_delay", 120)
                elif last_channel == "whatsapp" and next_channel == "sms":
                    delay = no_ans_rules.get("whatsapp_to_sms_delay", 360)
                else:
                    delay = 120 # default fallback
                    
                return {
                    "action": "wait",
                    "channel": next_channel,
                    "delay_minutes": delay,
                    "reason": f"No answer on {last_channel}, cascading to {next_channel}"
                }
                
        # Default safety fallback
        return {
            "action": "call",
            "channel": "voice",
            "delay_minutes": 0,
            "reason": "Default fallback"
        }
