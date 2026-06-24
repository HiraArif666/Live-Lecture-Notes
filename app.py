import streamlit as st
import networkx as nx
import plotly.graph_objects as go
import time
from audio_utils import record_chunk, is_silent
from note_engine import transcribe_audio, generate_notes, parse_response, generate_final_summary

st.set_page_config(
    page_title="Live Lecture Notes",
    page_icon="🎓",
    layout="wide"
)

st.markdown("""
    <style>
        .stApp { background-color: #0f1117; color: #ffffff; }
        [data-testid="stSidebar"] {
            background-color: #1a1d27;
            border-right: 1px solid #2e3250;
        }
        h1 { color: #00d4aa; font-size: 2rem; font-weight: 700; }
        hr { border-color: #2e3250; }
        .note-box {
            background-color: #1e2130;
            border-radius: 10px;
            padding: 12px;
            margin-bottom: 8px;
            border-left: 3px solid #00d4aa;
        }
        .concept-tag {
            background-color: #2e3250;
            color: #00d4aa;
            padding: 4px 12px;
            border-radius: 20px;
            display: inline-block;
            margin: 4px;
            font-size: 0.85rem;
        }
    </style>
""", unsafe_allow_html=True)

# ── Session State Init ────────────────────────────────────
if "notes_list" not in st.session_state:
    st.session_state.notes_list = []
if "concepts" not in st.session_state:
    st.session_state.concepts = []
if "full_transcript" not in st.session_state:
    st.session_state.full_transcript = ""
if "running_context" not in st.session_state:
    st.session_state.running_context = ""
if "recording" not in st.session_state:
    st.session_state.recording = False
if "graph_edges" not in st.session_state:
    st.session_state.graph_edges = []

# ── Sidebar ───────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎓 Live Lecture Notes")
    st.markdown("---")
    st.markdown("### ℹ️ How it works")
    st.markdown("""
    1. Click **Start Recording**
    2. Speak or play your lecture
    3. Watch notes appear live every 5 seconds
    4. Click **Stop** when done
    5. Get a full structured summary
    """)
    st.markdown("---")
    st.markdown("### 🧠 Concepts Detected")
    concept_placeholder = st.empty()
    st.markdown("---")
    st.markdown("Built with Groq Whisper + LLaMA 3.3 70B")

# ── Main Area ─────────────────────────────────────────────
st.markdown("# 🎓 Live Lecture Note-Taker")
st.markdown("Real-time speech-to-text with AI-generated structured notes.")
st.markdown("---")

col1, col2 = st.columns([1, 1])

with col1:
    btn_col1, btn_col2, btn_col3 = st.columns(3)
    with btn_col1:
        start_btn = st.button("🎙️ Start Recording", use_container_width=True)
    with btn_col2:
        stop_btn = st.button("⏹️ Stop", use_container_width=True)
    with btn_col3:
        clear_btn = st.button("🗑️ Clear All", use_container_width=True)

    status_placeholder = st.empty()
    notes_placeholder = st.container()

with col2:
    st.markdown("### 🕸️ Live Knowledge Graph")
    graph_placeholder = st.empty()

# ── Clear Logic ───────────────────────────────────────────
if clear_btn:
    st.session_state.notes_list = []
    st.session_state.concepts = []
    st.session_state.full_transcript = ""
    st.session_state.running_context = ""
    st.session_state.graph_edges = []
    st.rerun()

# ── Knowledge Graph Drawing ───────────────────────────────
def draw_knowledge_graph(concepts, edges):
    if not concepts:
        return go.Figure()

    G = nx.Graph()
    G.add_nodes_from(concepts)
    G.add_edges_from(edges)

    pos = nx.spring_layout(G, seed=42)

    edge_x, edge_y = [], []
    for e in G.edges():
        x0, y0 = pos[e[0]]
        x1, y1 = pos[e[1]]
        edge_x += [x0, x1, None]
        edge_y += [y0, y1, None]

    node_x = [pos[n][0] for n in G.nodes()]
    node_y = [pos[n][1] for n in G.nodes()]

    edge_trace = go.Scatter(
        x=edge_x, y=edge_y, mode="lines",
        line=dict(width=1, color="#2e3250")
    )
    node_trace = go.Scatter(
        x=node_x, y=node_y, mode="markers+text",
        text=list(G.nodes()), textposition="top center",
        textfont=dict(color="#ffffff", size=11),
        marker=dict(size=20, color="#00d4aa", line=dict(width=2, color="#0f1117"))
    )

    fig = go.Figure(data=[edge_trace, node_trace])
    fig.update_layout(
        showlegend=False,
        paper_bgcolor="#0f1117",
        plot_bgcolor="#0f1117",
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        margin=dict(l=10, r=10, t=10, b=10),
        height=400
    )
    return fig

# ── Recording Loop ────────────────────────────────────────
if start_btn:
    st.session_state.recording = True

if stop_btn:
    st.session_state.recording = False

if st.session_state.recording:
    status_placeholder.success("🔴 Recording... speak now")

    # Record one chunk
    audio_buffer = record_chunk(duration=5)

    if not is_silent(audio_buffer):
        with st.spinner("Transcribing..."):
            text = transcribe_audio(audio_buffer)

        if text:
            st.session_state.full_transcript += " " + text

            with st.spinner("Generating notes..."):
                response = generate_notes(text, st.session_state.running_context)
                notes, concept = parse_response(response)

            if notes and notes.upper() != "SKIP":
                st.session_state.notes_list.append(notes)
                st.session_state.running_context += " " + notes

            if concept and concept.upper() != "NONE":
                if concept not in st.session_state.concepts:
                    if st.session_state.concepts:
                        st.session_state.graph_edges.append(
                            (st.session_state.concepts[-1], concept)
                        )
                    st.session_state.concepts.append(concept)

    time.sleep(0.5)
    st.rerun()
else:
    status_placeholder.info("⚪ Not recording. Click Start to begin.")

# ── Display Notes ─────────────────────────────────────────
with notes_placeholder:
    st.markdown("### 📝 Live Notes")
    if st.session_state.notes_list:
        for note in reversed(st.session_state.notes_list):
            st.markdown(f"<div class='note-box'>{note}</div>", unsafe_allow_html=True)
    else:
        st.info("Notes will appear here as the lecture progresses...")

# ── Display Concepts in Sidebar ───────────────────────────
with concept_placeholder:
    if st.session_state.concepts:
        tags_html = "".join([f"<span class='concept-tag'>{c}</span>" for c in st.session_state.concepts])
        st.markdown(tags_html, unsafe_allow_html=True)
    else:
        st.caption("No concepts detected yet")

# ── Display Knowledge Graph ────────────────────────────────
with graph_placeholder:
    fig = draw_knowledge_graph(st.session_state.concepts, st.session_state.graph_edges)
    st.plotly_chart(fig, use_container_width=True)

# ── Final Summary ──────────────────────────────────────────
if not st.session_state.recording and st.session_state.full_transcript:
    st.markdown("---")
    if st.button("📋 Generate Final Study Guide", use_container_width=True):
        with st.spinner("Creating comprehensive study guide..."):
            summary = generate_final_summary(st.session_state.full_transcript)
            st.session_state.final_summary = summary

    if "final_summary" in st.session_state:
        st.markdown("### 📚 Final Study Guide")
        st.markdown(st.session_state.final_summary)
        st.download_button(
            "📥 Download Study Guide",
            st.session_state.final_summary,
            file_name="lecture_study_guide.txt",
            use_container_width=True
        )