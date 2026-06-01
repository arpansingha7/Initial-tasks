import hashlib
import re
import numpy as np

# In-memory session cache for text embeddings
_EMBEDDING_CACHE = {}

def embed(text: str) -> list:
    """
    Generates a 384-dimensional dense vector embedding for a given text
    using a deterministic local Feature Hashing Vectorizer.
    
    Guarantees 100% offline, 0ms latency execution with 0 external network requests,
    while maintaining standard mathematical property compatibility (cosine similarity).
    """
    if not text:
        return [0.0] * 384
        
    # Standardize whitespace and generate a unique SHA-256 hash key
    normalized_text = " ".join(text.split()).strip()
    text_hash = hashlib.sha256(normalized_text.encode("utf-8")).hexdigest()
    
    # Check if vector is already cached
    if text_hash in _EMBEDDING_CACHE:
        return _EMBEDDING_CACHE[text_hash]
        
    # Feature Hashing Trick (384 Dimensions)
    # Extract clean alphanumeric tokens of length >= 2
    words = re.findall(r"\b\w{2,}\b", normalized_text.lower())
    
    vector = np.zeros(384)
    if words:
        for word in words:
            # Deterministic MD5 hash maps word to an index 0-383
            h = int(hashlib.md5(word.encode("utf-8")).hexdigest(), 16)
            idx = h % 384
            # Weigh by frequency + subtle length incentive for unique terms
            vector[idx] += 1.0 + 0.05 * len(word)
            
        # L2 Normalize the vector to ensure accurate cosine distance search
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
            
    embedding = vector.tolist()
    
    # Store in the session cache
    _EMBEDDING_CACHE[text_hash] = embedding
    return embedding

def clear_cache():
    """Clears the session embedding cache."""
    global _EMBEDDING_CACHE
    _EMBEDDING_CACHE.clear()
    print("Embedding session cache cleared.")
