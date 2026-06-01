from database import add_to_dnc_db, get_dnc_list_db

class DNCManager:
    def __init__(self):
        self._dnc_set = set()
        self.load_from_db()

    def load_from_db(self):
        """Loads all DNC phone numbers from the database into the in-memory set."""
        try:
            db_set = get_dnc_list_db()
            self._dnc_set = db_set
        except Exception as e:
            print(f"[DNC_MANAGER] Error loading DNC list: {e}")
            self._dnc_set = set()

    def is_dnc(self, phone: str) -> bool:
        """Returns True if the phone number is registered in the DNC list."""
        if not phone:
            return False
            
        # Standardize phone string: remove whitespace and +91 prefix for comparison
        clean_phone = self.standardize_phone(phone)
        
        # Check standard format as well as raw format
        for p in self._dnc_set:
            if self.standardize_phone(p) == clean_phone:
                return True
        return clean_phone in self._dnc_set or phone in self._dnc_set

    def add_dnc(self, phone: str, reason: str = "User requested DNC") -> None:
        """Adds a phone number permanently to both memory set and SQLite database."""
        if not phone:
            return
            
        clean_phone = self.standardize_phone(phone)
        self._dnc_set.add(clean_phone)
        self._dnc_set.add(phone)
        
        # Sync to DB
        try:
            add_to_dnc_db(phone, reason)
        except Exception as e:
            print(f"[DNC_MANAGER] DB Sync failed for DNC number {phone}: {e}")

    def get_all_dnc_numbers(self) -> set:
        """Returns all DNC numbers currently in memory."""
        return self._dnc_set

    @staticmethod
    def standardize_phone(phone: str) -> str:
        """Helper to strip spaces, dashes, parentheses and +91 prefix for robust comparison."""
        if not phone:
            return ""
        clean = "".join(c for c in phone if c.isdigit())
        # If it starts with 91 and has 12 digits (like 919876543210), strip the 91
        if len(clean) == 12 and clean.startswith("91"):
            return clean[2:]
        return clean
