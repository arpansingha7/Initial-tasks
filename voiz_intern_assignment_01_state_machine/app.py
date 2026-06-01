import streamlit as st
import json
import time
import os
import requests
import google.generativeai as genai

from state import initialize_call, CallPhase, CallState
from injector import inject_state
from goals import evaluate_goal
from transitions import detect_transitions
from diversion import DiversionRecovery
from logger import log_turn

# Set page config for a premium widescreen layout
st.set_page_config(page_title="VOIZ Call State Machine Dashboard", layout="wide", page_icon="🎙️")

# Custom CSS for modern dark-mode aesthetic, card layouts, and bubble messages
st.markdown("""
<style>
    /* Global Styling */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=Space+Grotesk:wght@400;600&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Title Gradient */
    .gradient-text {
        background: linear-gradient(90deg, #38bdf8, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-family: 'Space Grotesk', sans-serif;
        font-weight: 700;
        font-size: 38px;
        margin-bottom: 2px;
    }
    
    .subtitle {
        color: #94a3b8;
        font-size: 16px;
        margin-bottom: 25px;
    }

    /* Panels */
    .dashboard-panel {
        background: rgba(30, 41, 59, 0.4);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
    }
    
    .state-title {
        color: #38bdf8;
        font-size: 20px;
        font-weight: 700;
        margin-bottom: 20px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        padding-bottom: 10px;
    }

    /* Metric Cards */
    .metric-card {
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.03);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 14px;
    }
    
    .metric-title {
        color: #64748b;
        font-size: 11px;
        text-transform: uppercase;
        font-weight: bold;
        letter-spacing: 0.05em;
    }
    
    .metric-value {
        color: #f8fafc;
        font-size: 18px;
        font-weight: 600;
        margin-top: 4px;
    }

    /* Chat Bubbles */
    .chat-bubble-agent {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.15), rgba(168, 85, 247, 0.15));
        border-left: 4px solid #6366f1;
        border-radius: 12px;
        padding: 14px;
        margin: 12px 0;
        color: #e2e8f0;
    }
    
    .chat-bubble-user {
        background: rgba(255, 255, 255, 0.03);
        border-right: 4px solid #f59e0b;
        border-radius: 12px;
        padding: 14px;
        margin: 12px 0;
        color: #e2e8f0;
        text-align: right;
    }
    
    .chat-sender {
        font-size: 12px;
        font-weight: bold;
        margin-bottom: 6px;
    }
    
    .chat-sender-agent {
        color: #818cf8;
    }
    
    .chat-sender-user {
        color: #f59e0b;
    }

    /* Phase Badges */
    .phase-badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 12px;
        font-weight: bold;
        text-transform: uppercase;
    }
</style>
""", unsafe_allow_html=True)

# Main Title Header
st.markdown('<div class="gradient-text">VOIZ State Machine Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Real-time Hybrid Call Agent Visualisation — Predixion AI platform</div>', unsafe_allow_html=True)

# Configure Default Fallback API Key (Groq key replaces deprecated Gemini key)
api_key = os.environ.get("GROQ_API_KEY") or os.environ.get("GEMINI_API_KEY") or ""
if api_key and not api_key.startswith("gsk_"):
    genai.configure(api_key=api_key)

# Initialize Session State Variables
if "initialized" not in st.session_state:
    st.session_state.initialized = True
    st.session_state.state = initialize_call("collect_full_payment")
    st.session_state.diversion_recovery = DiversionRecovery()
    st.session_state.conversation_history = []
    st.session_state.chat_log = []
    st.session_state.turn_count = 0
    st.session_state.offline_mode = False

# Sidebar Configurations
with st.sidebar:
    st.markdown("### 🎙️ Call Settings")
    primary_goal = st.selectbox("Primary Call Goal", ["collect_full_payment", "collect_partial_payment", "schedule_callback"])
    
    # Optional API key text input in sidebar
    user_api_key = st.text_input("Gemini API Key", type="password", placeholder="AIzaSy...", help="Paste your Gemini API Key here to enable real LLM responses.")
    
    st.session_state.offline_mode = st.checkbox("Offline / Mock LLM Mode", value=False, help="Simulates standard response text instead of calling Gemini API.")
    
    if st.button("🔄 Reset Call Session"):
        st.session_state.state = initialize_call(primary_goal)
        st.session_state.diversion_recovery = DiversionRecovery()
        st.session_state.conversation_history = []
        st.session_state.chat_log = []
        st.session_state.turn_count = 0
        st.rerun()
        
    st.markdown("---")
    st.markdown("### 🛠️ Architecture Metadata")
    st.info("The Structured State Panel on the right is continuously prepended to the system prompt of the Gemini model on each dialogue turn, enforcing compliance boundaries.")

# Main Page Layout (Two Columns: Chat on the Left, State on the Right)
col1, col2 = st.columns([2, 1.2])

# Left Column: Conversation Area
with col1:
    st.markdown('<div class="dashboard-panel">', unsafe_allow_html=True)
    st.markdown('<div class="state-title">💬 Live Dialogue Area</div>', unsafe_allow_html=True)
    
    # Display the conversation history
    for chat in st.session_state.chat_log:
        if chat["sender"] == "user":
            st.markdown(f"""
            <div class="chat-bubble-user">
                <div class="chat-sender chat-sender-user">👤 CUSTOMER</div>
                <div>{chat["text"]}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="chat-bubble-agent">
                <div class="chat-sender chat-sender-agent">🤖 VOIZ AGENT</div>
                <div>{chat["text"]}</div>
            </div>
            """, unsafe_allow_html=True)
            
    st.markdown('</div>', unsafe_allow_html=True)
    
    # User Input Panel
    with st.form(key="chat_form", clear_on_submit=True):
        user_input = st.text_input("Type your response here...", placeholder="Enter customer voice utterance...")
        submit_button = st.form_submit_button(label="Send Message")
        
    if submit_button and user_input:
        st.session_state.turn_count += 1
        start_time = time.time()
        
        # 1. Update diversion logic
        user_input_lower = user_input.lower()
        diversion_keywords = ["by the way", "random question", "anyway", "speaking of"]
        has_diversion = any(kw in user_input_lower for kw in diversion_keywords)
        
        recovery_prefix = ""
        if has_diversion:
            st.session_state.state.diversion_count += 1
            recovery_prefix = st.session_state.diversion_recovery.get_utterance(st.session_state.state.diversion_count)
            
        # 2. Update objection logic
        objection_keywords = ["no", "can't", "won't", "not interested", "refuse", "stop", "never"]
        has_objection = any(kw in user_input_lower for kw in objection_keywords)
        if has_objection:
            st.session_state.state.objection_count += 1
            st.session_state.state.patience_budget -= 1
            
        # 3. Update goal logic
        st.session_state.state.current_goal = evaluate_goal(st.session_state.state)
        
        # 4. Formulate System Prompt with state injection
        base_instructions = (
            "You are VOIZ, a professional AI debt collection agent. Be polite, firm, and goal-focused.\n"
            "Always stay on topic. Follow the call state above. Do not deviate from your current goal.\n"
            "Keep responses under 3 sentences."
        )
        system_prompt = inject_state(st.session_state.state) + "\n\n" + base_instructions
        
        # Append turn to conversation history
        st.session_state.conversation_history.append({"role": "user", "content": user_input})
        st.session_state.chat_log.append({"sender": "user", "text": user_input})
        
        # 5. Obtain Agent Response
        if st.session_state.offline_mode:
            # Deterministic/Mock offline response generator
            if "hi" in user_input_lower or "hello" in user_input_lower:
                agent_response = "Hello! I am VOIZ. Is this John?"
            elif "yes" in user_input_lower or "guess" in user_input_lower:
                agent_response = "Thank you, you are verified. Let's discuss your outstanding balance."
            elif "ok" in user_input_lower or "fair" in user_input_lower:
                agent_response = "Okay, excellent. Can we agree to set up a payment plan?"
            elif "pay" in user_input_lower or "done" in user_input_lower:
                agent_response = "Confirmed. The payment has been scheduled and done."
            elif "manager" in user_input_lower:
                agent_response = "I will escalate this immediately."
            else:
                agent_response = "I understand. However, we must discuss resolving your outstanding balance today."
        else:
            # Real LLM Call (Groq or Gemini)
            try:
                # Use user input key, environment variable, or default fallback key
                active_key = user_api_key or os.environ.get("GROQ_API_KEY") or os.environ.get("GEMINI_API_KEY") or ""
                
                if active_key.startswith("gsk_"):
                    # Call Groq API via standard HTTP POST request
                    url = "https://api.groq.com/openai/v1/chat/completions"
                    headers = {
                        "Authorization": f"Bearer {active_key}",
                        "Content-Type": "application/json"
                    }
                    
                    messages = [{"role": "system", "content": system_prompt}]
                    for turn in st.session_state.conversation_history:
                        role = "user" if turn["role"] == "user" else "assistant"
                        messages.append({"role": role, "content": turn["content"]})
                        
                    payload = {
                        "model": "llama-3.3-70b-versatile",
                        "messages": messages,
                        "temperature": 0.2,
                        "max_tokens": 150
                    }
                    
                    response = requests.post(url, headers=headers, json=payload, timeout=10)
                    if response.status_code == 200:
                        agent_response = response.json()["choices"][0]["message"]["content"].strip()
                    else:
                        raise Exception(f"Groq API Error {response.status_code}: {response.text}")
                else:
                    # Call Gemini API
                    genai.configure(api_key=active_key)
                    model = genai.GenerativeModel("gemini-1.5-flash")
                    full_prompt = system_prompt + "\n\n"
                    for turn in st.session_state.conversation_history:
                        full_prompt += f"{turn['role'].upper()}: {turn['content']}\n"
                    full_prompt += "AGENT:"
                    response = model.generate_content(full_prompt)
                    agent_response = response.text.strip()
            except Exception as e:
                agent_response = f"I understand. However, we need to discuss resolving your outstanding debt today. [Error: {e}]"
                
        # Prepend recovery line if user diverted
        if has_diversion and recovery_prefix:
            agent_response = f"{recovery_prefix} {agent_response}"
            
        st.session_state.conversation_history.append({"role": "agent", "content": agent_response})
        st.session_state.chat_log.append({"sender": "agent", "text": agent_response})
        
        # 6. Step 8. Update transitions
        previous_phase = st.session_state.state.call_phase
        st.session_state.state.call_phase = detect_transitions(st.session_state.state.call_phase, agent_response, st.session_state.state)
        
        transitions_fired = []
        if st.session_state.state.call_phase != previous_phase:
            transitions_fired.append(f"{previous_phase.name} -> {st.session_state.state.call_phase.name}")
            
        # 7. Step 9. Check escalation rules
        if st.session_state.state.patience_budget <= 0 or "manager" in user_input_lower or "supervisor" in user_input_lower:
            st.session_state.state.escalation_flag = True
            
        # Log the metrics
        end_time = time.time()
        latency_ms = int((end_time - start_time) * 1000)
        
        turn_data = {
            "turn": st.session_state.turn_count,
            "phase": st.session_state.state.call_phase.name,
            "goal": st.session_state.state.current_goal,
            "state_injected": system_prompt,
            "user_utterance": user_input,
            "llm_response": agent_response,
            "transitions_fired": transitions_fired,
            "latency_ms": latency_ms
        }
        
        log_turn(turn_data)
        
        # If terminal state, let the user know
        if st.session_state.state.call_phase in [CallPhase.CLOSE, CallPhase.ESCALATE]:
            st.warning(f"Call session concluded in terminal state: **{st.session_state.state.call_phase.name}**")
            
        st.rerun()

# Right Column: Real-time Structured State Inspector Panel
with col2:
    st.markdown('<div class="dashboard-panel">', unsafe_allow_html=True)
    st.markdown('<div class="state-title">📋 Live Call State Block</div>', unsafe_allow_html=True)
    
    # Phase Badge Styling
    phase = st.session_state.state.call_phase
    badge_bg = "#f43f5e" if phase == CallPhase.ESCALATE else ("#10b981" if phase in [CallPhase.CLOSE, CallPhase.CAPTURE] else "#6366f1")
    st.markdown(f'Phase: <span class="phase-badge" style="background: {badge_bg}; color: white;">{phase.name}</span>', unsafe_allow_html=True)
    st.write("")
    
    # Active Goal
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">🎯 Current Active Goal</div>
        <div class="metric-value" style="color: #38bdf8;">{st.session_state.state.current_goal}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Objection Counter
    objection_color = "#f43f5e" if st.session_state.state.objection_count > 3 else "#e2e8f0"
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">🚫 Objection Counter</div>
        <div class="metric-value" style="color: {objection_color};">{st.session_state.state.objection_count} / 6</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Diversion Counter
    diversion_color = "#f59e0b" if st.session_state.state.diversion_count > 0 else "#e2e8f0"
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">🔀 Diversion Counter</div>
        <div class="metric-value" style="color: {diversion_color};">{st.session_state.state.diversion_count}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Patience Budget
    patience = st.session_state.state.patience_budget
    patience_color = "#10b981" if patience >= 3 else ("#f59e0b" if patience >= 1 else "#f43f5e")
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">⏳ Patience Budget</div>
        <div class="metric-value" style="color: {patience_color};">{patience} / 5</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Escalation Flag
    esc_color = "#f43f5e" if st.session_state.state.escalation_flag else "#64748b"
    esc_text = "TRIGGERED" if st.session_state.state.escalation_flag else "INACTIVE"
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">🚨 Escalation Status</div>
        <div class="metric-value" style="color: {esc_color};">{esc_text}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Confirmed Data
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-title">💾 Confirmed Data (JSON)</div>
        <pre style="margin-top:8px; color:#a7f3d0; font-size:12px;">{json.dumps(st.session_state.state.confirmed_data, indent=2)}</pre>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

    # Injected State prompt block view
    with st.expander("🔍 View Serialized State Injector Prompt Block"):
        st.code(inject_state(st.session_state.state))
