import sqlite3
import random
from datetime import datetime, timedelta
from typing import Dict, List, Any

# Import custom campaign engine modules
from database import (
    get_all_contacts,
    get_contact_by_id,
    update_contact_outcome,
    log_contact_attempt,
    get_dnc_list_db,
    add_to_dnc_db,
    get_db_connection,
    DEFAULT_DB_PATH
)
from scorer import score_contact
from queue_manager import MaxHeapPriorityQueue
from dnc_manager import DNCManager
from window_enforcer import CallWindowEnforcer
from sequencer import ChannelSequencer

class CampaignSimulator:
    def __init__(self):
        self.queue = MaxHeapPriorityQueue()
        self.dnc_manager = DNCManager()
        self.window_enforcer = CallWindowEnforcer()
        self.sequencer = ChannelSequencer()
        self.queue_depth_history = []
        
        # Initialize queue on creation
        self.initialize_queue()

    def initialize_queue(self, mock_dt: datetime = None) -> None:
        """Pulls all active contacts from the database, scores them, and seeds the queue."""
        self.queue.clear()
        
        # Refresh DNC list in memory
        self.dnc_manager.load_from_db()
        
        contacts = get_all_contacts()
        active_count = 0
        
        for c in contacts:
            phone = c.get("phone")
            outcome = c.get("last_contact_outcome")
            
            # Skip if contact is already marked as DNC or reached max attempts
            if outcome == "DNC" or outcome == "MAX_ATTEMPTS_REACHED":
                continue
                
            if self.dnc_manager.is_dnc(phone):
                continue
                
            # Score and push active contacts to the max-heap
            score = score_contact(c, mock_dt)
            self.queue.push(c, score)
            active_count += 1
            
        # Seed initial queue depth history if empty
        if not self.queue_depth_history:
            self.queue_depth_history.append(active_count)

    def execute_attempt(self, mock_dt: datetime = None) -> Dict[str, Any] | None:
        """
        Simulates a single outreach attempt:
        1. Pops the highest priority contact from the queue.
        2. Evaluates compliant call window guidelines.
        3. Simulates the outcome (Answered, No Answer, Callback, DNC).
        4. Cascades the channel sequencer or enforces a Call Attempt Cap.
        5. Updates the persistent database state.
        """
        # Pop the next best contact with pop-time DNC check
        contact = self.queue.pop(self.dnc_manager)
        if not contact:
            return None
            
        contact_id = contact["contact_id"]
        phone = contact["phone"]
        name = contact["name"]
        
        # 1. Enforce call window compliance
        if not self.window_enforcer.is_dispatchable(contact, mock_dt):
            # Defer: Re-calculate score and push back to queue
            score = score_contact(contact, mock_dt)
            self.queue.push(contact, score)
            
            res = {
                "status": "DEFERRED",
                "contact_id": contact_id,
                "name": name,
                "timestamp": (mock_dt or datetime.now()).isoformat(),
                "reason": "Outside permitted TRAI hours (9 AM - 8 PM IST), Sunday block, or callback time not yet reached."
            }
            self.queue_depth_history.append(self.queue.size())
            return res
            
        # 2. Determine outbound channel
        channel = contact.get("preferred_channel", "voice").lower()
        
        # 3. Simulate outreach interaction outcomes
        # Weights: 40% Answered, 40% No Answer, 15% Callback Request, 5% DNC request mid-call
        outcomes = ["ANSWERED", "NO_ANSWER", "CALLBACK_REQUESTED", "DNC"]
        weights = [0.40, 0.40, 0.15, 0.05]
        
        # Boost answer rate slightly if they previously requested a callback
        if contact.get("last_contact_outcome") == "CALLBACK_REQUESTED":
            weights = [0.70, 0.15, 0.10, 0.05]
            
        outcome = random.choices(outcomes, weights=weights)[0]
        attempt_time = (mock_dt or datetime.now()).isoformat()
        priority_score = score_contact(contact, mock_dt)
        
        # Log this attempt persistently in SQLite
        log_contact_attempt(contact_id, channel, outcome, priority_score)
        
        # 4. Check Call Attempt Cap (Max 3 attempts per campaign)
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM contact_logs WHERE contact_id = ?", (contact_id,))
        attempts_count = cursor.fetchone()[0]
        conn.close()
        
        # Determine sequencer cascade
        next_action = self.sequencer.get_next_action(outcome, channel)
        
        # Apply cap logic if they didn't answer and exceeded attempt threshold
        if attempts_count >= 3 and outcome == "NO_ANSWER":
            # Force close customer record to prevent harassment
            update_contact_outcome(contact_id, "MAX_ATTEMPTS_REACHED", attempt_time.split("T")[0])
            next_action = {
                "action": "remove",
                "channel": None,
                "delay_minutes": 0,
                "reason": "Call Attempt Cap Reached (Max 3)"
            }
        else:
            # Execute normal sequence routing
            if next_action["action"] == "remove" or outcome == "DNC":
                # Permanent DNC opt-out
                self.dnc_manager.add_dnc(phone, "Opt-out during simulated outreach")
                update_contact_outcome(contact_id, "DNC", attempt_time.split("T")[0])
                
            elif next_action["action"] == "hold":
                # Customer requested callback: Schedule 2 hours in the future
                callback_dt = (mock_dt or datetime.now()) + timedelta(hours=2)
                callback_time_str = callback_dt.isoformat()
                
                update_contact_outcome(contact_id, "CALLBACK_REQUESTED", attempt_time.split("T")[0], callback_time_str)
                
                # Re-push updated contact details back to the queue
                contact["last_contact_outcome"] = "CALLBACK_REQUESTED"
                contact["last_contact_date"] = attempt_time.split("T")[0]
                contact["callback_time"] = callback_time_str
                self.queue.push(contact, score_contact(contact, mock_dt))
                
            else: # action is wait or call
                next_channel = next_action["channel"]
                
                # Update preferred channel and outcome details in SQL DB
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE contacts 
                    SET preferred_channel = ?, last_contact_outcome = ?, last_contact_date = ?, callback_time = NULL
                    WHERE contact_id = ?
                """, (next_channel, outcome, attempt_time.split("T")[0], contact_id))
                conn.commit()
                conn.close()
                
                # Re-push updated contact details back to priority queue
                contact["preferred_channel"] = next_channel
                contact["last_contact_outcome"] = outcome
                contact["last_contact_date"] = attempt_time.split("T")[0]
                contact["callback_time"] = None
                self.queue.push(contact, score_contact(contact, mock_dt))

        res = {
            "status": "COMPLETED",
            "contact_id": contact_id,
            "name": name,
            "phone": phone,
            "channel": channel,
            "outcome": outcome,
            "timestamp": attempt_time,
            "priority_score": priority_score,
            "next_channel": next_action.get("channel") or "NONE",
            "delay_minutes": next_action.get("delay_minutes", 0)
        }
        self.queue_depth_history.append(self.queue.size())
        return res

    def run_bulk_simulation(self, steps: int = 20, mock_dt: datetime = None) -> List[Dict[str, Any]]:
        """Executes a series of sequential outreach steps."""
        results = []
        for _ in range(steps):
            res = self.execute_attempt(mock_dt)
            if not res:
                break
            results.append(res)
        return results

    def compute_analytics(self) -> Dict[str, Any]:
        """Aggregates campaign outreach statistics from persistent log records."""
        from database import get_all_logs
        logs = get_all_logs()
        
        if not logs:
            return {
                "contact_rate": 0.0,
                "rpc_rate": 0.0,
                "queue_depth_over_time": self.queue_depth_history if self.queue_depth_history else [0],
                "channel_effectiveness": {}
            }
            
        total_attempts = len(logs)
        answered = len([l for l in logs if l["outcome"] == "ANSWERED"])
        
        contact_rate = round((answered / total_attempts) * 100, 1) if total_attempts > 0 else 0.0
        # Right Party Contacts: Assumed 60% of answered calls are right-party contacts
        rpc_rate = round(((answered * 0.6) / total_attempts) * 100, 1) if total_attempts > 0 else 0.0
        
        # Channel effectiveness breakdown
        channel_stats = {}
        for l in logs:
            chan = l["channel"].lower()
            if chan not in channel_stats:
                channel_stats[chan] = {"attempts": 0, "answered": 0}
                
            channel_stats[chan]["attempts"] += 1
            if l["outcome"] == "ANSWERED":
                channel_stats[chan]["answered"] += 1
                
        for chan, stats in channel_stats.items():
            stats["success_rate"] = round((stats["answered"] / stats["attempts"]) * 100, 1) if stats["attempts"] > 0 else 0.0
            
        return {
            "contact_rate": contact_rate,
            "rpc_rate": rpc_rate,
            "queue_depth_over_time": self.queue_depth_history if self.queue_depth_history else [0],
            "channel_effectiveness": channel_stats
        }
