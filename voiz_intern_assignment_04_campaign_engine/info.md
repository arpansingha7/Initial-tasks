# VOIZ Campaign Management Engine — Master Deployment & Presentation Guide

This document is your complete playbook. It includes detailed instructions on **how to run the application**, simple **real-world analogies for technical terms**, and an **exhaustive, task-by-task Q&A** mapped directly to the 10 tasks in your intern assignment.

---

## 🚀 Part 1: Quick Start & How to Run the App

Follow these steps to run the campaign engine and visual dashboard on your local machine.

### 1. System Requirements & Prerequisites
- **Python**: Version `3.11` or higher installed on your system.
- **Terminal**: Command Prompt, PowerShell, or Git Bash.
- **Dependencies**: Streamlit and standard data/HTTP libraries.

### 2. Dependency Installation
Run the following command in your terminal to install the necessary libraries. No complex setup or heavy database servers are needed—SQLite is built into Python, and our Next-Best-Action engine uses light, direct HTTP requests.
```bash
pip install streamlit pandas requests
```

### 3. Running the Test Suite (Verification)
Before launching the UI, verify the logical correctness of the scoring engine, heap queue, DNC pop-time checks, and operational time windows by running the unit-test suite:
```bash
cd "c:\Users\arpan\OneDrive\Desktop\Predixion AI Tasks\voiz_intern_assignment_04_campaign_engine"
python test_engine.py
```
*Expected Output: `Ran 4 tests... OK` with a confirmation log of a successful pop-time DNC eviction.*

### 4. Launching the Streamlit Dashboard
Launch the visual orchestration panel with the following command:
```bash
streamlit run app.py
```
- Streamlit will compile the dashboard and automatically open it in your default web browser (usually at `http://localhost:8501`).
- If it doesn't open automatically, copy the local URL shown in your terminal and paste it into your browser.

---

## 🧠 Part 2: Intern-Friendly Concept Analogies (Explain it to a 5-Year-Old!)

Here are simple, intuitive explanations of the core technical concepts used in this project. Use these to explain the "why" and "how" to your mentor naturally.

### 1. Max-Heap Priority Queue (`heapq`)
*   **The Concept**: A data structure that keeps a list of items sorted so that the **highest priority item** is always at the absolute top of the pile.
*   **The Analogy**: Imagine a line of people waiting to board a flight, sorted by their boarding priority (First Class, Business, then Economy). A Max-Heap ensures that as people join or leave, the person with the highest priority is always standing at the very front of the gate.
*   **The Python Trick**: Python’s built-in `heapq` is a *Min-Heap* (smallest number at the top). To make it a *Max-Heap*, we multiply our scores by `-1` before pushing them. For example, if scores are `0.9` and `0.3`, storing them as `-0.9` and `-0.3` puts `-0.9` at the top because it's technically smaller in value. When popped, we multiply by `-1` again to get the original positive score back!

### 2. Tombstoning (Lazy Deletion)
*   **The Concept**: An optimization technique where, instead of immediately searching for and deleting an item deep inside a heap (which is slow, taking $O(N)$ time), you simply **label it as "deleted"** and leave it there. When it eventually rises to the top, you throw it away.
*   **The Analogy**: Imagine you are hosting a dinner party with a seating chart. Instead of erasing a guest's name and shifting everyone's seat when they cancel (slow and tedious), you just cross their name out on the list and write "CANCELLED" next to it. When it's time to serve dinner, if you look at a crossed-out seat, you just skip it and serve the next person.
*   **Why it's cool**: It turns a slow $O(N)$ operation into a blazing-fast $O(1)$ marker edit, keeping your priority queue extremely fast!

### 3. Thread Safety & Locks (`threading.Lock`)
*   **The Concept**: A mechanism that prevents multiple CPU processes or threads from changing the exact same data at the same exact split-second, which causes data corruption (called a "race condition").
*   **The Analogy**: Imagine a single-occupancy office restroom. If two people try to walk in at the exact same time, it causes chaos. To prevent this, you put a **lock** on the door. The first person in locks it, does their work, and when they walk out, the next person can enter. 
*   **Why we need it**: In a contact center, multiple dialing agents are popping leads from the queue simultaneously. The lock ensures only **one worker** can pop or update a lead at a time, preventing two agents from calling the exact same customer at the same time.

### 4. Pop-time vs Ingestion-time checks
*   **The Concept**: Deciding when to verify rules (like checking if someone is on the Do-Not-Call list). Ingestion-time is when you first load the data; Pop-time is the exact millisecond before you make the call.
*   **The Analogy**: 
    *   *Ingestion-time*: Checking plane tickets at the check-in desk 3 hours before the flight.
    *   *Pop-time*: Checking plane tickets at the boarding gate right before stepping onto the plane.
*   **Why it matters**: If a passenger gets their ticket cancelled (or adds themselves to the DNC list) *after* check-in but *before* boarding, the check-in desk wouldn't know. Checking at the **boarding gate (pop-time)** prevents them from getting on the plane, protecting you from massive regulatory fines.

### 5. Config-Driven Code (JSON config)
*   **The Concept**: Writing code so that its rules and operational logic are read from an external text file (like JSON) rather than being written directly into the code.
*   **The Analogy**: Imagine a restaurant kitchen. 
    *   *Hardcoded*: The chef has memorized the exact ingredients. To change a recipe, they have to undergo retraining (rewriting and redeploying code).
    *   *Config-driven*: The chef reads the recipe from a chalkboard on the wall. To change a recipe, you just edit the chalkboard (modify the JSON file). The chef's code doesn't change, but the food (output) does!

### 6. Batch LLM calls vs Per-Contact calls
*   **The Concept**: Sending multiple profiles together to an AI model in a single request, rather than sending them one by one.
*   **The Analogy**: 
    *   *Per-contact*: Sending a mail carrier to the post office 10 times, once for each individual letter. (Slow, expensive, high overhead).
    *   *Batch*: Putting all 10 letters into one single box and sending the mail carrier once. (Fast, efficient, cheap).
*   **Why it matters**: Running a batch call to Claude/Llama gets your Next-Best-Action recommendations in a single network trip under 1 second, saving API costs and avoiding rate limits.

### 7. SKIP LOCKED (Database Optimization)
*   **The Concept**: A database query strategy where multiple workers pulling jobs will automatically skip rows that are currently being processed by other workers.
*   **The Analogy**: Imagine 5 customers looking for an open fitting room in a clothing store. Instead of everyone standing in a line waiting for Room #1 to open, each customer walks down the hallway, skips the locked doors, and immediately walks into the first open, unlocked room.
*   **Why it matters**: In an enterprise campaign with 100,000 leads, thousands of automated dialers are pulling records from PostgreSQL. `SKIP LOCKED` allows them to pull leads concurrently without tripping over each other or locking up the database.

---

## 📖 Part 3: Task-by-Task Mentor Q&A — Master Your Presentation

Prepare for your code review and demo with these detailed questions, structured explanations, and expert answers for every task.

---

### 📂 Task 1: Synthetic Contact Dataset (50 Records)
**Q: How did you generate the 50 synthetic contacts? What are the key fields and data types?**
*   **Structured Answer**:
    *   I created a deterministic, high-fidelity generator using Python's random library with a fixed seed (`random.Random(42)`) to ensure the dataset is reproducible yet diverse.
    *   **Schema Fields**:
        *   `contact_id` (Text, Primary Key): Unique identifier formatted as `C001` through `C050`.
        *   `name` (Text): Realistic Indian names to ground the TRAI regulatory scope.
        *   `phone` (Text, Unique): 10-digit mobile numbers representing target endpoints.
        *   `email` (Text): Standard format emails derived from customer names.
        *   `risk_score` (Real, 0.0 to 1.0): Represents financial default exposure. High risk aligns with higher DPD buckets.
        *   `propensity_score` (Real, 0.0 to 1.0): Mathematical probability of repayment or sales purchase.
        *   `dpd_bucket` (Integer): Debt collection category: `0`, `30`, `60`, `90`, or `120` Days Past Due.
        *   `last_contact_date` (Text): Datetime formatted string or `"Never"`.
        *   `last_contact_outcome` (Text): Enums representing the last result: `ANSWERED`, `NO_ANSWER`, `CALLBACK_REQUESTED`, or `DNC`.
        *   `preferred_channel` (Text): Outbound preference: `voice`, `whatsapp`, or `sms`.
        *   `language` (Text): Multi-lingual target markers: `Hindi`, `English`, `Tamil`, `Telugu`, `Kannada`, `Bengali`, or `Marathi`.
        *   `callback_time` (Text): ISO format timestamp if the customer requested a call-back.

---

### 🧮 Task 2: Priority Scoring Formula & Critique
**Q: How is the priority scoring formula structured? How did you design the DPD Urgency and Recency curves? What are the edge cases?**
*   **Structured Answer**:
    *   The composite priority score formula is:
        $$\text{Priority Score} = 0.4 \times \text{risk\_score} + 0.3 \times \text{propensity\_score} + 0.2 \times \text{dpd\_urgency\_score} + 0.1 \times \text{recency\_score}$$
    *   **DPD Urgency Curve**: Scales linearly with risk urgency:
        $$\text{dpd\_urgency\_score} = \min\left(\frac{\text{dpd\_bucket}}{120.0}, 1.0\right)$$
        This maps: $0\text{ DPD} \rightarrow 0.0$, $30\text{ DPD} \rightarrow 0.25$, $60\text{ DPD} \rightarrow 0.50$, $90\text{ DPD} \rightarrow 0.75$, $120\text{ DPD} \rightarrow 1.0$.
    *   **Recency Score Curve (Operational Cooling)**:
        *   Contacts never called (`"Never"`) have maximum priority: $1.0$.
        *   Contacts called **today or yesterday (days elapsed $\le 1$)**: High cool-down penalty ($0.1$) to prevent customer harassment.
        *   **2 days elapsed**: $0.4$.
        *   **3 days elapsed**: $0.7$.
        *   **4+ days elapsed**: Maximum priority reset ($1.0$).
    *   **Edge Cases & Heuristic Critique**:
        *   *Edge Case 1: High Risk, Zero Propensity*. A debtor with 120 DPD and a risk score of 0.9, but a propensity score of 0.05. The formula gives a high score ($\approx 0.73$), pulling them to the top of the queue. However, since their propensity to pay is near zero, dialing them immediately wastes expensive voice resources.
        *   *Edge Case 2: Contact Fatigue*. If we call a contact, their outcome changes to `NO_ANSWER`. The channel sequencer schedules them on WhatsApp, but their score recency decays to $0.1$. This temporary cool-down is perfect, but if they repeatedly reject calls, their score will repeatedly bounce.
        *   *Resolution*: In a live system, we would introduce a **Call Count Cap (max 3 attempts per campaign)** to remove fatigued leads entirely, regardless of their risk profile.

---

### 🌲 Task 3: Max-Heap Priority Queue Architecture
**Q: Why use Python's `heapq` library? Since it's a min-heap, how did you make it a Max-Heap? How did you implement $O(\log N)$ updates?**
*   **Structured Answer**:
    *   Python's standard `heapq` is a highly optimized C implementation of a binary min-heap.
    *   **Max-Heap implementation**: We store the negative of the computed score (`-score`). Since $-1.0 < -0.1$, the highest positive score becomes the smallest negative number, positioning it at the root of the min-heap. We also push a monotonic `counter` inside the heap tuples: `[-score, counter, contact_id, contact]`. This prevents comparison errors if two contacts share the exact same priority score.
    *   **The Update Challenge ($O(\log N)$)**: A standard heap does not support random access updates; locating and shifting an element is an expensive $O(N)$ operation. 
    *   **The Tombstoning Solution**: We maintain a hash map (`entry_finder`) linking `contact_id` to its active heap node. 
        *   To **remove** or **update** a score, we locate the old node in `entry_finder` and mark its ID as `"<REMOVED>"` (tombstoning) in $O(1)$ time. 
        *   If updating, we then push a new entry with the updated score into the heap.
        *   When popping, we check if the contact ID is `"<REMOVED>"`. If so, we silently discard it and pop the next element.
        *   This pattern ensures that all queue operations—pushing, score adjustments, and deletions—remain highly efficient at **$O(\log N)$ complexity**.
    *   **Thread Safety**: To prevent race conditions in multi-threaded environment workers, all queue mutations are serialized using a **`threading.Lock`**.

---

### 🚫 Task 4: DNC Pop-Time Enforcement (The Compliance Core)
**Q: What is DNC? Why must DNC verification happen at pop-time instead of ingestion-time? How does your system enforce this?**
*   **Structured Answer**:
    *   **DNC** (Do Not Call) is a regulatory registry where customers opt out of commercial communications. Dialing a DNC number is a direct compliance violation that can result in massive financial penalties under TRAI regulations.
    *   **The Ingestion-Time Vulnerability**: If we only check DNC status when the contact list is ingested, we ignore any opt-out requests made mid-campaign. If a customer registers for DNC while the campaign is running, the engine will still dial them, committing a compliance violation.
    *   **The Pop-Time Solution**: In our engine, DNC checks are executed **inside the `.pop()` method of the queue, milliseconds before dispatching**. 
    *   **Demonstration in the UI**:
        1. Open the **Live Queue** tab to find the top contact (e.g. `C003`).
        2. Go to the **Live DNC Interceptor Form** under the simulator tab, enter their phone number, and block them.
        3. Click **Execute 1 Step** or **Run Bulk**.
        4. The queue manager will pop `C003`, identify their phone in the DNC registry, evict them permanently from all states, log the eviction, and pop the next contact automatically—**demonstrating pop-time DNC enforcement in a single click**.

---

### 🕒 Task 5: Operational Call Window Enforcement
**Q: What are the regulatory calling hours under TRAI rules? How does your enforcer check this? Why did you build the "Time Travel" control?**
*   **Structured Answer**:
    *   Under TRAI guidelines, promotional calling is restricted to **9:00 AM – 8:00 PM IST** and is strictly prohibited on **Sundays**.
    *   Our `CallWindowEnforcer` calculates the current time in Indian Standard Time (IST, UTC+5:30) and extracts the hour and day of the week.
    *   **Deferral (Not Blocking)**: If a popped contact is outside the operational window, our enforcer returns `False`. The engine does not block execution; instead, it defers the contact by re-pushing them onto the queue with their current score. They remain in the queue and will be processed once the calling window opens.
    *   **Time Travel Override**: Demonstrating compliance logic is difficult during normal business hours. By building a **Time Travel** sidebar widget, we can mock the system clock to a Sunday afternoon or 11:00 PM IST. This lets you show live operational window deferrals during your demo.

---

### 🔄 Task 6: Omnichannel Channel Sequencer
**Q: How does the sequencer cascade from Voice to WhatsApp and SMS? Why is it config-driven?**
*   **Structured Answer**:
    *   Outreach is driven by outcomes. When a contact attempt finishes, the engine updates the database and calls the `ChannelSequencer` to determine the next step:
        *   `ANSWERED` $\rightarrow$ Reset the sequence to the primary channel (`voice`).
        *   `CALLBACK_REQUESTED` $\rightarrow$ Hold the lead in a deferred state until the customer's specified callback time.
        *   `DNC` $\rightarrow$ Permanently halt all communication and remove them from the queue.
        *   `NO_ANSWER` $\rightarrow$ Cascade to the next channel in the sequence:
            *   If **Voice** failed, transition to **WhatsApp** after 120 minutes.
            *   If **WhatsApp** failed, transition to **SMS** after 360 minutes.
            *   If **SMS** failed, loop back to **Voice** after 1440 minutes (24 hours).
    *   **Benefits of a JSON Config File**: Rather than hardcoding the outreach flow, the rules are defined in `channel_sequence_config.json`. This allows the marketing or risk operations team to update the channel cascade order and delays in real-time **without modifying a single line of python code**.

---

### 🧠 Task 7: AI Next-Best-Action (NBA) Engine
**Q: How does the AI Next-Best-Action engine work? Why run a single batch call instead of per-contact calls? What is your fallback mechanism?**
*   **Structured Answer**:
    *   The NBA engine evaluates the top 10 queue candidates. Rather than making 10 individual LLM requests (which is slow, expensive, and subject to rate limits), we pack all 10 profiles into a single structured prompt and make a **single batch call**.
    *   **The Prompt Structure**: We provide a system prompt defining the collection agent persona and output JSON schema. The user prompt lists the 10 candidate profiles (risk, propensity, DPD, last attempt) and asks for the top 3 recommended targets with professional reasoning.
    *   **Latency & Performance**: We query **Llama-3.1 8B via the Groq API** because it supports structured JSON mode and returns responses in under **0.8 seconds**—well within the 3-second latency budget.
    *   **Multi-Layer Fallback**:
        *   *Layer 1*: Call Groq API (ultra-fast Llama-3.1).
        *   *Layer 2*: Fall back to Gemini 1.5 Flash using the user's Gemini key.
        *   *Layer 3 (Local Heuristic)*: If there are no API keys or a network failure occurs, the engine runs a local heuristic prioritizing contacts based on:
            $$\text{Heuristic score} = \text{Risk} \times 0.4 + \text{Propensity} \times 0.4 + \frac{\text{DPD}}{120.0} \times 0.2$$
            It applies a boost for callbacks, selects the top 3, generates realistic reasoning text, and outputs it in the same JSON format. This ensures the app **never crashes** and runs instantly.

---

### 📊 Task 8: Campaign Analytics & KPIs
**Q: How are your campaign metrics calculated? How did you define the RPC rate?**
*   **Structured Answer**:
    *   Our `CampaignSimulator` aggregates outreach metrics from the persistent SQLite transaction database:
        *   **Contact Rate**: Total Answered Attempts divided by Total Outreach Attempts.
        *   **Right-Party Contact (RPC) Rate**: Assumes that **60% of answered calls are right-party contacts**. It is calculated as:
            $$\text{RPC Rate} = \frac{\text{Total Answered} \times 0.6}{\text{Total Outreach Attempts}}$$
        *   **Channel Effectiveness**: Groups attempts and answers by channel type (`voice`, `whatsapp`, `sms`) and calculates the success rate for each:
            $$\text{Success Rate} = \frac{\text{Answered attempts on channel}}{\text{Total attempts on channel}} \times 100$$
        *   **Queue Depth History**: Tracks the remaining queue size at each step of the simulation to verify queue depletion.

---

### 🚀 Task 9 & 10: Streamlit Dashboard & Scaling Blueprint
**Q: How is your Streamlit Campaign Dashboard structured? What premium enhancements did you build into it? What is the scaling blueprint for 100,000+ contacts?**
*   **Structured Answer**:
    *   **Dashboard Structure**:
        *   **Tab 1: Live Campaign Queue & AI NBA**: Displays the sorted active queue. It features an interactive **🔍 Live Search Filter (Premium Enhancement)** allowing real-time, case-insensitive customer filtering by name or ID. It also contains the **AI Next Best Action panel** displaying beautiful, glassmorphic recommendation cards for the top 3 contacts.
        *   **Tab 2: Interactive Campaign Simulator**: Triggers single-step and bulk (20 attempts) operational dials. Includes a live **🚫 DNC Interceptor Form** that registers numbers instantly to demonstrate pop-time compliance.
        *   **Tab 3: Campaign Analytics Center**: Renders KPI cards (Contact Rate, RPC Rate, Queue size, DNC count) alongside dynamic charts for queue depth depletion and channel effectiveness.
        *   **Tab 4: Settings & SQLite Logs**: Renders editable JSON cascade sequences, the DNC database registry, and persistent transaction logs.
    *   **Scaling Blueprint (100,000+ Contacts)**:
        *   *See [design_doc.md](file:///c:/Users/arpan/OneDrive/Desktop/Predixion%20AI%20Tasks/voiz_intern_assignment_04_campaign_engine/design_doc.md) for full diagrams and details:*
        *   1. **Distributed Priority Queue**: Replace `heapq` with **Redis Sorted Sets (ZSET)**. Redis is optimized for distributed priority operations and supports atomic pops, updates, and deletes with sub-millisecond speeds.
        *   2. **Database Layer**: Migrate SQLite to **PostgreSQL** with replication. Use row-level locking with the `SKIP LOCKED` clause (e.g. `SELECT FOR UPDATE SKIP LOCKED LIMIT 1`) to allow hundreds of workers to lock and pull leads without collisions.
        *   3. **Asynchronous Scoring**: Decouple scoring into a microservice. It consumes outreach outcomes from a **Kafka** stream, calculates the new priority score, and updates the Redis ZSET asynchronously.
        *   4. **Event-Driven Sequencer**: Connect to Exotel or Twilio voice gateways. Webhook events (e.g., call hung up/no answer) are sent to Kafka, triggering the sequencer to schedule automated WhatsApp or SMS follow-ups using **RabbitMQ / Celery** delayed queues.

