import streamlit as st
import pandas as pd
import numpy as np
import json
import os
from datetime import datetime, timedelta

# Import custom campaign engine modules
from database import (
    init_db,
    seed_contacts,
    get_all_contacts,
    get_all_logs,
    add_to_dnc_db,
    get_dnc_list_db
)
from scorer import score_contact
from queue_manager import MaxHeapPriorityQueue
from dnc_manager import DNCManager
from window_enforcer import CallWindowEnforcer
from sequencer import ChannelSequencer
from nba_engine import fetch_next_best_actions
# pyrefly: ignore [missing-import]
from simulator import CampaignSimulator

# Set Streamlit page configurations
st.set_page_config(
    page_title="VOIZ Campaign Orchestration Engine",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database on first launch
init_db()
seed_contacts(force=False)

# CSS for a curated premium dark dashboard
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');
    
    /* Overall font and styling overrides */
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Glassmorphism containers */
    .metric-card {
        background: linear-gradient(135deg, rgba(20, 24, 45, 0.8) 0%, rgba(30, 36, 68, 0.8) 100%);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        margin-bottom: 16px;
    }
    .metric-title {
        color: rgba(255, 255, 255, 0.6);
        font-size: 0.95rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 8px;
    }
    .metric-value {
        font-size: 2.4rem;
        font-weight: 800;
        background: linear-gradient(45deg, #00F2FE 30%, #4FACFE 90%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2px;
    }
    .metric-desc {
        color: rgba(255, 255, 255, 0.4);
        font-size: 0.8rem;
    }
    
    /* Next Best Action Card styling */
    .nba-card {
        background: linear-gradient(135deg, rgba(13, 204, 188, 0.08) 0%, rgba(9, 131, 239, 0.08) 100%);
        border: 1.5px solid rgba(38, 208, 206, 0.3);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 15px;
        box-shadow: 0 4px 20px rgba(0, 242, 254, 0.05);
        transition: transform 0.2s ease;
    }
    .nba-card:hover {
        transform: translateY(-2px);
        border: 1.5px solid rgba(38, 208, 206, 0.5);
    }
    .nba-badge {
        background: linear-gradient(45deg, #00F2FE, #4FACFE);
        color: #0b0f19;
        font-size: 0.75rem;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 20px;
        display: inline-block;
        margin-bottom: 10px;
    }
    .nba-name {
        font-size: 1.25rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 4px;
    }
    .nba-meta {
        font-size: 0.85rem;
        color: rgba(255, 255, 255, 0.5);
        margin-bottom: 12px;
    }
    .nba-reason {
        font-size: 0.95rem;
        color: rgba(255, 255, 255, 0.85);
        line-height: 1.5;
        border-left: 3px solid #00F2FE;
        padding-left: 12px;
    }
    
    /* Header decoration */
    .logo-container {
        display: flex;
        align-items: center;
        gap: 15px;
        margin-bottom: 25px;
    }
    .logo-badge {
        background: #00F2FE;
        color: #0b0f19;
        padding: 8px 12px;
        border-radius: 8px;
        font-weight: 800;
        font-size: 1.4rem;
    }
    .logo-title {
        font-size: 1.8rem;
        font-weight: 800;
        margin: 0;
        background: linear-gradient(45deg, #ffffff, #8da2fb);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .logo-subtitle {
        font-size: 0.9rem;
        color: rgba(255, 255, 255, 0.4);
        margin-top: -5px;
    }
</style>
""", unsafe_allow_html=True)

# Session state initialization for holding the simulation state
if "simulator" not in st.session_state:
    st.session_state.simulator = CampaignSimulator()
if "last_sim_results" not in st.session_state:
    st.session_state.last_sim_results = []
if "nba_results" not in st.session_state:
    st.session_state.nba_results = None

sim = st.session_state.simulator

# Sidebar Panel
st.sidebar.markdown("""
<div class="logo-container">
    <div class="logo-badge">VOIZ</div>
    <div>
        <h1 class="logo-title">CAMPAIGN ENGINE</h1>
        <p class="logo-subtitle">Intern Assignment 04 • Orchestrator</p>
    </div>
</div>
""", unsafe_allow_html=True)

st.sidebar.divider()

# Sidebar: Time Travel / Clock Mocking
st.sidebar.header("🕒 Time Travel Override")
st.sidebar.caption("Override system time to test call windows (Sundays, non-operational hours) mid-run.")

enable_override = st.sidebar.checkbox("Activate Mock Clock", value=False)
if enable_override:
    override_date = st.sidebar.date_input("Mock Operational Date", datetime.now().date())
    override_time = st.sidebar.time_input("Mock Operational Time", datetime.now().time())
    mock_dt = datetime.combine(override_date, override_time)
    st.sidebar.success(f"Clock locked to: \n{mock_dt.strftime('%A, %d-%b-%Y %I:%M %p')} IST")
else:
    mock_dt = None
    st.sidebar.info("Using real-time system clock (IST standard offset computed automatically).")

st.sidebar.divider()

# Sidebar: Campaign Quick Actions
st.sidebar.header("⚡ Administrative Controls")
if st.sidebar.button("↻ Hard Reset Campaign Database", use_container_width=True):
    seed_contacts(force=True)
    sim.initialize_queue(mock_dt)
    st.session_state.last_sim_results = []
    st.session_state.nba_results = None
    st.sidebar.success("Database fully seeded with 50 fresh records!")
    st.rerun()

st.sidebar.divider()
st.sidebar.caption("Developed by Intern 4 — Campaign Management Stack. TRAI TCCCPR 2018 Compliant.")

# Main Board Header
st.title("🎙️ VOIZ Campaign Management Dashboard")
st.write("Orchestrate outbound collections & sales portfolios, configure multi-channel cascading sequences, and query AI Next-Best-Action recommendations.")

# Tabs
tab_queue, tab_simulator, tab_analytics, tab_settings = st.tabs([
    "📈 Live Queue & AI Next-Best-Actions",
    "🚀 Live Campaign Simulator",
    "📊 Analytics Center",
    "⚙️ Campaign Settings & Logs"
])

# ----------------- TAB 1: LIVE QUEUE & AI NEXT BEST ACTIONS -----------------
with tab_queue:
    st.header("📋 Priority Dispatch Queue")
    st.write("Below is the real-time max-heap priority queue containing all active contacts, ranked according to their computed Priority Score.")
    
    # Peek the top 10 queue contacts
    top_10 = sim.queue.get_top_n(10)
    
    if not top_10:
        st.info("The campaign queue is currently empty! All contacts have been completed or marked as DNC.")
    else:
        # Construct DataFrame to show
        records = []
        for contact, score in top_10:
            records.append({
                "Rank": len(records) + 1,
                "ID": contact["contact_id"],
                "Name": contact["name"],
                "Phone": contact["phone"],
                "DPD Bucket": f"{contact['dpd_bucket']} DPD",
                "Risk": f"{contact['risk_score']:.2f}",
                "Propensity": f"{contact['propensity_score']:.2f}",
                "Last Outcome": contact["last_contact_outcome"],
                "Last Date": contact["last_contact_date"],
                "Channel Sequence": contact["preferred_channel"].upper(),
                "Priority Score": f"{score:.4f}"
            })
        
        df_queue = pd.DataFrame(records)
        
        # Search Filter (Premium Enhancement)
        search_col1, search_col2 = st.columns([2, 1])
        with search_col1:
            search_query = st.text_input("🔍 Search Queue by Customer Name or ID", placeholder="Type name or ID to filter...")
        with search_col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if search_query:
                st.caption(f"Filtering on: `{search_query}`")
                
        if search_query:
            df_queue = df_queue[
                df_queue["Name"].str.contains(search_query, case=False) | 
                df_queue["ID"].str.contains(search_query, case=False)
            ]
            
        st.dataframe(
            df_queue.set_index("Rank") if not df_queue.empty else df_queue,
            use_container_width=True,
            column_config={
                "Priority Score": st.column_config.NumberColumn(format="%.4f"),
                "Risk": st.column_config.ProgressColumn("Risk Index", min_value=0.0, max_value=1.0),
                "Propensity": st.column_config.ProgressColumn("Propensity Index", min_value=0.0, max_value=1.0)
            }
        )
        
        st.divider()
        
        # Next-Best-Action Batch Model Execution (Task 7)
        st.subheader("💡 AI Next-Best-Actions (Claude Engine)")
        st.write("Run a single batch LLM request to evaluate the top 10 queue candidates. Claude will reason about profiles and recommend the top 3 immediate outreach targets.")
        
        col_nba_btn, col_nba_info = st.columns([1, 3])
        with col_nba_btn:
            if st.button("🪄 Fetch AI Recommendations", type="primary", use_container_width=True):
                with st.spinner("Batching top 10 profiles for LLM reasoning..."):
                    top_10_dicts = [contact for contact, _ in top_10]
                    # Call the engine
                    recs = fetch_next_best_actions(top_10_dicts)
                    st.session_state.nba_results = recs
                    st.success("Recommendations successfully generated!")
        
        with col_nba_info:
            st.caption("This executes a batch analysis using **Llama-3.1 via Groq** with an operational fallback to **Gemini 1.5 Flash** or **local smart heuristic decision weights** depending on environment variables.")
            
        if st.session_state.nba_results:
            st.markdown("### 🏆 Top 3 Recommended Outreach Targets")
            nba_cols = st.columns(3)
            
            # Map contact details for ease of reference
            contact_lookup = {c["contact_id"]: c for c, _ in top_10}
            
            for idx, rec in enumerate(st.session_state.nba_results[:3]):
                cid = rec.get("contact_id")
                rank = rec.get("rank", idx + 1)
                reason = rec.get("reasoning", "")
                
                # Fetch full contact details
                c_details = contact_lookup.get(cid)
                
                if c_details:
                    with nba_cols[idx]:
                        # Make badge style based on rank
                        badge_color = "#00F2FE" if rank == 1 else ("#8da2fb" if rank == 2 else "#a0a4c0")
                        
                        st.markdown(f"""
                        <div class="nba-card">
                            <span class="nba-badge" style="background: {badge_color};">PRIORITY {rank}</span>
                            <div class="nba-name">{c_details['name']} ({cid})</div>
                            <div class="nba-meta">📞 {c_details['phone']} | {c_details['dpd_bucket']} DPD | Lang: {c_details['language']}</div>
                            <div class="nba-reason">{reason}</div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    # In case LLM suggested a contact outside the top 10 (rare)
                    with nba_cols[idx]:
                        st.markdown(f"""
                        <div class="nba-card">
                            <span class="nba-badge">RECOMMENDED</span>
                            <div class="nba-name">Contact ID: {cid}</div>
                            <div class="nba-reason">{reason}</div>
                        </div>
                        """, unsafe_allow_html=True)


# ----------------- TAB 2: INTERACTIVE SIMULATOR -----------------
with tab_simulator:
    st.header("🚀 Campaign Outreach Simulator")
    st.write("Execute simulated voice, WhatsApp, or SMS outreach events step-by-step or in bulk (20 calls) to test the queue updates and DNC actions.")
    
    col_ctrl, col_dnc = st.columns([3, 2])
    
    with col_ctrl:
        st.subheader("🎮 Simulation Triggers")
        st.write("Simulate calling agents and customer responses to trigger state updates.")
        
        sim_col1, sim_col2 = st.columns(2)
        with sim_col1:
            if st.button("⚡ Execute 1 Step", use_container_width=True):
                res = sim.execute_attempt(mock_dt)
                if res:
                    st.session_state.last_sim_results = [res]
                    sim.initialize_queue(mock_dt) # refresh state
                    st.success("Step simulated successfully!")
                else:
                    st.warning("Campaign queue is empty or all contacts are currently deferred (outside operational hours).")
                    
        with sim_col2:
            if st.button("🔥 Run Bulk Simulation (20 Attempts)", type="primary", use_container_width=True):
                with st.spinner("Executing 20 simulated outreach interactions..."):
                    results = sim.run_bulk_simulation(20, mock_dt)
                    st.session_state.last_sim_results = results
                    sim.initialize_queue(mock_dt) # refresh state
                    if results:
                        st.success(f"Simulated {len(results)} attempts! Deferral limits checked.")
                    else:
                        st.warning("No attempts executed. Confirm operational clock windows aren't deferring queue pop operations.")
                        
        # Render simulator outcome list
        if st.session_state.last_sim_results:
            st.write("### 📝 Interaction Outputs:")
            
            sim_records = []
            for r in st.session_state.last_sim_results:
                if r["status"] == "DEFERRED":
                    sim_records.append({
                        "Time": r["timestamp"].split("T")[1][:8],
                        "Contact ID": r["contact_id"],
                        "Name": r["name"],
                        "Phone": "N/A",
                        "Attempted Channel": "NONE",
                        "Outcome / Status": "❌ DEFERRED",
                        "Reason": r["reason"]
                    })
                else:
                    sim_records.append({
                        "Time": r["timestamp"].split("T")[1][:8],
                        "Contact ID": r["contact_id"],
                        "Name": r["name"],
                        "Phone": r["phone"],
                        "Attempted Channel": r["channel"].upper(),
                        "Outcome / Status": f"🟢 {r['outcome']}",
                        "Reason": f"Score: {r['priority_score']:.2f}. Cascaded to {r['next_channel'].upper()} after {r['delay_minutes']} mins delay."
                    })
            st.dataframe(pd.DataFrame(sim_records), use_container_width=True)

    with col_dnc:
        # Mid-run DNC enforcement demonstration (Task 4)
        st.subheader("🚫 Live DNC Interceptor Form")
        st.write("Demonstrate DNC enforcement. Register a phone number to the Do-Not-Call (DNC) list. If that number was active in the queue, when popped it will be evicted instantly without being called.")
        
        with st.form("dnc_form"):
            dnc_phone = st.text_input("Customer Phone Number to Block", placeholder="e.g. 9876500001")
            dnc_reason = st.text_input("Opt-out Reason / Context", value="Customer requested DNC via callback")
            submitted = st.form_submit_button("Block Number Permanently", type="secondary")
            
            if submitted:
                if dnc_phone.strip():
                    # Check if standardizing matches any active contacts
                    sim.dnc_manager.add_dnc(dnc_phone, dnc_reason)
                    # Trigger queue refresh
                    sim.initialize_queue(mock_dt)
                    st.success(f"Phone number {dnc_phone} has been permanently blocked. Popping from the queue will now automatically drop this customer.")
                else:
                    st.error("Please enter a valid phone number.")


# ----------------- TAB 3: ANALYTICS CENTER -----------------
with tab_analytics:
    st.header("📊 Campaign Analytics Dashboard")
    st.write("Compute and inspect operational KPIs from the campaign SQLite engine logs.")
    
    analytics = sim.compute_analytics()
    
    # 1. Stat cards
    card_col1, card_col2, card_col3, card_col4 = st.columns(4)
    with card_col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Contact Rate</div>
            <div class="metric-value">{analytics['contact_rate']}%</div>
            <div class="metric-desc">Outbound answered attempts</div>
        </div>
        """, unsafe_allow_html=True)
        
    with card_col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">RPC Rate</div>
            <div class="metric-value">{analytics['rpc_rate']}%</div>
            <div class="metric-desc">Right-Party Contacts (60% answered)</div>
        </div>
        """, unsafe_allow_html=True)
        
    with card_col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">Queue Size</div>
            <div class="metric-value">{sim.queue.size()}</div>
            <div class="metric-desc">Remaining active contacts</div>
        </div>
        """, unsafe_allow_html=True)
        
    with card_col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">DNC Size</div>
            <div class="metric-value">{len(get_dnc_list_db())}</div>
            <div class="metric-desc">Total permanent blocks</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.divider()
    
    # Graphs
    graph_col1, graph_col2 = st.columns(2)
    
    with graph_col1:
        st.subheader("📉 Queue Depth Over Time")
        st.write("Tracking the outstanding contact volume in the heap queue as outreach simulates.")
        if len(analytics["queue_depth_over_time"]) > 1:
            st.line_chart(analytics["queue_depth_over_time"])
        else:
            st.info("Insufficient timeline records. Execute some steps under the Simulator tab to render trends.")
            
    with graph_col2:
        st.subheader("💬 Channel Effectiveness")
        st.write("Compare successful answer outcomes vs total attempts per communication channel.")
        eff = analytics["channel_effectiveness"]
        if eff:
            # Construct DataFrame for chart
            eff_records = []
            for chan, stats in eff.items():
                eff_records.append({
                    "Channel": chan.upper(),
                    "Attempts": stats["attempts"],
                    "Answered": stats["answered"],
                    "Success %": stats["success_rate"]
                })
            df_eff = pd.DataFrame(eff_records)
            st.bar_chart(df_eff.set_index("Channel")[["Attempts", "Answered"]])
            st.dataframe(df_eff.set_index("Channel"), use_container_width=True)
        else:
            st.info("No outreach attempts logged yet. Run simulation steps to gather data.")


# ----------------- TAB 4: CAMPAIGN SETTINGS & LOGS -----------------
with tab_settings:
    st.header("⚙️ Operational Settings & SQLite Transaction Log")
    
    col_settings, col_logs_all = st.columns([1, 2])
    
    with col_settings:
        st.subheader("🔧 Sequence Configuration")
        st.write("Dynamic JSON cascade sequencing rule structure (voice → whatsapp → sms). Modify rules directly to adapt the operational orchestration flow without code edits.")
        
        config_path = os.path.join(os.path.dirname(__file__), "channel_sequence_config.json")
        try:
            with open(config_path, "r") as f:
                raw_config = f.read()
                
            edited_config = st.text_area("Sequencer Configuration JSON", raw_config, height=260)
            if st.button("Save Sequencer Config", type="secondary", use_container_width=True):
                # Validate JSON
                try:
                    json_data = json.loads(edited_config)
                    with open(config_path, "w") as fw:
                        json.dump(json_data, fw, indent=2)
                    sim.sequencer.load_config() # Reload
                    st.success("JSON sequence configurations successfully validated & updated in real time!")
                except Exception as e:
                    st.error(f"Malformed JSON configuration: {e}")
        except Exception as e:
            st.error(f"Failed to access sequence config file: {e}")
            
        st.divider()
        
        # DNC list viewer
        st.subheader("🚫 Active DNC Registry")
        dnc_set = get_dnc_list_db()
        if dnc_set:
            st.write(f"The campaign registry currently contains **{len(dnc_set)}** permanently blocked phone numbers.")
            st.dataframe(pd.DataFrame(list(dnc_set), columns=["Blocked Phone Number"]), height=150)
        else:
            st.info("DNC registry is empty.")

    with col_logs_all:
        st.subheader("📋 SQLite Transaction Logs")
        st.write("Audit log of all outreach attempts saved persistently to `voiz_campaign.db`.")
        
        db_logs = get_all_logs()
        if db_logs:
            records = []
            for log in db_logs:
                # Format time string nicely
                dt_obj = datetime.fromisoformat(log["attempt_time"])
                formatted_time = dt_obj.strftime("%H:%M:%S | %d-%b")
                
                records.append({
                    "Log ID": log["log_id"],
                    "Time": formatted_time,
                    "Name": log["name"],
                    "Phone": log["phone"],
                    "Channel Tried": log["channel"].upper(),
                    "Outcome": log["outcome"],
                    "Queue Score": f"{log['priority_score']:.4f}"
                })
            st.dataframe(pd.DataFrame(records).set_index("Log ID"), use_container_width=True)
        else:
            st.info("No attempts recorded in the SQLite log yet.")
