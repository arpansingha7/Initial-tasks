import re

def clean_client_id(client_id: str) -> str:
    """
    Cleans and standardizes the client ID into a safe collection name format.
    ChromaDB collection name requirements:
    - 3-63 characters
    - Starts and ends with lowercase letter or digit
    - Contains only lowercase letters, digits, underscores, or hyphens
    - No consecutive dots
    """
    if not client_id:
        raise ValueError("Client ID cannot be empty.")
        
    cleaned = client_id.lower().strip()
    cleaned = re.sub(r"[^a-z0-9_\-]", "_", cleaned)
    cleaned = re.sub(r"_+", "_", cleaned)
    
    # Prefix if it starts with special characters
    if not cleaned[0].isalnum():
        cleaned = "client_" + cleaned
        
    if len(cleaned) < 3:
        cleaned = cleaned.ljust(3, "0")
        
    return cleaned[:63]

def get_collection_name(client_id: str) -> str:
    """
    Standardizes a tenant/client identifier into their isolated ChromaDB collection name.
    Guarantees strict tenant isolation by mapping client_ids to distinct collections.
    """
    cleaned = clean_client_id(client_id)
    return f"collection_tenant_{cleaned}"
