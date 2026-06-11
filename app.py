import streamlit as st
import time
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarizer import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions
from core.rag_engine import build_rag_chain, ask_question
from utils.report_generator import generate_pdf_report, generate_markdown_report

# ─── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Video Assistant",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Root Variables ── */
:root {
    --bg: #09090e;
    --surface: rgba(18, 18, 29, 0.7);
    --surface-2: rgba(26, 26, 41, 0.85);
    --border: rgba(255, 255, 255, 0.08);
    --accent: #6366f1;
    --accent-glow: #818cf8;
    --accent-gradient: linear-gradient(135deg, #6366f1 0%, #a855f7 100%);
    --accent-2: #06b6d4;
    --text: #f3f4f6;
    --text-muted: #9ca3af;
    --success: #10b981;
    --warning: #f59e0b;
    --danger: #ef4444;
}

/* ── Global Reset ── */
html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
    background-color: var(--bg) !important;
    color: var(--text) !important;
}

.stApp {
    background: var(--bg) !important;
}

/* Animated grid background */
.stApp::before {
    content: '';
    position: fixed;
    top: 0; left: 0;
    width: 100%; height: 100%;
    background-image:
        linear-gradient(rgba(99, 102, 241, 0.025) 1px, transparent 1px),
        linear-gradient(90deg, rgba(99, 102, 241, 0.025) 1px, transparent 1px);
    background-size: 50px 50px;
    pointer-events: none;
    z-index: 0;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: rgba(10, 10, 15, 0.9) !important;
    border-right: 1px solid var(--border) !important;
    backdrop-filter: blur(20px);
}

[data-testid="stSidebar"] * {
    color: var(--text) !important;
}

/* ── Headings ── */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Outfit', sans-serif !important;
    color: var(--text) !important;
    font-weight: 700 !important;
}

/* ── Hero Title ── */
.hero-title {
    font-family: 'Outfit', sans-serif;
    font-size: clamp(2.2rem, 6vw, 3.8rem);
    font-weight: 800;
    line-height: 1.1;
    margin: 0;
    background: linear-gradient(135deg, #ffffff 0%, var(--accent-glow) 50%, var(--accent-2) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    text-shadow: 0 0 40px rgba(99, 102, 241, 0.15);
}

.hero-sub {
    font-family: 'Outfit', sans-serif;
    font-size: 0.8rem;
    color: var(--text-muted);
    letter-spacing: 0.25em;
    text-transform: uppercase;
    margin-top: 0.5rem;
    font-weight: 600;
}

/* ── Cards ── */
.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.75rem;
    margin-bottom: 1.25rem;
    position: relative;
    overflow: hidden;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    backdrop-filter: blur(12px);
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
}

.card:hover {
    border-color: var(--accent) !important;
    transform: translateY(-3px);
    box-shadow: 0 16px 40px rgba(99, 102, 241, 0.2), 0 0 20px rgba(6, 182, 212, 0.1) !important;
}

.card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 4px; height: 100%;
    background: var(--accent-gradient);
}

.card-title {
    font-family: 'Outfit', sans-serif;
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--accent-glow);
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

.card-content {
    font-size: 0.95rem;
    line-height: 1.75;
    color: var(--text);
}

/* ── Metric Cards ── */
.metric-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.25rem;
    text-align: center;
    backdrop-filter: blur(12px);
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.metric-card:hover {
    border-color: var(--accent-2) !important;
    transform: translateY(-3px);
    box-shadow: 0 12px 30px rgba(6, 182, 212, 0.2) !important;
}

.metric-val {
    font-family: 'Outfit', sans-serif;
    font-size: 2rem;
    font-weight: 700;
    color: var(--accent-glow);
    text-shadow: 0 0 10px rgba(129, 140, 248, 0.2);
}

.metric-lbl {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--text-muted);
    margin-top: 0.35rem;
}

/* ── Tabs Customization ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: transparent;
    border-bottom: 1px solid var(--border);
    margin-bottom: 1.5rem;
}

.stTabs [data-baseweb="tab"] {
    height: 44px;
    white-space: pre-wrap;
    background-color: rgba(18, 18, 29, 0.3) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px 8px 0px 0px !important;
    color: var(--text-muted) !important;
    font-family: 'Outfit', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    padding: 0px 20px !important;
    transition: all 0.2s ease !important;
}

.stTabs [data-baseweb="tab"]:hover {
    color: var(--text) !important;
    border-color: var(--accent) !important;
    background-color: rgba(99, 102, 241, 0.05) !important;
}

.stTabs [aria-selected="true"] {
    background-color: rgba(99, 102, 241, 0.1) !important;
    border-color: var(--accent) !important;
    color: var(--accent-glow) !important;
}

/* ── Accent Badge ── */
.badge {
    display: inline-block;
    padding: 0.25rem 0.65rem;
    border-radius: 6px;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}

.badge-purple { background: rgba(99, 102, 241, 0.15); color: var(--accent-glow); border: 1px solid rgba(99, 102, 241, 0.3); }
.badge-cyan   { background: rgba(6, 182, 212, 0.15); color: var(--accent-2); border: 1px solid rgba(6, 182, 212, 0.3); }
.badge-green  { background: rgba(16, 185, 129, 0.15); color: var(--success); border: 1px solid rgba(16, 185, 129, 0.3); }

/* ── Input & Buttons ── */
.stTextInput > div > div > input {
    background: rgba(255, 255, 255, 0.03) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    padding: 0.4rem 0.8rem !important;
    font-size: 0.9rem !important;
    transition: all 0.2s ease !important;
}

.stSelectbox > div > div {
    background: rgba(255, 255, 255, 0.03) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 0.9rem !important;
    transition: all 0.2s ease !important;
}

.stTextInput > div > div > input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2) !important;
    background: rgba(255, 255, 255, 0.05) !important;
}

.stButton > button, .stDownloadButton > button {
    background: var(--accent-gradient) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Outfit', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.9rem !important;
    letter-spacing: 0.05em !important;
    padding: 0.6rem 1.5rem !important;
    transition: all 0.25s ease !important;
    text-transform: uppercase !important;
    box-shadow: 0 4px 12px rgba(99, 102, 241, 0.2) !important;
    width: 100%;
}

.stButton > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(99, 102, 241, 0.4) !important;
    background: linear-gradient(135deg, var(--accent-glow), var(--accent)) !important;
}

/* Secondary button */
.stButton > button[kind="secondary"] {
    background: rgba(255, 255, 255, 0.03) !important;
    border: 1px solid var(--border) !important;
    color: var(--text-muted) !important;
    box-shadow: none !important;
}
.stButton > button[kind="secondary"]:hover {
    background: rgba(255, 255, 255, 0.08) !important;
    color: var(--text) !important;
}

/* ── Progress / Status ── */
.status-bar {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.8rem 1.1rem;
    background: rgba(26, 26, 37, 0.6);
    border-radius: 10px;
    margin: 0.5rem 0;
    border: 1px solid var(--border);
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 0.85rem;
    transition: all 0.2s ease;
}

.status-bar:hover {
    border-color: var(--accent);
}

.status-dot {
    width: 10px; height: 10px;
    border-radius: 50%;
    flex-shrink: 0;
}

.dot-active   { background: var(--accent-glow); box-shadow: 0 0 12px var(--accent-glow); animation: pulse 1.5s infinite; }
.dot-done     { background: var(--success); box-shadow: 0 0 10px var(--success); }
.dot-pending  { background: var(--border); }

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50%       { opacity: 0.4; }
}

/* ── Chat ── */
.chat-container {
    background: rgba(18, 18, 29, 0.4);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.5rem;
    max-height: 480px;
    overflow-y: auto;
    margin-bottom: 1.5rem;
    backdrop-filter: blur(8px);
}

.chat-msg {
    margin-bottom: 1.25rem;
    display: flex;
    flex-direction: column;
    gap: 0.3rem;
}

.chat-label {
    font-family: 'Outfit', sans-serif;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
}

.chat-bubble {
    display: inline-block;
    padding: 0.8rem 1.2rem;
    border-radius: 14px;
    font-size: 0.9rem;
    line-height: 1.6;
    max-width: 80%;
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.user-label  { color: var(--accent-glow); }
.bot-label   { color: var(--accent-2); }

.user-bubble {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(168, 85, 247, 0.2) 100%);
    border: 1px solid rgba(99, 102, 241, 0.3);
    align-self: flex-end;
    border-bottom-right-radius: 4px;
}
.bot-bubble  {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    align-self: flex-start;
    border-bottom-left-radius: 4px;
}

/* ── Divider ── */
hr {
    border: none !important;
    border-top: 1px solid var(--border) !important;
    margin: 1.5rem 0 !important;
}

/* ── Transcript box ── */
.transcript-box {
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.5rem;
    font-size: 0.9rem;
    line-height: 1.8;
    max-height: 450px;
    overflow-y: auto;
    color: var(--text);
    white-space: pre-wrap;
    word-break: break-word;
    backdrop-filter: blur(8px);
}

/* ── Empty & Landing State ── */
.empty-state-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 5rem 2rem;
    text-align: center;
    background: rgba(18, 18, 29, 0.3);
    border: 1px solid var(--border);
    border-radius: 16px;
    backdrop-filter: blur(12px);
    margin-top: 2rem;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
}
.empty-state-icon {
    font-size: 4.5rem;
    margin-bottom: 1.5rem;
    animation: float 4s ease-in-out infinite;
}
.empty-state-title {
    font-family: 'Outfit', sans-serif !important;
    font-size: 1.8rem;
    font-weight: 700;
    color: var(--text) !important;
    margin-bottom: 0.75rem;
}
.empty-state-text {
    color: var(--text-muted);
    font-size: 0.95rem;
    max-width: 420px;
    line-height: 1.7;
    margin-bottom: 2rem;
}
.features-badge-row {
    display: flex;
    gap: 1rem;
    flex-wrap: wrap;
    justify-content: center;
}
@keyframes float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-10px); }
}

/* ── Stale Streamlit elements ── */
.stProgress > div > div > div { background: var(--accent) !important; }
.stSpinner > div { border-top-color: var(--accent) !important; }
[data-testid="stMarkdownContainer"] p { color: var(--text) !important; }
label { color: var(--text-muted) !important; font-size: 0.8rem !important; }

/* scrollbar */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}
::-webkit-scrollbar-track {
    background: rgba(18, 18, 29, 0.4) !important;
    border-radius: 8px;
}
::-webkit-scrollbar-thumb {
    background: linear-gradient(135deg, var(--accent) 0%, var(--accent-2) 100%) !important;
    border-radius: 8px;
    border: 2px solid #09090e;
}
::-webkit-scrollbar-thumb:hover {
    background: var(--accent-glow) !important;
}

/* Firefox scrollbar support */
* {
    scrollbar-width: thin;
    scrollbar-color: var(--accent) rgba(18, 18, 29, 0.4);
}
</style>
""", unsafe_allow_html=True)

# ─── Session State Init ──────────────────────────────────────────────────────────
for key, default in {
    "result": None,
    "chat_history": [],
    "processing": False,
    "pipeline_done": False,
    "pipeline_steps": {},
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ─── Helpers ────────────────────────────────────────────────────────────────────
def step_status(steps: dict, key: str) -> str:
    s = steps.get(key, "pending")
    if s == "active":  return "dot-active"
    if s == "done":    return "dot-done"
    return "dot-pending"

def render_step_bar(label: str, key: str, icon: str):
    css = step_status(st.session_state.pipeline_steps, key)
    st.markdown(f"""
    <div class="status-bar">
        <div class="status-dot {css}"></div>
        <span>{icon} {label}</span>
    </div>""", unsafe_allow_html=True)

def count_items(text: str) -> int:
    if not text:
        return 0
    lines = text.split("\n")
    count = 0
    for line in lines:
        line_strip = line.strip()
        if line_strip.startswith("-") or line_strip.startswith("*") or (line_strip and line_strip[0].isdigit() and line_strip.split(".")[0].isdigit()):
            count += 1
    return count

# ─── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="hero-title" style="font-size:1.6rem">🎬 AI<br>Video</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Meeting Intelligence</div>', unsafe_allow_html=True)
    st.markdown("---")

    st.markdown('<span class="badge badge-purple">Input</span>', unsafe_allow_html=True)
    source = st.text_input("YouTube URL or File Path", placeholder="https://youtube.com/watch?v=... or /path/to/file.mp4")

    language = st.selectbox("Language", ["english", "hinglish"], index=0)

    run_btn = st.button("⚡  Analyse", use_container_width=True)

    if st.session_state.pipeline_done:
        st.markdown("---")
        st.markdown('<span class="badge badge-green">Pipeline Status</span>', unsafe_allow_html=True)
        for step, icon, label in [
            ("audio",      "🔊", "Audio Processing"),
            ("transcript", "📝", "Transcription"),
            ("title",      "🏷️", "Title Generation"),
            ("summary",    "📋", "Summarisation"),
            ("extract",    "🔍", "Extraction"),
            ("rag",        "🧠", "RAG Engine"),
        ]:
            render_step_bar(label, step, icon)

# ─── Main Area ──────────────────────────────────────────────────────────────────
st.markdown('<div class="hero-title">AI Video Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">Transcribe · Summarise · Chat with your meetings</div>', unsafe_allow_html=True)
st.markdown("---")

# ── Run Pipeline ────────────────────────────────────────────────────────────────
if run_btn:
    if not source.strip():
        st.error("Please enter a YouTube URL or file path.")
    else:
        st.session_state.pipeline_done = False
        st.session_state.result = None
        st.session_state.chat_history = []
        st.session_state.pipeline_steps = {}

        progress_placeholder = st.empty()

        def update_step(key, state):
            st.session_state.pipeline_steps[key] = state

        try:
            with progress_placeholder.container():
                st.info("⚙️ Pipeline running — see sidebar for live status…")

            update_step("audio", "active")
            chunks = process_input(source)
            update_step("audio", "done")

            update_step("transcript", "active")
            transcript = transcribe_all(chunks, language)
            update_step("transcript", "done")

            update_step("title", "active")
            title = generate_title(transcript)
            update_step("title", "done")

            update_step("summary", "active")
            summary = summarize(transcript)
            update_step("summary", "done")

            update_step("extract", "active")
            action_items  = extract_action_items(transcript)
            decisions     = extract_key_decisions(transcript)
            questions     = extract_questions(transcript)
            update_step("extract", "done")

            update_step("rag", "active")
            rag_chain = build_rag_chain(transcript)
            update_step("rag", "done")

            st.session_state.result = {
                "title": title,
                "transcript": transcript,
                "summary": summary,
                "action_items": action_items,
                "key_decisions": decisions,
                "open_questions": questions,
                "rag_chain": rag_chain,
            }
            st.session_state.pipeline_done = True
            progress_placeholder.success("✅ Analysis complete!")
            time.sleep(0.5)
            progress_placeholder.empty()
            st.rerun()

        except Exception as e:
            for k in ["audio","transcript","title","summary","extract","rag"]:
                if st.session_state.pipeline_steps.get(k) == "active":
                    st.session_state.pipeline_steps[k] = "pending"
            progress_placeholder.error(f"❌ Error: {e}")

# ── Results ──────────────────────────────────────────────────────────────────────
if st.session_state.result:
    r = st.session_state.result

    # Title banner
    st.markdown(f"""
    <div class="card">
        <div class="card-title">📌 Session Title</div>
        <div style="font-family:'Outfit',sans-serif;font-size:1.6rem;font-weight:700;color:var(--text)">
            {r['title']}
        </div>
    </div>""", unsafe_allow_html=True)

    # Metrics / KPIs
    metric_cols = st.columns(4, gap="medium")
    with metric_cols[0]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-val">{len(r['transcript'].split())}</div>
            <div class="metric-lbl">Total Words</div>
        </div>""", unsafe_allow_html=True)
    with metric_cols[1]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-val">{count_items(r['action_items'])}</div>
            <div class="metric-lbl">Action Items</div>
        </div>""", unsafe_allow_html=True)
    with metric_cols[2]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-val">{count_items(r['key_decisions'])}</div>
            <div class="metric-lbl">Decisions Made</div>
        </div>""", unsafe_allow_html=True)
    with metric_cols[3]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-val">{count_items(r['open_questions'])}</div>
            <div class="metric-lbl">Open Questions</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Tabs definition
    tab_summary, tab_insights, tab_chat, tab_transcript = st.tabs([
        "📋 Overview & Summary",
        "🔑 Actions & Decisions",
        "💬 Ask Assistant",
        "📝 Full Transcript"
    ])

    with tab_summary:
        st.markdown(f"""
        <div class="card">
            <div class="card-title">📋 Executive Summary</div>
            <div class="card-content" style="font-size: 1rem;">{r['summary']}</div>
        </div>""", unsafe_allow_html=True)
        
        # Download Report Section
        st.markdown('<div style="font-family:\'Outfit\',sans-serif;font-size:1.1rem;font-weight:700;margin-top:2rem;margin-bottom:1rem">📥 Download Report</div>', unsafe_allow_html=True)
        dl_col1, dl_col2 = st.columns(2, gap="medium")
        
        with st.spinner("Generating exportable reports..."):
            pdf_data = generate_pdf_report(
                title=r['title'],
                summary=r['summary'],
                action_items=r['action_items'],
                key_decisions=r['key_decisions'],
                open_questions=r['open_questions']
            )
            md_data = generate_markdown_report(
                title=r['title'],
                summary=r['summary'],
                action_items=r['action_items'],
                key_decisions=r['key_decisions'],
                open_questions=r['open_questions']
            )
            
        file_basename = r['title'].lower().replace(" ", "_").replace(":", "").replace("/", "")
        with dl_col1:
            st.download_button(
                label="📄 Download PDF Report",
                data=pdf_data,
                file_name=f"{file_basename}_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        with dl_col2:
            st.download_button(
                label="✍️ Download Markdown Report",
                data=md_data.encode('utf-8'),
                file_name=f"{file_basename}_report.md",
                mime="text/markdown",
                use_container_width=True
            )

    with tab_insights:
        c1, c2, c3 = st.columns(3, gap="medium")
        with c1:
            st.markdown(f"""
            <div class="card">
                <div class="card-title">✅ Action Items</div>
                <div class="card-content">{r['action_items']}</div>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class="card">
                <div class="card-title">🔑 Key Decisions</div>
                <div class="card-content">{r['key_decisions']}</div>
            </div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""
            <div class="card">
                <div class="card-title">❓ Open Questions</div>
                <div class="card-content">{r['open_questions']}</div>
            </div>""", unsafe_allow_html=True)

    with tab_chat:
        st.markdown('<div style="font-family:\'Outfit\',sans-serif;font-size:1.2rem;font-weight:700;margin-bottom:1rem">💬 Interactive Chat Assistant</div>', unsafe_allow_html=True)
        
        # Chat history display
        if st.session_state.chat_history:
            chat_html = '<div class="chat-container">'
            for msg in st.session_state.chat_history:
                if msg["role"] == "user":
                    chat_html += f"""
                    <div class="chat-msg" style="align-items:flex-end">
                        <span class="chat-label user-label">You</span>
                        <div class="chat-bubble user-bubble">{msg['content']}</div>
                    </div>"""
                else:
                    chat_html += f"""
                    <div class="chat-msg" style="align-items:flex-start">
                        <span class="chat-label bot-label">🤖 Assistant</span>
                        <div class="chat-bubble bot-bubble">{msg['content']}</div>
                    </div>"""
            chat_html += '</div>'
            st.markdown(chat_html, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="card" style="text-align:center;padding:2.5rem;display:flex;flex-direction:column;align-items:center;">
                <div style="font-size:2.5rem;margin-bottom:0.75rem">💬</div>
                <div style="font-family:'Outfit',sans-serif;font-weight:600;font-size:1rem;margin-bottom:0.25rem">Ask anything about your meeting</div>
                <div style="color:var(--text-muted);font-size:0.85rem">The assistant has access to the full transcript context.</div>
            </div>""", unsafe_allow_html=True)

        # Chat input
        chat_col1, chat_col2 = st.columns([5, 1], gap="small")
        with chat_col1:
            user_input = st.text_input("Your question", placeholder="Ask a question about the meeting details...", label_visibility="collapsed")
        with chat_col2:
            send_btn = st.button("Send", use_container_width=True)

        if send_btn and user_input.strip():
            with st.spinner("Thinking…"):
                answer = ask_question(r["rag_chain"], user_input.strip())
            st.session_state.chat_history.append({"role": "user",      "content": user_input.strip()})
            st.session_state.chat_history.append({"role": "assistant", "content": answer})
            st.rerun()

        if st.session_state.chat_history:
            st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
            if st.button("🗑️ Clear Chat History", type="secondary"):
                st.session_state.chat_history = []
                st.rerun()

    with tab_transcript:
        st.markdown('<div style="font-family:\'Outfit\',sans-serif;font-size:1.2rem;font-weight:700;margin-bottom:1rem">📝 Full Meeting Transcript</div>', unsafe_allow_html=True)
        search_query = st.text_input("Search in transcript...", placeholder="Type keywords to search & highlight...", label_visibility="collapsed")
        
        st.markdown("<div style='margin-top: 1rem;'></div>", unsafe_allow_html=True)
        if search_query.strip():
            highlighted = r['transcript']
            q = search_query.strip()
            # Simple case-insensitive highlight
            import re
            def repl(m):
                return f'<mark style="background: rgba(99, 102, 241, 0.4); color: white; padding: 2px 4px; border-radius: 4px; font-weight: 600;">{m.group(0)}</mark>'
            highlighted = re.sub(re.escape(q), repl, highlighted, flags=re.IGNORECASE)
            st.markdown(f'<div class="transcript-box">{highlighted}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="transcript-box">{r["transcript"]}</div>', unsafe_allow_html=True)

else:
    # Empty state
    st.markdown("""
    <div class="empty-state-container">
        <div class="empty-state-icon">🎬</div>
        <h2 class="empty-state-title">Ready to Analyse</h2>
        <p class="empty-state-text">
            Paste a YouTube URL or local file path in the sidebar, choose your language, and hit <strong>Analyse</strong> to get started.
        </p>
        <div class="features-badge-row">
            <span class="badge badge-purple">Transcription</span>
            <span class="badge badge-cyan">Summarisation</span>
            <span class="badge badge-green">RAG Chat</span>
        </div>
    </div>""", unsafe_allow_html=True)