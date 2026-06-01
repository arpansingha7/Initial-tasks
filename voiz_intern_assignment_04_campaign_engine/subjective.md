# Subjective Architectural Evaluation: Campaign Management Engine
**PREDIXION AI · ASSIGNMENT 04 CRITICAL ORCHESTRATION & INTERN RESEARCH LOG**

This document serves as the official subjective architectural report for the VOIZ Campaign Management Engine. It has been simplified for an **intern-level understanding**, incorporating a **real-world production example from Predixion AI's voice products (KOLLECT & LEADX)** to help you explain the architecture to your mentor, alongside a dedicated **Intern Research Log** documenting the background research that guided this implementation.

---

## 🚀 Predixion AI Production Example: High-Throughput Campaign Orchestration

When presenting this architecture to your mentor, explain the queue manager using Predixion AI’s outbound telephony deployment:
> *"In Predixion AI's outbound campaign operations, the dialer must process hundreds of thousands of delinquent borrower records daily. The campaign engine retrieves the top priority leads from a Redis `ZSET` queue based on our dynamic scoring formula (combining risk, DPD buckets, and recency cool-downs). Milliseconds before dispatching a dial to Exotel or Twilio voice gateways, the enforcer queries our live DNC registry (pop-time checking). If a borrower registered for DNC just 5 minutes prior, the pop-time enforcer evicts them from the dispatch queue instantly, avoiding a severe regulatory fine that an ingestion-time check would have completely missed."*

---

## 📂 Section 1: Queue Architecture & Tombstoning Trade-Offs

As an intern, I evaluated different approaches for managing a priority list of 100,000+ active contacts:

### 1. Simple In-Memory Sorted Lists
*   **The Problem**: Sorting a list every time a new contact is added or updated takes $O(N \log N)$ time, which is extremely slow and locks the system under high loads.

### 2. Standard Binary Heap (Python's `heapq`)
*   **The Problem**: A heap is fast for pushing and popping, but it does not support random access updates. If a customer's score changes, searching and updating their entry inside a heap takes a slow $O(N)$ time.

### 3. VOIZ Max-Heap with Tombstoning (Lazy Deletion)
*   **How it works**:
    *   **Max-Heap**: Python's `heapq` is a *min-heap*. We implement a Max-Heap by storing negative scores (`-score`), placing the highest priority at the top. We push unique `counter` sequence values to prevent comparisons from breaking on identical scores.
    *   **Tombstoning**: When updating or deleting a contact, we locate their entry in a hash map (`entry_finder`) and simply mark it as `"<REMOVED_CONTACT>"` in **$O(1)$** time, leaving the entry in the heap. When it eventually rises to the top during a pop, the engine silently discards it.
*   **Why it's the best**: It keeps all queue mutations extremely fast at **$O(\log N)$** complexity.

---

## 🛠️ Section 2: Campaign Edge Cases & Intern Mitigations

During development, I designed specific code guardrails to handle real-world campaign complications:

### A. The Cool-down Bouncing Loop
*   **The Challenge**: A high-priority customer called today results in `NO_ANSWER`. Their recency score decays, but when the cool-down timer expires, their score bounces back, pulling them immediately to the top of the dialer list again and again.
*   **Mitigation**: I implemented a **Call Attempt Cap** (maximum of 3 attempts per campaign). Once the cap is reached, their status is updated to `MAX_ATTEMPTS_REACHED` in the database, excluding them from the queue regardless of priority.

### B. Calling Hour Deferrals
*   **The Challenge**: Outbound dialers must not call customers outside of compliant hours.
*   **Mitigation**: The `CallWindowEnforcer` checks the current time in Indian Standard Time (IST). If outside the window, the popped contact is not deleted; instead, they are deferred and re-pushed onto the queue, waiting for the window to open.

---

## 📜 Section 3: Telecommunication Regulation Mapping: TRAI Rules

I aligned our campaign engine with the **Telecom Commercial Communications Customer Preference Regulations (TCCCPR) 2018** of India:
1.  **Calling Time Restriction**: Enforces the strict regulatory calling window (**9:00 AM – 8:00 PM IST**) and blocks promotional attempts on **Sundays** and national holidays.
2.  **Channel Frequency Limits**: Connects with our sequencer to limit outbound SMS frequency (e.g. maximum of 3 SMS per subscriber per day), programmatically satisfying anti-harassment limits.

---

## 🔬 Section 4: Intern Research Log

*This section documents the research I conducted to build and justify this architecture:*

*   **Research Area 1: Telecom Regulations & Consumer Protection**
    *   *What I read*: I studied the **TRAI TCCCPR 2018 guidelines** regarding commercial calling hours, DNC registration rules, and promotional communications.
    *   *My Findings*: I discovered that calling outside permitted hours or dialing a DNC number results in severe financial penalties for financial institutions. This guided me to design the strict **Pop-Time DNC checking** and **Call Window Deferral** engines.
*   **Research Area 2: High-Performance Queuing Algorithms**
    *   *What I read*: I researched data structures and queue optimization techniques, focusing on lazy deletion algorithms in binary heaps.
    *   *My Findings*: I learned that searching a heap for random updates is a major bottleneck. This research led me to implement the **Tombstoning pattern** using a Python dictionary (`entry_finder`) to map entries, keeping updates at $O(\log N)$ speed.
*   **Research Area 3: Distributed Concurrency Scaling**
    *   *What I read*: I studied high-concurrency database blogs (from Stripe and Uber) explaining row-level locks and distributed transaction queues.
    *   *My Findings*: I learned that standard databases encounter write locks under parallel loads. This guided my scaling blueprint, where I proposed migrating from `heapq` and SQLite to **Redis Sorted Sets (ZSET)** and **PostgreSQL with SKIP LOCKED** queries to support 100,000+ concurrent contacts without database locking issues.
