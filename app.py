import base64
import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Nova AI • Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_URL = os.getenv(
    "FASTAPI_URL",
    "https://nova-ai-chatbot-wwsx.onrender.com",
).rstrip("/")
IMAGE_PATH = os.path.join(
    os.path.dirname(__file__), "assets", "robot_dashboard.png"
)

# Keep the selected appearance across Streamlit reruns.
if "nova_theme" not in st.session_state:
    st.session_state.nova_theme = "System"

# Theme control is placed in the sidebar; the rest of the app follows it.
with st.sidebar:
    st.markdown("## 🤖 Nova AI")
    st.caption("Your personal AI companion")
    st.divider()
    st.markdown("### Appearance")
    theme = st.selectbox(
        "Choose theme",
        ["System", "Dark", "Light"],
        key="nova_theme",
        label_visibility="collapsed",
    )

try:
    with open(IMAGE_PATH, "rb") as image_file:
        encoded_bg = base64.b64encode(image_file.read()).decode("utf-8")
    image_layer = (
        'url("data:image/png;base64,' + encoded_bg + '")'
    )
except OSError:
    image_layer = "none"

# A softer image overlay is used in Light mode so the robot artwork remains
# visible without making text or cards difficult to read.
if theme == "Dark":
    background_css = f"""
    .stApp {{
        background-image:
            linear-gradient(110deg, rgba(5, 11, 27, .94), rgba(8, 16, 38, .82)),
            {image_layer};
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    """
    palette_css = """
    :root {
        --page-text: #eef2ff;
        --muted: #b7c3dc;
        --sidebar: rgba(7, 15, 34, .94);
        --surface: rgba(14, 27, 55, .86);
        --surface-strong: rgba(10, 21, 44, .96);
        --border: rgba(145, 165, 255, .24);
        --input: rgba(10, 21, 44, .96);
        --shadow: rgba(0, 0, 0, .24);
        --hero-a: rgba(12, 27, 59, .88);
        --hero-b: rgba(39, 29, 78, .78);
        --card-text: #f3f5ff;
        --card-muted: #c4cee4;
    }
    """
elif theme == "Light":
    background_css = f"""
    .stApp {{
        background-image:
            linear-gradient(110deg, rgba(239, 244, 255, .91), rgba(246, 242, 255, .88)),
            {image_layer};
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    """
    palette_css = """
    :root {
        --page-text: #17213b;
        --muted: #596782;
        --sidebar: rgba(247, 249, 255, .96);
        --surface: rgba(255, 255, 255, .84);
        --surface-strong: rgba(255, 255, 255, .97);
        --border: rgba(94, 113, 174, .22);
        --input: rgba(255, 255, 255, .98);
        --shadow: rgba(43, 55, 92, .10);
        --hero-a: rgba(255, 255, 255, .88);
        --hero-b: rgba(239, 235, 255, .86);
        --card-text: #1c2947;
        --card-muted: #586783;
    }
    """
else:
    # System mode uses the operating system/browser preference.
    background_css = f"""
    .stApp {{
        background-image:
            linear-gradient(110deg, rgba(5, 11, 27, .94), rgba(8, 16, 38, .82)),
            {image_layer};
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    """
    palette_css = """
    :root {
        --page-text: #eef2ff;
        --muted: #b7c3dc;
        --sidebar: rgba(7, 15, 34, .94);
        --surface: rgba(14, 27, 55, .86);
        --surface-strong: rgba(10, 21, 44, .96);
        --border: rgba(145, 165, 255, .24);
        --input: rgba(10, 21, 44, .96);
        --shadow: rgba(0, 0, 0, .24);
        --hero-a: rgba(12, 27, 59, .88);
        --hero-b: rgba(39, 29, 78, .78);
        --card-text: #f3f5ff;
        --card-muted: #c4cee4;
    }
    @media (prefers-color-scheme: light) {
        :root {
            --page-text: #17213b;
            --muted: #596782;
            --sidebar: rgba(247, 249, 255, .96);
            --surface: rgba(255, 255, 255, .84);
            --surface-strong: rgba(255, 255, 255, .97);
            --border: rgba(94, 113, 174, .22);
            --input: rgba(255, 255, 255, .98);
            --shadow: rgba(43, 55, 92, .10);
            --hero-a: rgba(255, 255, 255, .88);
            --hero-b: rgba(239, 235, 255, .86);
            --card-text: #1c2947;
            --card-muted: #586783;
        }
        .stApp {
            background-image:
                linear-gradient(110deg, rgba(239, 244, 255, .91), rgba(246, 242, 255, .88)),
                __IMAGE_LAYER__;
        }
    }
    """.replace("__IMAGE_LAYER__", image_layer)

css = """
<style>
""" + background_css + palette_css + """
:root { color-scheme: light dark; }
html, body, [data-testid="stAppViewContainer"], .stApp {
    color: var(--page-text);
}
[data-testid="stHeader"] {
    background: transparent !important;
}
[data-testid="stSidebar"] {
    background: var(--sidebar) !important;
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] * {
    color: var(--page-text);
}
.block-container {
    max-width: 1250px;
    padding-top: 1.7rem;
    padding-bottom: 6rem;
}
.hero {
    padding: 2.5rem 1.5rem 1.4rem;
    text-align: center;
    background: linear-gradient(135deg, var(--hero-a), var(--hero-b));
    border: 1px solid var(--border);
    border-radius: 28px;
    backdrop-filter: blur(16px);
    box-shadow: 0 18px 55px var(--shadow);
}
.hero h1 {
    font-size: clamp(2.5rem, 6vw, 4.5rem);
    margin: .35rem 0;
    color: var(--page-text);
    letter-spacing: -2px;
    font-weight: 750;
}
.gradient-text {
    background: linear-gradient(90deg, #36bdf5, #8b83f6, #c36ce8);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero p {
    color: var(--muted);
    font-size: 1.08rem;
}
.pill {
    display: inline-block;
    padding: 7px 14px;
    border-radius: 30px;
    color: #7165d9;
    background: rgba(132, 119, 255, .13);
    border: 1px solid rgba(132, 119, 255, .28);
    font-size: .82rem;
    font-weight: 650;
    letter-spacing: .04em;
}
.feature {
    padding: 1.15rem;
    border-radius: 19px;
    min-height: 145px;
    background: var(--surface);
    border: 1px solid var(--border);
    backdrop-filter: blur(14px);
    box-shadow: 0 10px 30px var(--shadow);
    transition: transform .2s ease, border-color .2s ease;
}
.feature:hover {
    transform: translateY(-3px);
    border-color: rgba(116, 130, 245, .55);
}
.feature h4 {
    margin: .35rem 0 .45rem;
    color: var(--card-text);
}
.feature p {
    color: var(--card-muted);
    font-size: .9rem;
    margin: 0;
    line-height: 1.5;
}
div[data-testid="stChatMessage"] {
    background: var(--surface) !important;
    border: 1px solid var(--border);
    border-radius: 18px;
    backdrop-filter: blur(12px);
    box-shadow: 0 8px 24px var(--shadow);
}
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] code {
    color: var(--page-text);
}
[data-testid="stBottom"] {
    background: transparent !important;
}
[data-testid="stBottom"] > div {
    background: transparent !important;
}
[data-testid="stChatInput"] {
    background: var(--input) !important;
    border: 1px solid var(--border) !important;
    border-radius: 17px !important;
    box-shadow: 0 8px 28px var(--shadow);
}
[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: var(--page-text) !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color: var(--muted) !important;
}
[data-testid="stChatInput"] button {
    color: var(--page-text) !important;
}
.small-muted {
    color: var(--muted);
    font-size: .84rem;
    line-height: 1.6;
}
div.stButton > button {
    border-radius: 12px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--page-text);
}
div.stButton > button:hover {
    border-color: #8980ef;
    color: var(--page-text);
}
[data-testid="stCaptionContainer"] {
    color: var(--muted);
}
@media (max-width: 700px) {
    .block-container { padding-top: 1rem; }
    .hero { padding: 1.8rem 1rem; border-radius: 21px; }
}
</style>
"""
st.markdown(css, unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.divider()
    if st.button("＋  New conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    # Model remains configured as before.
    model = "openai/gpt-oss-20b"
    st.markdown("---")
    st.markdown("### ✨ What I can do")
    st.markdown(
        "- Explain concepts simply\n"
        "- Help write and debug code\n"
        "- Brainstorm project ideas\n"
        "- Summarize and plan tasks"
    )
    st.markdown("---")
    st.markdown(
        '<p class="small-muted">🔒 API key stays on the backend.'
        "<br>⚡ Powered by Groq + FastAPI</p>",
        unsafe_allow_html=True,
    )

st.markdown(
    """
    <div class="hero">
      <span class="pill">✦ GROQ-POWERED INTELLIGENCE</span>
      <h1>Meet <span class="gradient-text">Nova AI</span></h1>
      <p>Your ideas, questions and projects — powered by a fast large language model.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write("")
if not st.session_state.messages:
    st.markdown("### 🚀 What would you like to explore today?")
    cols = st.columns(4)
    cards = [
        ("💬", "Ask anything", "Get clear answers to everyday questions."),
        ("⌨️", "Code assistant", "Understand, write and debug code."),
        ("🧠", "Learn faster", "Break complex topics into simple steps."),
        ("⚡", "Create more", "Brainstorm ideas and plan your next project."),
    ]
    for col, (emoji, title, description) in zip(cols, cards):
        with col:
            st.markdown(
                f'<div class="feature"><div style="font-size:1.7rem">{emoji}</div>'
                f'<h4>{title}</h4><p>{description}</p></div>',
                unsafe_allow_html=True,
            )
    st.write("")
    st.caption('Try: “Explain how an API works with a simple example.”')

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Message Nova AI…")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        with st.spinner("Nova is thinking…"):
            try:
                response = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "messages": st.session_state.messages,
                        "model": model,
                    },
                    timeout=120,
                )
                response.raise_for_status()
                answer = response.json()["reply"]
            except requests.exceptions.ConnectionError:
                answer = (
                    "I can’t reach the FastAPI server. Start it with "
                    "`uvicorn backend.main:app --reload`."
                )
            except requests.exceptions.Timeout:
                answer = "The request timed out. Please try again."
            except requests.exceptions.HTTPError:
                try:
                    detail = response.json().get("detail", response.text)
                except Exception:
                    detail = response.text
                answer = f"API error: {detail}"
            except Exception as exc:
                answer = f"Unexpected error: {exc}"

        response_placeholder.markdown(answer)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )
