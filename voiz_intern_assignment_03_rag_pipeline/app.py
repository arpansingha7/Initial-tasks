import os
import streamlit as st
from dotenv import load_dotenv

# Set page configuration to wide layout with premium tab title
st.set_page_config(
    page_title="VOIZ Agentic RAG Control Panel",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Ensure root directory is on path to import RAG pipeline
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.rag_pipeline import run_rag_pipeline

load_dotenv()

# Inject premium custom CSS for glassmorphism, custom typography (Outfit), and harmony styling
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

/* Main layout overrides */
html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif;
}

/* Custom dark gradient background */
.stApp {
    background: linear-gradient(135deg, #070b13 0%, #0d1527 100%);
    color: #e2e8f0;
}

/* Header style */
.main-header {
    background: linear-gradient(90deg, #3b82f6 0%, #8b5cf6 50%, #ec4899 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 700;
    font-size: 2.6rem;
    margin-bottom: 5px;
    letter-spacing: -1px;
}

.sub-header {
    color: #94a3b8;
    font-size: 1.1rem;
    margin-bottom: 25px;
    font-weight: 300;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background: rgba(13, 21, 39, 0.8) !important;
    border-right: 1px solid rgba(255, 255, 255, 0.05) !important;
    backdrop-filter: blur(10px);
}

/* Glassmorphic card styling */
.glass-card {
    background: rgba(22, 35, 60, 0.4);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 15px;
    backdrop-filter: blur(8px);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
}

/* Response panel styling */
.response-container {
    background: rgba(15, 23, 42, 0.6);
    border: 1px solid rgba(59, 130, 246, 0.2);
    border-radius: 12px;
    padding: 25px;
    margin-top: 10px;
    box-shadow: 0 0 25px rgba(59, 130, 246, 0.05);
}

/* Citations grid cards */
.citation-card {
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 15px;
    margin-bottom: 10px;
    transition: all 0.2s ease-in-out;
}

.citation-card:hover {
    border-color: rgba(59, 130, 246, 0.4);
    transform: translateY(-2px);
}

/* Badge values */
.score-badge {
    background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
    color: #ffffff;
    font-size: 0.8rem;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 20px;
    float: right;
}

.doc-tag {
    color: #38bdf8;
    font-weight: 600;
    font-size: 0.9rem;
    display: inline-flex;
    align-items: center;
    gap: 5px;
}

/* Glowing Faithfulness statuses */
.status-faithful {
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.3);
    border-radius: 8px;
    padding: 12px 18px;
    color: #34d399;
    font-weight: 600;
    margin-bottom: 15px;
    box-shadow: 0 0 15px rgba(16, 185, 129, 0.08);
    display: flex;
    align-items: center;
    gap: 8px;
}

.status-hallucinated {
    background: rgba(239, 68, 68, 0.1);
    border: 1px solid rgba(239, 68, 68, 0.3);
    border-radius: 8px;
    padding: 12px 18px;
    color: #f87171;
    font-weight: 600;
    margin-bottom: 15px;
    box-shadow: 0 0 15px rgba(239, 68, 68, 0.08);
}
</style>
""", unsafe_allow_html=True)

# ----------------- SIDEBAR PANEL (SETTINGS) -----------------
with st.sidebar:
    st.image("https://img.icons8.com/color/96/shield.png", width=60)
    st.markdown("<h2 style='margin-top:0px; font-weight:600;'>VOIZ Command</h2>", unsafe_allow_html=True)
    st.markdown("---")
    
    # 1. Multi-Tenant Selection
    st.markdown("### 🏢 Multi-Tenant Routing")
    client_selection = st.selectbox(
        "Active Tenant Collection",
        ["Client A (Core Knowledge Base)", "Client B (Isolated Auto-Loan Policy)"],
        index=0
    )
    client_id = "client_A" if "Client A" in client_selection else "client_B"
    
    st.markdown("---")
    
    # 2. API Key Diagnostics
    st.markdown("### 🔑 API Access Tokens")
    groq_key = os.environ.get("GROQ_API_KEY", "")
    gemini_key = os.environ.get("GEMINI_API_KEY", "")
    
    if groq_key and not groq_key.startswith("YOUR_"):
        st.success("Groq Llama 3: ACTIVE")
    else:
        st.warning("Groq Llama 3: MOCK FALLBACK")
        
    if gemini_key and not gemini_key.startswith("YOUR_"):
        st.success("Gemini Flash: ACTIVE")
    else:
        st.warning("Gemini Flash: MOCK FALLBACK")
        
    st.markdown("---")
    
    # 3. Quick-Sample Questions
    st.markdown("### 💡 Recommended Sample Queries")
    st.info("Click a question to test Grounding, Refusals, or Hallucination flags:")
    
    samples = [
        "What are the DPD buckets for collections?",
        "What is the late fee flat rate for Bucket 0?",
        "Can I pay using Google Pay or PhonePe?",
        "What is the standard processing fee for Tier C?",
        "Can I call a borrower's employer?",
        "What is the standard processing fee for Tier E?",
        "Can I pay using Bitcoin?",
        "I am in Bucket 1. Can we settle for a 50% waiver?"
    ]
    
    for sample in samples:
        if st.button(sample, key=sample, use_container_width=True):
            st.session_state["query_input"] = sample

# ----------------- MAIN LAYOUT -----------------

# Page Headers
st.markdown("<div class='main-header'>VOIZ Agentic RAG Pipeline</div>", unsafe_allow_html=True)
st.markdown("<div class='sub-header'>Secure Knowledge Layer & Real-time Compliance Faithfulness Audit</div>", unsafe_allow_html=True)

# Define columns: Left = Input/Chat, Right = Dashboard
col1, col2 = st.columns([1, 1], gap="large")

# Manage query input state
if "query_input" not in st.session_state:
    st.session_state["query_input"] = ""

# Handle query execution
query = ""
with col1:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.markdown("<h3 style='margin-top:0px;'>💬 Ask the Knowledge Base</h3>", unsafe_allow_html=True)
    
    query = st.text_input(
        "Enter borrower query or support question:",
        value=st.session_state["query_input"],
        placeholder="Type here (e.g. What is the verification protocol for DOB?)...",
        key="query_text_box"
    )
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Reset helper sessions
    if query != st.session_state["query_input"]:
        st.session_state["query_input"] = query

# Execute RAG Pipeline when query is supplied
if query:
    with st.spinner("Retrieving facts, generating grounded answer, and auditing faithfulness..."):
        result = run_rag_pipeline(query, client_id, top_k=3)
        
    with col1:
        st.markdown("<div class='response-container'>", unsafe_allow_html=True)
        st.markdown("<h4 style='color:#3b82f6; margin-top:0px; font-weight:600;'>VOIZ Agent Response:</h4>", unsafe_allow_html=True)
        st.write(result["response"])
        st.markdown("</div>", unsafe_allow_html=True)
        
    # ----------------- RIGHT COLUMN (GROUNDING AUDIT DASHBOARD) -----------------
    with col2:
        st.markdown("<h3 style='margin-top:0px;'>🛡️ Compliance & Attribution Dashboard</h3>", unsafe_allow_html=True)
        
        # 1. Faithfulness Score / Judge Indicator
        hallucinated = result["hallucinated"]
        flagged_claims = result["flagged_claims"]
        
        if not hallucinated:
            st.markdown("""
            <div class='status-faithful'>
                <span>🛡️ <b>FAITHFUL & GROUNDED (PASS)</b></span>
                <span style='margin-left:auto; font-size:0.9rem; font-weight:normal; color:#a7f3d0;'>Faithfulness score: 1.00</span>
            </div>
            """, unsafe_allow_html=True)
            st.info("All claims made in the generated response are successfully verified and grounded in the retrieved knowledge base chunks.")
        else:
            st.markdown(f"""
            <div class='status-hallucinated'>
                <span style='font-size:1.1rem;'>⚠️ <b>COMPLIANCE ALERT: HALLUCINATION DETECTED</b></span>
                <div style='margin-top:8px; font-weight:normal; font-size:0.95rem; color:#fca5a5;'>
                    The hallucination judge has flagged the following unsupported claims:
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            for claim in flagged_claims:
                st.markdown(f"<li style='color:#f87171; font-size:0.95rem;'>*\"{claim}\"*</li>", unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            
        # 2. Source Attribution Grid (Top 3 Chunks)
        st.markdown("#### 📄 Grounding Source Attribution")
        
        chunks = result["retrieved_chunks"]
        if not chunks:
            st.warning("Zero reference chunks retrieved. Response generated without context.")
        else:
            for idx, chunk in enumerate(chunks, 1):
                doc_name = chunk["source_doc"]
                # Determine beautiful document tag icons
                doc_icon = "📝"
                if doc_name.endswith(".pdf"):
                    doc_icon = "📕"
                elif doc_name.endswith(".docx"):
                    doc_icon = "📘"
                    
                st.markdown(f"""
                <div class='citation-card'>
                    <span class='score-badge'>Cosine Sim: {chunk['score']:.4f}</span>
                    <div class='doc-tag'>{doc_icon} {doc_name} (Chunk #{idx})</div>
                    <div style='color:#94a3b8; font-size:0.85rem; margin-top:3px; margin-bottom:8px;'>
                        Page Reference: Page {chunk['page_number']} | Location: local storage
                    </div>
                    <div style='background:rgba(0,0,0,0.2); border-left:3px solid #3b82f6; padding:8px 12px; font-size:0.9rem; color:#cbd5e1; font-style:italic;'>
                        "{chunk['text'][:180]}..."
                    </div>
                </div>
                """, unsafe_allow_html=True)

else:
    with col2:
        st.markdown("<h3 style='margin-top:0px;'>🛡️ Compliance & Attribution Dashboard</h3>", unsafe_allow_html=True)
        st.info("Enter a question on the left or click a sample query to launch the real-time RAG compliance audit.")
        
        # Display aesthetic preview graphic when empty
        st.markdown("""
        <div style='text-align:center; padding:50px; opacity:0.15;'>
            <img src='https://img.icons8.com/color/144/shield.png' width='100'><br>
            <span style='font-size:1.1rem; font-weight:600;'>System Standing By</span>
        </div>
        """, unsafe_allow_html=True)
