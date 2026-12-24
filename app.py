import base64
import os
from turtle import color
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

API_URL = os.getenv("FASTAPI_URL", "https://nova-ai-chatbot-wwsx.onrender.com").rstrip("/")
IMAGE_PATH = os.path.join(os.path.dirname(__file__), "assets", "robot_dashboard.png")

def image_as_base64(path):
    with open(path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode()

try:
    encoded_bg = image_as_base64(IMAGE_PATH)
    background_css = f"""
    .stApp {{
        background:
            linear-gradient(90deg, rgba(4, 9, 24, .92), rgba(4, 9, 24, .72)),
            url("data:image/png;base64,{encoded_bg}");
        background-size: cover;
        background-position: center center;
        background-attachment: fixed;
    }}
    """
except OSError:
    background_css = ".stApp { background: #071326; }"

st.markdown(f"""
<style>
{background_css}
header[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stSidebar"] {{
    background: rgba(5, 12, 29, .88);
    border-right: 1px solid rgba(115, 155, 255, .22);
}}
.block-container {{ padding-top: 2rem; padding-bottom: 2rem; max-width: 1250px; }}
.hero {{
    padding: 2.4rem 1.5rem 1.2rem;
    text-align: center;
    background: linear-gradient(135deg, rgba(8,20,45,.70), rgba(37,22,76,.35));
    border: 1px solid rgba(153, 133, 255, .25);
    border-radius: 26px;
    backdrop-filter: blur(10px);
    box-shadow: 0 15px 55px rgba(0,0,0,.22);
}}
.hero h1 {{
    font-size: clamp(2.5rem, 6vw, 4.6rem);
    margin: .3rem 0;
    color: #f5f7ff;
    letter-spacing: -2px;
}}
.gradient-text {{
    background: linear-gradient(90deg,#83d8ff,#b69aff,#ed8bff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}}
.hero p {{ color: #d2dcf5; font-size: 1.12rem; }}
.pill {{
    display:inline-block; padding:7px 13px; border-radius:30px;
    color:#d9ceff; background:rgba(131,104,255,.15);
    border:1px solid rgba(170,145,255,.32); font-size:.85rem;
}}
.feature {{
    padding: 1rem; border-radius: 18px; min-height: 128px;
    background: rgba(12, 27, 55, .76);
    border: 1px solid rgba(129, 160, 255, .22);
    backdrop-filter: blur(8px);
}}
.feature h4 {{ margin: .2rem 0 .45rem; color: #f3f5ff; }}
.feature p {{ color: #c0cce5; font-size: .9rem; margin: 0; }}
div[data-testid="stChatMessage"] {{
    background: rgba(8, 20, 43, .80);
    border: 1px solid rgba(120, 150, 255, .18);
    border-radius: 16px;
    backdrop-filter: blur(8px);
}}
.stChatInput textarea {{
    background: rgba(10, 20, 43, .9) !important;
    color: white !important;
}}
.small-muted {{ color: #aebbd5; font-size: .82rem; }}
div.stButton > button {{
    border-radius: 12px; border: 1px solid rgba(160,135,255,.45);
}}
/* Fix bottom chat input background */
[data-testid="stBottom"] {
    background: transparent !important;
}

[data-testid="stChatInput"] {
    background: rgba(15, 25, 55, 0.95) !important;
    border: 1px solid rgba(120, 150, 255, 0.3) !important;
    border-radius: 16px !important;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
}

[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: white !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #aebbd5 !important;
}
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.markdown("## 🤖 Nova AI")
    st.caption("Your personal AI companion")
    st.divider()
    if st.button("＋  New conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

     # Hidden default model
    model = "openai/gpt-oss-20b"
    st.markdown("---")
    st.markdown("### ✨ What I can do")
    st.markdown("- Explain concepts simply\n- Help write and debug code\n- Brainstorm project ideas\n- Summarize and plan tasks")
    st.markdown("---")
    st.markdown('<p class="small-muted">🔒 API key stays on the backend.<br>⚡ Powered by Groq + FastAPI</p>', unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <span class="pill">✦ GROQ-POWERED INTELLIGENCE</span>
  <h1>Meet <span class="gradient-text">Nova AI</span></h1>
  <p>Your ideas, questions and projects — powered by a fast large language model.</p>
</div>
""", unsafe_allow_html=True)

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
    st.caption("Try: “Explain how an API works with a simple example.”")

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
                    json={"messages": st.session_state.messages, "model": model},
                    timeout=120,
                )
                response.raise_for_status()
                answer = response.json()["reply"]
            except requests.exceptions.ConnectionError:
                answer = "I can’t reach the FastAPI server. Start it with `uvicorn backend.main:app --reload`."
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

    st.session_state.messages.append({"role": "assistant", "content": answer})
