import os
import sys

# Ensure root directory is on PATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.retrieval_engine import initialize_collection, retrieve
from src.multi_tenant_manager import get_collection_name

def run_isolation_tests():
    print("=" * 70)
    print("RUNNING MULTI-TENANT ISOLATION TESTS")
    print("=" * 70 + "\n")
    
    # 1. Define distinct corpuses
    client_a_docs = [
        {
            "chunk_id": "cc_policy_chunk_1",
            "text": "VOIZ Client A Credit Card outstanding collection policy. The standard monthly interest rate is 2.5% applied to credit card balances. Late fees are flat $20.",
            "source_doc": "credit_card_policy.txt",
            "page_number": 1
        }
    ]
    
    client_b_docs = [
        {
            "chunk_id": "auto_policy_chunk_1",
            "text": "VOIZ Client B Auto Loan default and recovery guidelines. Repossession of vehicles is triggered strictly after 90 DPD. Late fees are flat $50.",
            "source_doc": "auto_loan_policy.txt",
            "page_number": 1
        }
    ]
    
    # 2. Ingest into isolated collections
    print("Ingesting isolated client data...")
    coll_a = get_collection_name("client_A")
    coll_b = get_collection_name("client_B")
    
    initialize_collection(coll_a, client_a_docs)
    initialize_collection(coll_b, client_b_docs)
    print("Ingestion complete.\n")
    
    # 3. Test isolation queries
    print("--- Executing Isolation Query 1 (Query CC details from Auto Loan collection) ---")
    # Querying client_B collection with Client A terms
    results_from_b = retrieve("credit card interest rate", coll_b, top_k=3)
    print(f"Results returned from collection B: {[r['chunk_id'] for r in results_from_b]}")
    
    # Assert no Client A document was returned
    leakage_b = any(r["source_doc"] == "credit_card_policy.txt" for r in results_from_b)
    print(f"Leakage from Client A to Client B collection: {'YES (FAIL)' if leakage_b else 'NO (PASS)'}")
    
    print("\n--- Executing Isolation Query 2 (Query Vehicle Repossession from Credit Card collection) ---")
    # Querying client_A collection with Client B terms
    results_from_a = retrieve("vehicle repossession DPD threshold", coll_a, top_k=3)
    print(f"Results returned from collection A: {[r['chunk_id'] for r in results_from_a]}")
    
    # Assert no Client B document was returned
    leakage_a = any(r["source_doc"] == "auto_loan_policy.txt" for r in results_from_a)
    print(f"Leakage from Client B to Client A collection: {'YES (FAIL)' if leakage_a else 'NO (PASS)'}")
    
    # 4. Final assertions
    assert not leakage_a, "Multi-tenant leakage detected: Client B docs leaked into Client A queries!"
    assert not leakage_b, "Multi-tenant leakage detected: Client A docs leaked into Client B queries!"
    
    # Check that search inside the correct collection returns expected results
    correct_a = retrieve("credit card interest", coll_a, top_k=1)
    correct_b = retrieve("vehicle repossession DPD", coll_b, top_k=1)
    
    assert len(correct_a) > 0 and correct_a[0]["chunk_id"] == "cc_policy_chunk_1", "Collection A failed internal retrieval."
    assert len(correct_b) > 0 and correct_b[0]["chunk_id"] == "auto_policy_chunk_1", "Collection B failed internal retrieval."
    
    print("\n" + "=" * 70)
    print("ALL ISOLATION TESTS COMPLETED SUCCESSFULLY!")
    print("Result: PASS | Cross-collection leakage: 0.00% (Strictly Isolated)")
    print("=" * 70)

if __name__ == "__main__":
    run_isolation_tests()
