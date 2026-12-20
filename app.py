import time
import os
import streamlit as st
import streamlit.components.v1 as components

# Load API keys from Streamlit Cloud Secrets before importing Agent.
for key in ("GROQ_API_KEY", "TAVILY_API_KEY"):
    try:
        os.environ.setdefault(key, st.secrets[key])
    except (KeyError, FileNotFoundError):
        pass

from Agent import build_reader_agent, build_search_agent, writer_chain, critic_chain
# Needed for the "is this a research topic?" check.
# Use the same variable you created in Agent.py (e.g. llm = ChatGroq(...)).
try:
    from Agent import llm
except ImportError:
    llm = None

# Change the app name here
NAME_LIGHT = "Insight"
NAME_ACCENT = "Forge"

st.set_page_config(
    page_title=f"{NAME_LIGHT}{NAME_ACCENT} | AI Research",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------
# Styling
# ---------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Unbounded:wght@700;800&family=DM+Sans:wght@400;500;700&family=JetBrains+Mono:wght@500;700&display=swap');

:root {
  --ink: #0b0d12;
  --panel: #12151c;
  --line: #232733;
  --cream: #f3efe6;
  --muted: #8b90a0;
  --orange: #ff8a1f;
  --orange-deep: #ff5e0e;
  --green: #35d07f;
  --red: #ff5a5f;
}

html, body, [class*="css"], .stApp {
  font-family: 'DM Sans', sans-serif;
}
.stApp {
  background:
    radial-gradient(900px 420px at 50% -80px, rgba(255,138,31,0.16), transparent 70%),
    var(--ink);
  color: var(--cream);
}
header[data-testid="stHeader"], footer, #MainMenu { display: none; }
.block-container { max-width: 1180px; padding-top: 3rem; padding-bottom: 5rem; }

/* Hero */
.hero { text-align: center; padding: 1.5rem 0 2.5rem 0; }
.hero-tag {
  font-family: 'JetBrains Mono', monospace; font-weight: 700;
  font-size: 0.8rem; letter-spacing: 0.35em; color: var(--orange);
}
.hero-title {
  font-family: 'Unbounded', sans-serif; font-weight: 800;
  font-size: clamp(2.4rem, 7.5vw, 5.6rem); line-height: 1.05;
  margin: 1rem 0 1.2rem 0; color: var(--cream); letter-spacing: -0.02em;
}
.hero-title span { color: var(--orange); }
.hero-sub {
  max-width: 640px; margin: 0 auto; color: var(--muted);
  font-size: 1.1rem; line-height: 1.6;
}

/* Section labels */
.label {
  font-family: 'JetBrains Mono', monospace; font-weight: 700;
  font-size: 0.78rem; letter-spacing: 0.22em; color: var(--orange);
  margin: 0 0 0.6rem 0;
}
.section-title {
  font-family: 'Unbounded', sans-serif; font-weight: 700;
  font-size: 1.5rem; margin: 0 0 1rem 0; color: var(--cream);
}

/* Input */
div[data-baseweb="input"] {
  background: var(--panel) !important; border: 1px solid var(--line) !important;
  border-radius: 12px !important;
}
div[data-baseweb="input"]:focus-within { border-color: var(--orange) !important; }
div[data-baseweb="input"] input {
  color: var(--cream) !important; font-size: 1.05rem !important; padding: 0.85rem 1rem !important;
}
div[data-baseweb="input"] input::placeholder { color: #5d6272 !important; }

/* Buttons */
.stButton > button, .stDownloadButton > button {
  border-radius: 12px; border: 1px solid var(--line);
  background: var(--panel); color: var(--cream);
  font-family: 'DM Sans', sans-serif; font-weight: 500;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color: var(--orange); color: var(--orange);
}
.stButton > button:focus-visible, .stDownloadButton > button:focus-visible {
  outline: 2px solid var(--orange); outline-offset: 2px;
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
  background: linear-gradient(90deg, var(--orange), var(--orange-deep));
  border: none; color: #1a0f00; font-weight: 700; font-size: 1.05rem;
  padding: 0.8rem 1rem; box-shadow: 0 10px 30px rgba(255,110,14,0.28);
}
.stButton > button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover {
  color: #1a0f00; filter: brightness(1.08);
}

/* Pipeline cards */
.step {
  display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem;
  background: var(--panel); border: 1px solid var(--line);
  border-left: 4px solid var(--line); border-radius: 14px;
  padding: 1.1rem 1.3rem; margin-bottom: 0.9rem;
}
.step.running { border-left-color: var(--orange); }
.step.done { border-left-color: var(--green); }
.step.error { border-left-color: var(--red); }
.step-head { display: flex; align-items: baseline; gap: 0.9rem; }
.step-num { font-family: 'JetBrains Mono', monospace; font-size: 0.85rem; color: var(--muted); }
.step-name { font-family: 'Unbounded', sans-serif; font-weight: 700; font-size: 1.05rem; color: var(--cream); }
.step-desc { color: var(--muted); font-size: 0.95rem; margin-top: 0.35rem; }
.badge { font-family: 'JetBrains Mono', monospace; font-weight: 700; font-size: 0.75rem; letter-spacing: 0.12em; white-space: nowrap; }
.badge.idle { color: #5d6272; }
.badge.running { color: var(--orange); }
.badge.done { color: var(--green); }
.badge.error { color: var(--red); }
.dot {
  display: inline-block; width: 8px; height: 8px; border-radius: 50%;
  background: var(--orange); margin-right: 0.45rem;
  animation: pulse 1.1s ease-in-out infinite;
}
@keyframes pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.25; } }
@media (prefers-reduced-motion: reduce) { .dot { animation: none; } }

/* Notice */
.notice {
  background: var(--panel); border: 1px solid var(--line); border-left: 4px solid var(--orange);
  border-radius: 14px; padding: 1.1rem 1.3rem; color: var(--cream); margin: 1.2rem 0;
}

/* Expanders */
[data-testid="stExpander"] {
  background: var(--panel); border: 1px solid var(--line) !important; border-radius: 14px;
  margin-bottom: 0.8rem;
}
[data-testid="stExpander"] summary { color: var(--cream); font-weight: 500; }
textarea { background: var(--ink) !important; color: var(--cream) !important; font-family: 'JetBrains Mono', monospace !important; font-size: 0.8rem !important; }

/* Report */
.report-head {
  background: var(--panel); border: 1px solid var(--line); border-radius: 14px;
  padding: 1.1rem 1.5rem; margin: 1.5rem 0 1rem 0;
  font-family: 'JetBrains Mono', monospace; font-weight: 700;
  font-size: 0.85rem; letter-spacing: 0.22em; color: var(--orange);
}
.report-body h1, .report-body h2, .report-body h3 { font-family: 'Unbounded', sans-serif; }
.divider { border: none; border-top: 1px solid var(--line); margin: 2.5rem 0; }
.meta { font-family: 'JetBrains Mono', monospace; font-size: 0.8rem; color: var(--muted); }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

if llm is None:
    st.error(
        "Could not import `llm` from Agent.py. Open Agent.py, find the variable that holds "
        "your model (for example `llm = ChatGroq(...)`), and change `from Agent import llm` "
        "in this file to use that name."
    )
    st.stop()

# ---------------------------------------------------------------
# Session state
# ---------------------------------------------------------------
STEPS = [
    ("01", "Search Agent", "Gathers recent web information"),
    ("02", "Reader Agent", "Scrapes and extracts deep content"),
    ("03", "Writer", "Drafts the research report"),
    ("04", "Critic", "Reviews the report and gives feedback"),
]

defaults = {
    "state": None,
    "topic": "",
    "elapsed": None,
    "topic_input": "",
    "notice": None,
    "statuses": ["idle"] * 4,
    "clear_topic": False,
    "scroll_to_results": False,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


def set_example(text: str):
    st.session_state.topic_input = text


# ---------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------
def to_text(value) -> str:
    if hasattr(value, "content"):
        return value.content
    return str(value)


GATE_PROMPT = (
    "You are the front desk of a research assistant that searches the web and writes "
    "reports on topics.\n"
    "If the user's message is a topic, subject or question that can be researched, reply "
    "with exactly one word: RESEARCH\n"
    "Otherwise (greetings, small talk, thanks, questions about you, or a message too vague "
    "to research such as only a first name), reply normally in 1-2 short friendly sentences "
    "and ask them to enter a topic they want researched.\n\n"
    "User message: {text}"
)


def check_input(text: str):
    """Returns (is_research, reply_text)."""
    try:
        answer = to_text(llm.invoke(GATE_PROMPT.format(text=text))).strip()
        if answer.upper().startswith("RESEARCH") and len(answer) < 20:
            return True, None
        return False, answer
    except Exception:
        return True, None


def pipeline_html(statuses) -> str:
    labels = {"idle": "WAITING", "running": '<span class="dot"></span>RUNNING', "done": "✓ DONE", "error": "✕ FAILED"}
    parts = []
    for (num, name, desc), status in zip(STEPS, statuses):
        parts.append(
            f'<div class="step {status}">'
            f'<div><div class="step-head"><span class="step-num">{num}</span>'
            f'<span class="step-name">{name}</span></div>'
            f'<div class="step-desc">{desc}</div></div>'
            f'<div class="badge {status}">{labels[status]}</div></div>'
        )
    return "".join(parts)


# ---------------------------------------------------------------
# Pipeline steps (same logic as your original code)
# ---------------------------------------------------------------
def run_search(topic: str) -> str:
    agent = build_search_agent()
    result = agent.invoke(
        {"messages": [("user", f"find recent, reliable and detailed information about {topic}")]}
    )
    return "\n\n".join(m.content for m in result["messages"] if m.type == "tool")


def run_reader(topic: str, search_results: str) -> str:
    agent = build_reader_agent()
    result = agent.invoke(
        {
            "messages": [
                (
                    "user",
                    f"Based on the following search results about '{topic}', "
                    f"pick the most relevant URL and scrape it for deeper content.\n\n"
                    f"Search Results:\n{search_results}",
                )
            ]
        }
    )
    return "\n\n".join(m.content for m in result["messages"] if m.type == "tool")


def run_writer(topic: str, search_results: str, scraped: str) -> str:
    research_combined = (
        f"SEARCH RESULT : \n{search_results[:3000]}\n\n"
        f"DETAILED RESULT : \n{scraped[:5000]}\n\n"
    )
    return to_text(writer_chain.invoke({"topic": topic, "research": research_combined}))


def run_critic(report: str) -> str:
    return to_text(critic_chain.invoke({"report": report}))


# ---------------------------------------------------------------
# Hero
# ---------------------------------------------------------------
st.markdown(
    f"""
    <div class="hero">
      <div class="hero-tag">MULTI-AGENT AI SYSTEM</div>
      <div class="hero-title">{NAME_LIGHT}<span>{NAME_ACCENT}</span></div>
      <div class="hero-sub">Four specialized AI agents collaborate to search, scrape, write and critique,
      then deliver a polished research report on any topic.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------
# Input (left) + Pipeline (right)
# ---------------------------------------------------------------
# After a finished run, empty the box so it is ready for the next topic.
# This has to happen before the text_input widget is created.
if st.session_state.clear_topic:
    st.session_state.topic_input = ""
    st.session_state.clear_topic = False

left, right = st.columns([1.15, 1], gap="large")

with left:
    st.markdown('<div class="label">RESEARCH TOPIC</div>', unsafe_allow_html=True)
    topic = st.text_input(
        "Research topic",
        key="topic_input",
        placeholder="e.g. Quantum computing breakthroughs in 2025",
        label_visibility="collapsed",
    )
    run_clicked = st.button("⚡ Run research pipeline", type="primary", use_container_width=True)

    st.markdown('<div class="label" style="margin-top:1.4rem;">TRY ONE OF THESE</div>', unsafe_allow_html=True)
    for ex in [
        "Quantum computing breakthroughs in 2025",
        "Impact of AI on healthcare diagnostics",
        "Future of renewable energy in India",
    ]:
        st.button(ex, on_click=set_example, args=(ex,), use_container_width=True, key=f"ex_{ex}")

with right:
    st.markdown('<div class="section-title">Pipeline</div>', unsafe_allow_html=True)
    pipe_ph = st.empty()
    pipe_ph.markdown(pipeline_html(st.session_state.statuses), unsafe_allow_html=True)

# ---------------------------------------------------------------
# Run
# ---------------------------------------------------------------
if run_clicked:
    st.session_state.notice = None
    st.session_state.state = None
    st.session_state.scroll_to_results = False
    st.session_state.statuses = ["idle"] * 4
    pipe_ph.markdown(pipeline_html(st.session_state.statuses), unsafe_allow_html=True)

    if not topic.strip():
        st.session_state.notice = "Enter a topic first, for example: Quantum computing breakthroughs in 2025."
    else:
        topic = topic.strip()
        with st.spinner("Checking your input..."):
            is_research, reply = check_input(topic)

        if not is_research:
            st.session_state.notice = reply
        else:
            statuses = ["idle"] * 4
            state = {}
            start = time.time()
            current = 0

            def set_status(i, s):
                statuses[i] = s
                st.session_state.statuses = list(statuses)
                pipe_ph.markdown(pipeline_html(statuses), unsafe_allow_html=True)

            try:
                current = 0
                set_status(0, "running")
                state["search_results"] = run_search(topic)
                set_status(0, "done")

                current = 1
                set_status(1, "running")
                state["scraped_content"] = run_reader(topic, state["search_results"])
                set_status(1, "done")

                current = 2
                set_status(2, "running")
                state["report"] = run_writer(topic, state["search_results"], state["scraped_content"])
                set_status(2, "done")

                current = 3
                set_status(3, "running")
                state["feedback"] = run_critic(state["report"])
                set_status(3, "done")

                st.session_state.state = state
                st.session_state.topic = topic
                st.session_state.elapsed = time.time() - start
                st.session_state.clear_topic = True
                st.session_state.scroll_to_results = True

            except Exception as e:
                set_status(current, "error")
                st.session_state.notice = (
                    f"The {STEPS[current][1]} failed: {e}. Check your API keys and internet connection, then run it again."
                )

# A finished run: rerun once so the topic box shows empty and the page can scroll.
# (Results and pipeline status are already saved in session state.)
if run_clicked and st.session_state.scroll_to_results:
    st.rerun()

# ---------------------------------------------------------------
# Notice (non-topic input or errors)
# ---------------------------------------------------------------
if st.session_state.notice:
    st.markdown(f'<div class="notice">{st.session_state.notice}</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------
# Results
# ---------------------------------------------------------------
state = st.session_state.state
if state:
    st.markdown(
        '<div id="results-anchor" style="scroll-margin-top: 1.5rem;"></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Results</div>', unsafe_allow_html=True)

    # Scroll to the results once, right after a fresh run.
    if st.session_state.scroll_to_results:
        components.html(
            """
            <script>
            setTimeout(function () {
              var el = window.parent.document.getElementById('results-anchor');
              if (el) { el.scrollIntoView({behavior: 'smooth', block: 'start'}); }
            }, 400);
            </script>
            """,
            height=0,
        )
        st.session_state.scroll_to_results = False
    if st.session_state.elapsed:
        st.markdown(
            f'<div class="meta">Topic: {st.session_state.topic} | Completed in {st.session_state.elapsed:.1f}s</div>',
            unsafe_allow_html=True,
        )
        st.write("")

    with st.expander("🔍 Search results (raw)"):
        st.text_area("search", state["search_results"], height=300, label_visibility="collapsed")

    with st.expander("📄 Scraped content (raw)"):
        st.text_area("scraped", state["scraped_content"], height=300, label_visibility="collapsed")

    st.markdown('<div class="report-head">📝 FINAL RESEARCH REPORT</div>', unsafe_allow_html=True)
    st.markdown(state["report"])
    st.download_button(
        "⬇️ Download report (.md)",
        data=state["report"],
        file_name="research_report.md",
        mime="text/markdown",
    )

    st.markdown('<div class="report-head">🧐 CRITIC FEEDBACK</div>', unsafe_allow_html=True)
    st.markdown(state["feedback"])
