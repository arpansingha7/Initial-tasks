import heapq
import threading
from typing import Dict, List, Tuple, Any

# We'll use a sentinel for deleted items in the heap
REMOVED = "<REMOVED_CONTACT>"

class MaxHeapPriorityQueue:
    def __init__(self):
        self.pq: List[List[Any]] = []      # list of entries: [-score, counter, contact_id, contact]
        self.entry_finder: Dict[str, List[Any]] = {}  # mapping contact_id -> entry
        self.counter = 0                   # unique sequence counter to prevent comparison collisions
        self.lock = threading.Lock()       # thread safety lock

    def clear(self):
        with self.lock:
            self.pq.clear()
            self.entry_finder.clear()
            self.counter = 0

    def push(self, contact: Dict[str, Any], score: float) -> None:
        """Pushes a new contact or updates its score if it already exists."""
        contact_id = contact.get("contact_id")
        if not contact_id:
            return
            
        with self.lock:
            if contact_id in self.entry_finder:
                # If already exists, treat as update: mark old as removed
                self._remove_under_lock(contact_id)
                
            entry = [-score, self.counter, contact_id, contact]
            self.entry_finder[contact_id] = entry
            self.counter += 1
            heapq.heappush(self.pq, entry)

    def _remove_under_lock(self, contact_id: str) -> None:
        """Internal helper to mark a contact as removed. Must be called under lock."""
        entry = self.entry_finder.pop(contact_id, None)
        if entry:
            entry[2] = REMOVED
            entry[3] = None  # Free up contact reference

    def remove(self, contact_id: str) -> None:
        """Permanently removes a contact from the queue (tombstoning)."""
        with self.lock:
            self._remove_under_lock(contact_id)

    def update(self, contact_id: str, new_score: float) -> None:
        """Updates a contact's score by marking old one removed and adding new entry."""
        with self.lock:
            entry = self.entry_finder.get(contact_id)
            if not entry:
                return
            contact = entry[3] # Get reference to contact data before removal
            if contact:
                self._remove_under_lock(contact_id)
                
                # Push new entry
                new_entry = [-new_score, self.counter, contact_id, contact]
                self.entry_finder[contact_id] = new_entry
                self.counter += 1
                heapq.heappush(self.pq, new_entry)

    def pop(self, dnc_manager=None) -> Dict[str, Any] | None:
        """
        Pops the highest priority contact.
        Enforces pop-time DNC check: if a popped contact has a DNC-registered phone,
        it is permanently removed from the queue and we pop the next contact.
        """
        while True:
            with self.lock:
                if not self.pq:
                    return None
                    
                neg_score, count, contact_id, contact = heapq.heappop(self.pq)
                
                if contact_id != REMOVED:
                    # Remove from entry finder
                    self.entry_finder.pop(contact_id, None)
                    
                    # Verify against DNC registry at pop time
                    if dnc_manager and dnc_manager.is_dnc(contact.get("phone")):
                        # Log/print that DNC pop-time eviction happened
                        print(f"[DNC EVICTION] Contact {contact_id} ({contact.get('phone')}) popped but skipped due to DNC.")
                        continue
                        
                    return contact

    def size(self) -> int:
        """Returns the number of active items in the queue."""
        with self.lock:
            return len(self.entry_finder)

    def get_top_n(self, n: int) -> List[Tuple[Dict[str, Any], float]]:
        """
        Peeks the top N active items in the queue, sorted by descending priority.
        Does not pop or modify the queue. Safe for UI rendering.
        """
        with self.lock:
            # We copy and sort the active items from the entry_finder to get an accurate view
            active_entries = []
            for contact_id, entry in self.entry_finder.items():
                if entry[2] != REMOVED and entry[3] is not None:
                    # entry = [-score, counter, contact_id, contact]
                    score = -entry[0]
                    contact = entry[3]
                    active_entries.append((contact, score))
                    
            # Sort by score descending
            active_entries.sort(key=lambda x: x[1], reverse=True)
            return active_entries[:n]
