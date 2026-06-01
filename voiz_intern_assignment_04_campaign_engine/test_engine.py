import unittest
from datetime import datetime, timedelta

from scorer import dpd_urgency_score, recency_score, score_contact
from queue_manager import MaxHeapPriorityQueue
from dnc_manager import DNCManager
from window_enforcer import CallWindowEnforcer
from sequencer import ChannelSequencer

class TestVoizCampaignEngine(unittest.TestCase):

    def test_priority_scorer_formulas(self):
        """Task 2: Verifies that our pure scoring formula calculates correct values."""
        # 1. Test DPD urgency score
        self.assertEqual(dpd_urgency_score(0), 0.0)
        self.assertEqual(dpd_urgency_score(30), 0.25)
        self.assertEqual(dpd_urgency_score(60), 0.50)
        self.assertEqual(dpd_urgency_score(90), 0.75)
        self.assertEqual(dpd_urgency_score(120), 1.0)
        self.assertEqual(dpd_urgency_score(150), 1.0) # upper bound clamp

        # 2. Test Recency score
        self.assertEqual(recency_score("Never"), 1.0)
        self.assertEqual(recency_score(None), 1.0)
        
        # Test cool-down for recent calls (today/yesterday)
        curr = datetime.now()
        yesterday_str = (curr - timedelta(days=1)).strftime("%Y-%m-%d")
        two_days_ago_str = (curr - timedelta(days=2)).strftime("%Y-%m-%d")
        three_days_ago_str = (curr - timedelta(days=3)).strftime("%Y-%m-%d")
        four_days_ago_str = (curr - timedelta(days=4)).strftime("%Y-%m-%d")
        
        self.assertEqual(recency_score(yesterday_str, curr), 0.1) # cool down
        self.assertEqual(recency_score(two_days_ago_str, curr), 0.4)
        self.assertEqual(recency_score(three_days_ago_str, curr), 0.7)
        self.assertEqual(recency_score(four_days_ago_str, curr), 1.0)

        # 3. Test composite priority score
        # Formula: 0.4*risk + 0.3*propensity + 0.2*dpd_urgency + 0.1*recency
        contact = {
            "risk_score": 0.8,
            "propensity_score": 0.5,
            "dpd_bucket": 60,  # urgency = 0.5
            "last_contact_date": "Never"  # recency = 1.0
        }
        # Expected: 0.4*0.8 + 0.3*0.5 + 0.2*0.5 + 0.1*1.0 = 0.32 + 0.15 + 0.10 + 0.10 = 0.67
        score = score_contact(contact)
        self.assertAlmostEqual(score, 0.67, places=4)

    def test_priority_queue_max_heap(self):
        """Task 3: Verifies max-heap sorting, pop ordering, updates, and tombstoning."""
        pq = MaxHeapPriorityQueue()
        
        c1 = {"contact_id": "C001", "name": "Alice", "phone": "111"}
        c2 = {"contact_id": "C002", "name": "Bob", "phone": "222"}
        c3 = {"contact_id": "C003", "name": "Charlie", "phone": "333"}
        
        pq.push(c1, 0.45)
        pq.push(c2, 0.85)
        pq.push(c3, 0.60)
        
        # 1. Pop next should return bob (highest score 0.85)
        popped = pq.pop()
        self.assertEqual(popped["contact_id"], "C002")
        
        # 2. Update Alice's score to 0.95 (should move to top)
        pq.update("C001", 0.95)
        popped = pq.pop()
        self.assertEqual(popped["contact_id"], "C001")
        
        # 3. Test removal
        pq.push(c2, 0.80) # Re-add bob
        pq.remove("C002") # Remove bob
        popped = pq.pop()
        self.assertEqual(popped["contact_id"], "C003") # Bob should be skipped, Charlie popped
        
        # Queue should be empty
        self.assertIsNone(pq.pop())

    def test_dnc_pop_time_eviction(self):
        """Task 4: Verifies DNC enforcement works at queue pop-time, not ingestion-time."""
        class MockDNCManager:
            def __init__(self):
                self.dnc_numbers = set()
            def is_dnc(self, phone):
                return phone in self.dnc_numbers

        dnc = MockDNCManager()
        pq = MaxHeapPriorityQueue()
        
        c1 = {"contact_id": "C001", "name": "Alice", "phone": "9876543201"}
        c2 = {"contact_id": "C002", "name": "Bob", "phone": "9876543202"}
        
        pq.push(c1, 0.90)
        pq.push(c2, 0.70)
        
        # Mid-campaign, Alice registers for DNC!
        dnc.dnc_numbers.add("9876543201")
        
        # Pop next should skip Alice (DNC phone) and return Bob immediately
        popped = pq.pop(dnc_manager=dnc)
        self.assertEqual(popped["contact_id"], "C002")
        self.assertEqual(popped["name"], "Bob")

    def test_call_window_enforcement(self):
        """Task 5: Verifies TRAI time-window enforcements (9am-8pm IST, no Sundays)."""
        enforcer = CallWindowEnforcer()
        contact = {"contact_id": "C001", "name": "Alice", "callback_time": None}
        
        # Test Monday at 10:00 AM IST (Allowed call window)
        # Year 2026, May 25 is a Monday
        mon_10am = datetime(2026, 5, 25, 10, 0)
        self.assertTrue(enforcer.is_dispatchable(contact, current_time_override=mon_10am))
        
        # Test Monday at 11:00 PM IST (Outside permitted hours: 9am-8pm IST)
        mon_11pm = datetime(2026, 5, 25, 23, 0)
        self.assertFalse(enforcer.is_dispatchable(contact, current_time_override=mon_11pm))
        
        # Test Sunday at 10:00 AM IST (Sundays are strictly forbidden)
        # Year 2026, May 24 is a Sunday
        sun_10am = datetime(2026, 5, 24, 10, 0)
        self.assertFalse(enforcer.is_dispatchable(contact, current_time_override=sun_10am))

if __name__ == '__main__':
    unittest.main()
