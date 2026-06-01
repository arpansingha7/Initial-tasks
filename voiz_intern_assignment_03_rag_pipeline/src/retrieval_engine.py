import os
import chromadb
from src.embedding_generator import embed

# Local directory where ChromaDB stores its index persistently
CHROMA_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "chroma_db_storage"))

_CHROMA_CLIENT = None

def get_chroma_client() -> chromadb.PersistentClient:
    """Returns the persistent ChromaDB client, initializing it if necessary."""
    global _CHROMA_CLIENT
    if _CHROMA_CLIENT is None:
        os.makedirs(CHROMA_PATH, exist_ok=True)
        _CHROMA_CLIENT = chromadb.PersistentClient(path=CHROMA_PATH)
    return _CHROMA_CLIENT

def initialize_collection(collection_name: str, chunks: list):
    """
    Initializes a ChromaDB collection, overwriting it if it already exists,
    and ingests a list of document chunks.
    """
    client = get_chroma_client()
    
    # Overwrite collection if it exists
    try:
        client.delete_collection(name=collection_name)
        print(f"Deleted existing collection '{collection_name}' for initialization.")
    except Exception:
        pass
        
    collection = client.create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"}  # Enforce cosine similarity space
    )
    
    if not chunks:
        print(f"No chunks provided for collection '{collection_name}'. Created empty collection.")
        return collection
        
    ids = []
    documents = []
    metadatas = []
    embeddings = []
    
    for chunk in chunks:
        ids.append(chunk["chunk_id"])
        documents.append(chunk["text"])
        metadatas.append({
            "source_doc": chunk["source_doc"],
            "chunk_id": chunk["chunk_id"],
            "chunk_text": chunk["text"],
            "page_number": chunk["page_number"]
        })
        # Generate and cache embedding vector
        embeddings.append(embed(chunk["text"]))
        
    # Ingest into ChromaDB
    collection.add(
        ids=ids,
        embeddings=embeddings,
        metadatas=metadatas,
        documents=documents
    )
    print(f"Ingested {len(chunks)} chunks into collection '{collection_name}'.")
    return collection

def retrieve(query: str, collection_name: str, top_k: int = 3) -> list:
    """
    Retrieves the top_k most similar chunks from the specified collection.
    Returns: List of {"chunk_id": str, "text": str, "source_doc": str, "page_number": int, "score": float}
    """
    client = get_chroma_client()
    
    try:
        collection = client.get_collection(name=collection_name)
    except Exception as e:
        print(f"Collection '{collection_name}' not found: {e}")
        return []
        
    # Embed the query
    query_vector = embed(query)
    
    results = collection.query(
        query_embeddings=[query_vector],
        n_results=top_k
    )
    
    retrieved_chunks = []
    if not results or not results["ids"] or not results["ids"][0]:
        return []
        
    ids = results["ids"][0]
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    
    # Cosine distance: ChromaDB returns cosine distance.
    # To convert to cosine similarity/relevance score: Similarity = 1.0 - Distance
    distances = results["distances"][0] if "distances" in results and results["distances"] else [0.0] * len(ids)
    
    for idx in range(len(ids)):
        dist = distances[idx]
        similarity = max(0.0, min(1.0, 1.0 - dist))  # Normalise to [0, 1]
        
        retrieved_chunks.append({
            "chunk_id": ids[idx],
            "text": documents[idx],
            "source_doc": metadatas[idx].get("source_doc", "unknown"),
            "page_number": metadatas[idx].get("page_number", 1),
            "score": round(similarity, 4)
        })
        
    return retrieved_chunks
