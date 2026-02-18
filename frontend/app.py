import sys
import os
import time
import re
import streamlit as st
# the graphing library is optional; if it's missing we still want the app
# to start. fall back to a stub which displays a message later.
try:
    from streamlit_agraph import agraph, Node, Edge, Config  # type: ignore[import]
    HAS_AGRAPH = True
except ImportError:  # pragma: no cover - optional dependency
    HAS_AGRAPH = False
    # define no-op placeholders so references later don't crash
    def agraph(*args, **kwargs):
        st.warning("`streamlit_agraph` not installed; graph disabled.")
    class Node:
        def __init__(self, *args, **kwargs):
            pass
    class Edge:
        def __init__(self, *args, **kwargs):
            pass
    class Config:
        def __init__(self, *args, **kwargs):
            pass

# ---------------- BACKEND IMPORT ----------------
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.orchestrator import OrchestratorAgent

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Nexus OS",
    page_icon="🧠",
    layout="wide"
)

# ---------------- SESSION STATE ----------------
if "orchestrator" not in st.session_state:
    st.session_state.orchestrator = OrchestratorAgent()

if "result" not in st.session_state:
    st.session_state.result = ""

if "plan" not in st.session_state:
    st.session_state.plan = []

if "logs" not in st.session_state:
    st.session_state.logs = []

if "timings" not in st.session_state:
    st.session_state.timings = {}

if "latency" not in st.session_state:
    st.session_state.latency = 0.0

if "analysis" not in st.session_state:
    st.session_state.analysis = {}

if "tool_output" not in st.session_state:
    st.session_state.tool_output = ""

# theme state for light/dark toggle
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

# track application start time for uptime metric
if "start_time" not in st.session_state:
    st.session_state.start_time = time.time()

# simple toggle function

def _toggle_theme():
    st.session_state.dark_mode = not st.session_state.dark_mode
    st.experimental_rerun()

# ---------------- CSS ----------------
# compute theme colors based on session state
if st.session_state.get("dark_mode", True):
    accent = "#00ff9f"        # neon teal
    accent2 = "#00c6a1"       # softer secondary
    bg = "#0b0d17"            # deep navy
    card = "rgba(10,10,20,0.85)"  # darker card backdrop
    text = "#e0e0e0"          # light grey text
    textmuted = "#6a6a7a"     # muted grey
else:
    accent = "#005f73"
    accent2 = "#0a9396"
    bg = "#f4f4f8"
    card = "rgba(255,255,255,0.85)"
    text = "#0a0a0a"
    textmuted = "#555555"

st.markdown(f"""
<style>

@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600&family=Poppins:wght@300;500&display=swap');
@import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css');

:root {{
    --accent: {accent};
    --accent2: {accent2};
    --bg: {bg};
    --card-bg: {card};
    --text: {text};
    --text-muted: {textmuted};
}}

.stApp {{
    background: linear-gradient(135deg, #0b0d17, #101424);
    font-family: 'Montserrat', sans-serif;
    color: var(--text);
    transition: background 0.5s, color 0.5s;
}}

.header-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 30px;
    background: linear-gradient(90deg, var(--accent), var(--accent2));
    border-radius: 0 0 12px 12px;
    position: sticky;
    top: 0;
    z-index: 100;
    box-shadow: 0 2px 10px rgba(0,0,0,0.4);
}}
.header-bar .logo {{
    height: 44px;
    margin-right: 15px;
}}
.header-bar .header-title {{
    font-size: 34px;
    font-weight: 700;
    color: #fff;
}}
.header-bar .theme-toggle {{
    font-size: 20px;
    color: #fff;
    cursor: pointer;
    transition: transform 0.2s;
}}
.header-bar .theme-toggle:hover {{
    transform: scale(1.1);
}}
.header-status {{
    margin-left: auto;
    font-size: 14px;
    color: #fff;
    opacity: 0.8;
}}

.title {{
    font-size: 44px;
    font-weight: 700;
    color: var(--text);
}}

.subtitle {{
    color: var(--text-muted);
    margin-bottom: 18px;
}}

.metric-card, .card {{
    background: var(--card-bg);
    border: 1px solid rgba(255,255,255,0.1);
    padding: 18px;
    border-radius: 12px;
    margin-bottom: 14px;
    backdrop-filter: blur(10px);
    transition: transform 0.2s, box-shadow 0.2s, border-color 0.2s;
}}
.metric-card:hover, .card:hover {{
    transform: translateY(-3px);
    box-shadow: 0 8px 16px rgba(0,0,0,0.5);
    border-color: var(--accent2);
}}

.metric-value {{
    font-family: 'Poppins', sans-serif;
    font-size: 20px;
    color: var(--accent);
}}

.log-box, .result-box, .plan-box {{
    background: var(--card-bg);
    border: 1px solid rgba(255,255,255,0.1);
    padding: 18px;
    border-radius: 12px;
    overflow-y: auto;
    color: var(--text);
    font-family: 'Poppins', sans-serif;
}}
.result-box {{
    border-color: var(--accent);
}}
.plan-box {{
    max-height: 300px;
}}

/* input styling */
.stTextInput>div>div>input {{
    background: var(--card-bg) !important;
    color: var(--text) !important;
    border: none !important;
    padding: 14px !important;
    border-radius: 8px !important;
    width: 100%;
}}
.stButton>button {{
    background: var(--accent) !important;
    color: #000 !important;
    padding: 14px 24px !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    transition: background 0.3s, color 0.3s !important;
}}
.stButton>button:hover {{
    background: var(--accent2) !important;
    color: #fff !important;
}}

/* sidebar customization */
[data-testid="stSidebar"] {{
    background: var(--card-bg) !important;
    backdrop-filter: blur(10px);
    border-right: 1px solid rgba(255,255,255,0.1);
    color: var(--text) !important;
}}

/* custom scrollbar */
::-webkit-scrollbar {{
    width: 10px;
}}
::-webkit-scrollbar-track {{
    background: var(--bg);
}}
::-webkit-scrollbar-thumb {{
    background: var(--accent);
    border-radius: 5px;
}}

/* tab styles */
[role="tablist"] > button {{
    background: var(--card-bg) !important;
    color: var(--text) !important;
    border: none !important;
    margin-right: 6px !important;
    padding: 8px 16px !important;
    border-radius: 8px !important;
    transition: background 0.3s !important;
}}
[role="tablist"] > button[aria-selected="true"] {{
    background: var(--accent) !important;
    color: #fff !important;
}}

/* sidebar header and metrics */
.sidebar-header {{
    text-align:center;
    padding:6px 0;
    font-family:'Poppins',sans-serif;
    font-size:10px;
    color: var(--text-muted);
}}
.sidebar-header .version {{
    display:block;
    color: var(--accent);
    font-weight:600;
}}
.sidebar-header .accent {{
    color: var(--accent);
    font-weight:600;
}}
/* nav icons */
.nav-icons {{
    display:flex;
    flex-direction:column;
    align-items:center;
    gap:20px;
    padding:20px 0;
}}
.nav-icons i {{
    color: var(--accent);
    cursor:pointer;
}}
.nav-icons i:hover {{
    color: var(--accent2);
}}

/* profile card */
.profile-card {{
    display:flex;
    align-items:center;
    gap:10px;
    padding:12px 0;
}}
.profile-pic {{
    border-radius:50%;
    width:50px;
    height:50px;
    object-fit:cover;
    border:2px solid var(--accent);
}}
.profile-info {{
    display:flex;
    flex-direction:column;
    font-family:'Poppins',sans-serif;
}}
.profile-info .greeting {{
    font-size:12px;
    color: var(--text-muted);
}}
.profile-info .profile-name {{
    font-size:16px;
    color: var(--text);
    font-weight:600;
}}
.sidebar-metrics {{
    display:grid;
    grid-template-columns:1fr 1fr;
    gap:8px;
}}
.sidebar-metrics .metric-card {{
    padding:10px;
    font-size:14px;
}}

/* execution plan steps */
.plan-box .step {{
    display:flex;
    align-items:flex-start;
    margin-bottom:6px;
}}
.plan-box .step .icon {{
    color: var(--accent);
    margin-right:8px;
    margin-top:2px;
}}

/* mission output console style */
.result-box {{
    background: #031017;
    border: 1px solid var(--accent);
    color: #7cfc00;
    font-family: 'JetBrains Mono', monospace;
    padding:20px;
    border-radius:10px;
    height:500px;
    overflow-y:auto;
}}

/* mission input styling */
.mission-input textarea {{
    background: var(--card-bg) !important;
    color: var(--text) !important;
    border: 1px solid var(--accent) !important;
    border-radius:6px !important;
    padding:12px !important;
    font-size:16px !important;
}}

/* responsive tweaks */
@media (max-width: 768px) {{
    .header-bar {{ flex-direction: column; gap: 10px; }}
}}

</style>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
with st.sidebar:
    # vertical navigation icons
    
    # profile pane
    st.markdown("""
    <div class="profile-card">
      <img src="https://placehold.co/50x50?text=U" class="profile-pic" />
      <div class="profile-info">
        <div class="greeting">Good Morning,</div>
        <div class="profile-name">Operator</div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    # version and mode text smaller
    st.markdown('<div class="sidebar-header"><span class="version">v4.2.0-PROD Groq</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-header">MODE: <span class="accent">AUTONOMOUS</span></div>', unsafe_allow_html=True)

    st.markdown('### System Metrics')
    # metrics grid
    st.markdown(f"""
    <div class="sidebar-metrics">
      <div class="metric-card"><i class="fas fa-tachometer-alt"></i> Latency<br><span class="metric-value">{st.session_state.latency:.2f}s</span></div>
      <div class="metric-card"><i class="fas fa-database"></i> Memory Nodes<br><span class="metric-value">{st.session_state.orchestrator.memory.count}</span></div>
      <div class="metric-card"><i class="fas fa-clock"></i> Uptime<br><span class="metric-value">{int(time.time() - st.session_state.get('start_time', time.time()))//3600:02d}:{int(time.time() - st.session_state.get('start_time', time.time()))%3600//60:02d}:{int(time.time() - st.session_state.get('start_time', time.time()))%60:02d}</span></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('### Agent Swarm Monitor')
    if st.session_state.result:
        st.success('Orchestrator — COMPLETE')
        st.success('Memory — ACTIVE')
        st.success('Reasoning — COMPLETE')
        st.success('Execution — COMPLETE')
    elif st.session_state.logs:
        st.success('Orchestrator — ACTIVE')
        st.success('Memory — ACTIVE')
        st.info('Reasoning — RUNNING')
        st.info('Execution — RUNNING')
    else:
        st.success('Orchestrator — ONLINE')
        st.success('Memory — ONLINE')
        st.info('Reasoning — IDLE')
        st.info('Execution — IDLE')

    st.markdown('---')
    st.markdown('### Memory Metrics')
    # placeholder metrics
    st.write('Memory Reads: 14')
    st.write('Memory Writes: 1')
    st.write('Tasks Completed: 13')
    st.write('Tokens Streamed: 43.2k')

    st.markdown('---')
    st.markdown('### Session Controls')
    st.checkbox('Autonomous Mode', value=True)
    st.checkbox('Memory Persistence', value=True)

    st.markdown('### Reasoning Depth')
    rd = st.radio('', ['STANDARD', 'DEEP', 'RECURSIVE'], index=1)


# ---------------- HEADER ----------------
# build header with theme toggle aligned to the right
col_head, col_toggle = st.columns([8,2])
with col_head:
    st.markdown(f"""
<div class="header-bar">
    <img src="https://placehold.co/40x40?text=N" class="logo" />
    <span class="header-title">Nexus OS</span>
    <span class="header-status">LATENCY: {st.session_state.latency:.2f}s&nbsp;&nbsp;<span style='color:var(--accent)'>READY</span></span>
</div>
""", unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Autonomous Multi-Agent Intelligence System</div>', unsafe_allow_html=True)
with col_toggle:
    # button uses emoji to indicate light/dark
    if st.button("🌓", key="theme_btn"):
        _toggle_theme()

# ---------------- INPUT ----------------
# mission directive input area
st.markdown('<h2 class="title" style="margin-top:0;">AUTONOMOUS AGENT INTERFACE</h2>', unsafe_allow_html=True)
demo_tasks = [
    "Calculate 20 + 22 * 3",
    "Research quantum computing",
    "Compare Python vs Java for backend development",
    "Write a haiku about AI",
]

# card around input
st.markdown('<div class="card mission-input" style="padding:20px;margin-bottom:20px;">', unsafe_allow_html=True)
col_input, col_btn = st.columns([4,1])

with col_input:
    choice = st.selectbox("Example tasks", ["<custom>"] + demo_tasks, index=0)
    if choice != "<custom>":
        task = st.text_area(
            "Task",
            value=choice,
            height=80,
            label_visibility="collapsed"
        )
    else:
        task = st.text_area(
            "Task",
            placeholder="Issue mission directive to the agent swarm...",
            height=80,
            label_visibility="collapsed",
            key='mission_input'
        )

with col_btn:
    execute = st.button("🚀 EXECUTE MISSION", use_container_width=True)

st.markdown('</div>', unsafe_allow_html=True)

# ---------------- EXECUTION ----------------
if execute and task:

    st.session_state.logs = []
    st.session_state.result = ""
    st.session_state.plan = []
    st.session_state.timings = {}

    start_total = time.time()

    with st.spinner("Executing autonomous agents..."):

        t0 = time.time()
        analysis = st.session_state.orchestrator.analyze_task(task)
        t1 = time.time()

        st.session_state.analysis = analysis
        st.session_state.plan = analysis.get("execution_plan", [])

        st.session_state.timings["Analysis"] = t1 - t0

        t0 = time.time()
        memories = st.session_state.orchestrator.memory.retrieve(task)
        t1 = time.time()

        st.session_state.timings["Memory"] = t1 - t0

        t0 = time.time()
        result, tool_out, trace = st.session_state.orchestrator.execute_task_with_trace(task)
        t1 = time.time()

        st.session_state.timings["Reasoning"] = t1 - t0

        st.session_state.result = result
        st.session_state.tool_output = tool_out
        st.session_state.logs = trace

    end_total = time.time()

    st.session_state.timings["Total"] = end_total - start_total
    st.session_state.latency = end_total - start_total

# ---------------- PLAN + OUTPUT ----------------
# main content area without tabs: two columns
col_left, col_right = st.columns([1,2])

# left column: execution plan and memory inspector
with col_left:
    st.markdown("### EXECUTION PLAN")
    if st.session_state.plan:
        html = '<div class="plan-box">'
        for i, step in enumerate(st.session_state.plan):
            clean = re.sub(r'<[^>]+>', '', step)
            html += f"""
<div class="step">
  <span class="icon"><i class='fas fa-check-circle'></i></span>
  <div>{clean}</div>
</div>
"""
        html += "</div>"
        st.markdown(html, unsafe_allow_html=True)
    else:
        st.info("No execution yet.")

    st.markdown("### MEMORY RETRIEVAL INSPECTOR")
    memory_nodes = st.session_state.orchestrator.memory.texts
    if memory_nodes:
        html = '<div class="plan-box">'
        for i, mem in enumerate(reversed(memory_nodes[-5:])):
            clean = re.sub(r'<[^>]+>', '', mem)
            html += f"""
<div style="
padding:10px;
margin-bottom:8px;
border-left:3px solid var(--accent);
background:var(--card-bg);
border-radius:6px;
font-family:JetBrains Mono;
font-size:13px;
">

NODE {len(memory_nodes)-i}<br><br>

{clean[:300]}...

</div>
"""
        html += "</div>"
        st.markdown(html, unsafe_allow_html=True)
    else:
        st.info("No memory stored yet.")

# right column: mission output and logs
with col_right:
    st.markdown("### MISSION OUTPUT STREAM")
    if st.session_state.result:
        clean_result = re.sub(r'<[^>]+>', '', st.session_state.result)
        st.markdown(f"<div class='result-box'>{clean_result}</div>", unsafe_allow_html=True)
    else:
        st.info("Output will appear here.")

    if st.session_state.timings:
        st.markdown("### TIMINGS")
        html = '<div class="metric-card">'
        for k, v in st.session_state.timings.items():
            html += f"{k}: <span class='metric-value'>{v:.2f}s</span><br>"
        html += "</div>"
        st.markdown(html, unsafe_allow_html=True)

    st.markdown("### SYSTEM KERNEL LOGS")
    if st.session_state.logs:
        html = '<div class="log-box">'
        for log in st.session_state.logs:
            html += f"{log}<br>"
        html += "</div>"
        st.markdown(html, unsafe_allow_html=True)
    else:
        st.info("Trace will appear here.")
