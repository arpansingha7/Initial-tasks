from datetime import datetime

def dpd_urgency_score(dpd_bucket: int) -> float:
    """
    Computes DPD urgency score (0 to 1).
    0 DPD -> 0.0
    30 DPD -> 0.25
    60 DPD -> 0.50
    90 DPD -> 0.75
    120 DPD or more -> 1.00
    """
    if not dpd_bucket:
        return 0.0
    return min(float(dpd_bucket) / 120.0, 1.0)

def recency_score(last_contact_date_str: str, current_date=None) -> float:
    """
    Computes recency score (0 to 1).
    For a collections campaign, contacts not called recently should be prioritized (recency score -> 1.0).
    Contacts called very recently (today or yesterday) should have a cool-down period (recency score -> 0.1).
    
    If never contacted: returns 1.0.
    """
    if not last_contact_date_str or last_contact_date_str == "Never":
        return 1.0
        
    if current_date is None:
        current_date = datetime.now()
        
    try:
        # Parse date from string format (YYYY-MM-DD)
        if isinstance(last_contact_date_str, str):
            last_date = datetime.strptime(last_contact_date_str, "%Y-%m-%d")
        else:
            last_date = last_contact_date_str
            
        # Strip time for pure day difference
        last_date_clean = datetime(last_date.year, last_date.month, last_date.day)
        current_date_clean = datetime(current_date.year, current_date.month, current_date.day)
        
        days_elapsed = (current_date_clean - last_date_clean).days
        
        if days_elapsed < 0:
            return 1.0 # Future dates default to highest priority (or bad data, but safe default)
            
        if days_elapsed <= 1:
            return 0.1 # High cool-down (recently called)
        elif days_elapsed == 2:
            return 0.4
        elif days_elapsed == 3:
            return 0.7
        else:
            return 1.0 # Reached max priority for contact window
    except Exception:
        # Graceful fallback on malformed dates
        return 1.0

def score_contact(contact: dict, current_date=None) -> float:
    """
    Computes the composite priority score:
    Score = (0.4 * risk_score) + (0.3 * propensity_score) + (0.2 * dpd_urgency_score) + (0.1 * recency_score)
    Returns a float rounded to 4 decimal places.
    """
    risk = float(contact.get("risk_score", 0.0))
    propensity = float(contact.get("propensity_score", 0.0))
    dpd = int(contact.get("dpd_bucket", 0))
    last_date = contact.get("last_contact_date", "Never")
    
    urgency = dpd_urgency_score(dpd)
    recency = recency_score(last_date, current_date)
    
    composite = (0.4 * risk) + (0.3 * propensity) + (0.2 * urgency) + (0.1 * recency)
    return round(composite, 4)
