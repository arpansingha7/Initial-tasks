import sqlite3
import os
import random
from datetime import datetime, timedelta

DEFAULT_DB_PATH = os.path.join(os.path.dirname(__file__), "voiz_campaign.db")

def get_db_connection(db_path=DEFAULT_DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path=DEFAULT_DB_PATH):
    """Initializes the SQLite tables for contacts, DNC registry, and contact logs."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    # 1. Create Contacts Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            contact_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL,
            email TEXT NOT NULL,
            risk_score REAL NOT NULL,
            propensity_score REAL NOT NULL,
            dpd_bucket INTEGER NOT NULL,
            last_contact_date TEXT,
            last_contact_outcome TEXT,
            preferred_channel TEXT NOT NULL,
            language TEXT NOT NULL,
            callback_time TEXT
        )
    """)
    
    # 2. Create DNC List Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dnc_list (
            phone TEXT PRIMARY KEY,
            reason TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)
    
    # 3. Create Contact Attempt Logs Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contact_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            contact_id TEXT NOT NULL,
            attempt_time TEXT NOT NULL,
            channel TEXT NOT NULL,
            outcome TEXT NOT NULL,
            priority_score REAL NOT NULL,
            FOREIGN KEY (contact_id) REFERENCES contacts(contact_id)
        )
    """)
    
    conn.commit()
    conn.close()

def seed_contacts(db_path=DEFAULT_DB_PATH, force=False):
    """Seeds 50 high-quality synthetic contacts representing a collection/sales campaign."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    
    # Check if table already has data
    if not force:
        cursor.execute("SELECT COUNT(*) FROM contacts")
        if cursor.fetchone()[0] > 0:
            conn.close()
            return False
            
    # Delete existing data if force=True
    cursor.execute("DELETE FROM contacts")
    cursor.execute("DELETE FROM contact_logs")
    # We do NOT clear DNC list unless explicitly requested, let's keep it safe.
    
    # Indian names for realistic context
    first_names = [
        "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Krishna", "Ishaan", "Shaurya",
        "Diya", "Ananya", "Aadhya", "Pihu", "Prisha", "Ira", "Riya", "Aahana", "Anvi", "Kiara",
        "Rohan", "Rahul", "Amit", "Sanjay", "Deepak", "Vikram", "Neha", "Priya", "Pooja", "Anjali"
    ]
    last_names = [
        "Sharma", "Verma", "Gupta", "Patel", "Mehta", "Reddy", "Rao", "Nair", "Iyer", "Joshi",
        "Singh", "Kumar", "Choudhury", "Das", "Banerjee", "Chatterjee", "Mishra", "Pandey", "Naidu", "Pillai"
    ]
    
    languages = ["Hindi", "English", "Tamil", "Telugu", "Kannada", "Bengali", "Marathi"]
    outcomes = ["ANSWERED", "NO_ANSWER", "CALLBACK_REQUESTED", "DNC"]
    channels = ["voice", "whatsapp", "sms"]
    
    # Generate deterministic synthetic contacts with random seed
    rng = random.Random(42)
    
    contacts = []
    base_phone = 9876500000
    
    # We will seed specific interesting profiles first, then fill rest
    for i in range(1, 51):
        contact_id = f"C{i:03d}"
        name = f"{rng.choice(first_names)} {rng.choice(last_names)}"
        phone = str(base_phone + i)
        email = f"{name.lower().replace(' ', '.')}@example.com"
        
        # Standard variables
        dpd_bucket = rng.choice([0, 30, 60, 90, 120])
        
        # Risk score generally aligns with DPD but with some noise
        if dpd_bucket == 0:
            risk_score = round(rng.uniform(0.0, 0.25), 2)
        elif dpd_bucket == 30:
            risk_score = round(rng.uniform(0.2, 0.5), 2)
        elif dpd_bucket == 60:
            risk_score = round(rng.uniform(0.4, 0.7), 2)
        elif dpd_bucket == 90:
            risk_score = round(rng.uniform(0.6, 0.9), 2)
        else: # 120
            risk_score = round(rng.uniform(0.8, 1.0), 2)
            
        propensity_score = round(rng.uniform(0.1, 0.95), 2)
        preferred_channel = rng.choice(channels)
        language = rng.choice(languages)
        
        # Last contact outcomes
        last_outcome = rng.choice(outcomes)
        
        # If DNC outcome, we will sync it with the dnc_list table too
        if last_outcome == "DNC":
            # Add to DNC list automatically
            cursor.execute(
                "INSERT OR IGNORE INTO dnc_list (phone, reason, timestamp) VALUES (?, ?, ?)",
                (phone, "Seeded DNC contact", datetime.now().isoformat())
            )
            
        # Determine last contact date
        if rng.random() > 0.15: # 85% have been called before
            days_ago = rng.randint(0, 10)
            contact_date = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")
        else:
            contact_date = "Never"
            last_outcome = "NO_ANSWER" # Defaults
            
        callback_time = None
        if last_outcome == "CALLBACK_REQUESTED":
            # set callback time to somewhere between 1 hour ago and 4 hours in the future
            cb_minutes = rng.randint(-60, 240)
            callback_time = (datetime.now() + timedelta(minutes=cb_minutes)).isoformat()
            
        contacts.append((
            contact_id, name, phone, email, risk_score, propensity_score,
            dpd_bucket, contact_date, last_outcome, preferred_channel, language, callback_time
        ))
        
    cursor.executemany("""
        INSERT OR REPLACE INTO contacts (
            contact_id, name, phone, email, risk_score, propensity_score,
            dpd_bucket, last_contact_date, last_contact_outcome, preferred_channel, language, callback_time
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, contacts)
    
    conn.commit()
    conn.close()
    return True

def get_all_contacts(db_path=DEFAULT_DB_PATH):
    """Fetch all contacts from SQLite as a list of dictionaries."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM contacts")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_contact_by_id(contact_id, db_path=DEFAULT_DB_PATH):
    """Retrieve details for a single contact."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM contacts WHERE contact_id = ?", (contact_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def update_contact_outcome(contact_id, outcome, last_contact_date, callback_time=None, db_path=DEFAULT_DB_PATH):
    """Update a contact's outcome and contact history in the database."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE contacts
        SET last_contact_outcome = ?, last_contact_date = ?, callback_time = ?
        WHERE contact_id = ?
    """, (outcome, last_contact_date, callback_time, contact_id))
    conn.commit()
    conn.close()

def log_contact_attempt(contact_id, channel, outcome, priority_score, db_path=DEFAULT_DB_PATH):
    """Logs an outreach attempt to the contact_logs table."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    attempt_time = datetime.now().isoformat()
    cursor.execute("""
        INSERT INTO contact_logs (contact_id, attempt_time, channel, outcome, priority_score)
        VALUES (?, ?, ?, ?, ?)
    """, (contact_id, attempt_time, channel, outcome, priority_score))
    conn.commit()
    conn.close()

def get_all_logs(db_path=DEFAULT_DB_PATH):
    """Fetch all outreach logs from SQLite."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT l.*, c.name, c.phone 
        FROM contact_logs l 
        JOIN contacts c ON l.contact_id = c.contact_id
        ORDER BY l.log_id DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

# DNC helper functions
def add_to_dnc_db(phone, reason, db_path=DEFAULT_DB_PATH):
    """Inserts a record permanently into the dnc_list table."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    timestamp = datetime.now().isoformat()
    cursor.execute("""
        INSERT OR IGNORE INTO dnc_list (phone, reason, timestamp)
        VALUES (?, ?, ?)
    """, (phone, reason, timestamp))
    conn.commit()
    conn.close()

def get_dnc_list_db(db_path=DEFAULT_DB_PATH):
    """Fetch all DNC phone numbers as a set of strings."""
    conn = get_db_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT phone FROM dnc_list")
    rows = cursor.fetchall()
    conn.close()
    return {row['phone'] for row in rows}
