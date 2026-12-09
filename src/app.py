# ── Silence HuggingFace / transformers log spam before any other import ───────
import os, logging, warnings

os.environ["TRANSFORMERS_VERBOSITY"]       = "error"
os.environ["TOKENIZERS_PARALLELISM"]       = "false"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
os.environ["CUDA_VISIBLE_DEVICES"]         = ""   # force CPU — avoids NVML/CUDA assert crash
os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"

# Suppress via Python logging (what transformers actually uses internally)
for _noisy in (
    "transformers",
    "transformers.modeling_utils",
    "transformers.configuration_utils",
    "sentence_transformers",
    "langchain",
    "langchain_core",
    "langchain_community",
    "chromadb",
):
    logging.getLogger(_noisy).setLevel(logging.ERROR)

warnings.filterwarnings("ignore")          # catch any remaining UserWarnings
# ─────────────────────────────────────────────────────────────────────────────

import streamlit as st

# Run with `python app.py` and Streamlit emits about a hundred lines of
# "missing ScriptRunContext" warnings, loads the whole pipeline, then exits
# without ever starting a server. That reads like a broken application rather
# than the wrong command, so fail fast and say which command to use.
if not st.runtime.exists():
    import sys
    _dir = os.path.basename(os.path.dirname(os.path.abspath(__file__)))
    sys.stderr.write(
        "\nThis is a Streamlit app and cannot be run as a plain Python script.\n\n"
        "    streamlit run src/app.py     (from the repository root)\n"
        "    streamlit run app.py         (from inside " + _dir + "/)\n\n"
    )
    raise SystemExit(1)

import re
from rag_pipeline import create_vector_store, process_query, translate_text, PROVIDERS

st.set_page_config(
    page_title="Ayushman Bharat AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Styling ────────────────────────────────────────────────────────────────
# The stylesheets live beside this file rather than inline. Roughly 280 of this
# module's lines were a single CSS string, which buried the application logic
# and made every style change a diff against Python source. They are read once
# and cached; @st.cache_data means a rerun (a theme toggle, a new message) does
# not re-read them from disk.
@st.cache_data
def _load_css(name: str) -> str:
    """Read a stylesheet shipped alongside app.py."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name)
    with open(path, encoding="utf-8") as fh:
        return fh.read()


st.html(_load_css("styles_base.css"))

# ─── Theme state ────────────────────────────────────────────────────────────
if "theme" not in st.session_state:
    st.session_state.theme = "dark"

# Inject light-mode CSS variable overrides when needed
if st.session_state.theme == "light":
    st.html(_load_css("styles_light.css"))


# ─── Sidebar ────────────────────────────────────────────────────────────────
with st.sidebar:
    # ── Theme toggle ─────────────────────────────
    _is_dark = st.session_state.get("theme", "dark") == "dark"
    if st.button("☀️ Light Mode" if _is_dark else "🌙 Dark Mode", key="theme_toggle"):
        st.session_state.theme = "light" if _is_dark else "dark"
        st.rerun()
    st.markdown("---")
    # ── Clear Chat ───────────────────────────────
    if st.button("🗑️ Clear Chat", key="clear_chat"):
        st.session_state.messages = []
        st.rerun()
    st.markdown("---")
    st.markdown("### ⚙️ Configuration")


    provider = st.selectbox("LLM Provider", options=list(PROVIDERS.keys()),
                            index=0, key="provider")
    provider_cfg = PROVIDERS[provider]

    model = st.selectbox("Model", options=provider_cfg["models"],
                         index=0, key="model")

    # ── API key ──────────────────────────────────────────────────────────────
    # Resolution order, most explicit first:
    #   1. an environment variable already set in the shell
    #   2. .env at the repository root (loaded by rag_pipeline on import)
    #   3. st.secrets, which is how Streamlit Community Cloud supplies secrets
    #      and where a .env file cannot be shipped
    #   4. the sidebar box, shown only when the first three found nothing
    # The box is kept as a fallback so a stranger opening a deployed instance
    # can still use it with their own key.
    key_name = provider_cfg["env_key"]

    if not os.environ.get(key_name):
        try:
            if key_name in st.secrets:
                os.environ[key_name] = str(st.secrets[key_name])
        except Exception:
            pass          # no secrets.toml configured; entirely normal locally

    if os.environ.get(key_name):
        st.caption(f"🔑 {key_name} loaded from environment")
    else:
        api_key = st.text_input(f"🔑 API Key  ({key_name})", type="password", key="api_key")
        if api_key:
            os.environ[key_name] = api_key

    st.markdown("---")
    st.markdown(
        f'<div class="sidebar-badge">'
        f'Provider: <b>{provider}</b><br>'
        f'Model: <b>{model}</b>'
        f'</div>',
        unsafe_allow_html=True,
    )
    st.markdown("<br>", unsafe_allow_html=True)

    language = st.selectbox("🌐 Reply language", options=["English", "Hindi"],
                            index=0, key="language")

    st.markdown("---")
    st.markdown("### ⚡ Retrieval")
    use_multi_query = st.checkbox(
        "🔀 Multi-Query Retrieval",
        value=False,
        key="multi_query",
        help="Generates 3 query variants for better recall. Uses extra LLM tokens.",
    )

    st.markdown("---")
    st.markdown(
        '<p style="font-size:0.72rem;color:#334155;text-align:center;">'
        'Powered by official PM-JAY documents<br>'
        '<span style="color:#1e3a5f;">© Ayushman Bharat AI</span>'
        '</p>',
        unsafe_allow_html=True,
    )

# ─── Key warning ────────────────────────────────────────────────────────────
if not os.environ.get(provider_cfg["env_key"]):
    st.warning(
        f"⚠️  No **{provider_cfg['env_key']}** found. Either put it in a `.env` file at the "
        f"project root as `{provider_cfg['env_key']}=...`, or paste it in the sidebar."
    )

# ─── Session state ───────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []


def _extract_answer_text(content: str) -> str:
    match = re.search(r'<div class="answer-card">\s*(.*?)\s*</div>', content, re.S)
    if match:
        return match.group(1).strip()
    return content.strip()


def _normalize_message_history():
    for message in st.session_state.messages:
        if message.get("role") == "assistant" and "answer_text" not in message:
            content = message.get("content", "")
            message["answer_text"] = _extract_answer_text(content)
            message["generated_language"] = message.get("generated_language", "English")
            message["display_language"] = message.get("display_language",
                                                       message["generated_language"])
            message["sources"] = message.get("sources", [])


def _render_assistant_message(message: dict, index: int):
    provider_name = st.session_state.get("provider", list(PROVIDERS.keys())[0])
    model_name    = st.session_state.get("model")
    generated_language = message.get("generated_language", "English")
    display_language   = message.get("display_language", generated_language)
    answer_text = message.get("answer_text", "")
    sources     = message.get("sources", [])

    if display_language != generated_language:
        # Cache translation in the message dict to avoid re-calling LLM on every rerun
        # (e.g. theme toggle triggers st.rerun which would otherwise re-translate and truncate)
        cache_key = f"translated_{display_language}"
        if cache_key not in message:
            message[cache_key] = translate_text(
                answer_text,
                target_language=display_language,
                source_language=generated_language,
                provider=provider_name,
                model=model_name,
            )
        rendered_answer = message[cache_key]
    else:
        rendered_answer = answer_text

    # Language toggle button
    toggle_target = "Hindi" if display_language == "English" else "English"
    st.button(f"🌐 {toggle_target}", key=f"toggle_lang_{index}",
              on_click=lambda: message.update({"display_language": toggle_target}))

    # Answer card
    st.markdown(
        f'<div class="answer-card">{rendered_answer}</div>',
        unsafe_allow_html=True,
    )

    # Citations chips
    citations = message.get("debug_info", {}).get("citations", [])
    if citations:
        chips = "".join(
            f'<span class="citation-chip">📄 {c}</span>'
            for c in citations
        )
        st.markdown(
            f'<div class="citations-bar">{chips}</div>',
            unsafe_allow_html=True,
        )

    # Sources section
    if sources:
        items = "".join(
            f'<div class="source-item">{s}</div>'
            for s in sorted(set(sources))
        )
        st.markdown(
            f'<div class="sources-section">'
            f'<div class="sources-title">Sources</div>'
            f'{items}'
            f'</div>',
            unsafe_allow_html=True,
        )


# ─── Vector store ────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner="⚡ Loading knowledge base...")
def load_db():
    return create_vector_store()

try:
    vector_store = load_db()
except Exception as e:
    st.error(f"Error loading vector store: {e}")
    st.stop()

_normalize_message_history()

# ─── Header ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="chat-header">
    <div class="badge">🏥 &nbsp; Official PM-JAY Intelligence</div>
    <h1>Ayushman Bharat AI</h1>
    <p>Ask questions grounded in official PM-JAY scheme documents</p>
</div>
""", unsafe_allow_html=True)

# ─── Chat history ─────────────────────────────────────────────────────────────
for index, message in enumerate(st.session_state.messages):
    role   = message["role"]
    avatar = "👤" if role == "user" else "🏥"
    with st.chat_message(role, avatar=avatar):
        if role == "assistant":
            _render_assistant_message(message, index)
        else:
            _q_color = "#1e293b" if st.session_state.get("theme", "dark") == "light" else "#e2e8f0"
            st.markdown(
                f'<div style="color:{_q_color};font-size:1.2rem;font-weight:500;">{message["content"]}</div>',
                unsafe_allow_html=True,
            )

# ─── Input ───────────────────────────────────────────────────────────────────
if prompt := st.chat_input("Ask about Ayushman Bharat PM-JAY…"):
    with st.chat_message("user", avatar="👤"):
        _q_color = "#1e293b" if st.session_state.get("theme", "dark") == "light" else "#e2e8f0"
        st.markdown(
            f'<div style="color:{_q_color};font-size:1.2rem;font-weight:500;">{prompt}</div>',
            unsafe_allow_html=True,
        )
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant", avatar="🏥"):
        with st.spinner(""):
            response, sources, debug_info = process_query(
                prompt, vector_store,
                provider=st.session_state.get("provider", list(PROVIDERS.keys())[0]),
                model=st.session_state.get("model"),
                chat_history=st.session_state.messages,
                language=st.session_state.get("language", "English"),
                use_multi_query=st.session_state.get("multi_query", False),
            )

        assistant_message = {
            "role": "assistant",
            "content": response,
            "answer_text": response,
            "generated_language": st.session_state.get("language", "English"),
            "display_language":   st.session_state.get("language", "English"),
            "sources":    sources,
            "debug_info": debug_info,
        }
        st.session_state.messages.append(assistant_message)
        _render_assistant_message(assistant_message, len(st.session_state.messages) - 1)


