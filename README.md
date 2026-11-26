# Nova AI — Streamlit + FastAPI + Groq

A beginner-friendly AI chatbot with a Streamlit dashboard, custom robot background, FastAPI backend, and Groq-hosted LLM.

## Architecture

`Browser → Streamlit frontend (:8501) → FastAPI (:8000) → Groq Chat Completions → LLM reply`

The Groq API key is read only by the backend from `.env`. It is never sent to the browser or Streamlit UI.

## 1. Requirements

- Python 3.10 or newer
- A Groq account and API key: https://console.groq.com/keys

## 2. Create and activate a virtual environment

### Windows PowerShell
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 3. Install packages

```bash
pip install -r requirements.txt
```

## 4. Add your Groq API key

Copy `.env.example` to `.env`, then replace the placeholder with your real key:

```env
GROQ_API_KEY=gsk_your_actual_key
FASTAPI_URL=http://127.0.0.1:8000
```

Do not share your key, upload `.env`, or commit it to GitHub.

## 5. Start the FastAPI backend

Open terminal 1 in the project root:

```bash
uvicorn backend.main:app --reload --port 8000
```

Test the API:
- Health: http://127.0.0.1:8000/health
- Interactive API docs: http://127.0.0.1:8000/docs

## 6. Start the Streamlit frontend

Open terminal 2 in the same project root:

```bash
streamlit run app.py
```

Open the local URL Streamlit prints, usually http://localhost:8501.

Keep both terminals running while you use the chatbot.

## Models

The starter UI offers:
- `openai/gpt-oss-20b`
- `openai/gpt-oss-120b`
- `qwen/qwen3.8-27b`

Model availability can depend on your Groq account, region, and current platform access. Check the live model list at https://console.groq.com/docs/models.

## Common problems

- **API connection error:** Start FastAPI first and check `http://127.0.0.1:8000/health`.
- **Missing API key:** Ensure `.env` is in the project root, next to `app.py`, and contains `GROQ_API_KEY=...`.
- **Model error:** Check the model ID and access in the Groq console; update `ALLOWED_MODELS` in `backend/main.py` and the select list in `app.py` together.
- **Port already in use:** Run FastAPI with another port and update `FASTAPI_URL` in `.env`.

## Project structure

```text
groq_streamlit_ai_chatbot/
├── app.py
├── backend/
│   ├── __init__.py
│   └── main.py
├── assets/
│   └── robot_dashboard.png
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```
