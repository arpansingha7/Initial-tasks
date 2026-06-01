from datetime import datetime, timedelta, timezone

class CallWindowEnforcer:
    def __init__(self, permitted_start_hour: int = 9, permitted_end_hour: int = 20):
        """
        By default, permitted windows are 9:00 AM (9) to 8:00 PM (20) IST.
        """
        self.permitted_start_hour = permitted_start_hour
        self.permitted_end_hour = permitted_end_hour

    def get_ist_time(self, current_time_override: datetime = None) -> datetime:
        """
        Returns the current time in IST (UTC+5:30).
        If current_time_override is provided, treats that override as the evaluation time.
        """
        if current_time_override is not None:
            return current_time_override
            
        # Get UTC time and apply IST offset
        utc_now = datetime.now(timezone.utc)
        ist_offset = timedelta(hours=5, minutes=30)
        return utc_now + ist_offset

    def is_dispatchable(self, contact: dict, current_time_override: datetime = None) -> bool:
        """
        Enforces call window rules:
        - Must be within permitted hours (9 AM to 8 PM IST).
        - Must NOT be Sunday.
        - Returns True if dispatchable, False if outside window (defer).
        """
        ist_now = self.get_ist_time(current_time_override)
        
        # Check Day of Week (0 = Monday, 6 = Sunday)
        # Sunday is forbidden under strict TRAI regulations
        if ist_now.weekday() == 6:
            return False
            
        # Check Hour & Minutes
        hour = ist_now.hour
        minute = ist_now.minute
        
        # Determine decimal time for precise check
        decimal_time = hour + (minute / 60.0)
        
        if decimal_time < self.permitted_start_hour or decimal_time >= self.permitted_end_hour:
            return False
            
        # Check if the contact has specific callback time set
        callback_time_str = contact.get("callback_time")
        if callback_time_str:
            try:
                callback_time = datetime.fromisoformat(callback_time_str)
                # If we are before the callback time, do not call yet
                # Match timezone awareness
                if callback_time.tzinfo is None:
                    # Assume naive local time matches ist_now
                    if ist_now.replace(tzinfo=None) < callback_time:
                        return False
                else:
                    if ist_now < callback_time:
                        return False
            except Exception:
                pass # If callback_time is invalid, ignore it and check time window
                
        return True
