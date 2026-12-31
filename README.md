<div align="center">

# ✨ Nova AI

### Your Intelligent AI-Powered Workspace

An AI-powered chatbot application designed to make conversations, information discovery, and productivity smarter through an intuitive interface and modern AI technologies.

<br>

[![Live Demo](https://img.shields.io/badge/🚀_Live_Demo-Try_Nova_AI-8A2BE2?style=for-the-badge)](https://nova-ai-chatbot-43twhermzwrgqorqgmkpak.streamlit.app/)
[![GitHub](https://img.shields.io/badge/GitHub-Repository-black?style=for-the-badge&logo=github)](https://github.com/ayushdwivedi2223/Nova-AI-Chatbot)
[![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit)](https://streamlit.io/)

</div>

---

## 🌌 Overview

**Nova AI** is a modern AI chatbot platform built to provide users with an intelligent and interactive conversational experience.

The application combines a Streamlit-based frontend with a FastAPI backend and Groq-powered AI integration to deliver responsive AI interactions.

Nova AI focuses on providing a clean user experience, account-based access, guest access, and an extensible architecture for future AI-powered capabilities.

Whether you want to ask questions, explore ideas, or interact with an AI assistant, Nova AI provides a unified workspace.

## 🚀 Live Application

Experience Nova AI:

**[🌐 Launch Nova AI](https://nova-ai-chatbot-43twhermzwrgqorqgmkpak.streamlit.app/)**

Backend API:

**[FastAPI Backend](https://nova-ai-chatbot-wwsx.onrender.com/)**

API Documentation:

**[Explore API Documentation](https://nova-ai-chatbot-wwsx.onrender.com/docs)**

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🤖 AI Chatbot | Interact with an AI-powered conversational assistant. |
| 🔐 User Authentication | Create an account and securely sign in. |
| 👤 Guest Mode | Explore Nova AI without creating an account. |
| 💬 Chat Management | Start new conversations and manage chat sessions. |
| 📚 Conversation History | Access saved conversations through your account. |
| 🎨 Dual Theme | Switch between Dark and Light themes. |
| 🔎 Live Web Search | Search public web information when the feature is enabled. |
| 📎 File Processing | Supports file-related interactions through the backend. |
| ⚙️ Settings | Manage application preferences through the workspace. |
| 📱 Responsive Interface | Designed for a convenient experience across screen sizes. |

---

## 🛠️ Technology Stack

### Frontend
- Python
- Streamlit
- HTML
- CSS
- JavaScript

### Backend
- Python
- FastAPI
- REST API

### Artificial Intelligence
- Groq API
- Large Language Models (LLMs)

### Database & Storage
- MongoDB (backend configuration)
- Session State Management

### Deployment & Development
- Git & GitHub
- Streamlit Community Cloud
- Render
- VS Code

---

## 🏗️ Application Architecture

Nova AI follows a frontend-backend architecture.

```text
              USER
                |
                |
        STREAMLIT FRONTEND
                |
                |
          FASTAPI BACKEND
                |
        -------------------
        |                 |
    GROQ API          DATABASE
        |                 |
        -------------------
                |
                |
       AI-GENERATED RESPONSE
                |
                |
        STREAMLIT FRONTEND
                |
                |
              USER
```

### How It Works

1. The user interacts with the Streamlit interface.
2. The frontend sends requests to the FastAPI backend.
3. The backend processes the incoming request.
4. AI-related requests are handled through the configured Groq model.
5. Database operations manage supported user and conversation data.
6. The response is returned to the frontend and displayed to the user.

---

## 💻 Run Locally

Follow these steps to run Nova AI on your local machine.

### Prerequisites

Make sure you have installed:

- Python 3.10 or later
- Git
- VS Code or another code editor
- Groq API key

### 1. Clone the Repository

```bash
git clone https://github.com/ayushdwivedi2223/Nova-AI-Chatbot.git
```

### 2. Navigate to the Project

```bash
cd Nova-AI-Chatbot
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the appropriate backend directory and configure the required environment variables.

Example:

```env
GROQ_API_KEY=your_groq_api_key
MONGODB_URI=your_mongodb_connection_string
JWT_SECRET=your_secure_secret
```

For the Streamlit frontend, configure:

```env
FASTAPI_URL=http://127.0.0.1:8000
```

**Important:** Use your actual backend configuration and environment variable names. Never upload API keys, passwords, database credentials, or secret tokens to GitHub.

### 6. Start the Backend

Run the FastAPI application using the module path configured in your project.

Example:

```bash
uvicorn backend.main:app --reload --port 8000
```

If your backend entry-point is located elsewhere, adjust the module path accordingly.

Backend API:

```text
http://127.0.0.1:8000
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

### 7. Start the Frontend

Open another terminal and execute:

```bash
streamlit run app.py
```

Nova AI should now be accessible locally through the Streamlit URL displayed in your terminal.

---

## 🔑 Environment Configuration

| Variable | Purpose |
|---|---|
| `FASTAPI_URL` | Backend API URL used by the frontend. |
| `GROQ_API_KEY` | Authentication for Groq AI services. |
| `MONGODB_URI` | Database connection string. |
| `JWT_SECRET` | Secret used for authentication token configuration. |

Keep sensitive environment variables in deployment settings rather than committing them to the repository.

---

## ☁️ Deployment

Nova AI uses separate frontend and backend deployment services.

| Component | Platform |
|---|---|
| Frontend | Streamlit Community Cloud |
| Backend | Render |
| Source Code | GitHub |

### Deployment Links

- **Frontend:** [Nova AI Application](https://nova-ai-chatbot-43twhermzwrgqorqgmkpak.streamlit.app/)
- **Backend:** [Nova AI API](https://nova-ai-chatbot-wwsx.onrender.com/)
- **API Documentation:** [FastAPI Swagger UI](https://nova-ai-chatbot-wwsx.onrender.com/docs)

---

## 🔒 Security Considerations

Nova AI follows basic security practices:

- Authentication-based access.
- Environment-based secret configuration.
- API-based frontend/backend communication.
- Protected configuration values.
- No hardcoded production API credentials.

Never share your private API keys or authentication secrets publicly.

---

## 🔮 Future Improvements

Nova AI is designed to evolve with additional capabilities.

Potential future improvements include:

- Advanced multimodal AI interactions.
- Improved document understanding.
- Enhanced conversation management.
- More AI model integrations.
- Advanced RAG-based knowledge retrieval.
- Premium subscription features.
- Improved mobile experience.
- Additional personalization options.

---

## 🎯 Project Goals

The main goal of Nova AI is to explore and implement modern AI application development through:

- AI-powered conversational systems.
- Full-stack application architecture.
- API integration and management.
- Authentication and session handling.
- Cloud deployment.
- Modern user interface development.

---

## 👨‍💻 Developer

**Ayush Dwivedi**

B.Tech Computer Science & Engineering Student

- GitHub: [@ayushdwivedi2223](https://github.com/ayushdwivedi2223)
- Project Repository: [Nova AI Chatbot](https://github.com/ayushdwivedi2223/Nova-AI-Chatbot)
- Live Application: [Try Nova AI](https://nova-ai-chatbot-43twhermzwrgqorqgmkpak.streamlit.app/)

---

## ⭐ Support

If you find Nova AI interesting, consider giving this repository a ⭐ on GitHub.

Your support and feedback are appreciated!

---

<div align="center">

### Built with ❤️ by Ayush Dwivedi

**Nova AI — Think Smarter. Explore Further.**

</div>
