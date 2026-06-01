# Systems Architecture Design Document
## Scaling the VOIZ Campaign Management Engine to 100,000+ Contacts

### 1. Architectural Blueprint
To transition from a local SQLite / `heapq` architecture to a highly scalable, distributed enterprise campaign orchestrator processing **100,000+ active contacts** with millisecond latencies and high availability, we propose the following high-throughput system topology:

```mermaid
graph TD
    CRM[Live CRM / Lead Ingestion] -->|Events| Kafka[Apache Kafka Event Broker]
    Kafka -->|Consume Lead| IngestionService[Lead Ingestion Microservice]
    IngestionService -->|Persist| PG[(PostgreSQL DB + SKIP LOCKED)]
    IngestionService -->|Queue Score| Redis[(Redis Sorted Sets ZSET)]
    
    subgraph Execution Layer
        Worker1[Campaign Worker Agent 1]
        Worker2[Campaign Worker Agent 2]
        WorkerN[Campaign Worker Agent N]
    end
    
    Redis -->|POP next_best_lead| Worker1
    Redis -->|POP next_best_lead| Worker2
    Redis -->|POP next_best_lead| WorkerN
    
    Worker1 -->|Dial Dispatch| Telephony[Telephony & Omnichannel Gateways<br>Twilio / Exotel / WhatsApp API]
    Telephony -->|Webhooks / Call Status| Kafka
    
    ScoringService[Async Scoring Engine] -->|Recalculate Score| Redis
    Kafka -->|Outreach Outcomes| ScoringService
    ScoringService -->|Update DB| PG
```

---

### 2. Queue Architecture Evolution
- **The Problem with In-Memory HeapQ**: Python `heapq` is strictly in-memory and locked to a single thread/process. At 100,000 contacts, multiple outbound dialer nodes or agent interfaces trying to pop from `heapq` would encounter severe memory contention, locking limits, and total loss of queue states on process crashes.
- **The Production Solution**: Transition the priority queue to a **Redis Sorted Set (`ZSET`)**:
  - **Why Redis?**: Redis is a high-performance, in-memory distributed data store supporting atomic operations. It can easily manage 100,000 sorted items with $O(\log N)$ insertions, updates, and pops.
  - **Data Structure**: Store `contact_id` as the member and the calculated priority score as the score.
  - **Operations**:
    - `pop_next()` $\rightarrow$ Atomic transaction using `ZPOPMIN` or `ZPOPMAX` (since we need high score, we pop from the max end: `ZREVRANGEBYSCORE` then `ZREM`).
    - `re_insert()` $\rightarrow$ Simply call `ZADD` to overwrite the contact's priority score.
    - `mark_dnc() / remove()` $\rightarrow$ Call `ZREM` to delete the key instantly in $O(1)$.
  - **Concurrency & Locks**: By using Redis's single-threaded atomic operations, we prevent "double-dialing" (race conditions where two workers pop the same contact simultaneously).

---

### 3. Database Layer Scaling
- **The Problem with SQLite**: SQLite locks the entire database for writes, leading to `database is locked` errors under concurrent worker loads.
- **The Production Solution**: Migrate to **PostgreSQL** clustered with replication:
  - **Concurrency Controls**: Use PostgreSQL row-level locks combined with `SKIP LOCKED`:
    ```sql
    SELECT * FROM contacts 
    WHERE status = 'READY' AND is_dispatchable = TRUE 
    FOR UPDATE SKIP LOCKED 
    LIMIT 1;
    ```
    This allows hundred of distributed campaign worker threads to query the database simultaneously, lock only the specific row they are processing, skip already-locked rows, and execute dials with **zero collision overhead**.

---

### 4. Scoring Model Async Decentralization
- **The Problem with Synchronous Scoring**: Re-calculating scores inside the dialer loop blocks outbound operations and introduces severe latencies.
- **The Production Solution**: Decouple the scoring formula into an **Asynchronous Scoring Microservice**:
  - The service consumes outreach outcomes from a Kafka queue, queries payment/risk state changes, computes the composite priority score mathematically, and updates Redis `ZSET` asynchronously.
  - **Dynamic Recency Decay**: Rather than querying absolute times inside the queue, use a Redis-scheduled task or a Cron processor (e.g. Celery beat) to decay scores automatically as the hours elapse without customer contact.

---

### 5. Channel Sequencer & Live Telephony Integration
- **Omnichannel Gateway Connectors**: Replace mock dialers with **Twilio**, **Exotel**, or **Gupshup** APIs for Voice, WhatsApp, and SMS channels.
- **Event-Driven Webhook Escalation**:
  1. The campaign engine pops a contact and makes a Twilio call API request.
  2. Twilio dials the customer. If the call outcome is `NO_ANSWER`, Twilio sends a webhook event to our Kafka server.
  3. Our event-driven **Sequencer Microservice** consumes the `NO_ANSWER` event, looks up the campaign config, and places a delayed WhatsApp message execution task into a **RabbitMQ / Celery delay queue** (e.g. `voice_to_whatsapp_delay` set to 120 minutes).
  4. Once the 120 minutes expire, a worker retrieves the message from the queue, checks the database to ensure the customer hasn't registered for DNC or paid in the interim, and dispatches a WhatsApp template message.
